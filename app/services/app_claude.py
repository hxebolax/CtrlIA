"""Empezar o retomar sesiones en la app de escritorio de Claude (sin wx).

Lo usa «Nueva sesión en la app de Claude» (Archivo, Ctrl+Alt+D). Todo lo que
sigue está comprobado contra la app de Claude 19.39161 para Windows (su
``claudeURLHandler`` y probándolo con la app abierta):

- ``claude://code/new?folder=<carpeta>&q=<texto>`` abre en la ventana PRINCIPAL una
  sesión nueva de Claude Code con la carpeta ya elegida y el texto escrito en el
  cuadro de mensaje, sin enviarlo. La app la comprueba contra sus copias aisladas
  (worktrees) y puede pedir confiar en la carpeta. No admite modelo, esfuerzo ni
  modo de permisos: se eligen en la app.
- ``claude://code/new?window=new`` abre una ventana NUEVA con una sesión en blanco.
  Solo funciona sin ningún otro dato: con la carpeta, el enlace va a la ventana
  principal. Por eso una ventana nueva no puede llegar con la carpeta puesta.
- ``claude://resume?session=<uuid>`` importa una conversación de Claude Code (de la
  terminal o de Ctrl+IA) y la abre; si ya estaba importada, solo la abre. Al
  importarla se trae su modelo y su modo de permisos (los lee del final de la
  conversación); el esfuerzo no.
- Las sesiones propias de la app se abren con su enlace de siempre
  (``historial.claude.url_abrir_en_claude``).

Para que una sesión empiece con un modelo, un esfuerzo y unos permisos elegidos,
Ctrl+IA la empieza él mismo con ellos, envía el primer mensaje y, cuando Claude
contesta, se la pasa a la app con ``claude://resume`` (``vp_sesiones``).
"""

from __future__ import annotations

import ctypes
import logging
import ntpath
import os
import time
from collections.abc import Callable, Iterable, Mapping
from ctypes import wintypes
from pathlib import Path
from typing import Any
from urllib.parse import quote

log = logging.getLogger(__name__)

#: Abre una ventana nueva de la app con una sesión en blanco (solo así: sin más datos).
URL_VENTANA_NUEVA = "claude://code/new?window=new"
#: La app recorta el texto inicial a este tamaño; más largo, mejor como primer mensaje enviado.
MAX_TEXTO_INICIAL = 4000
#: Cuánto se espera a que aparezca o se active la ventana de la app tras abrir un enlace.
ESPERA_VENTANA = 12.0


def app_instalada() -> bool:
	"""Si Windows sabe abrir los enlaces ``claude://`` (la app de escritorio de Claude está instalada)."""
	try:
		import winreg  # noqa: PLC0415 - solo Windows

		with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "claude"):
			return True
	except OSError:
		return False


def url_nueva_sesion(carpeta: str | Path, texto: str = "") -> str:
	"""Enlace que abre en la ventana principal una sesión nueva con ``carpeta`` y ``texto`` escrito (sin enviar)."""
	partes = ["folder=" + quote(str(carpeta), safe="")]
	texto = (texto or "").strip()[:MAX_TEXTO_INICIAL]
	if texto:
		partes.append("q=" + quote(texto, safe=""))
	return "claude://code/new?" + "&".join(partes)


def abrir_enlace(url: str) -> None:
	"""Pide a Windows que abra un enlace ``claude://`` (lo atiende la app de Claude)."""
	if not url.startswith("claude://"):
		raise ValueError(url)
	os.startfile(url)  # noqa: S606 - enlace propio de la app de Claude, sin datos de la persona en la orden


def normalizar_carpeta(ruta: str) -> str:
	"""Ruta comparable sin distinguir mayúsculas, barras ni la barra final."""
	if not ruta:
		return ""
	return ntpath.normcase(ntpath.normpath(ruta.strip().strip('"'))).rstrip("\\")


def conversaciones_de_carpeta(filas: Iterable[Any], carpeta: str) -> list[Any]:
	"""Las conversaciones de Claude de este equipo en ``carpeta``, la más reciente primero.

	Valen las de la app, las de la terminal y las de Ctrl+IA; no las de otros equipos,
	las importadas ni las que Claude Code ya borró (no se pueden abrir en la app).
	"""
	objetivo = normalizar_carpeta(carpeta)
	if not objetivo:
		return []
	elegidas = [f for f in filas
		if getattr(f, "proveedor", "") == "claude" and not getattr(f, "remota", False) and not getattr(f, "importada", False)
		and not getattr(f, "conservada", False) and not getattr(f, "sin_conversacion", False)
		and normalizar_carpeta(getattr(f, "carpeta", "")) == objetivo]
	return sorted(elegidas, key=lambda f: float(getattr(f, "actividad", 0) or 0), reverse=True)


