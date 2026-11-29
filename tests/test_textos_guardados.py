"""Los textos de herramientas que se guardan en español se traducen al mostrarlos (app/ui/textos_guardados.py)."""

from __future__ import annotations

import builtins

import pytest

from app.core import i18n
from app.ui import textos_guardados


@pytest.fixture
def en_ingles(monkeypatch):
	"""Un «catálogo» que pone entre corchetes angulares lo traducido, para ver qué se traduce."""
	monkeypatch.setattr(i18n, "idioma_actual", lambda: "en")
	monkeypatch.setattr(builtins, "_", lambda texto: f"<{texto}>")
	monkeypatch.setattr(builtins, "ngettext", lambda uno, varios, n: f"<{uno if n == 1 else varios}>")


def test_en_espanol_no_cambia_nada(monkeypatch):
	monkeypatch.setattr(i18n, "idioma_actual", lambda: "es")
	texto = "Ejecutar orden: git status\n\nResultado:\nok"
	assert textos_guardados.traducir(texto) == texto


def test_traduce_el_nombre_de_la_herramienta_y_deja_la_orden(en_ingles):
	assert textos_guardados.traducir("Ejecutar orden: git status") == "<Ejecutar orden>: git status"
	# El más largo gana: «Leer archivo» antes que «Leer».
	assert textos_guardados.traducir("Leer archivo: app.py") == "<Leer archivo>: app.py"
	assert textos_guardados.traducir("Leer: app.py") == "<Leer>: app.py"


def test_traduce_las_lineas_cambiadas_y_el_movido(en_ingles):
	assert textos_guardados.traducir("Editar archivo: x.py (3 líneas añadidas, 1 quitada)") == \
		"<Editar archivo>: x.py (<<3 líneas añadidas>, 1 quitada>)"
	assert textos_guardados.traducir("Archivo modificado: b.py (movido a c.py)") == \
		"<Archivo modificado>: b.py <(movido a c.py)>"


def test_traduce_encabezados_y_marcas_del_plan(en_ingles):
	assert textos_guardados.traducir("Ejecutar: dir\n\nResultado:\nhola") == "<Ejecutar>: dir\n\n<Resultado>:\nhola"
	assert textos_guardados.traducir("[hecho] Escribir pruebas") == "<[hecho]> Escribir pruebas"


def test_no_toca_lo_que_escribe_la_persona_ni_el_agente(en_ingles):
	assert textos_guardados.traducir_mensaje("usuario", "Leer archivo: esto lo escribí yo") == "Leer archivo: esto lo escribí yo"
	assert textos_guardados.traducir_mensaje("asistente", "Resultado: bien") == "Resultado: bien"
	assert textos_guardados.traducir_mensaje("herramienta", "Leer archivo: a").startswith("<Leer archivo>")


def test_una_palabra_suelta_no_se_confunde_con_un_prefijo(en_ingles):
	assert textos_guardados.traducir("Buscar en la web: gatos") == "Buscar en la web: gatos"
	assert textos_guardados.traducir("Leerlo todo") == "Leerlo todo"
