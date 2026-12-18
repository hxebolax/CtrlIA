"""Escritorios virtuales de Windows (sin wx): listarlos y mover a uno la ventana de otro programa.

Lo usa «Nueva sesión en la app de Claude» para dejar la ventana de Claude en el
escritorio que elijas. Windows no tiene una interfaz pública para mover ventanas
de otro programa (``IVirtualDesktopManager.MoveWindowToDesktop`` solo vale para
las propias), así que se usa ``pyvda``: Python puro sobre ``comtypes`` que habla
con las interfaces COM internas del Explorador y sigue sus cambios de GUID en cada
versión de Windows 10 y 11.

Todo es opcional: sin ``pyvda``, con un solo escritorio o si el Explorador no
responde, :func:`listar` devuelve una lista vacía y el diálogo no ofrece nada.

Hilos: los gestores COM de ``pyvda`` son locales a cada hilo y se guardan en él.
:func:`mover_ventana` se llama en un hilo propio y de corta vida (lo hace
``app_claude.preparar_ventana``): inicializa COM en ese hilo y los objetos se van
con él. No se libera COM a mano porque ``pyvda`` aún guarda referencias.
"""

from __future__ import annotations

import logging
import warnings
from dataclasses import dataclass

log = logging.getLogger(__name__)


class ErrorEscritorios(Exception):
	"""No se ha podido usar un escritorio virtual; el texto se puede enseñar a la persona."""


@dataclass(frozen=True, slots=True)
class Escritorio:
	"""Un escritorio virtual, numerado desde 1 como en la Vista de tareas."""

	numero: int
	nombre: str = ""
	actual: bool = False

	def describir(self) -> str:
		"""«Escritorio 2: Trabajo (el actual)»."""
		texto = _("Escritorio {n}").format(n=self.numero)
		if self.nombre:
			texto = _("{escritorio}: {nombre}").format(escritorio=texto, nombre=self.nombre)
		if self.actual:
			texto = _("{escritorio} (el actual)").format(escritorio=texto)
		return texto


def _pyvda():
	"""Importa ``pyvda`` callando el aviso de ``comtypes`` sobre Python 3.15 (no afecta a lo que se usa)."""
	with warnings.catch_warnings():
		warnings.simplefilter("ignore", FutureWarning)
		import pyvda  # noqa: PLC0415 - opcional y lento de importar

	return pyvda


def listar() -> list[Escritorio]:
	"""Los escritorios en el orden de la Vista de tareas; vacío si no se pueden leer."""
	try:
		pyvda = _pyvda()
		actual = pyvda.VirtualDesktop.current().number
		return [Escritorio(d.number, " ".join(str(d.name or "").split())[:80], d.number == actual)
			for d in pyvda.get_virtual_desktops()]
	except Exception:  # noqa: BLE001 - sin pyvda, versión de Windows desconocida, Explorador reiniciándose...
		log.info("No se pueden leer los escritorios virtuales", exc_info=True)
		return []


def mover_ventana(hwnd: int, numero: int, ir: bool = False) -> None:
	"""Lleva la ventana ``hwnd`` al escritorio ``numero`` y, con ``ir``, cambia a ese escritorio.

	Lanza :class:`ErrorEscritorios` con un texto para la persona si no se puede.
	"""
	import comtypes  # noqa: PLC0415 - solo cuando se usa

	comtypes.CoInitialize()
	try:
		pyvda = _pyvda()
		escritorios = pyvda.get_virtual_desktops()
		if not 1 <= numero <= len(escritorios):
			raise ErrorEscritorios(_("Ya no existe el escritorio {n}; ahora hay {total}.").format(n=numero, total=len(escritorios)))
		destino = pyvda.VirtualDesktop(numero)
		origen = pyvda.VirtualDesktop.current().number
		try:
			pyvda.AppView(hwnd=hwnd).move(destino)
		except Exception as error:  # noqa: BLE001 - ventana cerrada, elevada o especial
			log.warning("No se pudo mover la ventana %s al escritorio %s", hwnd, numero, exc_info=True)
			raise ErrorEscritorios(_("Windows no ha dejado mover la ventana al escritorio {n}.").format(n=numero)) from error
		if not ir and pyvda.VirtualDesktop.current().number != origen:
			# Windows sigue a la ventana activa: si la app la puso delante, al moverla te lleva con ella.
			try:
				pyvda.VirtualDesktop(origen).go()
			except Exception:  # noqa: BLE001 - quedarse en el otro escritorio no rompe nada
				log.warning("No se pudo volver al escritorio %s", origen, exc_info=True)
		if ir:
			try:
				destino.go()
			except Exception as error:  # noqa: BLE001 - el Explorador puede negarse un momento
				log.warning("No se pudo cambiar al escritorio %s", numero, exc_info=True)
				raise ErrorEscritorios(_("La ventana está en el escritorio {n}, pero no se ha podido cambiar a él.").format(
					n=numero)) from error
	except ErrorEscritorios:
		raise
	except Exception as error:  # noqa: BLE001 - pyvda no disponible en esta versión de Windows
		log.warning("No se pueden usar los escritorios virtuales", exc_info=True)
		raise ErrorEscritorios(_("No se pueden usar los escritorios virtuales en esta versión de Windows.")) from error
