"""Lo que Claude Code 2.1.309 a 2.1.337 manda y Ctrl+IA no atendía (formatos comprobados en el binario 2.1.337).

Avisos (``informational``, ``notification``, rechazos del modelo, ``commands_changed``,
``permission_check_status``), mensajes de otras sesiones (``origin`` y ``peer_message_hold`` con
``decide_held_peer_message``), ``origin: human`` y ``priority: now`` en los mensajes, ``background_tasks``,
la lista de modelos de ``initialize``, el modo rápido y el asesor.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.services.agentes.base import AjustesSesion, Evento, RespuestaPermiso, TipoEvento
from app.services.agentes.claude import (
	OPCION_DESCARTAR,
	OPCION_ENTREGAR_SIEMPRE,
	ProveedorClaude,
	_ProcesoClaude,
	_Turno,
	modelos_de_initialize,
)


class Recolector:
	def __init__(self) -> None:
		self.eventos: list[Evento] = []

	def __call__(self, evento: Evento) -> None:
		self.eventos.append(evento)

	def de_tipo(self, tipo: TipoEvento) -> list[Evento]:
		return [e for e in self.eventos if e.tipo is tipo]

	def textos(self) -> list[str]:
		return [e.texto for e in self.de_tipo(TipoEvento.AVISO)]


def _preparar(proveedor: ProveedorClaude | None = None):
	recolector = Recolector()
	proveedor = proveedor or ProveedorClaude(orden_base=["claude"])
	conversacion = proveedor.crear_conversacion(AjustesSesion(carpeta=Path(".")), recolector)
	escrito: list[dict] = []
	vivo = _ProcesoClaude()
	vivo.proceso = SimpleNamespace(vivo=True, escrito=escrito, escribir_json=lambda d: escrito.append(d) or True,
		cerrar_entrada=lambda: None, esperar_fin=lambda _t=0: True, terminar=lambda **_k: None,
		errores_recientes=lambda _n=0: [])
	vivo.inicializado.set()
	turno = _Turno(vivo)
	turno.mensaje_escrito = True
	conversacion._turno = turno  # noqa: SLF001
	conversacion._vivo = vivo  # noqa: SLF001
	return conversacion, turno, escrito, recolector


def _sistema(conversacion, turno, **datos) -> None:
	conversacion._al_sistema(turno, {"type": "system", **datos})  # noqa: SLF001


# ── Avisos ───────────────────────────────────────────────────────────────────


def test_informational_y_notification_se_dicen():
	conversacion, turno, _escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="informational", content="Hook blocked your prompt", level="warning", tag="x")
	_sistema(conversacion, turno, subtype="informational", content="", level="info")
	_sistema(conversacion, turno, subtype="notification", key="fast-mode-overage-rejected", text="Out of credits",
		priority="immediate", color="error")
	textos = recolector.textos()
	assert len(textos) == 2
	assert "Hook blocked your prompt" in textos[0] and "Advertencia" in textos[0]
	assert "Out of credits" in textos[1]


def test_informational_de_nivel_info_y_progresos_repetidos():
	conversacion, turno, _escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="informational", content="Solo para el transcript", level="info")
	_sistema(conversacion, turno, subtype="informational", content="Esperando 1", level="notice", tool_use_id="t9")
	_sistema(conversacion, turno, subtype="informational", content="Esperando 2", level="notice", tool_use_id="t9")
	_sistema(conversacion, turno, subtype="informational", content="Usa /rewind", level="suggestion")
	textos = recolector.textos()
	assert textos == ["Claude Code dice: Esperando 1", "Claude Code dice: Usa /rewind"]


def test_rechazos_del_modelo():
	conversacion, turno, _escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="model_refusal_fallback", trigger="refusal", direction="retry", scope="session",
		original_model="claude-fable-5-2", fallback_model="claude-opus-5-5")
	_sistema(conversacion, turno, subtype="model_refusal_fallback", trigger="refusal", direction="retry", scope="local",
		original_model="a", fallback_model="b")
	_sistema(conversacion, turno, subtype="model_refusal_no_fallback", original_model="claude-opus-5-5", content="refused")
	_sistema(conversacion, turno, subtype="model_consent_fallback", choice="switch_default", original_model="x",
		original_model_name="Fable 5", fallback_model="opus")
	avisos = recolector.de_tipo(TipoEvento.AVISO)
	assert len(avisos) == 4
	assert avisos[0].datos["modelo_cambiado"] == "claude-opus-5-5"
	assert "modelo_cambiado" not in avisos[1].datos  # un subagente: la sesión no cambia de modelo
	assert "claude-opus-5-5" in avisos[2].texto and avisos[2].datos["detalle_tecnico"] == "refused"
	assert "Fable 5" in avisos[3].texto


def test_comandos_que_llegan_despues():
	conversacion, turno, _escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="commands_changed",
		commands=[{"name": "compact", "description": "Compacta"}, {"name": "github:revisar", "description": "Skill MCP"}])
	comandos = recolector.de_tipo(TipoEvento.COMANDOS)[-1].datos["comandos"]
	assert ("/github:revisar", "Skill MCP") in comandos


def test_comprobacion_del_modo_automatico():
	conversacion, turno, _escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="permission_check_status", tool_use_id="t1", status="checking")
	_sistema(conversacion, turno, subtype="permission_check_status", tool_use_id="t1", status="done")
	_sistema(conversacion, turno, subtype="permission_check_status", tool_use_id="t1", status="checking")
	assert len(recolector.textos()) == 1 and "comprobando" in recolector.textos()[0]


# ── Otras sesiones ───────────────────────────────────────────────────────────


def test_mensaje_retenido_se_pregunta_y_se_decide():
	conversacion, turno, escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="peer_message_hold", state="held", hold_id="h1", can_deliver=True,
		always_scope="mine", session_class="prompting", from_name="Web",
		preview={"text": "Haz un commit", "total_chars": 13, "other_blocks": 0, "is_whole": True})
	solicitud = recolector.de_tipo(TipoEvento.PERMISO)[-1].datos["solicitud"]
	assert "Web" in solicitud.titulo and "Haz un commit" in solicitud.detalle and "{" not in solicitud.detalle
	assert "tus sesiones" in next(o for o in solicitud.opciones if o.id == OPCION_ENTREGAR_SIEMPRE).etiqueta
	assert solicitud.opcion_segura().id == OPCION_DESCARTAR
	conversacion.responder(solicitud.id, RespuestaPermiso(OPCION_ENTREGAR_SIEMPRE))
	peticion = escrito[-1]["request"]
	assert peticion == {"subtype": "decide_held_peer_message", "hold_id": "h1", "decision": "deliver",
		"always": {"scope": "mine", "made_in": "prompting"}}
	_sistema(conversacion, turno, subtype="peer_message_hold", state="released", hold_id="h1", from_name="Web")
	assert "ha llegado" in recolector.textos()[-1]


def test_mensaje_retenido_cortado_y_de_cualquiera_en_sesion_sin_permisos():
	conversacion, turno, _escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="peer_message_hold", state="held", hold_id="h3", can_deliver=True,
		always_scope="anyone", session_class="bypass", from_name="otra",
		preview={"text": "Borra  todo", "total_chars": 900, "other_blocks": 1, "is_whole": False})
	solicitud = recolector.de_tipo(TipoEvento.PERMISO)[-1].datos["solicitud"]
	assert "Borra todo" in solicitud.detalle and "no está entero" in solicitud.detalle
	siempre = next(o for o in solicitud.opciones if o.id == OPCION_ENTREGAR_SIEMPRE)
	assert "cualquier sesión" in siempre.etiqueta and "sin pedir permiso" in siempre.ayuda


def test_mensaje_retenido_que_caduca_retira_la_pregunta():
	conversacion, turno, _escrito, recolector = _preparar()
	_sistema(conversacion, turno, subtype="peer_message_hold", state="held", hold_id="h2", can_deliver=True, from_name="x")
	_sistema(conversacion, turno, subtype="peer_message_hold", state="dropped", outcome="expired", hold_id="h2", from_name="x")
	assert recolector.de_tipo(TipoEvento.PERMISO_RETIRADO)[-1].datos["id"] == "retenido-h2"
	assert "caducado" in recolector.textos()[-1]


def test_mensaje_de_otra_sesion_se_dice_una_vez():
	conversacion, turno, _escrito, recolector = _preparar()
	datos = {"type": "user", "uuid": "u-1", "origin": {"kind": "peer", "from": "sesion-2", "name": "Revisor",
		"body": "Ya está revisado"}, "message": {"role": "user", "content": "<envelope>"}}
	conversacion._anunciar_mensaje_ajeno(datos)  # noqa: SLF001
	conversacion._anunciar_mensaje_ajeno(datos)  # noqa: SLF001
	assert recolector.textos() == ["Mensaje de otra sesión de Claude (Revisor): Ya está revisado"]
	conversacion._anunciar_mensaje_ajeno({"type": "user", "origin": {"kind": "human"}})  # noqa: SLF001
	assert len(recolector.textos()) == 1


def test_origen_humano_salvo_en_el_relevo():
	conversacion, _turno, _escrito, _recolector = _preparar()
	assert conversacion._mensaje_usuario("hola", [])["origin"] == {"kind": "human"}  # noqa: SLF001
	conversacion.marcar_relevo("respuesta de Codex")
	assert "origin" not in conversacion._mensaje_usuario("respuesta de Codex", [])  # noqa: SLF001
	# Solo una vez: el mismo texto escrito después por la persona sí es suyo.
	assert conversacion._mensaje_usuario("respuesta de Codex", [])["origin"] == {"kind": "human"}  # noqa: SLF001


# ── Segundo plano ────────────────────────────────────────────────────────────


def test_enviar_ahora_usa_prioridad_sin_interrumpir():
	conversacion, _turno, escrito, _recolector = _preparar()
	conversacion.enviar_ahora("para y mira esto")
	assert not any((d.get("request") or {}).get("subtype") == "interrupt" for d in escrito)
	assert escrito[-1]["priority"] == "now" and escrito[-1]["origin"] == {"kind": "human"}


def test_mandar_al_fondo():
	conversacion, turno, escrito, recolector = _preparar()
	conversacion.mandar_al_fondo()
	peticion = escrito[-1]
	assert peticion["request"] == {"subtype": "background_tasks"}
	conversacion._al_respuesta_control(turno, {"type": "control_response", "response": {  # noqa: SLF001
		"subtype": "success", "request_id": peticion["request_id"], "response": {}}})
	assert "segundo plano" in recolector.textos()[-1]


# ── Modelos y créditos ───────────────────────────────────────────────────────


def test_modelos_de_initialize():
	modelos = modelos_de_initialize({"models": [
		{"value": "default", "displayName": "Default", "description": "Recomendado"},
		{"value": "claude-fable-5-1", "displayName": "Fable 5.1", "description": "Anterior"},
		{"value": "opusplan", "displayName": "Opus Plan", "description": "Opus para planificar"},
		{"value": "mal; nombre", "displayName": "x"},
		{"value": "zdr", "displayName": "Bloqueado", "disabled": True},
	]})
	assert [m.id for m in modelos] == ["default", "claude-fable-5-1", "opusplan"]
	proveedor = ProveedorClaude(orden_base=["claude"])
	proveedor.recordar_modelos(modelos)
	ids = [o.id for o in proveedor.modelos()]
	assert ids[:4] == ["", "opus", "sonnet", "haiku"] and "opusplan" in ids
	assert "default" not in ids and "claude-fable-5-1" not in ids  # Fable solo con un plan que lo incluya
	proveedor.plan = "max"
	assert "claude-fable-5-1" in [o.id for o in proveedor.modelos()]


def test_modo_rapido_y_asesor():
	conversacion, turno, _escrito, recolector = _preparar()
	conversacion._al_modo_rapido("on")  # noqa: SLF001
	conversacion._al_modo_rapido("on")  # noqa: SLF001
	conversacion._al_modo_rapido("off")  # noqa: SLF001
	assert len(recolector.textos()) == 2 and "créditos" in recolector.textos()[0]
	mensaje = {"content": [{"type": "server_tool_use", "name": "advisor", "id": "a"}]}
	conversacion._ver_asesor(turno, {"advisor_model": "claude-fable-5-2"}, mensaje)  # noqa: SLF001
	conversacion._ver_asesor(turno, {}, mensaje)  # noqa: SLF001
	assert len(recolector.textos()) == 3 and "Fable" in recolector.textos()[-1]
