"""Herramientas, «Lanzador de proyectos para el móvil».

Las carpetas en las que la app de Claude del móvil y claude.ai/code pueden empezar
sesiones de Claude Code que trabajan en este equipo (``services/lanzador_remoto``).
Lo que se hace aquí vale al momento: añadir una carpeta la pone en marcha,
quitarla la para y «Arrancar o parar» cambia la elegida.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import wx

from app.services import lanzador_remoto
from app.ui import avisos
from app.ui.accesibilidad.dialogos import confirmar, crear_botonera, enfocar, mostrar_error, preparar_dialogo
from app.ui.accesibilidad.nombres import crear_campo, habilitar
from app.ui.comun import _

log = logging.getLogger(__name__)

#: Modos de permisos que se ofrecen: (id de ``--permission-mode``, etiqueta marcada con ``N_``).
MODOS = (
	("default", N_("Preguntar antes de cada acción (en el móvil)")),
	("acceptEdits", N_("Aceptar las ediciones de archivos")),
	("plan", N_("Solo planificar")),
	("auto", N_("Modo automático (Claude decide qué es seguro)")),
)


class DialogoLanzador(wx.Dialog):
	def __init__(self, padre: wx.Window | None, lanzador: lanzador_remoto.LanzadorRemoto, config: Any) -> None:
		super().__init__(padre, title=_("Lanzador de proyectos para el móvil"), style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
		self.lanzador = lanzador
		self.config = config
		self._carpetas = [str(c) for c in config.obtener("lanzador.carpetas", []) or [] if isinstance(c, str)]
		raiz = wx.BoxSizer(wx.VERTICAL)
		explicacion = wx.StaticText(self, label=_(
			"Con una carpeta en marcha, desde la app de Claude del móvil o desde claude.ai/code puedes empezar sesiones de "
			"Claude Code que trabajan en ella, en este equipo. Siguen en marcha mientras Ctrl+IA esté abierto."))
		explicacion.Wrap(self.FromDIP(480))
		raiz.Add(explicacion, 0, wx.ALL, 6)
		_e, self.lista = crear_campo(self, _("&Carpetas:"), wx.ListBox, sizer=raiz, vacia=_("No hay ninguna carpeta"),
			ayuda=_("Las carpetas del lanzador y si están en marcha. Insert añade una y Suprimir quita la elegida."))
		self.lista.SetMinSize(self.FromDIP(wx.Size(480, 140)))
		fila = wx.BoxSizer(wx.HORIZONTAL)
		self.anadir = wx.Button(self, label=_("&Añadir una carpeta..."))
		self.anadir.SetHelpText(_("Elige una carpeta y la pone en marcha."))
		self.quitar = wx.Button(self, label=_("&Quitar la carpeta"))
		self.quitar.SetHelpText(_("Para la carpeta elegida y la quita del lanzador."))
		self.alternar = wx.Button(self, label=_("Arrancar o pa&rar"))
		self.alternar.SetHelpText(_("Pone en marcha la carpeta elegida o, si ya lo estaba, la para."))
		for boton in (self.anadir, self.quitar, self.alternar):
			fila.Add(boton, 0, wx.RIGHT, 6)
		raiz.Add(fila, 0, wx.ALL, 6)
		modo = str(config.obtener("lanzador.modo", "default") or "default")
		_e, self.modo = crear_campo(self, _("Modo de &permisos de las sesiones del móvil:"), wx.Choice,
			choices=[_(n) for _m, n in MODOS], sizer=raiz, ayuda=_("Qué pueden hacer sin preguntar las sesiones que empiezas "
				"desde el móvil. Las preguntas de permiso te llegan allí. Vale para las carpetas que arranques desde ahora."))
		self.modo.SetSelection(next((i for i, (m, _n) in enumerate(MODOS) if m == modo), 0))
		self.al_abrir = wx.CheckBox(self, label=_("Ponerlas en marcha al a&brir Ctrl+IA"))
		self.al_abrir.SetHelpText(_("Al abrir Ctrl+IA, arranca solas todas las carpetas del lanzador."))
		self.al_abrir.SetValue(bool(config.obtener("lanzador.al_abrir", False)))
		raiz.Add(self.al_abrir, 0, wx.ALL, 6)
		raiz.Add(crear_botonera(self, wx.CLOSE), 0, wx.EXPAND | wx.ALL, 6)
		self.SetSizerAndFit(raiz)
		self.anadir.Bind(wx.EVT_BUTTON, lambda _e: self._anadir())
		self.quitar.Bind(wx.EVT_BUTTON, lambda _e: self._quitar())
		self.alternar.Bind(wx.EVT_BUTTON, lambda _e: self._alternar())
		self.lista.Bind(wx.EVT_KEY_DOWN, self._al_tecla)
		self.modo.Bind(wx.EVT_CHOICE, lambda _e: self._guardar())
		self.al_abrir.Bind(wx.EVT_CHECKBOX, lambda _e: self._guardar())
		self.Bind(wx.EVT_BUTTON, lambda _e: self.EndModal(wx.ID_CLOSE), id=wx.ID_CLOSE)
		self.SetEscapeId(wx.ID_CLOSE)
		self._rellenar()
		self.CentreOnParent()
		preparar_dialogo(self, foco_inicial=self.lista)

	def _texto(self, carpeta: str) -> str:
		estado = _("en marcha") if self.lanzador.en_marcha(carpeta) else _("parada")
		return _("{nombre}, {estado}: {ruta}").format(nombre=Path(carpeta).name or carpeta, estado=estado, ruta=carpeta)

	def _rellenar(self, elegir: int | None = None) -> None:
		anterior = self.lista.GetSelection() if elegir is None else elegir
		self.lista.Set([self._texto(c) for c in self._carpetas])
		if self._carpetas:
			self.lista.SetSelection(max(0, min(anterior if anterior >= 0 else 0, len(self._carpetas) - 1)))
		habilitar(self.quitar, bool(self._carpetas))
		habilitar(self.alternar, bool(self._carpetas))

	def _guardar(self) -> None:
		try:
			self.config.establecer_varias({"lanzador.carpetas": list(self._carpetas),
				"lanzador.modo": MODOS[max(0, self.modo.GetSelection())][0], "lanzador.al_abrir": self.al_abrir.GetValue()})
		except (ValueError, KeyError, TypeError):
			log.debug("No se pudo guardar el lanzador", exc_info=True)

	def _al_tecla(self, evento: wx.KeyEvent) -> None:
		tecla = evento.GetKeyCode()
		# atajo: Insert añadir una carpeta al lanzador
		if tecla in (wx.WXK_INSERT, wx.WXK_NUMPAD_INSERT) and evento.GetModifiers() == wx.MOD_NONE:
			self._anadir()
			return
		# atajo: Suprimir quitar la carpeta elegida del lanzador
		if tecla in (wx.WXK_DELETE, wx.WXK_NUMPAD_DELETE) and evento.GetModifiers() == wx.MOD_NONE:
			self._quitar()
			return
		evento.Skip()

	def arrancar(self, carpeta: str) -> bool:
		"""Pone en marcha ``carpeta``; la primera vez pregunta si activar el control remoto de Claude Code."""
		aceptar = False
		if not lanzador_remoto.consentimiento_dado():
			if confirmar(self, _("Es la primera vez que usas el control remoto de Claude Code en este equipo, y Claude Code "
				"pregunta: «Enable Remote Control?» (¿Activar el control remoto?). Con él, desde la app de Claude del móvil o "
				"desde claude.ai/code con tu cuenta se pueden empezar sesiones que trabajan en este equipo. Claude Code "
				"lo recuerda y no vuelve a preguntar. ¿Lo activas?"), _("Activar el control remoto")) != wx.ID_YES:
				return False
			aceptar = True
		try:
			self.lanzador.arrancar(carpeta, MODOS[max(0, self.modo.GetSelection())][0], aceptar=aceptar)
		except RuntimeError as error:
			mostrar_error(self, str(error), _("Lanzador de proyectos para el móvil"))
			return False
		return True

	def _anadir(self) -> None:
		with wx.DirDialog(self, _("Carpeta para el lanzador"), style=wx.DD_DEFAULT_STYLE | wx.DD_DIR_MUST_EXIST) as dialogo:
			if dialogo.ShowModal() != wx.ID_OK:
				enfocar(self.lista)
				return
			carpeta = dialogo.GetPath()
		if lanzador_remoto.clave_carpeta(carpeta) in {lanzador_remoto.clave_carpeta(c) for c in self._carpetas}:
			avisos.anunciar(_("Esa carpeta ya está en el lanzador."), interrumpir=True)
			enfocar(self.lista)
			return
		self._carpetas.append(carpeta)
		self._guardar()
		en_marcha = self.arrancar(carpeta)
		self._rellenar(len(self._carpetas) - 1)
		enfocar(self.lista)
		if en_marcha:
			avisos.anunciar(_("{c} en marcha: ya puedes empezar sesiones en ella desde el móvil.").format(
				c=Path(carpeta).name or carpeta), interrumpir=True)

	def _quitar(self) -> None:
		indice = self.lista.GetSelection()
		if not 0 <= indice < len(self._carpetas):
			return
		carpeta = self._carpetas.pop(indice)
		self.lanzador.parar(carpeta)
		self._guardar()
		self._rellenar(indice)
		enfocar(self.lista)
		avisos.anunciar(_("{c} quitada del lanzador.").format(c=Path(carpeta).name or carpeta), interrumpir=True)

	def _alternar(self) -> None:
		indice = self.lista.GetSelection()
		if not 0 <= indice < len(self._carpetas):
			return
		carpeta = self._carpetas[indice]
		if self.lanzador.en_marcha(carpeta):
			self.lanzador.parar(carpeta)
			avisos.anunciar(_("{c} parada.").format(c=Path(carpeta).name or carpeta), interrumpir=True)
		elif self.arrancar(carpeta):
			avisos.anunciar(_("{c} en marcha.").format(c=Path(carpeta).name or carpeta), interrumpir=True)
		wx.CallLater(300, self._rellenar, indice)
		enfocar(self.lista)
