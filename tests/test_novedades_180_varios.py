"""Novedades y arreglos sueltos de la 1.8.0: faulthandler en Windows, vigilancia de la vista con
formato, archivos peligrosos, sonido de fin de lista, datos de la compilación, conversaciones de
VoLlama, adjuntos de texto para Ollama y reinicios guardados de Codex. Nada se muestra ni habla.
"""

from __future__ import annotations

import json
import sys
import time
import types
import wave
from pathlib import Path

import pytest
import wx

RAIZ = Path(__file__).resolve().parent.parent


# ── 1. faulthandler: en Windows, solo el hilo que falla ─────────────────────────


def test_faulthandler_no_recorre_los_demas_hilos_en_windows(tmp_path, monkeypatch):
	from app.core import registro

	llamadas: list[dict] = []
	monkeypatch.setattr(registro.faulthandler, "enable", lambda **opciones: llamadas.append(opciones))
	for clave in ("sesion", "archivo_fallo_nativo", "ruta_fallo_nativo", "inicio_fallo_nativo"):
		monkeypatch.setitem(registro._estado, clave, registro._estado.get(clave))
	registro._estado["sesion"] = "prueba"
	registro._activar_faulthandler(tmp_path)
	try:
		assert len(llamadas) == 1
		assert llamadas[0]["all_threads"] is (sys.platform != "win32")
		assert llamadas[0]["file"] is registro._estado["archivo_fallo_nativo"]
	finally:
		registro._estado["archivo_fallo_nativo"].close()


# ── 2. La vista con formato que deja de responder ───────────────────────────────


@pytest.fixture
def html_sano(monkeypatch):
	from app.ui import visor_ayuda

	monkeypatch.setitem(visor_ayuda._estado_html, "roto", False)
	return visor_ayuda


def _avanzar(vigilante, desde: float, hasta: float, **estado) -> bool:
	"""Comprueba cada segundo de ``desde`` a ``hasta`` (incluidos), como el reloj del visor."""
	rota = False
	instante = desde
	while instante <= hasta:
		rota = vigilante.comprobar(instante, **estado)
		instante += 1.0
	return rota


def test_sin_latido_la_pagina_se_da_por_rota_a_los_10_segundos(html_sano):
	vigilante = html_sano.VigilantePagina(100.0)
	assert not _avanzar(vigilante, 101.0, 110.0)
	assert vigilante.comprobar(111.0)
	assert vigilante.comprobar(112.0)  # una vez rota, lo sigue estando


def test_con_la_navegacion_confirmada_espera_30_segundos(html_sano):
	vigilante = html_sano.VigilantePagina(0.0)
	vigilante.navegacion_confirmada()
	assert not _avanzar(vigilante, 1.0, 30.0)
	assert vigilante.comprobar(31.0)


def test_tras_un_latido_solo_cuenta_el_silencio_con_la_ventana_activa(html_sano):
	vigilante = html_sano.VigilantePagina(0.0)
	vigilante.latido(1.0)
	assert not _avanzar(vigilante, 1.0, 31.0)
	# Sin foco, el motor frena los temporizadores de la página: no cuenta.
	assert not _avanzar(vigilante, 32.0, 120.0, activa=False)
	assert not _avanzar(vigilante, 121.0, 150.0)
	assert vigilante.comprobar(151.0)


def test_los_latidos_mantienen_viva_la_pagina(html_sano):
	vigilante = html_sano.VigilantePagina(0.0)
	for instante in range(1, 200):
		if instante % 2 == 0:
			vigilante.latido(float(instante))
		assert not vigilante.comprobar(float(instante))


def test_una_suspension_del_equipo_no_cuenta(html_sano):
	vigilante = html_sano.VigilantePagina(0.0)
	vigilante.latido(1.0)
	assert not _avanzar(vigilante, 2.0, 20.0)
	# El equipo se suspende una hora: el reloj salta y se vuelve a empezar a contar.
	assert not vigilante.comprobar(3620.0)
	assert not _avanzar(vigilante, 3621.0, 3650.0)
	assert vigilante.comprobar(3651.0)


def test_oculto_no_se_da_por_rota(html_sano):
	vigilante = html_sano.VigilantePagina(0.0)
	assert not _avanzar(vigilante, 1.0, 60.0, visible=False)
	assert not _avanzar(vigilante, 61.0, 70.0)
	assert vigilante.comprobar(71.0)


