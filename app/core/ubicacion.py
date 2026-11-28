"""¿Está Ctrl+IA en una carpeta que sincroniza la nube (OneDrive, Dropbox…)?

Ctrl+IA es portable y guarda todo en ``data`` junto al ejecutable. En una carpeta
de OneDrive o parecida el programa de sincronización bloquea los archivos
mientras los sube, los marca de solo lectura o los deja «solo en la nube», y
alarga las rutas. Con eso, una actualización puede quedarse a medias (la copia
de la versión nueva falla y la vuelta atrás tampoco puede restaurar) y la base de
datos o la configuración pueden dar errores de acceso. Este módulo solo lo
detecta; la ventana principal avisa a la persona una vez por carpeta.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import PureWindowsPath

# Variables que el propio OneDrive pone con su carpeta (personal y de empresa).
VARIABLES_ONEDRIVE = ("OneDrive", "OneDriveConsumer", "OneDriveCommercial")

# Nombres de carpeta de los servicios de sincronización más comunes. «OneDrive»
# cubre también «OneDrive - Empresa».
_PREFIJOS = (("onedrive", "OneDrive"),)
_NOMBRES = {
	"dropbox": "Dropbox",
	"google drive": "Google Drive",
	"mi unidad": "Google Drive",
	"my drive": "Google Drive",
	"iclouddrive": "iCloud Drive",
	"icloud drive": "iCloud Drive",
	"synologydrive": "Synology Drive",
	"synology drive": "Synology Drive",
	"megasync": "MEGA",
}


def _partes(ruta: str) -> tuple[str, ...]:
	return tuple(p.casefold() for p in PureWindowsPath(ruta).parts)


def _dentro_de(ruta: str, carpeta: str) -> bool:
	hija, madre = _partes(ruta), _partes(carpeta)
	return bool(madre) and len(hija) >= len(madre) and hija[: len(madre)] == madre


def servicio_de_nube(ruta: str | os.PathLike[str], entorno: Mapping[str, str] | None = None) -> str | None:
	"""Nombre del servicio que sincroniza ``ruta`` («OneDrive», «Dropbox»…) o ``None``.

	Primero mira las carpetas que dice OneDrive en sus variables de entorno (así
	sirve aunque la carpeta tenga otro nombre); después, el nombre de cada
	carpeta de la ruta.
	"""
	texto = os.fspath(ruta)
	variables = os.environ if entorno is None else entorno
	for nombre in VARIABLES_ONEDRIVE:
		carpeta = str(variables.get(nombre, "") or "").strip()
		if carpeta and _dentro_de(texto, carpeta):
			return "OneDrive"
	# La unidad («C:\\») no cuenta.
	for parte in _partes(texto)[1:]:
		for prefijo, servicio in _PREFIJOS:
			if parte.startswith(prefijo):
				return servicio
		if parte in _NOMBRES:
			return _NOMBRES[parte]
	return None
