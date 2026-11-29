"""Letras de acceso en inglés: dentro de una misma función (un diálogo, un menú) no se repiten más que en español.

Se agrupan los textos con «&» del catálogo inglés por la función del código donde aparecen (``#: archivo:línea``).
Si en inglés dos textos del mismo grupo usan la misma letra y en español no, la traducción ha creado un choque.
Las repeticiones que ya hay en español suelen ser etiquetas alternativas del mismo control (no salen a la vez).
"""

from __future__ import annotations

import ast
import re
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PO = RAIZ / "data" / "locales" / "en" / "LC_MESSAGES" / "ctrlia.po"
sys.path.insert(0, str(RAIZ / "tools"))

import catalogo_po  # noqa: E402


def _letra(texto: str) -> str | None:
	coincidencia = re.search(r"&(\w)", texto.split("\t", 1)[0].replace("&&", ""))
	return coincidencia.group(1).lower() if coincidencia else None


@cache
def _funciones(archivo: str) -> list[tuple[int, int, str]]:
	"""(primera línea, última línea, nombre) de cada función del archivo, de la más interna a la más externa."""
	arbol = ast.parse((RAIZ / archivo).read_text(encoding="utf-8"))
	resultado = []
	for nodo in ast.walk(arbol):
		if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
			resultado.append((nodo.lineno, nodo.end_lineno or nodo.lineno, nodo.name))
	return sorted(resultado, key=lambda f: f[1] - f[0])


def _grupo(referencia: str) -> str | None:
	archivo, _sep, linea = referencia.rpartition(":")
	if not archivo.startswith("app/") or not linea.isdigit():
		return None
	numero = int(linea)
	for inicio, fin, nombre in _funciones(archivo):
		if inicio <= numero <= fin:
			return f"{archivo}:{nombre}:{inicio}"
	return None  # Nivel de módulo (tablas como MENUS): lo comprueban las pruebas de menús.


def test_la_traduccion_no_crea_letras_de_acceso_repetidas():
	grupos: dict[str, list[tuple[str, str]]] = defaultdict(list)
	for entrada in catalogo_po.leer_po(PO).entradas:
		if "&" not in entrada.msgid or not entrada.msgstr or entrada.es_plural:
			continue
		for referencia in entrada.referencias:
			grupo = _grupo(referencia)
			if grupo:
				grupos[grupo].append((entrada.msgid, entrada.msgstr))
	problemas = []
	for grupo, textos in grupos.items():
		por_letra_en: dict[str, list[tuple[str, str]]] = defaultdict(list)
		for original, traducido in dict.fromkeys(textos):
			letra = _letra(traducido)
			if letra:
				por_letra_en[letra].append((original, traducido))
		for letra, usos in por_letra_en.items():
			if len(usos) < 2:
				continue
			# ¿Ya chocaban en español? Entonces son alternativas del mismo control.
			letras_es = [_letra(o) for o, _t in usos]
			if len(set(letras_es)) == 1:
				continue
			problemas.append(f"{grupo}: «{letra}» en " + " / ".join(t for _o, t in usos))
	assert not problemas, f"{len(problemas)} grupos con letras repetidas:\n" + "\n".join(problemas)