def test_la_pagina_manda_latidos_solo_con_canal_de_mensajes(html_sano):
	con_canal = html_sano.markdown_a_html("Hola", "Título", teclas={"Escape": "cerrar"}, latido=True)
	assert "latido: true" in con_canal and f"setInterval(latido, {html_sano.INTERVALO_LATIDO_MS})" in con_canal
	assert "DOMContentLoaded" in con_canal
	sin_canal = html_sano.markdown_a_html("Hola", "Título", teclas={"Escape": "cerrar"}, por_mensaje=False, latido=True)
	assert "latido" not in sin_canal
	assert "latido" not in html_sano.markdown_a_html("Hola", "Título")


def test_rota_la_vista_con_formato_no_se_usa_hasta_reiniciar(html_sano):
	assert not html_sano.html_roto()
	html_sano.marcar_html_roto()
	assert html_sano.html_roto()
	assert html_sano.html_disponible() is False


def test_el_latido_de_la_pagina_llega_al_vigilante(app_wx, html_sano):
	visor = html_sano.VisorAyuda(None, "Latido de prueba", "Texto.", forzar_texto=True)
	try:
		visor._vigilante = html_sano.VigilantePagina(time.monotonic())
		visor._orden_de_pagina(json.dumps({"latido": True}))
		assert visor._vigilante.con_latido
	finally:
		visor.Destroy()


def test_pasar_a_texto_muestra_lo_mismo_y_avisa(app_wx, html_sano, monkeypatch):
	from app.ui import avisos

	dichos: list[str] = []
	monkeypatch.setattr(avisos, "anunciar", lambda texto, **opciones: dichos.append(texto))
	visor = html_sano.VisorAyuda(None, "Vista rota", "# Título\n\nUn párrafo con **negrita**.", forzar_texto=True)
	try:
		visor.modo = "html"  # como si la página con formato se hubiera roto
		visor.pasar_a_texto()
		assert visor.modo == "texto" and visor.web is None
		assert "Un párrafo con negrita." in visor.contenido.GetValue()
		assert html_sano.html_roto()
		assert dichos == ["La vista con formato ha dejado de funcionar. Se muestra como texto hasta que reinicies "
			"Ctrl+IA."]
		hijos = list(visor.GetChildren())
		assert hijos.index(visor.contenido) < hijos.index(visor._primer_boton)
		visor.pasar_a_texto()  # ya en texto: nada
		assert len(dichos) == 1
	finally:
		visor.Destroy()


def test_el_visor_con_formato_tiene_etiqueta_propia():
	codigo = (RAIZ / "app" / "ui" / "visor_ayuda.py").read_text(encoding="utf-8")
	assert "self.web.SetLabel(self.titulo)" in codigo


# ── 3. Archivos peligrosos con puntos o espacios al final ───────────────────────


@pytest.mark.parametrize("nombre", [
	"a.exe.", "a.exe ", "a.exe . .", "C:/x/a.BAT.", "x.website", "x.searchconnector-ms", "x.PHP", "x.bash",
	"x.deskthemepack", "x.mshxml", "x.appxbundle", "x.rdp", "x.wsb", "x.pyo", "x.cjs",
])
def test_es_peligroso_normaliza_y_conoce_las_nuevas(nombre):
	from app.ui.dialogos import listas

	assert listas.es_peligroso(Path(nombre)), nombre
	assert listas.es_peligroso(nombre), nombre


@pytest.mark.parametrize("nombre", ["x.txt.", "x.md ", "notas", "x.png . "])
def test_no_peligrosos_aunque_acaben_en_punto(nombre):
	from app.ui.dialogos import listas

	assert not listas.es_peligroso(Path(nombre)), nombre


def test_extension_real():
	from app.ui.dialogos import listas

	assert listas.extension_real("a.EXE. ") == ".exe"
	assert listas.extension_real("sin_extension.") == ""


def test_las_rutas_de_una_respuesta_pierden_el_espacio_final():
	from app.services import extraccion

	assert [r[1] for r in extraccion._rutas_de_texto("Mira [x](<C:/proyecto/notas.md .>)")] == ["C:/proyecto/notas.md"]


# ── 4. Sonido al llegar al principio o al final de una lista ────────────────────


