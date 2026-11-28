"""Cierre ordenado cuando Windows se apaga, se reinicia o cierra la sesión.

Sin esto, wx responde a la pregunta de Windows («¿puedo apagar?») cerrando la
ventana principal *con* las preguntas de salida («¿Quieres salir?»): Windows
se queda esperando, muestra «Ctrl+IA impide apagar» y al final mata el
programa. Los agentes no se detienen bien, la configuración puede quedarse sin
guardar y la siguiente sesión dice que la anterior «no terminó limpiamente».

Ahora:

- A la pregunta (``EVT_QUERY_END_SESSION``) se contesta que sí, sin preguntar
  nada a la persona: ha sido ella (o Windows Update) quien ha pedido apagar.
- Al aviso de que la sesión termina (``EVT_END_SESSION``) se cierra la ventana
  principal sin preguntas, que detiene los agentes, guarda la configuración y
  cierra la base de datos, y se cierra el registro marcando la sesión como
  terminada bien. Después wx termina el proceso por su cuenta.
"""

from __future__ import annotations

import logging
from collections.abc import Callable

import wx

log = logging.getLogger(__name__)


def instalar(aplicacion: wx.App, ventana: wx.TopLevelWindow, al_terminar: Callable[[], None] | None = None) -> None:
	"""Atiende el apagado de Windows en ``aplicacion``.

	``al_terminar`` se llama después de cerrar la ventana: es el cierre que
	``main.py`` hace tras el bucle de eventos, que en un apagado no llega a
	ejecutarse porque wx termina el proceso al volver de este evento.
	"""
	aplicacion.Bind(wx.EVT_QUERY_END_SESSION, al_preguntar_fin)
	aplicacion.Bind(wx.EVT_END_SESSION, lambda evento: al_terminar_sesion(evento, ventana, al_terminar))


def al_preguntar_fin(evento: wx.CloseEvent) -> None:
	"""Windows pregunta si puede terminar: sí, y sin abrir ningún diálogo."""
	log.info("Windows va a %s: Ctrl+IA no lo impide y se cerrará sin preguntar.",
		"cerrar la sesión" if evento.GetLoggingOff() else "apagarse o reiniciarse")
	# Sin Skip a propósito: lo de wx por defecto cerraría la ventana con las preguntas de salida.


def al_terminar_sesion(evento: wx.CloseEvent, ventana: wx.TopLevelWindow | None,
		al_terminar: Callable[[], None] | None = None) -> None:
	"""La sesión de Windows termina: se cierra todo en orden antes de que mate el proceso."""
	log.info("Windows termina la sesión: Ctrl+IA se cierra en orden.")
	try:
		if ventana:
			# Close(True): el cierre no se puede vetar, así que _al_cerrar no pregunta nada.
			ventana.Close(True)
	except Exception:  # noqa: BLE001 - Windows va a terminar el proceso: se cierra lo que se pueda
		log.exception("No se pudo cerrar la ventana principal al apagar Windows")
	if al_terminar is not None:
		try:
			al_terminar()
		except Exception:  # noqa: BLE001
			log.exception("No se pudo terminar el cierre al apagar Windows")
	evento.Skip()
