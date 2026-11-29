"""La traducción al inglés: completa, compilada, y sin letras de acceso repetidas en los menús."""

from __future__ import annotations

import builtins
import gettext
import re
import sys
import tempfile
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
PO = RAIZ / "data" / "locales" / "en" / "LC_MESSAGES" / "ctrlia.po"
MO = PO.with_suffix(".mo")
sys.path.insert(0, str(RAIZ / "tools"))

import catalogo_po  # noqa: E402
import compilar_traducciones  # noqa: E402
import extraer_cadenas  # noqa: E402


def test_el_catalogo_ingles_tiene_todos_los_textos_del_codigo():
	with tempfile.TemporaryDirectory() as carpeta:
		pot = Path(carpeta) / "ctrlia.pot"
		assert extraer_cadenas.main(["--raiz", str(RAIZ), "--salida", str(pot)]) == 0
		traducidas = {e.clave for e in catalogo_po.leer_po(PO).entradas if e.traducida and not e.aproximada}
		faltan = [e.msgid for e in catalogo_po.leer_po(pot).entradas if e.clave not in traducidas]
	assert not faltan, f"{len(faltan)} textos sin traducir al inglés, por ejemplo: {faltan[:5]}"


def test_el_catalogo_compila_sin_errores():
	informe = compilar_traducciones.compilar(PO, destino=Path(tempfile.mkdtemp()) / "ctrlia.mo") \
		if "destino" in compilar_traducciones.compilar.__code__.co_varnames else compilar_traducciones.compilar(PO)
	assert not informe.errores, informe.errores[:5]
	assert MO.is_file()


@pytest.fixture
def ingles():
	"""Instala el catálogo inglés en builtins y deja el español al terminar."""
	traduccion = gettext.translation("ctrlia", localedir=str(RAIZ / "data" / "locales"), languages=["en"])
	anteriores = {n: getattr(builtins, n) for n in ("_", "gettext", "ngettext", "pgettext", "npgettext", "n_")}
	traduccion.install(names=["gettext", "ngettext", "pgettext", "npgettext"])
	builtins.n_ = traduccion.ngettext
	yield traduccion
	for nombre, funcion in anteriores.items():
		setattr(builtins, nombre, funcion)


def _letra(etiqueta: str) -> str | None:
	texto = etiqueta.split("\t", 1)[0].replace("&&", "")
	coincidencia = re.search(r"&(\w)", texto)
	return coincidencia.group(1).lower() if coincidencia else None


def _repetidas(menu, ruta: str) -> list[str]:
	problemas = []
	vistas: dict[str, str] = {}
	for item in menu.GetMenuItems():
		if item.IsSeparator():
			continue
		etiqueta = item.GetItemLabel()
		letra = _letra(etiqueta)
		if letra:
			if letra in vistas:
				problemas.append(f"{ruta}: «{vistas[letra]}» y «{etiqueta}» usan «{letra}»")
			vistas[letra] = etiqueta
		if item.GetSubMenu() is not None:
			problemas += _repetidas(item.GetSubMenu(), ruta + " > " + item.GetItemLabelText())
	return problemas


def test_los_menus_en_ingles_no_repiten_letras_de_acceso(app_wx, ingles, tmp_path, monkeypatch):
	import wx

	from app.core.configuracion import Configuracion
	from app.services.almacen import Almacen
	from app.ui import avisos
	from app.ui.ventana_principal import VentanaPrincipal
	from tests.ayudas_wx import procesar_eventos

	monkeypatch.setattr(avisos, "notificacion_sistema", lambda *a, **k: None)
	monkeypatch.setattr(avisos, "sonar", lambda *a, **k: None)
	config = Configuracion(tmp_path / "settings.json")
	config.establecer_varias({"historial.claude": False, "historial.codex": False, "historial.antigravity": False,
		"historial.ollama": False, "general.confirmar_salida": False, "anuncios.sonidos": False,
		"general.abrir_ultima_sesion": False})
	marco = VentanaPrincipal(config, None, almacen=Almacen(tmp_path / "prueba.db"), proveedores={})
	try:
		procesar_eventos()
		barra = marco.GetMenuBar()
		titulos = [barra.GetMenuLabel(i) for i in range(barra.GetMenuCount())]
		# Está en inglés de verdad.
		assert any(t.replace("&", "") == "File" for t in titulos), titulos
		problemas = []
		letras: dict[str, str] = {}
		for titulo in titulos:
			letra = _letra(titulo)
			if letra in letras:
				problemas.append(f"barra de menús: «{letras[letra]}» y «{titulo}»")
			letras[letra or ""] = titulo
		for i in range(barra.GetMenuCount()):
			problemas += _repetidas(barra.GetMenu(i), barra.GetMenuLabelText(i))
		assert not problemas, "\n".join(problemas)
		assert isinstance(marco, wx.Frame)
	finally:
		marco.salir()
		procesar_eventos()