@pytest.fixture
def topes(monkeypatch):
	from app.ui.accesibilidad import lista as modulo_lista

	sonados: list[str] = []
	monkeypatch.setattr(modulo_lista, "sonar_fin_lista", lambda: sonados.append("fin_lista"))
	return sonados


def _evento(tipo, control, codigo, modificadores=wx.MOD_NONE):
	evento = wx.KeyEvent(tipo)
	evento.SetKeyCode(codigo)
	evento.SetControlDown(bool(modificadores & wx.MOD_CONTROL))
	evento.SetShiftDown(bool(modificadores & wx.MOD_SHIFT))
	evento.SetAltDown(bool(modificadores & wx.MOD_ALT))
	evento.SetEventObject(control)
	return evento


def _pulsar(control, codigo, modificadores=wx.MOD_NONE):
	control._al_pulsar(_evento(wx.wxEVT_KEY_DOWN, control, codigo, modificadores))


def _soltar(control, codigo):
	control._al_soltar(_evento(wx.wxEVT_KEY_UP, control, codigo))


def _lista(marco, filas=3):
	from app.ui.accesibilidad.lista import ListaAccesible

	lista = ListaAccesible(marco, "Prueba", [("Nombre", 100), ("Estado", 80)])
	for numero in range(filas):
		lista.agregar_fila([f"fila {numero}", "bien"])
	return lista


def test_suena_en_la_primera_y_la_ultima_fila(marco, topes):
	lista = _lista(marco)
	lista.enfocar_fila(0, anunciar=False)
	_pulsar(lista, wx.WXK_UP)
	assert topes == ["fin_lista"]
	_soltar(lista, wx.WXK_UP)
	_pulsar(lista, wx.WXK_HOME)
	_soltar(lista, wx.WXK_HOME)
	_pulsar(lista, wx.WXK_NUMPAD_UP)
	_soltar(lista, wx.WXK_NUMPAD_UP)
	assert len(topes) == 3
	_pulsar(lista, wx.WXK_DOWN)  # en la primera fila, abajo sí se mueve
	assert len(topes) == 3
	lista.enfocar_fila(2, anunciar=False)
	for tecla in (wx.WXK_DOWN, wx.WXK_END, wx.WXK_NUMPAD_DOWN, wx.WXK_NUMPAD_END):
		_pulsar(lista, tecla)
		_soltar(lista, tecla)
	assert len(topes) == 7
	_pulsar(lista, wx.WXK_UP)  # en la última, arriba sí se mueve
	assert len(topes) == 7


def test_una_tecla_mantenida_suena_una_vez(marco, topes):
	lista = _lista(marco)
	lista.enfocar_fila(0, anunciar=False)
	for _vez in range(5):
		_pulsar(lista, wx.WXK_UP)
	assert topes == ["fin_lista"]
	_soltar(lista, wx.WXK_UP)
	_pulsar(lista, wx.WXK_UP)
	assert len(topes) == 2


def test_perder_el_foco_olvida_la_tecla_mantenida(marco, topes):
	lista = _lista(marco)
	lista.enfocar_fila(0, anunciar=False)
	_pulsar(lista, wx.WXK_UP)
	lista._al_perder_foco(wx.FocusEvent(wx.wxEVT_KILL_FOCUS))
	_pulsar(lista, wx.WXK_UP)
	assert len(topes) == 2


def test_no_suena_con_modificadores_ni_en_una_lista_vacia(marco, topes, monkeypatch):
	from app.ui.accesibilidad import voz

	monkeypatch.setattr(voz, "hablar", lambda *a, **k: None)
	lista = _lista(marco)
	lista.enfocar_fila(0, anunciar=False)
	_pulsar(lista, wx.WXK_UP, wx.MOD_SHIFT)
	_pulsar(lista, wx.WXK_HOME, wx.MOD_CONTROL | wx.MOD_SHIFT)  # lee la primera columna, no suena
	vacia = _lista(marco, filas=0)
	_pulsar(vacia, wx.WXK_UP)
	_pulsar(vacia, wx.WXK_END)
	assert topes == []


def test_en_el_tope():
	from app.ui.accesibilidad.lista import en_el_tope

	assert en_el_tope(wx.WXK_UP, wx.MOD_NONE, 0, 1) and en_el_tope(wx.WXK_DOWN, wx.MOD_NONE, 0, 1)
	assert not en_el_tope(wx.WXK_UP, wx.MOD_NONE, wx.NOT_FOUND, 3)
	assert not en_el_tope(wx.WXK_LEFT, wx.MOD_NONE, 0, 3)
	assert not en_el_tope(wx.WXK_END, wx.MOD_ALT, 2, 3)


