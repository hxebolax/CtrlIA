"""El manual, las teclas y las novedades se buscan primero en el idioma de la interfaz (docs/<idioma>/)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.core import documentacion as doc
from app.core import i18n

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture
def datos(tmp_path, monkeypatch):
	monkeypatch.setenv(doc.VARIABLE_DATA, str(tmp_path / "data"))
	return tmp_path / "data"


def test_en_ingles_se_prefiere_la_carpeta_del_idioma(datos, monkeypatch):
	monkeypatch.setattr(i18n, "idioma_actual", lambda: "en")
	(datos / "docs" / "en").mkdir(parents=True)
	(datos / "docs" / "doc_prueba.md").write_text("# Hola\n", encoding="utf-8")
	assert doc.ruta_documento("doc_prueba.md") == datos / "docs" / "doc_prueba.md"
	(datos / "docs" / "en" / "doc_prueba.md").write_text("# Hello\n", encoding="utf-8")
	assert doc.ruta_documento("doc_prueba.md") == datos / "docs" / "en" / "doc_prueba.md"


def test_en_espanol_nunca_mira_otra_carpeta(datos, monkeypatch):
	monkeypatch.setattr(i18n, "idioma_actual", lambda: "es_ES")
	(datos / "docs" / "en").mkdir(parents=True)
	(datos / "docs" / "en" / "doc_prueba.md").write_text("# Hello\n", encoding="utf-8")
	assert doc.ruta_documento("doc_prueba.md") is None
	assert doc.idioma_documentos() == ""


def test_el_registro_de_cambios_en_ingles_se_entiende():
	texto = "# What's new\n\n## Version 1.8.0 - 2026-11-29\n\n### New\n\n- A thing.\n\n## Version 1.7.2 - 2026-11-28\n\n- Fix.\n"
	versiones = doc.leer_changelog(texto)
	assert [v.numero for v in versiones] == ["1.8.0", "1.7.2"]


@pytest.mark.parametrize("nombre", [doc.MANUAL, doc.TECLAS, doc.CHANGELOG])
def test_los_documentos_en_ingles_existen_y_tienen_las_mismas_versiones(nombre):
	ingles = RAIZ / "docs" / "en" / nombre
	assert ingles.is_file(), f"Falta docs/en/{nombre}"
	if nombre == doc.CHANGELOG:
		espanol = doc.leer_changelog((RAIZ / "docs" / nombre).read_text(encoding="utf-8"))
		traducido = doc.leer_changelog(ingles.read_text(encoding="utf-8"))
		assert [v.numero for v in traducido] == [v.numero for v in espanol]
