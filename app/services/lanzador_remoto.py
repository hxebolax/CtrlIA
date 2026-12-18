"""Lanzador de proyectos para el móvil (sin wx): ``claude remote-control --spawn`` por carpeta.

Herramientas, «Lanzador de proyectos para el móvil». Con cada carpeta en marcha,
la app de Claude del móvil y claude.ai/code pueden EMPEZAR sesiones nuevas de
Claude Code en ella, que trabajan en este equipo (comprobado con Claude Code
2.1.308: ``claude remote-control --spawn same-dir --permission-mode <modo> --name
<nombre> --no-create-session-in-dir``). Cada carpeta es un proceso de Claude Code
que sigue mientras Ctrl+IA esté abierto (el Job Object lo cierra al salir).

La primera vez Claude Code pregunta «Enable Remote Control? (y/n)» y lo apunta en
su configuración (``remoteDialogSeen`` de ``~/.claude.json``). Ctrl+IA nunca lo
contesta solo: el diálogo te lo pregunta y solo con tu «sí» escribe «y».
"""

from __future__ import annotations

import json
import logging
import threading
from collections.abc import Callable
from pathlib import Path

from app.services.agentes import procesos

log = logging.getLogger(__name__)

#: Modos de permisos de las sesiones que se empiezan desde el móvil (los de ``--permission-mode``).
MODOS = ("default", "acceptEdits", "plan", "auto")
#: Cuántas sesiones a la vez puede empezar el móvil en cada carpeta.
CAPACIDAD = 8


def consentimiento_dado(ruta: Path | None = None) -> bool:
	"""Si ya contestaste «y» a «Enable Remote Control?» de Claude Code en este equipo."""
	ruta = ruta or Path.home() / ".claude.json"
	try:
		datos = json.loads(ruta.read_text(encoding="utf-8"))
	except (OSError, ValueError):
		return False
	return isinstance(datos, dict) and datos.get("remoteDialogSeen") is True


def clave_carpeta(carpeta: str) -> str:
	return str(Path(carpeta)).lower().rstrip("\\/")


def orden_lanzador(base: list[str], carpeta: str, modo: str) -> list[str]:
	"""La orden de ``claude remote-control`` para ``carpeta``."""
	nombre = "Ctrl+IA " + (Path(carpeta).name or carpeta)
	return [*base, "remote-control", "--spawn", "same-dir", "--permission-mode", modo if modo in MODOS else "default",
		"--name", nombre[:80], "--capacity", str(CAPACIDAD), "--no-create-session-in-dir"]


class LanzadorRemoto:
	"""Los ``claude remote-control`` en marcha, uno por carpeta."""

	def __init__(self, orden_base: Callable[[], list[str] | None], entorno: Callable[[], dict[str, str]],
			al_terminar: Callable[[str, int | None, str], None] | None = None) -> None:
		self._orden_base = orden_base
		self._entorno = entorno
		self._al_terminar = al_terminar
		self._procesos: dict[str, tuple[str, procesos.ProcesoLineas]] = {}
		self._ultimas: dict[str, str] = {}
		self._candado = threading.Lock()

	def en_marcha(self, carpeta: str) -> bool:
		with self._candado:
			dato = self._procesos.get(clave_carpeta(carpeta))
		return dato is not None and dato[1].vivo

	def carpetas_en_marcha(self) -> list[str]:
		with self._candado:
			return [c for c, p in self._procesos.values() if p.vivo]

	def arrancar(self, carpeta: str, modo: str = "default", aceptar: bool = False) -> None:
		"""Pone en marcha ``carpeta``. ``aceptar``: la persona dijo «sí» a activar el control remoto.

		Lanza ``RuntimeError`` con un texto para la persona si no se puede.
		"""
		if not Path(carpeta).is_dir():
			raise RuntimeError(_("La carpeta {c} ya no existe.").format(c=carpeta))
		if self.en_marcha(carpeta):
			return
		base = self._orden_base()
		if not base:
			raise RuntimeError(_("Claude Code no está instalado."))
		clave = clave_carpeta(carpeta)

		def linea(texto: str) -> None:
			if texto.strip():
				self._ultimas[clave] = texto.strip()[:300]

		def fin(codigo: int | None) -> None:
			with self._candado:
				actual = self._procesos.get(clave)
				if actual is not None and actual[1] is proceso:
					self._procesos.pop(clave, None)
			if self._al_terminar is not None and not proceso.detenido_por_ctrlia:
				self._al_terminar(carpeta, codigo, self._ultimas.get(clave, ""))

		proceso = procesos.ProcesoLineas(orden_lanzador(base, carpeta, modo), linea, fin, carpeta=Path(carpeta),
			entorno=self._entorno(), nombre="claude-lanzador")
		try:
			proceso.iniciar()
		except OSError as error:
			raise RuntimeError(_("No se ha podido arrancar Claude Code: {e}").format(e=error)) from error
		if aceptar:
			proceso.escribir("y\n")
		with self._candado:
			self._procesos[clave] = (carpeta, proceso)
		log.info("Lanzador de proyectos en marcha en %s", carpeta)

	def parar(self, carpeta: str) -> None:
		with self._candado:
			dato = self._procesos.pop(clave_carpeta(carpeta), None)
		if dato is not None:
			threading.Thread(target=dato[1].terminar, name="claude-lanzador-parar", daemon=True).start()

	def parar_todos(self) -> None:
		with self._candado:
			datos = list(self._procesos.values())
			self._procesos.clear()
		for _carpeta, proceso in datos:
			proceso.terminar(espera=1)