def test_sonar_fin_lista_usa_el_sonido_del_esquema(monkeypatch):
	from app.ui import avisos
	from app.ui.accesibilidad import lista as modulo_lista

	sonados: list[str] = []
	monkeypatch.setattr(avisos, "sonar", lambda nombre, forzar=False: sonados.append(nombre))
	modulo_lista.sonar_fin_lista()
	assert sonados == ["fin_lista"]


def test_el_sonido_de_fin_de_lista_existe_y_es_corto():
	from app.ui import avisos

	assert "fin_lista" in dict(avisos.EVENTOS_SONIDO)
	with wave.open(str(RAIZ / "data" / "sounds" / "fin_lista.wav"), "rb") as archivo:
		assert archivo.getsampwidth() == 2 and archivo.getnchannels() == 1
		assert archivo.getnframes() / archivo.getframerate() < 0.15


# ── 5. Qué compilación es ───────────────────────────────────────────────────────


def test_datos_de_la_compilacion_desde_el_modulo():
	from app.core import compilacion

	datos = compilacion.desde_modulo(types.SimpleNamespace(COMMIT="1A2B3C4D5E", RAMA="main", FECHA="2026-11-29"))
	assert datos == compilacion.DatosCompilacion("1a2b3c4", "main", "2026-11-29", compilada=True)
	assert compilacion.linea_compilacion(datos) == "Compilación: commit 1a2b3c4 de main, 2026-11-29"
	assert compilacion.desde_modulo(types.SimpleNamespace(COMMIT="no es un commit")) is None
	raro = compilacion.desde_modulo(types.SimpleNamespace(COMMIT="abcdef1", RAMA="mal rama; x", FECHA="ayer"))
	assert raro.rama == "" and raro.fecha == ""
	assert compilacion.linea_compilacion(raro) == "Compilación: commit abcdef1"


def _repositorio(raiz: Path, cabeza: str) -> Path:
	git = raiz / ".git"
	(git / "refs" / "heads").mkdir(parents=True)
	(git / "HEAD").write_text(cabeza + "\n", encoding="utf-8")
	return git


def test_desde_el_codigo_lee_el_git_sin_llamar_a_git(tmp_path, monkeypatch):
	from app.core import compilacion

	commit = "0123456789abcdef0123456789abcdef01234567"
	git = _repositorio(tmp_path, "ref: refs/heads/main")
	(git / "refs" / "heads" / "main").write_text(commit + "\n", encoding="utf-8")
	assert compilacion.desde_git(tmp_path) == compilacion.DatosCompilacion("0123456", "main")
	(git / "refs" / "heads" / "main").unlink()
	assert compilacion.desde_git(tmp_path) is None
	(git / "packed-refs").write_text(f"# pack-refs with: peeled\n{commit} refs/heads/main\n^ffffff\n", encoding="utf-8")
	assert compilacion.desde_git(tmp_path).commit == "0123456"
	(git / "HEAD").write_text("fedcba9876543210fedcba9876543210fedcba98\n", encoding="utf-8")
	assert compilacion.desde_git(tmp_path) == compilacion.DatosCompilacion("fedcba9", "")
	assert compilacion.linea_compilacion(compilacion.desde_git(tmp_path)) == "Código fuente: commit fedcba9"
	monkeypatch.setattr("subprocess.run", lambda *a, **k: pytest.fail("no se llama a git"))
	compilacion.desde_git(tmp_path)


def test_desde_una_copia_aislada(tmp_path):
	from app.core import compilacion

	principal = tmp_path / "principal"
	git = _repositorio(principal, "ref: refs/heads/main")
	(git / "refs" / "heads" / "nueva").write_text("abcdef0123456789abcdef0123456789abcdef01\n", encoding="utf-8")
	copia_git = git / "worktrees" / "nueva"
	copia_git.mkdir(parents=True)
	(copia_git / "HEAD").write_text("ref: refs/heads/nueva\n", encoding="utf-8")
	(copia_git / "commondir").write_text("../..\n", encoding="utf-8")
	copia = tmp_path / "copia"
	copia.mkdir()
	(copia / ".git").write_text(f"gitdir: {copia_git}\n", encoding="utf-8")
	assert compilacion.desde_git(copia) == compilacion.DatosCompilacion("abcdef0", "nueva")


