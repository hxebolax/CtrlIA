"""Traduce al mostrarlos los textos de herramientas y cambios que se guardan en español.

Algunos textos de los mensajes se guardan en la base siempre en español porque ``app/services/extraccion.py``
los vuelve a leer para montar las listas de la sesión (órdenes ejecutadas, archivos cambiados, tareas):
«Ejecutar orden: git status», «Leer archivo: app.py (2 líneas añadidas)», «Archivo modificado: x.py (movido a
y.py)», «Resultado:», «[hecho] paso»... Guardarlos traducidos rompería esas listas y mezclaría idiomas en una
misma sesión si se cambia de idioma.

Aquí se traducen solo al enseñarlos (lista de mensajes, visor, copiar, voz) y solo las partes fijas que se
reconocen; lo demás (la orden, la ruta, la salida) queda tal cual. Con la interfaz en español no cambia nada.
"""

from __future__ import annotations

import re

from app.core import i18n

#: Prefijos que se guardan en español, de más largo a más corto (así «Leer archivo» gana a «Leer»).
_PREFIJOS = sorted({
	# Claude Code (agentes.claude.NOMBRES_HERRAMIENTAS).
	N_("Ejecutar orden de PowerShell"), N_("Ejecutar orden"), N_("Leer archivo"), N_("Escribir archivo"),
	N_("Editar archivo"), N_("Editar cuaderno"), N_("Buscar archivos"), N_("Buscar texto"), N_("Leer página web"),
	N_("Buscar en internet"), N_("Lanzar subagente"), N_("Actualizar la lista de tareas"), N_("Crear tarea"),
	N_("Actualizar tarea"), N_("Informar de los hallazgos de la revisión"), N_("Preguntar al usuario"),
	N_("Presentar el plan"),
	# Agentes ACP (agentes.acp.NOMBRES_TIPO_HERRAMIENTA).
	N_("Leer"), N_("Editar"), N_("Borrar"), N_("Mover"), N_("Buscar"), N_("Pensar"), N_("Consultar internet"),
	N_("Cambiar de modo"),
	# Codex (detalles que lee extraccion) y los cambios de archivos de cualquier agente.
	N_("Ejecutar"), N_("Subagente"), N_("Archivo nuevo"), N_("Archivo borrado"), N_("Archivo modificado"),
}, key=len, reverse=True)
#: Encabezados de la salida de una herramienta en el detalle («\n\nResultado:\n...»).
_ENCABEZADOS = {"Resultado": N_("Resultado"), "Error": N_("Error")}
#: Marcas de los pasos del plan («[hecho] Escribir las pruebas»).
_MARCAS_PLAN = {"[hecho]": N_("[hecho]"), "[en curso]": N_("[en curso]"), "[pendiente]": N_("[pendiente]")}

_RE_HERRAMIENTA = re.compile(r"^Herramienta (?P<nombre>\S+)")
_RE_MOVIDO = re.compile(r" \(movido a (?P<destino>.+)\)$")
_RE_LINEAS = re.compile(
	r" \((?:(?P<mas>\d+) líneas? añadidas?)?(?:, )?(?:(?P<menos>\d+) líneas? quitadas?|(?P<menos2>\d+) quitadas?)?\)$")
_RE_TOTAL = re.compile(r" \((?P<n>\d+) líneas?\)$")


def _traducir_lineas(mas: int, menos: int) -> str:
	if mas and menos:
		texto = ngettext("{n} línea añadida", "{n} líneas añadidas", mas).format(n=mas)
		texto = ngettext("{anteriores}, {n} quitada", "{anteriores}, {n} quitadas", menos).format(anteriores=texto, n=menos)
	elif mas:
		texto = ngettext("{n} línea añadida", "{n} líneas añadidas", mas).format(n=mas)
	elif menos:
		texto = ngettext("{n} línea quitada", "{n} líneas quitadas", menos).format(n=menos)
	else:
		return ""
	return " (" + texto + ")"


def _linea(linea: str) -> str:
	if linea in _ENCABEZADOS.values() or linea.rstrip(":") in _ENCABEZADOS:
		nombre = linea.rstrip(":")
		return _(_ENCABEZADOS[nombre]) + linea[len(nombre):]
	for marca, marcada in _MARCAS_PLAN.items():
		if linea.startswith(marca):
			return _(marcada) + linea[len(marca):]
	resto = None
	for prefijo in _PREFIJOS:
		if linea == prefijo or linea.startswith(prefijo + ":"):
			resto = linea[len(prefijo):]
			linea = _(prefijo) + resto
			break
	else:
		coincidencia = _RE_HERRAMIENTA.match(linea)
		if coincidencia:
			resto = linea[coincidencia.end():]
			linea = _("Herramienta {nombre}").format(nombre=coincidencia.group("nombre")) + resto
	if resto is None:
		return linea
	movido = _RE_MOVIDO.search(linea)
	if movido:
		linea = linea[:movido.start()] + " " + _("(movido a {destino})").format(destino=movido.group("destino"))
	lineas = _RE_LINEAS.search(linea)
	if lineas and (lineas.group("mas") or lineas.group("menos") or lineas.group("menos2")):
		mas = int(lineas.group("mas") or 0)
		menos = int(lineas.group("menos") or lineas.group("menos2") or 0)
		return linea[:lineas.start()] + _traducir_lineas(mas, menos)
	total = _RE_TOTAL.search(linea)
	if total:
		n = int(total.group("n"))
		return linea[:total.start()] + " (" + ngettext("{n} línea", "{n} líneas", n).format(n=n) + ")"
	return linea


def traducir(texto: str) -> str:
	"""El texto con sus partes fijas en el idioma de la interfaz (igual si es español)."""
	if not texto or i18n.idioma_actual().split("_")[0] == "es":
		return texto
	return "\n".join(_linea(linea) for linea in texto.split("\n"))


def traducir_mensaje(rol: str, texto: str) -> str:
	"""Solo los mensajes que escribe Ctrl+IA (herramientas, cambios, plan): lo tuyo y lo del agente, nunca."""
	return traducir(texto) if rol in ("herramienta", "cambio", "plan", "sistema") else texto
