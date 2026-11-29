"""Novedades de la 1.8.0 en Claude Code, Codex, los límites y la conversación (encargo F1).

1. Mayús+Intro en el cuadro de respuesta escribe un salto de línea, nunca un tabulador vertical.
2. Fable según el plan, créditos de uso: detener el turno, preguntar antes de enviar, la cola y el relevo.
3. «Aprobar sin empezar todavía» en el plan de Claude.
4. Lo que el agente no tiene en Ctrl+IA (Chrome, uso del ordenador) y ``--no-chrome``.
5. Volver a enviar el mensaje cuando se reinicia el límite de uso.
6. Mensajes sugeridos por Claude (``prompt_suggestion``).
7. Llamadas diferidas que no corren al cerrar la ventana.

Todo con datos simulados: sin Claude Code ni Codex de verdad y sin red.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from types import SimpleNamespace

import pytest
import wx

from app.core.configuracion import Configuracion
from app.services.agentes import claude as modulo_claude
from app.services.agentes import codex as modulo_codex
from app.services.agentes.base import (
	Adjunto,
	AjustesSesion,
	BloqueoCreditos,
	Conversacion,
	Estado,
	EstadoProveedor,
	Evento,
	Proveedor,
	RespuestaPermiso,
	TipoEvento,
)
from app.services.agentes.claude import ProveedorClaude, _ProcesoClaude, _Turno, notas_capacidades
from app.services.almacen import Almacen
from app.services.dialogo_agentes import ConversacionEntreSesiones, EstadoDialogo, Participante
from app.services.gestor import CreditosDeUso, GestorSesiones, MensajeVista, es_limite_de_uso, hora_reinicio
from app.ui import avisos
from tests.ayudas_wx import procesar_eventos

FAKE_CLAUDE = Path(__file__).parent / "fakes" / "fake_claude.py"
FUTURO = time.time() + 3600


# ---------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------


class Recolector:
	def __init__(self) -> None:
		self.eventos: list[Evento] = []

	def __call__(self, evento: Evento) -> None:
		self.eventos.append(evento)

	def avisos(self, clave: str) -> list[Evento]:
		return [e for e in self.eventos if e.tipo is TipoEvento.AVISO and e.datos.get(clave)]


def _proceso_falso() -> SimpleNamespace:
	"""Un ``claude -p`` que solo apunta lo que se le escribe."""
	escrito: list[dict] = []
	return SimpleNamespace(vivo=True, escrito=escrito, escribir_json=lambda datos: escrito.append(datos) or True,
		cerrar_entrada=lambda: None, esperar_fin=lambda _t=0: True, terminar=lambda **_k: None,
		errores_recientes=lambda _n=0: [])


def _conversacion_con_turno(proveedor: ProveedorClaude, recolector: Recolector, **ajustes):
	"""Una conversación de Claude con un turno en marcha sobre un proceso falso."""
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=Path("."), **ajustes), recolector)
	vivo = _ProcesoClaude()
	vivo.proceso = _proceso_falso()
	turno = _Turno(vivo)
	turno.mensaje_escrito = True
	conversacion._turno = turno  # noqa: SLF001
	conversacion._vivo = vivo  # noqa: SLF001
	return conversacion, turno, vivo.proceso


def _limites(overage: bool, **info) -> str:
	datos = {"status": "allowed_warning", "isUsingOverage": overage,
		"unifiedWindows": {"seven_day_overage_included": {"utilization": 1.0, "resetsAt": FUTURO}}}
	datos.update(info)
	return json.dumps({"type": "rate_limit_event", "rate_limit_info": datos})


def _interrumpido(proceso) -> bool:
	return any((d.get("request") or {}).get("subtype") == "interrupt" for d in proceso.escrito)


@pytest.fixture
def ventana(app_wx, tmp_path, monkeypatch):
	from app.ui.ventana_principal import VentanaPrincipal

	monkeypatch.setattr(avisos, "notificacion_sistema", lambda *a, **k: None)
	monkeypatch.setattr(avisos, "sonar", lambda *a, **k: None)
	config = Configuracion(tmp_path / "settings.json")
	config.establecer_varias({
		"historial.claude": False, "historial.codex": False, "historial.antigravity": False,
		"general.confirmar_salida": False, "anuncios.sonidos": False, "general.abrir_ultima_sesion": False,
		"agentes.puntos_restauracion": False,
	})
	almacen = Almacen(tmp_path / "prueba.db")
	proveedores = {"claude": ProveedorClaude(orden_base=[sys.executable, str(FAKE_CLAUDE)])}
	marco = VentanaPrincipal(config, None, almacen=almacen, proveedores=proveedores)
	procesar_eventos()
	yield marco
	if marco:
		marco.salir()
		procesar_eventos()


@pytest.fixture
def anuncios(monkeypatch):
	dichos: list[str] = []
	monkeypatch.setattr(avisos, "anunciar", lambda texto, *a, **k: dichos.append(texto))
	return dichos


# ---------------------------------------------------------------------------
# 1. Mayús+Intro
# ---------------------------------------------------------------------------


def test_normalizar_saltos_quita_el_tabulador_vertical():
	from app.ui.vp_conversacion import normalizar_saltos

	assert normalizar_saltos("uno\vdos\r\ntres\rcuatro") == "uno\ndos\ntres\ncuatro"
	assert normalizar_saltos("sin nada") == "sin nada"


@pytest.mark.parametrize("mayusculas", [True, False])
def test_intro_y_mayus_intro_escriben_un_salto_de_linea(ventana, mayusculas):
	ventana.respuesta.ChangeValue("hola")
	ventana.respuesta.SetInsertionPointEnd()
	evento = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
	evento.SetKeyCode(wx.WXK_RETURN)
	evento.SetShiftDown(mayusculas)
	ventana._al_tecla_respuesta(evento)  # noqa: SLF001
	assert not evento.GetSkipped()  # el cuadro no mete su propio carácter
	assert ventana.respuesta.GetValue() == "hola\n"
	assert "\v" not in ventana.respuesta.GetValue()


def test_control_intro_no_lo_toca(ventana):
	evento = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
	evento.SetKeyCode(wx.WXK_RETURN)
	evento.SetControlDown(True)
	ventana._al_tecla_respuesta(evento)  # noqa: SLF001
	assert evento.GetSkipped()


def test_al_enviar_el_tabulador_vertical_llega_como_salto(ventana, monkeypatch):
	enviados = []
	ventana.sesion_actual = "ctrlia:x"
	monkeypatch.setattr(ventana, "fila_de", lambda clave: SimpleNamespace(propia=True, importada=False, conservada=False))
	monkeypatch.setattr(ventana, "enviar_mensaje", lambda clave, texto, *a, **k: enviados.append(texto) or True)
	ventana.respuesta.ChangeValue("uno\vdos")
	ventana._enviar_desde_cuadro(ahora=False)  # noqa: SLF001
	assert enviados == ["uno\ndos"]


# ---------------------------------------------------------------------------
# 2. Fable y los créditos de uso
# ---------------------------------------------------------------------------


def test_fable_solo_se_ofrece_con_un_plan_que_lo_incluye():
	proveedor = ProveedorClaude(orden_base=["claude"])
	assert "fable" not in [m.id for m in proveedor.modelos()]  # sin plan conocido
	proveedor.fijar_plan("pro")
	assert "fable" not in [m.id for m in proveedor.modelos()]
	for plan in ("max", "ultra", "MAX"):
		proveedor.fijar_plan(plan)
		assert "fable" in [m.id for m in proveedor.modelos()]
	# Una sesión que ya lo tiene lo conserva, con su aviso.
	proveedor.fijar_plan("pro")
	assert "créditos de uso" in proveedor.opcion_modelo("fable").etiqueta


def test_detectar_guarda_el_plan(monkeypatch):
	from app.services.agentes import procesos

	monkeypatch.setattr(procesos, "version_de", lambda orden: "2.1.331")
	monkeypatch.setattr(procesos, "ejecutar_y_leer", lambda *a, **k: (0, json.dumps(
		{"loggedIn": True, "authMethod": "claude.ai", "email": "x@y.z", "subscriptionType": "max"}), ""))
	proveedor = ProveedorClaude(orden_base=["claude"])
	estado = proveedor.detectar()
	assert estado.plan == "max" and proveedor.plan == "max" and proveedor.plan_incluye_fable()


def test_creditos_para_segun_el_plan_y_los_creditos():
	proveedor = ProveedorClaude(orden_base=["claude"], detener_creditos=False)
	sin_plan = proveedor.creditos_para("fable")
	assert sin_plan is not None and not sin_plan.preguntar and "no ha confirmado" in sin_plan.motivo
	proveedor.fijar_plan("pro")
	pro = proveedor.creditos_para("fable")
	assert pro is not None and not pro.preguntar and "(Pro) no incluye Fable" in pro.motivo
	proveedor.fijar_plan("max")
	assert proveedor.creditos_para("fable") is None
	assert proveedor.creditos_para("opus") is None
	proveedor.marcar_creditos(True, True, FUTURO)
	en_creditos = proveedor.creditos_para("fable")
	assert en_creditos is not None and en_creditos.preguntar and "ya se cobran en créditos de uso" in en_creditos.motivo
	assert proveedor.creditos_para("opus") is None  # los demás modelos solo avisan
	proveedor._detener_creditos = True  # noqa: SLF001
	assert proveedor.creditos_para("opus").preguntar
	# Pasado su reinicio, deja de estar en créditos.
	proveedor.marcar_creditos(True, True, time.time() - 1)
	assert not proveedor.fable_en_creditos() and proveedor.creditos_para("fable") is None


def test_turno_de_fable_que_pasa_a_creditos_se_detiene_sin_matar_el_proceso():
	proveedor = ProveedorClaude(orden_base=["claude"], detener_creditos=False)
	proveedor.fijar_plan("max")
	recolector = Recolector()
	conversacion, turno, proceso = _conversacion_con_turno(proveedor, recolector, modelo="fable")
	try:
		conversacion._al_linea(turno, _limites(True))  # noqa: SLF001
		assert _interrumpido(proceso)  # como Control+punto
		detenido = recolector.avisos("creditos_detenido")
		assert len(detenido) == 1 and detenido[0].datos["uso_extra"]
		assert "ya se cobra en créditos de uso" in detenido[0].texto and "Usar créditos de uso" in detenido[0].texto
		assert proveedor.fable_en_creditos()
		assert proveedor._fable_en_creditos == pytest.approx(FUTURO)  # noqa: SLF001 - hasta su resetsAt
		# Llega otra vez: no se repite.
		conversacion._al_linea(turno, _limites(True))  # noqa: SLF001
		assert len(recolector.avisos("creditos_detenido")) == 1
	finally:
		turno.terminado = True


def test_el_modelo_del_turno_es_el_de_la_ultima_respuesta():
	proveedor = ProveedorClaude(orden_base=["claude"], detener_creditos=False)
	proveedor.fijar_plan("max")
	recolector = Recolector()
	conversacion, turno, proceso = _conversacion_con_turno(proveedor, recolector)
	try:
		conversacion._al_linea(turno, json.dumps({"type": "assistant", "parent_tool_use_id": None,  # noqa: SLF001
			"message": {"id": "m1", "model": "claude-fable-5", "content": [{"type": "text", "text": "Hola"}]}}))
		conversacion._al_linea(turno, json.dumps({"type": "assistant", "parent_tool_use_id": None,  # noqa: SLF001
			"message": {"id": "m2", "model": "<synthetic>", "content": []}}))
		assert turno.modelo == "claude-fable-5"
		conversacion._al_linea(turno, _limites(True))  # noqa: SLF001
		assert _interrumpido(proceso)
	finally:
		turno.terminado = True


def test_con_creditos_elegidos_o_tras_el_resultado_no_se_detiene():
	proveedor = ProveedorClaude(orden_base=["claude"], detener_creditos=False)
	proveedor.fijar_plan("max")
	recolector = Recolector()
	conversacion, turno, proceso = _conversacion_con_turno(proveedor, recolector, modelo="fable")
	try:
		turno.con_creditos = True
		conversacion._al_linea(turno, _limites(True))  # noqa: SLF001
		assert not _interrumpido(proceso) and not recolector.avisos("uso_extra")
		turno.con_creditos = False
		turno.tras_resultado = True  # la respuesta ya estaba completa: el siguiente envío es el que pregunta
		conversacion._al_linea(turno, _limites(True))  # noqa: SLF001
		assert not _interrumpido(proceso) and proveedor.fable_en_creditos()
		# Un turno de Fable sin créditos lo quita.
		conversacion._al_linea(turno, _limites(False))  # noqa: SLF001
		assert not proveedor.fable_en_creditos()
	finally:
		turno.terminado = True


def test_otro_modelo_solo_avisa_salvo_con_la_opcion():
	for detener in (False, True):
		proveedor = ProveedorClaude(orden_base=["claude"], detener_creditos=detener)
		recolector = Recolector()
		conversacion, turno, proceso = _conversacion_con_turno(proveedor, recolector, modelo="opus")
		try:
			conversacion._al_linea(turno, _limites(True))  # noqa: SLF001
			assert _interrumpido(proceso) is detener
			assert len(recolector.avisos("uso_extra")) == 1
			assert bool(recolector.avisos("creditos_detenido")) is detener
			assert proveedor.en_creditos() and not proveedor.fable_en_creditos()
		finally:
			turno.terminado = True


def test_la_cola_no_sale_con_creditos_sin_elegirlo():
	proveedor = ProveedorClaude(orden_base=["claude"], minutos_abierto=0, detener_creditos=False)
	proveedor.fijar_plan("max")
	proveedor.marcar_creditos(True, True, FUTURO)
	recolector = Recolector()
	conversacion, turno, _proceso = _conversacion_con_turno(proveedor, recolector, modelo="fable")
	lanzados = []
	conversacion._lanzar_turno = lambda *a: lanzados.append(a)  # noqa: SLF001
	conversacion._encolar("en cola", [], "u-1")  # noqa: SLF001
	conversacion._encolar("con créditos", [], "u-2")  # noqa: SLF001
	conversacion._uuids_con_creditos.add("u-2")  # noqa: SLF001 - la persona lo eligió para este
	turno.ultimo_resultado = {"type": "result", "subtype": "success"}
	conversacion._cerrar_turno(turno, salio=True)  # noqa: SLF001
	devueltos = recolector.avisos("no_enviado_creditos")
	assert [e.datos["devolver_texto"] for e in devueltos] == ["en cola"]
	assert [a[0] for a in lanzados] == ["con créditos"]


def test_el_permiso_de_creditos_vale_para_un_mensaje():
	proveedor = ProveedorClaude(orden_base=["claude"])
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=Path(".")), Recolector())
	conversacion.permitir_creditos("hola")
	assert conversacion._tomar_permiso_creditos("hola")  # noqa: SLF001
	assert not conversacion._tomar_permiso_creditos("hola")  # noqa: SLF001 - nunca se recuerda


class _ConversacionFalsa(Conversacion):
	def __init__(self, ajustes, al_evento):
		super().__init__(ajustes, al_evento)
		self.enviados: list[str] = []
		self.con_creditos: list[str] = []
		self.ocupada_ya = False

	@property
	def ocupada(self) -> bool:
		return self.ocupada_ya

	def enviar(self, texto: str, adjuntos: Sequence[Adjunto] = ()) -> None:
		self.enviados.append(texto)
		self.ajustes.id_externo = self.ajustes.id_externo or "externo-1"

	def permitir_creditos(self, texto: str) -> None:
		self.con_creditos.append(texto)

	def detener(self) -> None:
		pass

	def responder(self, solicitud_id: str, respuesta: RespuestaPermiso) -> None:
		pass

	def cerrar(self) -> None:
		pass


class _ProveedorFalso(Proveedor):
	id = "falso"
	nombre = "Agente falso"

	def __init__(self) -> None:
		self.bloqueo: BloqueoCreditos | None = None
		self.conversaciones: list[_ConversacionFalsa] = []

	def detectar(self) -> EstadoProveedor:
		return EstadoProveedor(True)

	def crear_conversacion(self, ajustes, al_evento):
		conversacion = _ConversacionFalsa(ajustes, al_evento)
		self.conversaciones.append(conversacion)
		return conversacion

	def creditos_para(self, modelo: str) -> BloqueoCreditos | None:
		return self.bloqueo


@pytest.fixture
def gestor(tmp_path):
	almacen = Almacen(tmp_path / "g.db")
	proveedor = _ProveedorFalso()
	eventos: list[tuple[str, Evento]] = []
	opciones = {"historial.claude": False, "historial.codex": False, "historial.antigravity": False,
		"historial.ollama": False, "agentes.puntos_restauracion": False}
	gestor = GestorSesiones(almacen, {"falso": proveedor}, lambda c, e: eventos.append((c, e)),
		lambda clave, defecto: opciones.get(clave, defecto))
	clave = gestor.nueva_sesion("falso", AjustesSesion(carpeta=tmp_path, titulo="Prueba", modelo="fable"))
	yield SimpleNamespace(gestor=gestor, proveedor=proveedor, eventos=eventos, clave=clave, opciones=opciones)
	gestor.cerrar_todo()
	almacen.cerrar()


def test_el_gestor_no_envia_con_creditos_sin_que_se_elija(gestor):
	g, clave = gestor.gestor, gestor.clave
	gestor.proveedor.bloqueo = BloqueoCreditos(True, "Los turnos con Fable ya se cobran en créditos de uso.", "Fable")
	assert g.creditos(clave) is gestor.proveedor.bloqueo
	with pytest.raises(CreditosDeUso):
		g.enviar(clave, "hola")
	assert not [m for m in g.mensajes(clave) if m.rol == "usuario"]  # no se guarda nada
	g.enviar(clave, "hola", con_creditos=True)
	conversacion = gestor.proveedor.conversaciones[-1]
	assert conversacion.enviados == ["hola"] and conversacion.con_creditos == ["hola"]
	# Si el plan no lo incluye, ni eligiéndolo.
	gestor.proveedor.bloqueo = BloqueoCreditos(False, "Tu plan no incluye Fable.", "Fable")
	with pytest.raises(CreditosDeUso):
		g.enviar(clave, "otra", con_creditos=True)


def test_preguntar_aparte_nunca_va_con_creditos(gestor):
	g, clave = gestor.gestor, gestor.clave
	type(gestor.proveedor).capacidades = SimpleNamespace(preguntar_aparte=True)
	try:
		g.almacen.actualizar_sesion(clave, id_externo="externo-1")
		gestor.proveedor.bloqueo = BloqueoCreditos(True, "En créditos.", "Fable")
		with pytest.raises(CreditosDeUso):
			g.preguntar_aparte(clave, "¿Qué hiciste?")
	finally:
		del type(gestor.proveedor).capacidades


def test_un_mensaje_de_la_cola_devuelto_se_quita_de_la_lista(gestor):
	g, clave = gestor.gestor, gestor.clave
	g.enviar(clave, "primero")
	g._recibir(clave, Evento(TipoEvento.AVISO, "No sale.", {  # noqa: SLF001
		"devolver_texto": "Presentación de skills\n\nprimero", "no_enviado_creditos": True}))
	aviso = gestor.eventos[-1][1]
	assert aviso.datos["devolver_texto"] == "primero" and aviso.datos["id_anadido"]
	assert g.almacen.mensaje(aviso.datos["id_anadido"]).datos.get("no_entregado")


def test_elegir_opcion_con_cancelar_predeterminado(app_wx):
	from app.ui.accesibilidad.dialogos import DialogoMensaje

	dialogo = DialogoMensaje(None, "Pregunta " * 40, "Créditos de uso",
		opciones=["Usar créditos de uso", "Cambiar de &modelo"], cancelar_predeterminado=True)
	try:
		assert dialogo.GetDefaultItem() is dialogo.boton_cancelar
		assert isinstance(dialogo.cuerpo, wx.StaticText)  # el lector lo lee con el diálogo; el foco va a Cancelar
		etiquetas = [b.GetLabel() for b in dialogo.GetChildren()[0].GetChildren() if isinstance(b, wx.Button)]
		assert etiquetas[0] == "Usar créditos de uso"  # sin letra de acceso
		letras = [e[e.index("&") + 1].lower() for e in etiquetas if "&" in e]
		assert len(letras) == len(set(letras))
	finally:
		dialogo.Destroy()


def test_la_ventana_pregunta_antes_de_enviar_con_creditos(ventana, monkeypatch, anuncios):
	from app.ui import vp_conversacion

	bloqueo = BloqueoCreditos(True, "Los turnos con Fable ya se cobran en créditos de uso.", "Fable")
	monkeypatch.setattr(ventana.gestor, "creditos", lambda clave: bloqueo)
	monkeypatch.setattr(ventana, "fila_de", lambda clave: SimpleNamespace(titulo="Mi sesión", proveedor="claude"))
	preguntas = []
	enviados = []
	monkeypatch.setattr(ventana.gestor, "enviar", lambda *a, **k: enviados.append(k.get("con_creditos")))
	respuesta = {"valor": None}

	def elegir(padre, mensaje, titulo, opciones, cancelar_predeterminado=False):
		preguntas.append((mensaje, opciones, cancelar_predeterminado))
		return respuesta["valor"]

	monkeypatch.setattr(vp_conversacion, "elegir_opcion", elegir)
	assert not ventana.enviar_mensaje("ctrlia:x", "hola")  # Cancelar
	assert "«Mi sesión»" in preguntas[0][0] and preguntas[0][2] is True
	assert preguntas[0][1] == ["Usar créditos de uso", "Cambiar de &modelo"]
	assert not enviados
	respuesta["valor"] = 0
	assert ventana.enviar_mensaje("ctrlia:x", "hola")
	assert enviados == [True]
	# El relevo entre sesiones no pregunta: el texto vuelve al cuadro con el motivo.
	from app.ui.dialogos import dialogo_agentes

	conservados = []
	monkeypatch.setattr(dialogo_agentes, "conservar", lambda v, clave, texto, motivo: conservados.append((texto, motivo)))
	assert not ventana.enviar_mensaje("ctrlia:x", "del relevo", relevo=True)
	assert conservados and conservados[0][0] == "del relevo" and "créditos de uso" in conservados[0][1]
	assert len(preguntas) == 2


def test_la_ventana_no_envia_si_el_plan_no_incluye_fable(ventana, monkeypatch):
	from app.ui import vp_conversacion

	bloqueo = BloqueoCreditos(False, "Tu plan de Claude (Pro) no incluye Fable.", "Fable")
	monkeypatch.setattr(ventana.gestor, "creditos", lambda clave: bloqueo)
	monkeypatch.setattr(ventana.gestor, "estado_proveedor", lambda _p: EstadoProveedor(True, plan="pro"))
	ventana.gestor.proveedor("claude").fijar_plan("pro")
	monkeypatch.setattr(ventana, "fila_de", lambda clave: SimpleNamespace(titulo="S", proveedor="claude"))
	mostrados = []
	monkeypatch.setattr(vp_conversacion, "mostrar_mensaje", lambda padre, texto, *a, **k: mostrados.append(texto))
	monkeypatch.setattr(ventana.gestor, "enviar", lambda *a, **k: pytest.fail("no debía enviarse"))
	assert not ventana.enviar_mensaje("ctrlia:x", "hola")
	assert mostrados == ["Tu plan de Claude (Pro) no incluye Fable."]


def test_nombres_de_los_limites():
	recolector = Recolector()
	conversacion = ProveedorClaude(orden_base=["claude"]).crear_conversacion(AjustesSesion(carpeta=Path(".")), recolector)
	conversacion._al_limites({"rate_limit_info": {"unifiedWindows": {  # noqa: SLF001
		"seven_day_overage_included": {"utilization": 0.4}, "overage": {"utilization": 0.1}}}})
	textos = [e.texto for e in recolector.eventos if e.tipo is TipoEvento.LIMITES]
	assert textos == ["El límite semanal de Fable: has usado el 40 %.", "El límite de los créditos de uso: has usado el 10 %."]


# ---------------------------------------------------------------------------
# 3. Aprobar el plan sin empezar
# ---------------------------------------------------------------------------


def _plan(conversacion, recolector):
	vivo = _ProcesoClaude()
	vivo.proceso = _proceso_falso()
	turno = _Turno(vivo)
	conversacion._turno = turno  # noqa: SLF001
	conversacion._al_peticion_control(turno, {"type": "control_request", "request_id": "p1", "request": {  # noqa: SLF001
		"subtype": "can_use_tool", "tool_name": "ExitPlanMode", "input": {"plan": "1. Leer\n2. Cambiar"}}})
	return next(e for e in recolector.eventos if e.tipo is TipoEvento.PERMISO).datos["solicitud"], turno


def test_aprobar_sin_empezar_deniega_y_sigue_en_plan():
	recolector = Recolector()
	conversacion = ProveedorClaude(orden_base=["claude"]).crear_conversacion(
		AjustesSesion(carpeta=Path("."), modo_permiso="plan"), recolector)
	solicitud, turno = _plan(conversacion, recolector)
	assert [o.id for o in solicitud.opciones] == ["aprobar_editar", "aprobar", "aprobar_sin_empezar", "seguir"]
	assert solicitud.opcion_segura().id == "seguir"  # Intro sigue planificando
	conversacion.responder("p1", RespuestaPermiso("aprobar_sin_empezar", mensaje="Abre una incidencia."))
	cuerpo = turno.proceso.escrito[-1]["response"]["response"]
	assert cuerpo["behavior"] == "deny" and "no empieces a ponerlo en marcha" in cuerpo["message"]
	assert cuerpo["message"].endswith("\n\nAbre una incidencia.") and "updatedPermissions" not in cuerpo
	assert conversacion.ajustes.modo_permiso == "plan"
	assert recolector.avisos("plan_sin_empezar")


def test_el_dialogo_del_plan_tiene_intro_en_seguir_y_letras_sin_repetir(app_wx):
	from app.ui.dialogos.solicitud import DialogoSolicitud

	recolector = Recolector()
	conversacion = ProveedorClaude(orden_base=["claude"]).crear_conversacion(AjustesSesion(carpeta=Path(".")), recolector)
	solicitud, _turno = _plan(conversacion, recolector)
	dialogo = DialogoSolicitud(None, solicitud, "Sesión")
	try:
		botones = [b for b in dialogo.GetChildren()[0].GetChildren() if isinstance(b, wx.Button)]
		assert dialogo.GetDefaultItem().GetLabel().replace("&", "") == "Seguir planificando"
		letras = [b.GetLabel()[b.GetLabel().index("&") + 1].lower() for b in botones if "&" in b.GetLabel()]
		assert len(letras) == len(set(letras)) == len(botones)
		assert not {"d", "q"} & set(letras)  # Detalle y «Qué cambiar del plan»
	finally:
		dialogo.Destroy()


def _relevo():
	enviados: list[tuple[str, str]] = []
	mensajes: dict[str, list[MensajeVista]] = {"A": [], "B": []}
	avisados: list[tuple[str, bool]] = []
	a = Participante("A", "Claude Code", "Planifica", "claude")
	b = Participante("B", "Codex", "Ejecuta", "codex")

	def ultima(clave):
		return mensajes[clave][-1] if mensajes[clave] else None

	conversacion = ConversacionEntreSesiones(a, b, "Haz un plan.", 4, lambda c, t: enviados.append((c, t)) or True,
		ultima, lambda texto, importante: avisados.append((texto, importante)), reloj=lambda: 0.0)
	return conversacion, enviados, mensajes, avisados


def test_el_relevo_se_pausa_con_un_plan_aprobado_sin_empezar():
	conversacion, enviados, mensajes, avisados = _relevo()
	conversacion.empezar()
	conversacion.al_evento("A", Evento(TipoEvento.PERMISO, "plan", {"solicitud": object()}))
	assert conversacion.estado is EstadoDialogo.PAUSADA
	conversacion.al_evento("A", Evento(TipoEvento.AVISO, "Aprobado sin empezar.", {"plan_sin_empezar": True}))
	mensajes["A"].append(MensajeVista("asistente", "El plan está listo.", 1.0, id=1))
	conversacion.al_evento("A", Evento(TipoEvento.FIN_TURNO, "", {"correcto": True, "interrumpido": False}))
	assert conversacion.estado is EstadoDialogo.ESPERANDO_RELEVO and conversacion.pendiente is not None
	assert len(enviados) == 1  # no se ha pasado a la otra sesión
	assert any("El plan de Claude Code está aprobado, pero no hay que empezarlo todavía" in t and imp for t, imp in avisados)
	assert conversacion.aprobar_relevo()
	assert enviados[-1][0] == "B"


# ---------------------------------------------------------------------------
# 4. Lo que no hay aquí y --no-chrome
# ---------------------------------------------------------------------------


def test_notas_de_capacidades():
	con, sin, remota = notas_capacidades(True), notas_capacidades(False), notas_capacidades(True, remota=True)
	assert "mcp__claude-in-chrome__" in con[0] and "Preferencias, Agentes" in sin[0] and "SSH" in remota[0]
	for notas in (con, sin, remota):
		assert "mcp__computer-use__" in notas[-1] and "mcp__Claude_Browser__" in notas[-1]


def test_no_chrome_y_las_notas_van_en_la_orden(tmp_path):
	sin = ProveedorClaude(orden_base=["claude"], chrome=False).crear_conversacion(AjustesSesion(carpeta=tmp_path), Recolector())
	orden = sin.construir_orden()
	assert "--no-chrome" in orden and "--chrome" not in orden
	sistema = next(a for a in orden if a.startswith("--append-system-prompt="))
	assert "Claude en Chrome está desactivado" in sistema and "mcp__computer-use__" in sistema
	con = ProveedorClaude(orden_base=["claude"], chrome=True).crear_conversacion(AjustesSesion(carpeta=tmp_path), Recolector())
	orden = con.construir_orden()
	assert "--chrome" in orden and "--no-chrome" not in orden
	remota = ProveedorClaude(orden_base=["claude"], chrome=False).crear_conversacion(
		AjustesSesion(carpeta=Path("/home/ana"), extra={"remoto": {"equipo": "mac"}}), Recolector())
	orden = remota._orden_completa()  # noqa: SLF001
	assert "--no-chrome" not in orden and "--chrome" not in orden


def test_las_notas_no_hacen_fresco_el_prompt_de_una_sesion_antigua_sin_nada_propio(tmp_path):
	ajustes = AjustesSesion(carpeta=tmp_path, id_externo="11111111-2222-3333-4444-555555555555")
	proveedor = ProveedorClaude(orden_base=["claude"], chrome=False)
	conversacion = proveedor.crear_conversacion(ajustes, Recolector())
	assert "--system-prompt-snapshot" not in conversacion.construir_orden()
	proveedor._chrome = True  # noqa: SLF001 - cambian las notas: el prompt se rehace
	assert "--system-prompt-snapshot" in conversacion.construir_orden()


def test_codex_dice_lo_que_no_tiene_en_cada_turno(tmp_path):
	from tests.test_agente_codex import FALSO, peticiones
	from tests.test_agente_codex import Recolector as RecolectorCodex

	registro = tmp_path / "registro.jsonl"
	proveedor = modulo_codex.ProveedorCodex(orden=[sys.executable, str(FALSO), "normal", str(registro)])
	eventos = RecolectorCodex()
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=tmp_path, extra={"instrucciones": "En verso."}),
		eventos)
	try:
		conversacion.enviar("hola")
		eventos.esperar(TipoEvento.FIN_TURNO)
		contexto = peticiones(registro, "turn/start")[0]["params"]["additionalContext"]
		assert contexto["ctrlia_capacidades"]["kind"] == "application"
		assert "Codex Cloud" in contexto["ctrlia_capacidades"]["value"]
		assert contexto["ctrlia_instrucciones"]["value"] == "En verso."
	finally:
		conversacion.cerrar()
		proveedor.cerrar()


# ---------------------------------------------------------------------------
# 5. Volver a enviar cuando se reinicia el límite
# ---------------------------------------------------------------------------


def test_reconocer_el_limite_por_el_texto():
	assert es_limite_de_uso("Claude AI usage limit reached")
	assert es_limite_de_uso("You've hit your limit · resets 3pm")
	assert es_limite_de_uso("Rate limit reached for requests")
	assert not es_limite_de_uso("rate limit warning")
	assert not es_limite_de_uso("stay within the rate limit")  # «within» lleva «hit» dentro
	assert not es_limite_de_uso("Has llegado al límite de uso")
	assert hora_reinicio(time.mktime(time.localtime())) == time.strftime("%H:%M")


def test_reinicio_de_codex_de_las_ventanas_al_100():
	ahora = 1000.0
	limites = {"primary": {"usedPercent": 100, "resetsAt": 5000}, "secondary": {"usedPercent": 100, "resetsAt": 3000}}
	assert modulo_codex.reinicio_limite(limites, ahora) == 3000
	assert modulo_codex.reinicio_limite({"primary": {"usedPercent": 50, "resetsAt": 3000}}, ahora) is None
	leido = {"rateLimits": {"primary": {"usedPercent": 10, "resetsAt": 2000}},
		"rateLimitsByLimitId": {"otro": {"primary": {"usedPercent": 100, "resetsAt": 4000}}}}
	assert modulo_codex.reinicio_limite(leido, ahora) == 4000
	assert modulo_codex.reinicio_limite({"primary": {"usedPercent": 100, "resetsAt": 500}}, ahora) is None  # ya pasó


def test_codex_da_la_hora_del_limite_alcanzado(tmp_path):
	from tests.test_agente_codex import FALSO
	from tests.test_agente_codex import Recolector as RecolectorCodex

	proveedor = modulo_codex.ProveedorCodex(orden=[sys.executable, str(FALSO), "fallo", str(tmp_path / "r.jsonl")])
	eventos = RecolectorCodex()
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=tmp_path), eventos)
	conversacion._ultimos_limites = {"primary": {"usedPercent": 100, "resetsAt": FUTURO}}  # noqa: SLF001
	try:
		conversacion.enviar("hola")
		eventos.esperar(TipoEvento.FIN_TURNO)
		error = eventos.de_tipo(TipoEvento.ERROR)[0]
		assert error.datos["limite_alcanzado"] is True and error.datos["reinicio"] == pytest.approx(FUTURO)
	finally:
		conversacion.cerrar()
		proveedor.cerrar()


def test_claude_da_la_hora_del_limite_rechazado():
	recolector = Recolector()
	conversacion = ProveedorClaude(orden_base=["claude"]).crear_conversacion(AjustesSesion(carpeta=Path(".")), recolector)
	conversacion._al_limites({"rate_limit_info": {"status": "rejected", "rateLimitType": "five_hour",  # noqa: SLF001
		"resetsAt": FUTURO}})
	alcanzado = recolector.avisos("limite_alcanzado")
	assert len(alcanzado) == 1 and alcanzado[0].datos["reinicio"] == FUTURO
	assert alcanzado[0].texto.startswith("Has llegado al límite de las próximas horas")


def _limite(g, clave, reinicio, tipo=TipoEvento.AVISO, texto="Límite"):
	g._recibir(clave, Evento(tipo, texto, {"limite_alcanzado": True, "reinicio": reinicio}))  # noqa: SLF001


def test_se_retiene_y_se_vuelve_a_enviar_al_reiniciarse(gestor):
	g, clave = gestor.gestor, gestor.clave
	g.enviar(clave, "haz la tarea")
	conversacion = gestor.proveedor.conversaciones[-1]
	reinicio = time.time() + 120
	_limite(g, clave, reinicio)
	retenido = g.retenido(clave)
	assert retenido is not None and retenido.texto == "haz la tarea" and retenido.proveedor == "falso"
	aviso = next(e for _c, e in gestor.eventos if e.datos.get("mensaje_retenido"))
	assert "volverá a enviar tu mensaje cuando se reinicie, a las" in aviso.texto and "Control+punto" in aviso.texto
	g.revisar_retenidos(ahora=reinicio + 1)  # aún dentro del margen
	assert conversacion.enviados == ["haz la tarea"]
	conversacion.ocupada_ya = True
	g.revisar_retenidos(ahora=reinicio + 10)  # hay otro turno en marcha: espera
	assert g.retenido(clave) is not None and conversacion.enviados == ["haz la tarea"]
	conversacion.ocupada_ya = False
	g.revisar_retenidos(ahora=reinicio + 10)
	assert conversacion.enviados == ["haz la tarea", "haz la tarea"] and g.retenido(clave) is None
	reenviado = next(e for _c, e in gestor.eventos if e.datos.get("mensaje_reenviado"))
	assert reenviado.texto == "El límite de uso se ha reiniciado: vuelvo a enviar tu mensaje."
	assert [m.texto for m in g.mensajes(clave) if m.rol == "usuario"] == ["haz la tarea", "haz la tarea"]


@pytest.mark.parametrize("cancelar", ["detener", "otro_mensaje", "cerrar", "archivar", "salir"])
def test_lo_cancelan_detener_otro_mensaje_cerrar_archivar_y_salir(gestor, cancelar):
	g, clave = gestor.gestor, gestor.clave
	g.enviar(clave, "haz la tarea")
	_limite(g, clave, time.time() + 120)
	assert g.retenido(clave) is not None
	if cancelar == "detener":
		g.detener(clave)
	elif cancelar == "otro_mensaje":
		g.enviar(clave, "otra cosa")
	elif cancelar == "cerrar":
		g.cerrar_conversacion(clave)
	elif cancelar == "archivar":
		g.ocultar(clave)
	else:
		g.cerrar_todo()
	assert g.retenido(clave) is None


def test_sin_hora_no_se_retiene_y_se_dice(gestor):
	g, clave = gestor.gestor, gestor.clave
	g.enviar(clave, "haz la tarea")
	conversacion = gestor.proveedor.conversaciones[-1]
	conversacion.ocupada_ya = True
	g._recibir(clave, Evento(TipoEvento.ERROR, "Claude AI usage limit reached"))  # noqa: SLF001
	assert g.retenido(clave) is None
	sin_hora = [e for _c, e in gestor.eventos if "no ha dicho cuándo se reinicia" in e.texto]
	assert not sin_hora  # se dice al acabar el turno, por si llega la hora en otro aviso
	conversacion.ocupada_ya = False
	g._recibir(clave, Evento(TipoEvento.FIN_TURNO, "", {"correcto": False, "interrumpido": False}))  # noqa: SLF001
	assert [e for _c, e in gestor.eventos if "no ha dicho cuándo se reinicia" in e.texto]


def test_la_hora_que_llega_despues_tambien_vale(gestor):
	g, clave = gestor.gestor, gestor.clave
	g.enviar(clave, "haz la tarea")
	gestor.proveedor.conversaciones[-1].ocupada_ya = True
	g._recibir(clave, Evento(TipoEvento.ERROR, "Límite", {"limite_alcanzado": True, "buscando_reinicio": True}))  # noqa: SLF001
	g._recibir(clave, Evento(TipoEvento.FIN_TURNO, "", {"correcto": False}))  # noqa: SLF001
	assert not [e for _c, e in gestor.eventos if "no ha dicho cuándo se reinicia" in e.texto]
	_limite(g, clave, time.time() + 60)
	assert g.retenido(clave) is not None


def test_con_la_opcion_apagada_o_si_cambia_la_sesion_no_se_reenvia(gestor):
	g, clave = gestor.gestor, gestor.clave
	g.enviar(clave, "haz la tarea")
	gestor.opciones["agentes.seguir_al_reiniciar_limite"] = False
	_limite(g, clave, time.time() + 60)
	assert g.retenido(clave) is None
	gestor.opciones["agentes.seguir_al_reiniciar_limite"] = True
	reinicio = time.time() + 60
	_limite(g, clave, reinicio)
	gestor.proveedor.conversaciones[-1].ajustes.id_externo = "otra-conversacion"
	g.revisar_retenidos(ahora=reinicio + 10)
	assert g.retenido(clave) is None and gestor.proveedor.conversaciones[-1].enviados == ["haz la tarea"]


def test_un_turno_que_acaba_bien_ya_no_se_reenvia(gestor):
	g, clave = gestor.gestor, gestor.clave
	g.enviar(clave, "haz la tarea")
	_limite(g, clave, time.time() + 60)
	g._recibir(clave, Evento(TipoEvento.FIN_TURNO, "", {"correcto": True, "interrumpido": False}))  # noqa: SLF001
	assert g.retenido(clave) is None


def test_control_punto_cancela_el_reenvio_en_la_ventana(ventana, monkeypatch, anuncios):
	ventana.sesion_actual = "ctrlia:x"
	monkeypatch.setattr(ventana.gestor, "ocupada", lambda clave: False)
	monkeypatch.setattr(ventana.gestor, "cancelar_retenido", lambda clave, motivo="": True)
	ventana.accion_detener()
	assert "ya no volverá a enviar tu mensaje" in anuncios[-1]


# ---------------------------------------------------------------------------
# 6. Mensajes sugeridos
# ---------------------------------------------------------------------------


def test_la_sugerencia_no_abre_un_turno_y_se_recorta():
	recolector = Recolector()
	proveedor = ProveedorClaude(orden_base=["claude"], sugerencias=True)
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=Path(".")), recolector)
	vivo = _ProcesoClaude()
	vivo.proceso = _proceso_falso()
	conversacion._vivo = vivo  # noqa: SLF001
	conversacion._al_linea_de(vivo, json.dumps({"type": "prompt_suggestion", "suggestion": "x" * 3000}))  # noqa: SLF001
	assert conversacion._turno is None  # noqa: SLF001 - ningún turno fantasma
	sugerencias = recolector.avisos("sugerencia")
	assert len(sugerencias) == 1 and len(sugerencias[0].datos["sugerencia"]) == 2000
	assert not [e for e in recolector.eventos if e.tipo is TipoEvento.ESTADO and e.datos.get("estado") is Estado.TRABAJANDO]


def test_las_sugerencias_van_en_la_orden_el_entorno_y_la_firma(tmp_path):
	con = ProveedorClaude(orden_base=["claude"], sugerencias=True).crear_conversacion(AjustesSesion(carpeta=tmp_path), Recolector())
	sin = ProveedorClaude(orden_base=["claude"], sugerencias=False).crear_conversacion(AjustesSesion(carpeta=tmp_path), Recolector())
	orden = con.construir_orden()
	assert orden[orden.index("--prompt-suggestions") + 1] == "true"
	assert "--prompt-suggestions" not in sin.construir_orden()
	assert con._firma(True, True, 30) != sin._firma(True, True, 30)  # noqa: SLF001 - cambiarla lo relanza
	assert modulo_claude.variables_anadidas(sugerencias=True)["CLAUDE_CODE_ENABLE_PROMPT_SUGGESTION"] == "1"
	assert "CLAUDE_CODE_ENABLE_PROMPT_SUGGESTION" not in modulo_claude.variables_anadidas()


def test_el_gestor_no_guarda_la_sugerencia(gestor):
	g, clave = gestor.gestor, gestor.clave
	g._recibir(clave, Evento(TipoEvento.AVISO, "Sugiere", {"sugerencia": "Ahora las pruebas"}))  # noqa: SLF001
	assert not [m for m in g.mensajes(clave) if m.rol == "sistema"]
	assert gestor.eventos[-1][1].datos["sugerencia"] == "Ahora las pruebas"


def test_la_sugerencia_va_al_cuadro_vacio_seleccionada(ventana, anuncios):
	ventana.sesion_actual = "ctrlia:x"
	ventana.respuesta.ChangeValue("")
	ventana._poner_sugerencia("ctrlia:x", "Ahora ejecuta las pruebas")  # noqa: SLF001
	assert ventana.respuesta.GetValue() == "Ahora ejecuta las pruebas"
	assert ventana.respuesta.GetStringSelection() == "Ahora ejecuta las pruebas"
	assert anuncios[-1] == "Mensaje sugerido en el cuadro de respuesta."
	ventana.respuesta.SetInsertionPointEnd()
	assert ventana.seleccionar_sugerencia() and ventana.respuesta.GetStringSelection() == "Ahora ejecuta las pruebas"
	# Nunca sustituye lo escrito ni va a otra sesión.
	ventana.respuesta.ChangeValue("lo mío")
	ventana._poner_sugerencia("ctrlia:x", "Otra")  # noqa: SLF001
	assert ventana.respuesta.GetValue() == "lo mío"
	ventana.respuesta.ChangeValue("")
	ventana._poner_sugerencia("ctrlia:otra", "Otra")  # noqa: SLF001
	assert ventana.respuesta.GetValue() == ""


def test_la_sugerencia_de_otra_sesion_sale_del_cuadro_al_cambiar(ventana):
	ventana.sesion_actual = "ctrlia:x"
	ventana.respuesta.ChangeValue("")
	ventana._poner_sugerencia("ctrlia:x", "Sigue")  # noqa: SLF001
	ventana.sesion_actual = "ctrlia:y"
	ventana._quitar_sugerencia_ajena()  # noqa: SLF001
	assert ventana.respuesta.GetValue() == ""


# ---------------------------------------------------------------------------
# 7. Llamadas diferidas
# ---------------------------------------------------------------------------


def test_mas_tarde_no_llama_si_la_ventana_se_esta_cerrando(ventana):
	llamadas = []
	ventana.mas_tarde(10, llamadas.append, "uno")
	procesar_eventos()
	time.sleep(0.05)
	procesar_eventos()
	assert llamadas == ["uno"] and not ventana._mas_tarde  # noqa: SLF001
	pendiente = ventana.mas_tarde(10, llamadas.append, "dos")
	ventana._saliendo = True  # noqa: SLF001
	time.sleep(0.05)
	procesar_eventos()
	assert llamadas == ["uno"]
	pendiente.Stop()
	ventana._saliendo = False  # noqa: SLF001


def test_al_cerrar_se_detienen_las_pendientes(ventana):
	llamadas = []
	pendiente = ventana.mas_tarde(5000, llamadas.append, "tarde")
	ventana.salir()
	procesar_eventos()
	assert not pendiente.IsRunning() and not llamadas