def test_sin_git_ni_compilacion_no_hay_linea(tmp_path, monkeypatch):
	from app.core import compilacion, paths

	if (RAIZ / "app" / "core" / "_compilacion.py").exists():
		pytest.skip("hay un _compilacion.py de una compilación a medias")
	monkeypatch.setattr(paths, "ruta_base", lambda: tmp_path)
	assert compilacion.datos_compilacion() is None
	assert compilacion.linea_compilacion() == ""


def test_acerca_de_y_el_informe_dicen_la_compilacion(app_wx, monkeypatch):
	from app.core import compilacion, diagnostico
	from app.services import informe_fallo
	from app.ui.acerca_de import texto_acerca_de

	monkeypatch.setattr(compilacion, "datos_compilacion",
		lambda: compilacion.DatosCompilacion("1a2b3c4", "main", "2026-11-29", compilada=True))
	lineas = texto_acerca_de().splitlines()
	assert lineas[1].startswith("Autor:")
	assert lineas[2] == "Compilación: commit 1a2b3c4 de main, 2026-11-29"
	monkeypatch.setattr(diagnostico, "informe_sistema", lambda *a, **k: "Aplicación: Ctrl+IA 9.9.9\nFecha: hoy")
	texto = informe_fallo.texto_entorno("Ctrl+IA", "9.9.9", diagnostico.DatosEntorno([], {}, 0, None))
	assert texto.splitlines() == ["Aplicación: Ctrl+IA 9.9.9", "Compilación: commit 1a2b3c4 de main, 2026-11-29",
		"Fecha: hoy"]