def carpetas_conocidas(filas: Iterable[Any], maximo: int = 30) -> list[str]:
	"""Carpetas de este equipo en las que hay conversaciones de Claude, de la más reciente a la más antigua."""
	vistas: dict[str, str] = {}
	for fila in sorted(filas, key=lambda f: float(getattr(f, "actividad", 0) or 0), reverse=True):
		if getattr(fila, "proveedor", "") != "claude" or getattr(fila, "remota", False) or getattr(fila, "importada", False):
			continue
		carpeta = str(getattr(fila, "carpeta", "") or "")
		clave = normalizar_carpeta(carpeta)
		if clave and clave not in vistas:
			vistas[clave] = carpeta
			if len(vistas) >= maximo:
				break
	return list(vistas.values())


# ── Ventanas de la app ────────────────────────────────────────────────────────

_PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
_GW_OWNER = 4


def _es_app_claude(ruta: str) -> bool:
	"""Si el ejecutable es el de la app de escritorio (MSIX o instalador), no el ``claude.exe`` de Claude Code."""
	ruta = ruta.lower()
	return ntpath.basename(ruta) == "claude.exe" and ("\\windowsapps\\claude_" in ruta or "\\anthropicclaude\\" in ruta)


def _ruta_proceso(pid: int) -> str:
	kernel32 = ctypes.windll.kernel32
	manejador = kernel32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
	if not manejador:
		return ""
	try:
		tamano = wintypes.DWORD(1024)
		bufer = ctypes.create_unicode_buffer(tamano.value)
		if kernel32.QueryFullProcessImageNameW(manejador, 0, bufer, ctypes.byref(tamano)):
			return bufer.value
		return ""
	finally:
		kernel32.CloseHandle(manejador)


def ventanas() -> dict[int, str]:
	"""Ventanas principales visibles de la app de Claude: identificador (HWND) → título."""
	user32 = ctypes.windll.user32
	rutas: dict[int, bool] = {}
	encontradas: dict[int, str] = {}

	@ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
	def visitar(hwnd: int, _parametro: int) -> bool:
		if not user32.IsWindowVisible(hwnd) or user32.GetWindow(hwnd, _GW_OWNER):
			return True
		pid = wintypes.DWORD()
		user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
		if pid.value not in rutas:
			rutas[pid.value] = _es_app_claude(_ruta_proceso(pid.value))
		if not rutas[pid.value]:
			return True
		bufer = ctypes.create_unicode_buffer(512)
		user32.GetWindowTextW(hwnd, bufer, 512)
		if bufer.value:
			encontradas[int(hwnd)] = bufer.value
		return True

	try:
		user32.EnumWindows(visitar, 0)
	except OSError:
		log.debug("No se pudieron recorrer las ventanas", exc_info=True)
	return encontradas


def elegir_ventana(antes: Mapping[int, str], ahora: Mapping[int, str], primer_plano: int, nueva: bool) -> int:
	"""La ventana de la app en la que ha caído el enlace, o 0 si aún no se sabe.

	- Ventana nueva: la que no estaba antes.
	- Ventana principal: la que la app ha traído al primer plano; si no, la que ha cambiado
	  de título; si no, la única que hay.
	"""
	if nueva:
		return next((h for h in ahora if h not in antes), 0)
	if primer_plano in ahora:
		return primer_plano
	cambiadas = [h for h, titulo in ahora.items() if h in antes and antes[h] != titulo]
	if len(cambiadas) == 1:
		return cambiadas[0]
	return next(iter(ahora)) if len(ahora) == 1 else 0


def esperar_ventana(antes: Mapping[int, str], nueva: bool, espera: float = ESPERA_VENTANA,
		cancelado: Callable[[], bool] | None = None) -> int:
	"""Espera a que la app muestre la ventana del enlace recién abierto (bloquea: llamar desde un hilo)."""
	user32 = ctypes.windll.user32
	limite = time.monotonic() + espera
	elegida = 0
	while time.monotonic() < limite and not (cancelado is not None and cancelado()):
		time.sleep(0.4)
		elegida = elegir_ventana(antes, ventanas(), int(user32.GetForegroundWindow() or 0), nueva)
		if elegida and (nueva or elegida == int(user32.GetForegroundWindow() or 0)):
			return elegida
	return elegida


def preparar_ventana(antes: Mapping[int, str], nueva: bool, escritorio: int, ir: bool) -> str:
	"""Tras abrir un enlace, lleva la ventana de la app al ``escritorio`` elegido (0: no la mueve).

	Bloquea varios segundos: llamar desde un hilo propio. Devuelve un texto para la persona
	(vacío si todo fue bien o no había nada que hacer).
	"""
	if escritorio <= 0:
		return ""
	from app.services import escritorios_virtuales  # noqa: PLC0415 - pyvda es opcional y lento de importar

	hwnd = esperar_ventana(antes, nueva)
	if not hwnd:
		return _("No se ha encontrado la ventana de Claude: se queda en el escritorio en el que la abrió la app.")
	try:
		escritorios_virtuales.mover_ventana(hwnd, escritorio, ir=ir)
	except escritorios_virtuales.ErrorEscritorios as error:
		return str(error)
	return ""
