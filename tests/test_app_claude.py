"""«Nueva sesión en la app de Claude» (1.8.2): enlaces, conversaciones de la carpeta, ventanas, escritorios y diálogo.

También lo que se trajo en la misma versión: versión real y esfuerzos de cada modelo (Claude Code y Codex),
vigilancias de ``Monitor``, ``command_lifecycle`` tardío y el nombre en claude.ai.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest

from app.services import app_claude
from app.services.agentes import claude as agente_claude
from app.services.agentes.base import OpcionLista
from app.services.agentes.codex import ProveedorCodex, esfuerzos_de_modelo
from app.services.escritorios_virtuales import Escritorio


@dataclass
class _Fila:
	clave: str
	carpeta: str
	actividad: float = 0.0
	proveedor: str = "claude"
	titulo: str = "Sesión"
	origen: str = "terminal"
	remota: bool = False
	importada: bool = False
	conservada: bool = False
	sin_conversacion: bool = False
	id_externo: str = ""

	@property
	def propia(self) -> bool:
		return self.clave.startswith("ctrlia:")


# ── Enlaces y conversaciones ──────────────────────────────────────────────────

def test_url_nueva_sesion_lleva_carpeta_y_texto_codificados():
	url = app_claude.url_nueva_sesion("E:\\Mis proyectos\\web & más", "  Hola, ¿qué tal?  ")
	partes = urlparse(url)
	assert (partes.scheme, partes.netloc, partes.path) == ("claude", "code", "/new")
	assert parse_qs(partes.query) == {"folder": ["E:\\Mis proyectos\\web & más"], "q": ["Hola, ¿qué tal?"]}
	assert "q=" not in app_claude.url_nueva_sesion("C:\\x", "   ")
	assert len(parse_qs(urlparse(app_claude.url_nueva_sesion("C:\\x", "a" * 9000)).query)["q"][0]) == app_claude.MAX_TEXTO_INICIAL
	# La ventana nueva solo funciona sin más datos: la app manda a la principal cualquier otro enlace.
	assert app_claude.URL_VENTANA_NUEVA == "claude://code/new?window=new"


def test_abrir_enlace_solo_acepta_enlaces_de_claude():
	with pytest.raises(ValueError):
		app_claude.abrir_enlace("https://ejemplo.com")


def test_conversaciones_de_carpeta_filtra_y_ordena():
	filas = [
		_Fila("a", "E:\\Proyecto", 10),
		_Fila("b", "e:/proyecto/", 30),
		_Fila("c", "E:\\Proyecto", 50, proveedor="codex"),
		_Fila("d", "E:\\Proyecto", 60, remota=True),
		_Fila("e", "E:\\Proyecto", 70, importada=True),
		_Fila("f", "E:\\Proyecto", 80, conservada=True),
		_Fila("g", "E:\\Otro", 90),
	]
	assert [f.clave for f in app_claude.conversaciones_de_carpeta(filas, "E:\\PROYECTO")] == ["b", "a"]
	assert app_claude.conversaciones_de_carpeta(filas, "") == []
	assert app_claude.carpetas_conocidas(filas) == ["E:\\Otro", "E:\\Proyecto"]  # la conservada cuenta: la carpeta es conocida


def test_reconoce_la_app_y_no_el_claude_de_la_terminal():
	assert app_claude._es_app_claude("C:\\Program Files\\WindowsApps\\Claude_19.39161.1.0_x64__pzs8sxrjxfjjc\\app\\claude.exe")
	assert app_claude._es_app_claude("C:\\Users\\x\\AppData\\Local\\AnthropicClaude\\app-1.2\\claude.exe")
	assert not app_claude._es_app_claude("C:\\Users\\x\\.local\\bin\\claude.exe")


def test_elegir_ventana():
	antes = {1: "Claude", 2: "Otra sesión"}
	# Ventana nueva: la que no estaba.
	assert app_claude.elegir_ventana(antes, {1: "Claude", 2: "Otra sesión", 3: "Nueva sesión"}, 0, nueva=True) == 3
	assert app_claude.elegir_ventana(antes, antes, 0, nueva=True) == 0
	# Principal: la que la app trae al frente; si no, la que ha cambiado de título; si no, la única.
	assert app_claude.elegir_ventana(antes, antes, 2, nueva=False) == 2
	assert app_claude.elegir_ventana(antes, {1: "Proyecto", 2: "Otra sesión"}, 99, nueva=False) == 1
	assert app_claude.elegir_ventana({}, {5: "Claude"}, 99, nueva=False) == 5
	assert app_claude.elegir_ventana(antes, antes, 99, nueva=False) == 0


def test_preparar_ventana_sin_escritorio_no_hace_nada(monkeypatch):
	monkeypatch.setattr(app_claude, "esperar_ventana", lambda *a, **k: pytest.fail("no debe buscar la ventana"))
	assert app_claude.preparar_ventana({}, False, 0, True) == ""


def test_preparar_ventana_mueve_o_explica(monkeypatch):
	from app.services import escritorios_virtuales

	movidas = []
	monkeypatch.setattr(app_claude, "esperar_ventana", lambda antes, nueva: 42)
	monkeypatch.setattr(escritorios_virtuales, "mover_ventana", lambda hwnd, n, ir=False: movidas.append((hwnd, n, ir)))
	assert app_claude.preparar_ventana({}, True, 3, False) == ""
	assert movidas == [(42, 3, False)]

	def falla(*_a, **_k):
		raise escritorios_virtuales.ErrorEscritorios("Windows no ha dejado")

	monkeypatch.setattr(escritorios_virtuales, "mover_ventana", falla)
	assert app_claude.preparar_ventana({}, True, 3, False) == "Windows no ha dejado"
	monkeypatch.setattr(app_claude, "esperar_ventana", lambda antes, nueva: 0)
	assert "No se ha encontrado" in app_claude.preparar_ventana({}, True, 3, False)


def test_describir_escritorio():
	assert Escritorio(2).describir() == "Escritorio 2"
	assert Escritorio(1, "Trabajo", actual=True).describir() == "Escritorio 1: Trabajo (el actual)"


# ── Modelos y esfuerzos ───────────────────────────────────────────────────────

INICIALIZAR = {"models": [
	{"value": "default", "displayName": "Default", "resolvedModel": "claude-opus-5-5", "supportedEffortLevels": ["low", "high"]},
	{"value": "opus", "displayName": "Opus", "resolvedModel": "claude-opus-5-5", "supportsEffort": True,
		"supportedEffortLevels": ["low", "medium", "high", "xhigh", "max"]},
	{"value": "haiku", "displayName": "Haiku", "resolvedModel": "claude-haiku-4-5-20251001", "supportsEffort": False},
]}


def test_version_de_cada_modelo():
	assert agente_claude.nombre_de_version("claude-opus-5-5") == "Opus 5.5"
	assert agente_claude.nombre_de_version("claude-haiku-4-5-20251001") == "Haiku 4.5"
	assert agente_claude.nombre_de_version("opus") == ""
	datos = agente_claude.datos_modelos_de_initialize(INICIALIZAR)
	assert datos["haiku"].esfuerzos == frozenset() and datos["opus"].version == "Opus 5.5"


def test_claude_esfuerzos_segun_el_modelo():
	proveedor = agente_claude.ProveedorClaude(orden_base=["claude"])
	assert [e.id for e in proveedor.esfuerzos_de("haiku")] == [e.id for e in proveedor.esfuerzos()]
	proveedor.recordar_de_initialize(INICIALIZAR)
	assert [e.id for e in proveedor.esfuerzos_de("haiku")] == [""]
	assert [e.id for e in proveedor.esfuerzos_de("")] == ["", "low", "high"]
	assert [e.id for e in proveedor.esfuerzos_de("sonnet")] == [e.id for e in proveedor.esfuerzos()]
	etiquetas = {o.id: o.etiqueta for o in proveedor.modelos()}
	assert etiquetas["opus"].endswith("ahora Opus 5.5") and etiquetas["haiku"].endswith("ahora Haiku 4.5")


def test_codex_esfuerzos_segun_el_modelo():
	assert esfuerzos_de_modelo({"supportedReasoningEfforts": [{"reasoningEffort": "low"}, {"reasoningEffort": "high"}]}) == {"low", "high"}
	assert esfuerzos_de_modelo({}) is None
	proveedor = ProveedorCodex()
	proveedor._esfuerzos_modelo = {"gpt-x": frozenset({"low"})}
	assert [e.id for e in proveedor.esfuerzos_de("gpt-x")] == ["", "low"]
	assert len(proveedor.esfuerzos_de("otro")) == len(proveedor.esfuerzos())


# ── Claude Code: Monitor, command_lifecycle y nombre en claude.ai ─────────────

def test_duracion_de_las_vigilancias():
	assert agente_claude.duracion_vigilancia({}) == 300
	assert agente_claude.duracion_vigilancia({"timeout_ms": 10 * 3600 * 1000}) == 3600
	assert agente_claude.duracion_vigilancia({"timeout_ms": "raro"}) == 300
	assert agente_claude.duracion_vigilancia({"persistent": True}) == agente_claude.MAX_VIGILANCIA


def test_fin_de_orden_tardio():
	assert agente_claude.es_fin_de_orden(json.dumps({"type": "command_lifecycle", "state": "completed"}))
	assert not agente_claude.es_fin_de_orden(json.dumps({"type": "command_lifecycle", "state": "started"}))
	assert not agente_claude.es_fin_de_orden(json.dumps({"type": "assistant"}))


def test_nombre_en_claude_ai():
	assert agente_claude.nombre_control_remoto("Arreglar el login") == "Arreglar el login (Ctrl+IA)"
	assert agente_claude.nombre_control_remoto("") == "Ctrl+IA"
	assert len(agente_claude.nombre_control_remoto("x" * 300)) == 120


# ── Diálogo ───────────────────────────────────────────────────────────────────

class _Config:
	def __init__(self, valores: dict[str, Any] | None = None) -> None:
		self.valores = dict(valores or {})

	def obtener(self, clave: str, defecto: Any = None) -> Any:
		return self.valores.get(clave, defecto)

	def establecer_varias(self, cambios: dict[str, Any]) -> bool:
		self.valores.update(cambios)
		return True


class _Proveedor:
	id = "claude"

	def modelos(self):
		return [OpcionLista("", "Predeterminado"), OpcionLista("opus", "Opus"), OpcionLista("haiku", "Haiku")]

	def esfuerzos(self):
		return [OpcionLista("", "Predeterminado"), OpcionLista("low", "Bajo"), OpcionLista("high", "Alto")]

	def esfuerzos_de(self, modelo):
		return self.esfuerzos()[:1] if modelo == "haiku" else self.esfuerzos()

	def modos_permiso(self):
		return [OpcionLista("default", "Preguntar"), OpcionLista("acceptEdits", "Aceptar ediciones")]

	def modo_de_serie(self):
		return "default"


def _dialogo(monkeypatch, carpeta: Path, filas=(), escritorios=(), config=None):
	from app.ui.dialogos import sesion_app_claude

	errores: list[str] = []
	monkeypatch.setattr(sesion_app_claude, "mostrar_error", lambda padre, texto, titulo="": errores.append(texto))
	dialogo = sesion_app_claude.DialogoAppClaude(None, _Proveedor(), config or _Config(), list(filas), [], list(escritorios),
		carpeta=str(carpeta))
	monkeypatch.setattr(dialogo, "EndModal", lambda codigo: None)
	return dialogo, errores


def _letras(ventana) -> list[str]:
	import wx

	letras = []
	for hijo in ventana.GetChildren():
		etiqueta = hijo.GetLabel() if isinstance(hijo, (wx.StaticText, wx.Button, wx.CheckBox)) else ""
		if "&" in etiqueta:
			letras.append(etiqueta[etiqueta.index("&") + 1].lower())
		letras.extend(_letras(hijo))
	return letras


def test_dialogo_propone_seguir_la_ultima_conversacion(app_wx, monkeypatch, tmp_path):
	from app.ui.dialogos import sesion_app_claude

	filas = [_Fila("vieja", str(tmp_path), 10, titulo="Vieja"), _Fila("nueva", str(tmp_path), 20, titulo="Nueva", origen="escritorio")]
	dialogo, _errores = _dialogo(monkeypatch, tmp_path, filas, [Escritorio(1, actual=True), Escritorio(2)])
	try:
		assert dialogo.conversacion.GetCount() == 3
		assert dialogo.conversacion.GetSelection() == 1
		assert "Nueva" in dialogo.conversacion.GetString(1) and "app de Claude" in dialogo.conversacion.GetString(1)
		assert not dialogo.forma.IsEnabled() and not dialogo.mensaje.IsEnabled()
		assert dialogo.escritorio is not None and dialogo.escritorio.GetCount() == 3
		dialogo.escritorio.SetSelection(2)
		dialogo._aceptar()
		resultado = dialogo.resultado
		assert resultado.accion == sesion_app_claude.ABRIR_EXISTENTE and resultado.fila.clave == "nueva"
		assert resultado.escritorio == 2
		assert len(set(_letras(dialogo))) == len(_letras(dialogo)), "teclas Alt repetidas"
	finally:
		dialogo.Destroy()


def test_dialogo_nueva_con_ctrlia_pide_mensaje_y_guarda_lo_elegido(app_wx, monkeypatch, tmp_path):
	from app.ui.dialogos import sesion_app_claude

	config = _Config()
	dialogo, errores = _dialogo(monkeypatch, tmp_path, config=config)
	try:
		assert dialogo.escritorio is None, "con un solo escritorio no se ofrece"
		assert dialogo.conversacion.GetCount() == 1 and not dialogo.conversacion.IsEnabled()
		assert not dialogo.modelo.IsEnabled()
		dialogo.forma.SetSelection(1)
		dialogo._actualizar()
		assert dialogo.modelo.IsEnabled()
		dialogo.modelo.SetSelection(2)  # Haiku: sin esfuerzo
		dialogo._poner_esfuerzos()
		assert dialogo.esfuerzo.GetCount() == 1 and not dialogo.esfuerzo.IsEnabled()
		dialogo._aceptar()
		assert errores and dialogo.resultado is None
		dialogo.mensaje.SetValue("Revisa el README")
		dialogo.modo.SetSelection(1)
		dialogo._aceptar()
		resultado = dialogo.resultado
		assert resultado.accion == sesion_app_claude.NUEVA_CON_CTRLIA
		assert (resultado.modelo, resultado.modo, resultado.mensaje) == ("haiku", "acceptEdits", "Revisa el README")
		assert config.valores["app_claude.forma"] == "ctrlia" and config.valores["app_claude.modelo"] == "haiku"
	finally:
		dialogo.Destroy()


def test_dialogo_ventana_nueva_y_carpeta_invalida(app_wx, monkeypatch, tmp_path):
	from app.ui.dialogos import sesion_app_claude

	dialogo, errores = _dialogo(monkeypatch, tmp_path / "no-existe")
	try:
		dialogo._aceptar()
		assert errores and dialogo.resultado is None
		dialogo.ventana.SetSelection(1)
		dialogo._actualizar()
		assert not dialogo.carpeta.IsEnabled() and not dialogo.mensaje.IsEnabled()
		dialogo._aceptar()
		assert dialogo.resultado.accion == sesion_app_claude.VENTANA_NUEVA
	finally:
		dialogo.Destroy()


def test_dialogo_nueva_en_la_app(app_wx, monkeypatch, tmp_path):
	from app.ui.dialogos import sesion_app_claude

	dialogo, _errores = _dialogo(monkeypatch, tmp_path)
	try:
		dialogo.mensaje.SetValue("Hola")
		dialogo._aceptar()
		assert dialogo.resultado.accion == sesion_app_claude.NUEVA_EN_APP
		assert (dialogo.resultado.carpeta, dialogo.resultado.mensaje) == (str(tmp_path), "Hola")
	finally:
		dialogo.Destroy()


# ── Plan de Claude en los límites ─────────────────────────────────────────────

def test_nombre_del_plan_con_su_nivel():
	assert agente_claude.nombre_plan("max", "max_20x") == "Max 20x"
	assert agente_claude.nombre_plan("max", "max_5x") == "Max 5x"
	assert agente_claude.nombre_plan("max", "max_other") == "Max"
	assert agente_claude.nombre_plan("pro") == "Pro"
	assert agente_claude.nombre_plan("ultra", "") == "Ultra"


def test_leer_limites_de_claude_dice_el_plan(monkeypatch):
	from app.services import limites

	informe = {"rate_limits": {"limits": [
		{"kind": "session", "group": "session", "percent": 37, "resets_at": "2030-01-01T10:00:00Z"},
		{"kind": "weekly_all", "group": "weekly", "percent": 12},
		{"kind": "weekly_scoped", "group": "weekly", "percent": 50, "scope": {"model": {"display_name": "Opus"}}},
	]}}

	def ejecutar(orden, _tiempo, _entorno):
		if "auth" in orden:
			return 0, json.dumps({"loggedIn": True, "subscriptionType": "max", "planTier": "max_20x"}), ""
		lineas = [{"type": "assistant", "message": {"content": []}, "usage_report": informe},
			{"type": "result", "num_turns": 0}]
		return 0, "\n".join(json.dumps(linea) for linea in lineas), ""

	monkeypatch.setattr(agente_claude.procesos, "ejecutar_y_leer", ejecutar)
	monkeypatch.setattr(agente_claude, "perfil_plan", lambda ruta=None: ("", ""))
	proveedor = agente_claude.ProveedorClaude(orden_base=["claude"])
	resultado = proveedor.leer_limites()
	assert resultado.plan == "Max 20x"
	texto = limites.lineas(resultado)
	assert texto[0].startswith("Límite de 5 horas: 37 % usado")
	assert any(t.startswith("Límite semanal: 12 % usado") for t in texto)
	assert any(t.startswith("Solo Opus, límite semanal: 50 % usado") for t in texto)
	assert "Plan: Max 20x." in texto


def test_perfil_del_plan(tmp_path, monkeypatch):
	ruta = tmp_path / ".claude.json"
	ruta.write_text(json.dumps({"oauthAccount": {"planDisplayName": "Ultra", "organizationType": "claude_max",
		"organizationRateLimitTier": "default_claude_max_20x"}}), encoding="utf-8")
	assert agente_claude.perfil_plan(ruta) == ("Ultra", "max_20x")
	assert agente_claude.perfil_plan(tmp_path / "no-existe.json") == ("", "")
	monkeypatch.setattr(agente_claude, "perfil_plan", lambda ruta=None: ("Ultra", "max_20x"))
	monkeypatch.setattr(agente_claude.procesos, "ejecutar_y_leer",
		lambda orden, _t, _e: (0, json.dumps({"loggedIn": True, "subscriptionType": "max"}), ""))
	assert agente_claude.ProveedorClaude(orden_base=["claude"])._plan_para_limites(["claude"]) == "Ultra (Max 20x)"


def test_consejos_de_uso_de_claude_en_espanol():
	from app.services import limites

	texto = """Current week (all models): 70% used · resets Dec 23, 12am (Europe/Paris)

