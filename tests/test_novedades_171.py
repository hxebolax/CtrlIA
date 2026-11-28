"""Arreglos de la 1.7.1: aviso de carpeta en OneDrive, cierre ordenado al apagar
Windows y acciones que se interrumpen porque la ventana se cierra. Nada se
muestra ni habla.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import wx

from app.core.ubicacion import servicio_de_nube
from app.services.almacen import Almacen

# ── ¿Está en la nube? ────────────────────────────────────────────────────────


@pytest.mark.parametrize(("ruta", "servicio"), [
	(r"C:\Users\ana\OneDrive\Documents\claude\CtrlIA", "OneDrive"),
	(r"C:\Users\ana\OneDrive - Empresa SL\Escritorio\CtrlIA", "OneDrive"),
	(r"C:\Users\ana\Dropbox\CtrlIA", "Dropbox"),
	(r"G:\Mi unidad\CtrlIA", "Google Drive"),
	(r"C:\CtrlIA", None),
	(r"D:\Programas\CtrlIA", None),
	(r"C:\Users\ana\Documents\CtrlIA", None),
])
def test_reconoce_las_carpetas_de_la_nube_por_su_nombre(ruta, servicio):
	assert servicio_de_nube(ruta, entorno={}) == servicio


def test_la_carpeta_que_dice_onedrive_cuenta_aunque_se_llame_distinto():
	entorno = {"OneDriveCommercial": r"C:\Users\ana\Trabajo nube"}
	assert servicio_de_nube(r"c:\users\ana\trabajo nube\CtrlIA", entorno=entorno) == "OneDrive"
	assert servicio_de_nube(r"C:\Users\ana\Trabajo nube2\CtrlIA", entorno=entorno) is None


# ── Ventana principal ─────────────────────────────────────────────────────────


@pytest.fixture
def ventana(app_wx, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
	from app.core.configuracion import Configuracion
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
	procesar_eventos()
	yield marco
	if marco:
		marco.salir()
		procesar_eventos()


def _mensajes(monkeypatch: pytest.MonkeyPatch) -> list[str]:
	from app.ui.accesibilidad import dialogos

	vistos: list[str] = []
	monkeypatch.setattr(dialogos, "mostrar_mensaje", lambda _p, texto, *_a, **_k: vistos.append(texto))
	return vistos


def test_avisa_una_sola_vez_si_esta_en_onedrive(ventana, monkeypatch):
	from app.core import paths

	carpeta = Path(r"C:\Users\ana\OneDrive\Documents\CtrlIA")
	monkeypatch.setattr(paths, "ruta_base", lambda: carpeta)
	vistos = _mensajes(monkeypatch)
	ventana.avisar_si_esta_en_la_nube()
	ventana.avisar_si_esta_en_la_nube()
	assert len(vistos) == 1
	assert "OneDrive" in vistos[0] and str(carpeta) in vistos[0] and "C:\\CtrlIA" in vistos[0]
	assert ventana.opcion("general.aviso_nube_ruta") == str(carpeta)


def test_fuera_de_la_nube_no_avisa(ventana, monkeypatch):
	from app.core import paths

	monkeypatch.setattr(paths, "ruta_base", lambda: Path(r"C:\CtrlIA"))
	vistos = _mensajes(monkeypatch)
	ventana.avisar_si_esta_en_la_nube()
	assert vistos == []


def test_una_accion_cortada_por_el_cierre_no_intenta_mostrar_un_error(ventana, monkeypatch):
	import app.ui.ventana_principal as modulo

	errores: list[str] = []
	monkeypatch.setattr(modulo, "mostrar_error", lambda _p, texto, *_a: errores.append(texto))

	def accion_cortada() -> None:
		ventana._saliendo = True  # noqa: SLF001 - lo que hace _al_cerrar
		raise RuntimeError("wrapped C/C++ object of type DialogoAgentes has been deleted")

	ventana.accion_cortada = accion_cortada
	ventana._ejecutar_accion("accion_cortada")  # noqa: SLF001
	assert errores == []
	ventana._saliendo = False  # noqa: SLF001 - para que la fixture cierre la ventana de verdad


def test_una_accion_que_falla_de_verdad_sigue_explicandose(ventana, monkeypatch):
	import app.ui.ventana_principal as modulo

	errores: list[str] = []
	monkeypatch.setattr(modulo, "mostrar_error", lambda _p, texto, *_a: errores.append(texto))

	def accion_rota() -> None:
		raise ValueError("algo")

	ventana.accion_rota = accion_rota
	ventana._ejecutar_accion("accion_rota")  # noqa: SLF001
	assert len(errores) == 1 and "algo" in errores[0]


# ── Apagado de Windows ───────────────────────────────────────────────────────


def test_a_la_pregunta_de_windows_no_se_veta_ni_se_pregunta(app_wx):
	from app.ui import apagado_windows

	evento = wx.CloseEvent(wx.wxEVT_QUERY_END_SESSION)
	evento.SetCanVeto(True)
	apagado_windows.al_preguntar_fin(evento)
	assert not evento.GetVeto()
	assert not evento.GetSkipped()  # lo de wx por defecto cerraría con las preguntas de salida


def test_al_terminar_la_sesion_se_cierra_sin_preguntas_y_se_cierra_el_registro(ventana, monkeypatch):
	from app.ui import apagado_windows
	from app.ui.accesibilidad import dialogos
	from tests.ayudas_wx import procesar_eventos

	ventana.config.establecer("general.confirmar_salida", True)
	preguntas: list[str] = []
	monkeypatch.setattr(dialogos, "confirmar", lambda _p, texto, *_a, **_k: preguntas.append(texto) or wx.ID_NO)
	terminado: list[bool] = []
	evento = wx.CloseEvent(wx.wxEVT_END_SESSION)
	evento.SetCanVeto(False)
	apagado_windows.al_terminar_sesion(evento, ventana, lambda: terminado.append(True))
	procesar_eventos()
	assert preguntas == []
	assert terminado == [True]
	assert ventana._saliendo  # noqa: SLF001
	assert evento.GetSkipped()  # wx termina el proceso por su cuenta


def test_un_fallo_al_cerrar_no_impide_terminar(app_wx):
	from app.ui import apagado_windows

	class Rota:
		def __bool__(self) -> bool:
			return True

		def Close(self, _forzar):  # noqa: N802 - API de wx
			raise RuntimeError("rota")

	terminado: list[bool] = []
	evento = wx.CloseEvent(wx.wxEVT_END_SESSION)
	apagado_windows.al_terminar_sesion(evento, Rota(), lambda: terminado.append(True))
	assert terminado == [True]


def test_el_script_de_actualizacion_reintenta_mas_los_archivos_bloqueados():
	from app.services import actualizador

	assert 'set "ROBO=/R:5 /W:2 ' in actualizador._PLANTILLA_BAT  # noqa: SLF001


# ── Claude Code con muchas reglas concedidas: WinError 206 ───────────────────


def _reglas_largas(cuantas: int) -> list[str]:
	return [f"PowerShell(Set-Location \"C:\\Users\\ana\\mis programas\\proyecto\"; python -m unittest discover -s pruebas "
		f"-p \"test_{n}.py\" 2>&1 | Select-String -Pattern \"ERROR|FAIL|Ran|OK\" | ForEach-Object Line {'x' * 200})"
		for n in range(cuantas)]


def _conversacion_claude(tmp_path, **ajustes):
	from app.services.agentes.base import AjustesSesion
	from app.services.agentes.claude import ProveedorClaude

	proveedor = ProveedorClaude(orden_base=["claude"])
	return proveedor.crear_conversacion(AjustesSesion(carpeta=tmp_path, **ajustes), lambda _e: None)


def test_una_orden_corta_no_cambia(tmp_path, data_temporal):
	conversacion = _conversacion_claude(tmp_path, reglas_permitidas=["Bash(ls)"])
	orden = conversacion.construir_orden()
	assert orden[orden.index("--allowedTools") + 1] == "Bash(ls)"
	assert "--append-system-prompt-file" not in orden


def test_muchas_reglas_largas_van_a_un_archivo_y_la_orden_cabe(tmp_path, data_temporal):
	import json

	from app.services.agentes.claude import LIMITE_ORDEN, largo_orden

	reglas = _reglas_largas(150)
	conversacion = _conversacion_claude(tmp_path, reglas_permitidas=reglas,
		extra={"instrucciones": "Contesta siempre en español. " * 400, "estilo": "Explanatory"})
	completa = conversacion._orden_completa()  # noqa: SLF001
	assert largo_orden(completa) > 32767  # sin el arreglo, Windows no la lanza (WinError 206)
	orden = conversacion.construir_orden()
	assert largo_orden(orden) <= LIMITE_ORDEN
	assert "--allowedTools" not in orden and not any(e.startswith("--append-system-prompt=") for e in orden)
	ajustes = json.loads(Path(orden[orden.index("--settings") + 1]).read_text(encoding="utf-8"))
	assert ajustes["outputStyle"] == "Explanatory"  # lo que ya iba en --settings se conserva
	assert all(r in ajustes["permissions"]["allow"] for r in reglas)
	sistema = Path(orden[orden.index("--append-system-prompt-file") + 1]).read_text(encoding="utf-8")
	assert "Contesta siempre en español." in sistema
	# Lo demás sigue igual: la sesión y las opciones de después de las reglas.
	assert "--session-id" in orden and "--input-format" in orden
	assert Path(orden[orden.index("--settings") + 1]).name.startswith("ctrlia-claude-orden-")


def test_los_archivos_de_la_misma_sesion_no_se_acumulan(tmp_path, data_temporal):
	from app.core.paths import ruta_temporales

	conversacion = _conversacion_claude(tmp_path, reglas_permitidas=_reglas_largas(150))
	conversacion.construir_orden()
	conversacion.construir_orden()
	assert len(list(ruta_temporales().glob("ctrlia-claude-orden-*"))) == 1


def test_acortar_junta_las_reglas_permitidas_y_prohibidas():
	from app.services.agentes.claude import acortar_orden

	orden = ["claude", "-p", "--allowedTools", "Bash(a)", "Bash(b)", "--add-dir", "C:\\x", "--allowedTools", "Bash(a)",
		"Read(//c/s/**)", "--disallowedTools", "Bash(rm)", "--settings", '{"outputStyle": "x"}', "--model", "opus"]
	import tempfile

	with tempfile.TemporaryDirectory() as carpeta:
		resultado = acortar_orden(orden, Path(carpeta), "clave")
		import json

		ajustes = json.loads(Path(resultado[resultado.index("--settings") + 1]).read_text(encoding="utf-8"))
	assert ajustes == {"outputStyle": "x", "permissions": {"allow": ["Bash(a)", "Bash(b)", "Read(//c/s/**)"],
		"deny": ["Bash(rm)"]}}
	assert resultado[:6] == ["claude", "-p", "--add-dir", "C:\\x", "--model", "opus"]


def test_la_limpieza_al_arrancar_borra_esos_archivos():
	from app.services import limpieza

	assert "ctrlia-claude-orden-" in limpieza.PREFIJOS
