"""Recuperar las conversaciones de Claude Code que no salen en la lista (1.8.5).

Todo con datos SINTÉTICOS en ``tmp_path``: nunca se leen los datos reales de Claude Code.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.services.almacen import Almacen
from app.services.gestor import GestorSesiones
from app.services.historial import claude as hc

CARPETA = "C:\\Proyectos\\demo"


@pytest.fixture
def entorno(tmp_path, monkeypatch):
	raiz = tmp_path / "claude"
	(raiz / "projects").mkdir(parents=True)
	monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(raiz))
	monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
	monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
	monkeypatch.setattr(hc, "_proceso_vivo", lambda pid: False)
	monkeypatch.setattr(hc, "_inicio_proceso", lambda pid: None)
	hc._cache_datos.clear()
	return tmp_path


def _transcript(raiz: Path, identificador: str, entrada: str, texto: str, respuesta: str = "") -> Path:
	ruta = raiz / "claude" / "projects" / hc.codificar_carpeta(CARPETA) / f"{identificador}.jsonl"
	ruta.parent.mkdir(parents=True, exist_ok=True)
	registros = [{"type": "user", "uuid": "u1", "timestamp": "2026-10-01T10:00:00.000Z", "entrypoint": entrada,
		"cwd": CARPETA, "sessionId": identificador, "message": {"role": "user", "content": texto}}]
	if respuesta:
		registros.append({"type": "assistant", "uuid": "a1", "timestamp": "2026-10-01T10:00:05.000Z",
			"message": {"role": "assistant", "id": "m1", "content": [{"type": "text", "text": respuesta}]}})
	ruta.write_text("".join(json.dumps(r) + "\n" for r in registros), encoding="utf-8")
	return ruta


def test_las_que_no_salen_en_la_lista_se_pueden_recuperar(entorno):
	_transcript(entorno, "sdk-ajeno", "sdk-cli", "hecho con claude -p")
	_transcript(entorno, "sdk-propio", "sdk-cli", "desde Ctrl+IA")
	_transcript(entorno, "huerfana", "claude-desktop", "escritorio borrado")
	_transcript(entorno, "terminal", "cli", "en la terminal")
	# La lista no cambia: ni las de claude -p ajenas ni las de escritorio sin su ficha.
	listadas = {s.id for s in hc.listar_sesiones(ids_propios={"sdk-propio"})}
	assert listadas == {"sdk-propio", "terminal"}
	sin_lista = {s.id: s for s in hc.sesiones_sin_lista({"sdk-propio"})}
	assert set(sin_lista) == {"sdk-ajeno", "huerfana"}
	assert sin_lista["sdk-ajeno"].origen == hc.ORIGEN_PROGRAMA
	assert sin_lista["huerfana"].origen == hc.ORIGEN_ESCRITORIO
	assert sin_lista["huerfana"].carpeta == CARPETA and sin_lista["huerfana"].ruta_transcript is not None


def test_sin_mensajes_no_se_ofrece(entorno):
	ruta = entorno / "claude" / "projects" / hc.codificar_carpeta(CARPETA) / "vacia.jsonl"
	ruta.parent.mkdir(parents=True, exist_ok=True)
	ruta.write_text(json.dumps({"type": "system", "entrypoint": "sdk-cli", "cwd": CARPETA, "uuid": "s",
		"timestamp": "2026-10-01T10:00:00.000Z"}) + "\n", encoding="utf-8")
	assert hc.sesiones_sin_lista() == []


def test_otro_equipo_apunta_las_que_no_lista():
	contenido = (json.dumps({"type": "user", "uuid": "u1", "timestamp": "2026-10-01T10:00:00.000Z",
		"entrypoint": "sdk-cli", "cwd": "/Users/ana/web", "message": {"role": "user", "content": "hola"}}) + "\n").encode()
	datos = hc.datos_de_trozos(contenido, contenido, len(contenido))
	ruta = "/Users/ana/.claude/projects/-Users-ana-web/aaaaaaaa-1111-2222-3333-444444444444.jsonl"
	sin_lista: list = []
	sesiones = hc.sesiones_de_otro_equipo("mac", {ruta: (datos, 1792400000.0)}, [], {}, sin_lista=sin_lista)
	assert sesiones == []
	assert len(sin_lista) == 1
	assert (sin_lista[0].equipo, sin_lista[0].ruta_remota, sin_lista[0].origen) == ("mac", ruta, hc.ORIGEN_PROGRAMA)


class _ClaudeFalso:
	id = "claude"


def test_recuperar_crea_una_sesion_de_ctrlia_con_la_misma_conversacion(entorno):
	ruta = _transcript(entorno, "11111111-2222-3333-4444-555555555555", "sdk-cli", "Arregla el menú", "Hecho")
	almacen = Almacen(entorno / "g.db")
	try:
		gestor = GestorSesiones(almacen, {"claude": _ClaudeFalso()}, lambda c, e: None, lambda clave, defecto: defecto)
		fuente = SimpleNamespace(id="11111111-2222-3333-4444-555555555555", titulo="Menú", carpeta=CARPETA,
			equipo="", ruta_transcript=ruta)
		clave = gestor.recuperar_sesion(fuente)
		sesion = almacen.sesion(clave)
		assert clave.startswith("ctrlia:")
		assert sesion.id_externo == fuente.id and sesion.proveedor == "claude" and sesion.titulo == "Menú"
		assert sesion.extra.get("recuperada") is True and not sesion.bifurcada_de
		textos = [m.texto for m in almacen.mensajes(clave)]
		assert "Arregla el menú" in textos and "Hecho" in textos
		# Ya es suya: no se puede recuperar dos veces.
		with pytest.raises(ValueError):
			gestor.recuperar_sesion(fuente)
	finally:
		almacen.cerrar()


def test_recuperar_rechaza_un_identificador_raro(entorno):
	almacen = Almacen(entorno / "g.db")
	try:
		gestor = GestorSesiones(almacen, {"claude": _ClaudeFalso()}, lambda c, e: None, lambda clave, defecto: defecto)
		with pytest.raises(ValueError):
			gestor.recuperar_sesion(SimpleNamespace(id="../../etc", titulo="", carpeta="", equipo=""))
	finally:
		almacen.cerrar()