What's contributing to your limits usage?
Approximate · sessions on this machine only · shares overlap

Last 24h · 3543 requests · 4 sessions
  94%  Give "general-purpose" subagents a cheaper model
  93%  Stop sessions you no longer need · some ran 8 hours or more
  88%  Start fresh when you switch tasks · run /clear"""
	detalle = limites.desde_texto_claude(texto).detalle
	assert not any("inglés" in linea for linea in detalle)
	assert any("«general-purpose»" in linea for linea in detalle)


def test_dialogo_propone_la_conversacion_elegida(app_wx, monkeypatch, tmp_path):
	from app.ui.dialogos import sesion_app_claude

	filas = [_Fila("vieja", str(tmp_path), 10, titulo="Vieja"), _Fila("nueva", str(tmp_path), 20, titulo="Nueva")]
	monkeypatch.setattr(sesion_app_claude, "mostrar_error", lambda *a, **k: None)
	dialogo = sesion_app_claude.DialogoAppClaude(None, _Proveedor(), _Config(), filas, [], [], carpeta=str(tmp_path),
		elegida="vieja")
	try:
		monkeypatch.setattr(dialogo, "EndModal", lambda codigo: None)
		assert dialogo.conversacion.GetSelection() == 2
		dialogo._aceptar()
		assert dialogo.resultado.fila.clave == "vieja"
	finally:
		dialogo.Destroy()
