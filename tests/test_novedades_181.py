"""Mejoras pequeñas de la 1.8.1 que no dependen de un agente de verdad.

Último mensaje sin Markdown, códigos de salida de Windows con palabras, fallos de herramientas MCP de Codex sin
objeto de error y el recuento de sesiones que te necesitan o trabajan.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.services.agentes.base import AjustesSesion, TipoEvento, texto_codigo
from app.services.agentes.codex import ProveedorCodex
from app.services.gestor import _recortar


def test_ultimo_mensaje_sin_marcas_de_markdown():
	texto = "## Hecho\n\n**Todo** listo en `app.py`:\n\n```python\nprint(1)\n```\n- uno\n- dos"
	recortado = _recortar(texto)
	assert "*" not in recortado and "#" not in recortado and "`" not in recortado
	assert recortado.startswith("Hecho Todo listo en app.py:")
	assert "Bloque de código" in recortado
	assert len(_recortar("palabra " * 100)) == 150


def test_codigos_de_salida_de_windows_con_palabras():
	assert "Windows lo cerró" in texto_codigo(0x40010004)
	assert "Control+C" in texto_codigo(-1073741510)  # 0xC000013A con signo
	assert texto_codigo(1) == "1"
	assert texto_codigo(None) == "None"


def test_herramienta_mcp_de_codex_que_falla_sin_objeto_de_error():
	eventos = []
	conversacion = ProveedorCodex(orden=["x"]).crear_conversacion(AjustesSesion(carpeta=Path(".")), eventos.append)
	for numero, item in enumerate([
		{"status": "failed", "result": None},
		{"status": "completed", "result": {"content": [{"type": "text", "text": "No existe"}], "isError": True}},
		{"status": "completed", "result": {"content": [{"type": "text", "text": "Bien"}]}},
	]):
		conversacion._item_completado({"type": "mcpToolCall", "id": f"i{numero}", "server": "s", "tool": "t", **item}, "t1")  # noqa: SLF001
	fines = [e for e in eventos if e.tipo is TipoEvento.HERRAMIENTA_FIN]
	assert [e.datos["error"] for e in fines] == [True, True, False]


def test_resumen_de_sesiones():
	from app.ui.vp_sesiones import MixinSesiones

	def fila(titulo, estado="inactiva", **otros):
		return SimpleNamespace(**{"titulo": titulo, "estado": estado, "terminada": False, "oculta": False,
			"archivada": False, "no_leidas": 0, **otros})

	ventana = SimpleNamespace(_todas=[
		fila("Web", "esperando"), fila("API", "trabajando", no_leidas=2), fila("Vieja", "esperando", terminada=True),
		fila("Fondo", "segundo_plano"), fila("Quieta"),
	])
	texto = MixinSesiones.resumen_de_sesiones(ventana)
	assert texto == "1 te necesita: Web. 2 trabajando: API, Fondo. 1 con mensajes sin leer."
	ventana._todas = [fila("Quieta")]
	assert "Ninguna sesión" in MixinSesiones.resumen_de_sesiones(ventana)


def test_creditos_de_uso_de_claude():
	from app.services.limites import nota_creditos_claude

	assert nota_creditos_claude(None) == ""
	assert nota_creditos_claude({"extra_usage": {"is_enabled": False}}) == ""
	texto = nota_creditos_claude({"spend": {"balance": {"amount_minor": 1234, "exponent": 2, "currency": "USD"}},
		"extra_usage": {"is_enabled": True, "used_credits": 550, "monthly_limit": 5000, "decimal_places": 2,
			"currency": "USD"}})
	assert texto == "Créditos de uso: te quedan 12,34 USD, llevas 5,50 USD este mes de un tope de 50,00 USD."
	assert "acabado" in nota_creditos_claude({"extra_usage": {"is_enabled": False, "disabled_reason": "out_of_credits"}})
	assert "uso adicional" in nota_creditos_claude({"extra_usage": {"is_enabled": True}})