def test_setup_cx_escribe_los_datos_de_la_compilacion(tmp_path, monkeypatch):
	import importlib.util

	from app.core import compilacion

	pytest.importorskip("cx_Freeze")
	especificacion = importlib.util.spec_from_file_location("setup_cx_prueba_180", RAIZ / "setup_cx.py")
	modulo = importlib.util.module_from_spec(especificacion)
	especificacion.loader.exec_module(modulo)
	respuestas = {("rev-parse", "--short", "HEAD"): "1a2b3c4", ("rev-parse", "--abbrev-ref", "HEAD"): "main"}
	monkeypatch.setattr(modulo, "_git", lambda *argumentos: respuestas[argumentos])
	destino = tmp_path / "_compilacion.py"
	commit, rama, fecha = modulo.escribir_datos_compilacion(destino)
	assert (commit, rama) == ("1a2b3c4", "main")
	espacio: dict = {}
	exec(compile(destino.read_text(encoding="utf-8"), str(destino), "exec"), espacio)  # noqa: S102 - archivo propio de la prueba
	datos = compilacion.desde_modulo(types.SimpleNamespace(**espacio))
	assert datos == compilacion.DatosCompilacion("1a2b3c4", "main", fecha, compilada=True)
	assert modulo.ARCHIVO_COMPILACION == RAIZ / "app" / "core" / "_compilacion.py"
	assert "/app/core/_compilacion.py" in (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()


# ── 6. Conversaciones de VoLlama (.json) ────────────────────────────────────────


def _vollama(ruta: Path, datos) -> Path:
	ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
	return ruta


_CONVERSACION = [
	{"role": "system", "content": "Eres un cocinero."},
	{"role": "system", "content": "Responde corto."},
	{"role": "user", "content": "¿Cómo hago una tortilla?"},
	{"role": "assistant", "content": None, "additional_kwargs": {"tool_calls": [
		{"id": "1", "function": {"name": "buscar", "arguments": "{}"}}]}},
	{"role": "tool", "content": "resultado", "extra": {"tool_call_id": "1", "name": "buscar"}},
	{"role": "assistant", "content": "Bate los huevos.", "extra": {"reasoning": "Pienso..."}},
]


def test_importar_una_conversacion_de_vollama(tmp_path):
	from app.services.almacen import Almacen
	from app.services.intercambio import ORIGEN_VOLLAMA, es_importada, es_vollama, importar_vollama

	almacen = Almacen(tmp_path / "prueba.db")
	ruta = _vollama(tmp_path / "Tortilla.JSON", _CONVERSACION)
	assert es_vollama(ruta)
	resultado = importar_vollama(ruta, almacen)
	assert resultado.nuevas == 1 and resultado.equipos == {ORIGEN_VOLLAMA}
	(clave,) = resultado.claves
	assert es_importada(clave)
	assert almacen.sesion(clave).titulo == "Tortilla"
	mensajes = almacen.mensajes(clave)
	assert [m.rol for m in mensajes] == ["sistema", "usuario", "asistente"]
	assert mensajes[0].texto == "Instrucciones de la conversación original: Eres un cocinero.\n\nResponde corto."
	assert mensajes[2].texto == "Bate los huevos."
	(aviso,) = resultado.avisos
	assert "el razonamiento" in aviso and "las llamadas a herramientas" in aviso and "resultados" in aviso
	assert importar_vollama(ruta, almacen).sin_cambios == 1
	_vollama(ruta, {"title": "Otro título", "messages": [*_CONVERSACION, {"role": "user", "content": "Gracias"}]})
	otra = importar_vollama(ruta, almacen)
	assert otra.actualizadas == 1 and otra.claves == [clave]
	assert almacen.sesion(clave).titulo == "Tortilla"
	assert len(almacen.mensajes(clave)) == 4


def test_una_conversacion_sin_nada_omitido_no_avisa(tmp_path):
	from app.services.almacen import Almacen
	from app.services.intercambio import importar_vollama

	ruta = _vollama(tmp_path / "corta.json", {"messages": [{"role": "user", "content": "Hola"},
		{"role": "assistant", "content": "Hola, ¿qué tal?"}]})
	resultado = importar_vollama(ruta, Almacen(tmp_path / "prueba.db"))
	assert resultado.nuevas == 1 and resultado.avisos == []


@pytest.mark.parametrize("datos", [
	{"mensajes": []},
	"texto",
	[{"role": "user", "content": "Hola"}, {"role": "robot", "content": "x"}],
	[{"role": "user", "content": 5}],
	[{"role": "user", "content": "Hola"}, "no es un mensaje"],
	[{"role": "assistant", "content": "x", "extra": ["no", "objeto"]}],
	[{"role": "assistant", "content": "x", "additional_kwargs": {"tool_calls": [{"id": "1", "function": "mal"}]}}],
	[{"role": "assistant", "content": "x", "extra": {"reasoning": 3}}],
	{"title": 7, "messages": [{"role": "user", "content": "Hola"}]},
	[{"role": "system", "content": "Solo instrucciones"}],
])
def test_un_archivo_que_no_vale_se_rechaza_sin_dejar_nada(tmp_path, datos):
	from app.services.almacen import Almacen
	from app.services.intercambio import importar_vollama

	almacen = Almacen(tmp_path / "prueba.db")
	with pytest.raises(ValueError):
		importar_vollama(_vollama(tmp_path / "mal.json", datos), almacen)
	assert almacen.sesiones_importadas() == {}


def test_un_json_danado_se_rechaza(tmp_path):
	from app.services.almacen import Almacen
	from app.services.intercambio import importar_vollama

	ruta = tmp_path / "roto.json"
	ruta.write_bytes(b"{no es json")
	with pytest.raises(ValueError, match="VoLlama"):
		importar_vollama(ruta, Almacen(tmp_path / "prueba.db"))


def test_un_json_demasiado_grande_se_rechaza(tmp_path, monkeypatch):
	from app.services import intercambio
	from app.services.almacen import Almacen

	monkeypatch.setattr(intercambio, "MAX_VOLLAMA_BYTES", 10)
	ruta = _vollama(tmp_path / "grande.json", [{"role": "user", "content": "Hola, esto ya pasa de diez"}])
	with pytest.raises(ValueError, match="demasiado grande"):
		intercambio.importar_vollama(ruta, Almacen(tmp_path / "prueba.db"))


def test_el_dialogo_de_importar_abre_tambien_los_json():
	codigo = (RAIZ / "app" / "ui" / "vp_sesiones.py").read_text(encoding="utf-8")
	assert "Conversaciones de VoLlama (*.json)|*.json" in codigo
	assert "importar_vollama(ruta, self.almacen)" in codigo


# ── 7. Adjuntos de texto en cualquier codificación con Ollama ───────────────────


@pytest.mark.parametrize(("datos", "esperado"), [
	("año ñ €".encode("utf-16"), "año ñ €"),
	("\ufeffaño".encode("utf-16-be"), "año"),
	("año".encode("utf-32"), "año"),
	("\ufeffaño".encode(), "año"),
	("año €".encode(), "año €"),
	("año €".encode("cp1252"), "año €"),
	(b"linea\tuno\r\nlinea dos\f", "linea\tuno\r\nlinea dos\f"),
	(b"", ""),
])
def test_texto_de_adjunto(datos, esperado):
	from app.services.agentes.ollama import texto_de_adjunto

	assert texto_de_adjunto(datos) == esperado


def test_texto_de_adjunto_reconoce_los_binarios():
	from app.services.agentes.ollama import texto_de_adjunto

	assert texto_de_adjunto(b"PK\x03\x04\x00\x00") is None
	assert texto_de_adjunto(b"hola\x00") is None
	assert texto_de_adjunto(b"\x01\x02\x03" + b"a" * 20) is None  # más del 10 % de control
	assert texto_de_adjunto(b"\x7f" * 3 + b"a" * 20) is None  # 0x7F también cuenta
	assert texto_de_adjunto(b"\x01" + b"a" * 20) == "\x01" + "a" * 20  # menos del 10 %


def test_un_adjunto_utf16_llega_a_ollama(tmp_path):
	from app.services.agentes.base import Adjunto
	from app.services.agentes.ollama import ConversacionOllama

	utf16 = tmp_path / "notas.txt"
	utf16.write_bytes("Línea en UTF-16".encode("utf-16"))
	binario = tmp_path / "datos.bin"
	binario.write_bytes(b"\x00\x01\x02\x03")
	mensaje, avisos = ConversacionOllama._mensaje_usuario(None, "Mira", [Adjunto(utf16), Adjunto(binario)])
	assert "Línea en UTF-16" in mensaje["content"]
	assert avisos == ["datos.bin no es un archivo de texto: Ollama solo puede recibir texto e imágenes."]


# ── 8. Reinicios guardados del límite de Codex ──────────────────────────────────


def _respuesta_codex(**creditos):
	return {"rateLimits": {"primary": {"usedPercent": 40, "windowDurationMins": 300}}, **creditos}


def test_codex_dice_los_reinicios_guardados_y_la_caducidad_mas_cercana():
	import datetime as dt

	from app.services import limites

	ahora = time.time()
	pronto, tarde, pasada = ahora + 3 * 86400, ahora + 9 * 86400, ahora - 86400
	respuesta = _respuesta_codex(rateLimitResetCredits={"availableCount": 2, "credits": [
		{"title": "x", "grantedAt": ahora - 10, "expiresAt": tarde},
		{"title": "y", "grantedAt": ahora - 10, "expiresAt": pronto},
		{"title": "z", "expiresAt": pasada},
	]})
	cuenta = limites.desde_codex(respuesta, fecha=ahora)
	fecha = f"{dt.datetime.fromtimestamp(pronto):%d/%m/%Y}"
	assert cuenta.nota == (f"Tienes 2 reinicios guardados del límite de Codex; el primero caduca el {fecha}. "
		"Se usan desde chatgpt.com.")
	assert cuenta.nota in limites.lineas(cuenta, ahora)


def test_codex_un_reinicio_guardado_sin_caducidad():
	from app.services import limites

	cuenta = limites.desde_codex(_respuesta_codex(rateLimitResetCredits={"availableCount": 1}))
	assert cuenta.nota == "Tienes 1 reinicio guardado del límite de Codex. Se usan desde chatgpt.com."


def test_codex_sin_reinicios_guardados_no_dice_nada():
	from app.services import limites

	for datos in ({"availableCount": 0, "credits": []}, {"availableCount": "2"}, None, ["x"]):
		assert limites.desde_codex(_respuesta_codex(rateLimitResetCredits=datos)).nota == ""
	assert limites.desde_codex(_respuesta_codex()).nota == ""


def test_codex_reinicios_guardados_junto_a_los_creditos():
	from app.services import limites

	respuesta = {"rateLimits": {"primary": {"usedPercent": 40}, "credits": {"unlimited": True},
		"rateLimitResetCredits": {"availableCount": 3}}}
	nota = limites.desde_codex(respuesta).nota
	assert nota == ("Tu cuenta tiene créditos ilimitados. Tienes 3 reinicios guardados del límite de Codex. "
		"Se usan desde chatgpt.com.")
