"""Novedades de la 1.8.3: filtro por categorías, saltos de una tecla, «Acerca de los modelos», control remoto en línea
por horas, «Ejecutar como agente» y lanzador de proyectos para el móvil."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

from app.services import filtro_sesiones, lanzador_remoto, modelos_info
from app.services.agentes import claude as agente_claude
from app.services.agentes.base import AjustesSesion, OpcionLista


@dataclass
class _Fila:
	clave: str
	proveedor: str = "claude"
	estado: str = "inactiva"
	terminada: bool = False
	origen: str = "terminal"
	equipo: str = ""
	grupos: list[str] = field(default_factory=list)

	@property
	def propia(self) -> bool:
		return self.clave.startswith("ctrlia:")

	@property
	def importada(self) -> bool:
		return self.clave.startswith("importada:")


# ── Filtro por categorías ─────────────────────────────────────────────────────

def test_filtro_por_categorias_combina_y_guarda_lo_quitado():
	filas = [
		_Fila("ctrlia:1", "claude", "esperando", grupos=["Web"]),
		_Fila("codex:2", "codex", "trabajando", origen="codex"),
		_Fila("claude:3", "claude", terminada=True, origen="cowork", equipo="mac"),
	]
	opciones = filtro_sesiones.opciones(filas, ["Web", "Vacío"])
	assert opciones["agente"] == ["claude", "codex"]
	assert opciones["estado"] == ["te_necesita", "trabajando", "inactiva", "terminada"]
	assert opciones["origen"] == ["ctrlia", "codex", "escritorio"]
	assert opciones["equipo"] == ["", "mac"]
	assert opciones["grupo"] == ["", "Web", "Vacío"]
	sin_codex_ni_terminadas = {"agente": ["codex"], "estado": ["terminada"]}
	assert [f.clave for f in filas if filtro_sesiones.pasa(f, sin_codex_ni_terminadas)] == ["ctrlia:1"]
	assert all(filtro_sesiones.pasa(f, {}) for f in filas)
	# Una sesión de varios grupos pasa si alguno sigue marcado.
	assert filtro_sesiones.pasa(_Fila("x", grupos=["Web", "Otro"]), {"grupo": ["Web"]})
	assert not filtro_sesiones.pasa(_Fila("x"), {"grupo": [""]})
	assert filtro_sesiones.limpiar({"agente": ["codex", 3], "raro": ["x"], "estado": []}) == {"agente": ["codex"]}
	resumen = filtro_sesiones.resumen(sin_codex_ni_terminadas, lambda a: a.capitalize())
	assert resumen == "Agente: sin Codex; Estado: sin Terminada"


def test_dialogo_filtro(app_wx, monkeypatch):
	from app.ui.dialogos.filtro_sesiones import DialogoFiltroSesiones, contar_con

	filas = [_Fila("a", "claude"), _Fila("b", "codex")]
	opciones = filtro_sesiones.opciones(filas)
	dialogo = DialogoFiltroSesiones(None, opciones, {"agente": ["codex"]}, contar_con(filas, lambda f: True))
	try:
		monkeypatch.setattr(dialogo, "EndModal", lambda codigo: None)
		assert dialogo.resultado.GetValue() == "Se verían 1 de 2 sesiones."
		dialogo._marcar_todas()
		assert dialogo.resultado.GetValue() == "Se verían 2 de 2 sesiones."
		dialogo.listas["estado"].Check(0, False)
		dialogo._aceptar()
		assert dialogo.quitados == {"estado": ["te_necesita"]}
	finally:
		dialogo.Destroy()


# ── «Acerca de los modelos» ───────────────────────────────────────────────────

class _Proveedor:
	id = "falso"
	nombre = "Agente falso"

	def modelos(self):
		return [OpcionLista("", "Predeterminado"), OpcionLista("rapido", "Rápido", "Para respuestas cortas")]

	def esfuerzos(self):
		return [OpcionLista("", "Predeterminado"), OpcionLista("low", "Bajo"), OpcionLista("high", "Alto")]

	def esfuerzos_de(self, modelo):
		return self.esfuerzos()[:1]


def test_documento_de_modelos():
	texto = modelos_info.documento(modelos_info.leer_listas([_Proveedor()]))
	assert "## Agente falso" in texto and "### Rápido (rapido)" in texto
	assert "Para respuestas cortas. No tiene esfuerzo" in texto
	assert modelos_info.describir_modelo(_Proveedor(), OpcionLista("x", "X")) == "No tiene esfuerzo: siempre piensa lo mismo."


# ── Control remoto en línea ───────────────────────────────────────────────────

class _Vivo:
	def __init__(self, hasta: float = 0.0) -> None:
		self.en_linea_hasta = hasta

	def vivo(self) -> bool:
		return True


def test_tope_de_sesiones_en_linea():
	agente_claude._EN_LINEA.clear()
	agente_claude._VIVOS_EN_LINEA.clear()
	futuro = time.time() + 3600
	primero, segundo = _Vivo(futuro), _Vivo(futuro)
	assert agente_claude._reservar_en_linea(primero, 1)
	assert agente_claude._reservar_en_linea(primero, 1), "el que ya estaba sigue cabiendo"
	assert not agente_claude._reservar_en_linea(segundo, 1)
	primero.en_linea_hasta = time.time() - 1  # caducado: deja su sitio
	assert agente_claude._reservar_en_linea(segundo, 1)
	assert agente_claude.en_linea_ahora() == 1
	agente_claude._quitar_de_en_linea(segundo)
	assert agente_claude.en_linea_ahora() == 0


# ── Ejecutar como agente ──────────────────────────────────────────────────────

def test_agentes_de_initialize_y_orden(tmp_path):
	respuesta = {"agents": [{"name": "claude", "description": "genérico"},
		{"name": "egm:egm-style", "description": "Technical writing reviewer.", "model": "inherit"},
		{"name": "revisor", "description": "Revisa", "model": "haiku"}, {"name": "mal nombre"}]}
	agentes = agente_claude.agentes_de_initialize(respuesta)
	assert [a.id for a in agentes] == ["egm:egm-style", "revisor"]
	assert agentes[1].ayuda.endswith("Usa su propio modelo: haiku.")
	proveedor = agente_claude.ProveedorClaude(orden_base=["claude"])
	proveedor.recordar_de_initialize(respuesta)
	assert [a.id for a in proveedor.agentes_claude()] == ["", "egm:egm-style", "revisor"]
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=tmp_path, extra={"agente_claude": "revisor"}), lambda e: None)
	orden = conversacion.construir_orden()
	assert orden[orden.index("--agent") + 1] == "revisor"
	conversacion.ajustes.extra["agente_claude"] = "mal; nombre"
	assert "--agent" not in conversacion.construir_orden()


# ── Lanzador de proyectos ─────────────────────────────────────────────────────

def test_lanzador_orden_y_consentimiento(tmp_path):
	orden = lanzador_remoto.orden_lanzador(["claude.exe"], "E:\\Proyectos\\web", "raro")
	assert orden[:5] == ["claude.exe", "remote-control", "--spawn", "same-dir", "--permission-mode"]
	assert orden[5] == "default" and orden[orden.index("--name") + 1] == "Ctrl+IA web"
	assert "--no-create-session-in-dir" in orden
	ruta = tmp_path / ".claude.json"
	assert not lanzador_remoto.consentimiento_dado(ruta)
	ruta.write_text(json.dumps({"remoteDialogSeen": True}), encoding="utf-8")
	assert lanzador_remoto.consentimiento_dado(ruta)


def test_lanzador_rechaza_carpetas_que_no_existen(tmp_path):
	lanzador = lanzador_remoto.LanzadorRemoto(lambda: ["claude"], dict)
	try:
		lanzador.arrancar(str(tmp_path / "no-existe"))
	except RuntimeError as error:
		assert "ya no existe" in str(error)
	else:
		raise AssertionError("debía fallar")
	assert lanzador.carpetas_en_marcha() == []


def test_saltos_de_una_tecla(monkeypatch):
	from app.services.gestor import MensajeVista
	from app.ui import avisos, vp_avanzado

	dichos: list[str] = []
	monkeypatch.setattr(avisos, "anunciar", lambda texto, interrumpir=False: dichos.append(texto))
	monkeypatch.setattr(avisos, "sonar", lambda nombre: None)

	class _Lista:
		def __init__(self) -> None:
			self.foco = 0

		def GetFocusedItem(self) -> int:
			return self.foco

		def enfocar_fila(self, indice: int, anunciar: bool = False) -> None:
			self.foco = indice

	class _Ventana(vp_avanzado.MixinAvanzado):
		def __init__(self) -> None:
			self.lista_mensajes = _Lista()
			self._mensajes = [MensajeVista(rol, "x", 0.0) for rol in
				("usuario", "herramienta", "asistente", "error", "usuario", "cambio")]

	ventana = _Ventana()
	assert ventana.saltar_por_tecla("2", 1) and ventana.lista_mensajes.foco == 2
	assert ventana.saltar_por_tecla("1", 1) and ventana.lista_mensajes.foco == 4
	assert ventana.saltar_por_tecla("3", -1) and ventana.lista_mensajes.foco == 1
	assert ventana.saltar_por_tecla("4", -1) and ventana.lista_mensajes.foco == 1
	assert dichos == ["No hay más avisos ni errores hacia arriba."]
	assert not ventana.saltar_por_tecla("9", 1)


# ── 1.8.4: control remoto desde el principio ──────────────────────────────────

def test_abrir_en_linea_no_abre_dos_veces(tmp_path, monkeypatch):
	proveedor = agente_claude.ProveedorClaude(orden_base=["claude"])
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=tmp_path, extra={"control_remoto": {"activo": True}}),
		lambda e: None)
	llamadas = []
	monkeypatch.setattr(conversacion, "_lanzar_turno", lambda *a, **k: llamadas.append(k))
	assert conversacion.abrir_en_linea()
	assert llamadas == [{"solo_abrir": True}]
	conversacion._cerrada = True
	assert not conversacion.abrir_en_linea()


def test_casilla_de_control_remoto_en_la_app(app_wx, monkeypatch, tmp_path):
	from app.ui.dialogos import sesion_app_claude

	class _Config(dict):
		def obtener(self, clave, defecto=None):
			return self.get(clave, defecto)

		def establecer_varias(self, cambios):
			self.update(cambios)

	class _Prov:
		def modelos(self):
			return [OpcionLista("", "Predeterminado")]

		def esfuerzos(self):
			return [OpcionLista("", "Predeterminado")]

		def modos_permiso(self):
			return [OpcionLista("default", "Preguntar")]

		def modo_de_serie(self):
			return "default"

	config = _Config()
	monkeypatch.setattr(sesion_app_claude, "mostrar_error", lambda *a, **k: None)
	dialogo = sesion_app_claude.DialogoAppClaude(None, _Prov(), config, [], [], [], carpeta=str(tmp_path))
	try:
		monkeypatch.setattr(dialogo, "EndModal", lambda codigo: None)
		assert not dialogo.remoto.IsEnabled(), "solo con «Con Ctrl+IA»"
		dialogo.forma.SetSelection(1)
		dialogo._actualizar()
		assert dialogo.remoto.IsEnabled()
		dialogo.remoto.SetValue(True)
		dialogo.mensaje.SetValue("Hola")
		dialogo._aceptar()
		assert dialogo.resultado.remoto and config["app_claude.remoto"] is True
	finally:
		dialogo.Destroy()
