"""Archivo, «Nueva sesión en la app de Claude» (Ctrl+Alt+D).

Prepara desde Ctrl+IA una sesión de la app de escritorio de Claude: la carpeta,
si se sigue la conversación que ya tiene esa carpeta o se empieza otra, cómo se
empieza (en la app o con el modelo, el esfuerzo y los permisos elegidos aquí),
el primer mensaje, la ventana de Claude y el escritorio virtual en el que queda.
Lo que la app de Claude admite y lo que no está explicado en ``services/app_claude``.

El diálogo no abre nada: deja lo elegido en ``self.resultado``; lo hace
``VpSesiones.accion_nueva_sesion_app_claude``.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import wx

from app.services import app_claude
from app.services.agentes.base import OpcionLista, esfuerzos_para
from app.services.escritorios_virtuales import Escritorio
from app.ui.accesibilidad.dialogos import crear_botonera, enfocar, mostrar_error, preparar_dialogo
from app.ui.accesibilidad.nombres import crear_campo, habilitar
from app.ui.comun import _

log = logging.getLogger(__name__)

#: Qué se hace al aceptar (``ResultadoAppClaude.accion``).
ABRIR_EXISTENTE = "abrir"
NUEVA_EN_APP = "nueva_app"
NUEVA_CON_CTRLIA = "nueva_ctrlia"
VENTANA_NUEVA = "ventana_nueva"


@dataclass(slots=True)
class ResultadoAppClaude:
	"""Lo elegido en el diálogo."""

	accion: str
	carpeta: str = ""
	#: Con ``ABRIR_EXISTENTE``, la conversación que se abre (una ``FilaSesion``).
	fila: Any = None
	modelo: str = ""
	esfuerzo: str = ""
	modo: str = ""
	mensaje: str = ""
	#: Con ``NUEVA_CON_CTRLIA``: activar el control remoto para usarla también desde el móvil.
	remoto: bool = False
	#: Escritorio virtual al que se lleva la ventana (0: no se mueve) y si se cambia a él.
	escritorio: int = 0
	ir_escritorio: bool = True


def describir_conversacion(fila: Any) -> str:
	"""«Arreglar el login, de la app de Claude, hace 2 horas» para la lista de conversaciones."""
	from app.ui.comun import fecha_relativa

	if fila.origen in ("propia", "ctrlia"):
		origen = _("de Ctrl+IA")
	elif fila.origen in ("escritorio", "cowork"):
		origen = _("de la app de Claude")
	else:
		origen = _("de la terminal")
	cuando = fecha_relativa(fila.actividad) if fila.actividad else ""
	partes = [fila.titulo, origen] + ([cuando] if cuando else [])
	return ", ".join(partes)


class DialogoAppClaude(wx.Dialog):
	"""El resultado queda en ``self.resultado`` (``None`` si se cancela)."""

	def __init__(self, padre: wx.Window | None, proveedor: Any, config: Any, filas: list[Any], recientes: list[str],
			escritorios: list[Escritorio], carpeta: str = "", elegida: str = "") -> None:
		"""
		:param elegida: clave de la conversación que se propone seguir (la elegida en la lista de sesiones); si no, la más
			reciente de la carpeta.
		"""
		super().__init__(padre, title=_("Nueva sesión en la app de Claude"), style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
		self.proveedor = proveedor
		self.config = config
		self.filas = filas
		self.escritorios = escritorios
		self.resultado: ResultadoAppClaude | None = None
		self._conversaciones: list[Any] = []
		self._elegida = elegida
		panel = wx.Panel(self)
		raiz = wx.BoxSizer(wx.VERTICAL)

		carpetas = list(dict.fromkeys([*recientes, *app_claude.carpetas_conocidas(filas)]))
		inicial = carpeta or (carpetas[0] if carpetas else str(config.obtener("agentes.carpeta_predeterminada", "") or ""))
		fila_carpeta = wx.BoxSizer(wx.HORIZONTAL)
		_e, self.carpeta = crear_campo(panel, _("Carpeta de tra&bajo:"), wx.ComboBox, value=inicial, choices=carpetas,
			sizer=fila_carpeta, horizontal=True, ayuda=_(
				"La carpeta en la que trabajará Claude. La lista tiene las carpetas recientes y las que ya tienen "
				"conversaciones de Claude. Puedes escribir una carpeta nueva o elegirla con «Examinar»."))
		self.examinar = wx.Button(panel, label=_("E&xaminar..."))
		self.examinar.SetHelpText(_("Abre el cuadro para elegir la carpeta de trabajo."))
		fila_carpeta.Add(self.examinar, 0, wx.LEFT | wx.ALIGN_CENTER_VERTICAL, 6)
		raiz.Add(fila_carpeta, 0, wx.EXPAND)

		_e, self.conversacion = crear_campo(panel, _("C&onversación:"), wx.Choice, sizer=raiz, ayuda=_(
			"Si la carpeta ya tiene conversaciones de Claude (de la app, de la terminal o de Ctrl+IA), se propone "
			"seguir la más reciente: la app la abre con lo que Claude ya recuerda de ella. Elige «Empezar una "
			"conversación nueva» para empezar de cero en esa carpeta."))
		_e, self.forma = crear_campo(panel, _("Cómo &empezarla:"), wx.Choice, choices=[
			_("En la app: la carpeta y el primer mensaje ya puestos; el modelo y los permisos se eligen allí"),
			_("Con Ctrl+IA: con el modelo, el esfuerzo y los permisos de aquí; pasa a la app al responder Claude"),
		], sizer=raiz, ayuda=_(
			"La app de Claude no deja que otro programa le diga el modelo ni los permisos de una sesión nueva. «En "
			"la app» abre la sesión con la carpeta y el primer mensaje escrito, sin enviarlo, y el modelo, el "
			"esfuerzo y los permisos los eliges tú en la app. «Con Ctrl+IA» la empieza Ctrl+IA con lo que elijas "
			"aquí, envía el primer mensaje y, cuando Claude contesta, la abre en la app, que se queda con su "
			"modelo y su modo de permisos (el esfuerzo vuelve al de la app). Necesita un primer mensaje."))
		self.forma.SetSelection(1 if config.obtener("app_claude.forma", "app") == "ctrlia" else 0)

		self._modelos = proveedor.modelos() or [OpcionLista("", _("Predeterminado"))]
		self._esfuerzos: list[OpcionLista] = []
		self._modos = proveedor.modos_permiso() or [OpcionLista("", _("Predeterminado"))]
		_e, self.modelo = crear_campo(panel, _("&Modelo:"), wx.Choice, sizer=raiz, ayuda=_(
			"Modelo de Claude para la sesión. Solo con «Cómo empezarla: Con Ctrl+IA»."))
		_e, self.esfuerzo = crear_campo(panel, _("Es&fuerzo:"), wx.Choice, sizer=raiz, ayuda=_(
			"Cuánto piensa Claude antes de responder; solo salen los niveles que admite el modelo elegido. Vale para "
			"el primer mensaje: después, la app usa el suyo."))
		_e, self.modo = crear_campo(panel, _("Modo de &permisos:"), wx.Choice, sizer=raiz, ayuda=_(
			"Qué puede hacer Claude sin preguntarte. La app se queda con este modo al abrir la sesión, salvo "
			"«Saltarse los permisos», que la app convierte en «Aceptar las ediciones»."))
		self._llenar(self.modelo, self._modelos, str(config.obtener("app_claude.modelo", "") or ""))
		self._poner_esfuerzos(str(config.obtener("app_claude.esfuerzo", "") or ""))
		modo = str(config.obtener("app_claude.modo", "") or "") or proveedor.modo_de_serie()
		self._llenar(self.modo, self._modos, modo)
		self.remoto = wx.CheckBox(panel, label=_("&Usarla también desde el móvil o claude.ai (control remoto)"))
		self.remoto.SetHelpText(_("Solo con «Cómo empezarla: Con Ctrl+IA»: Ctrl+IA activa el control remoto al empezarla y la "
			"app de Claude se lo queda al recibirla, así que puedes seguirla y continuarla desde la app del móvil o desde "
			"claude.ai. «En la app» no deja que otro programa lo active: hazlo en la propia app."))
		self.remoto.SetValue(bool(config.obtener("app_claude.remoto", False)))
		raiz.Add(self.remoto, 0, wx.ALL, 5)

		_e, self.mensaje = crear_campo(panel, _("Primer me&nsaje:"), wx.TextCtrl, style=wx.TE_MULTILINE, sizer=raiz,
			ayuda=_("Lo que quieres que haga Claude. «En la app» lo deja escrito en el cuadro de la app, sin enviarlo; "
				"«Con Ctrl+IA» lo envía."))
		self.mensaje.SetMinSize(self.FromDIP(wx.Size(520, 90)))

		_e, self.ventana = crear_campo(panel, _("&Ventana de Claude:"), wx.Choice, choices=[
			_("La ventana principal"),
			_("Una ventana nueva, en blanco: la carpeta y lo demás se eligen en ella"),
		], sizer=raiz, ayuda=_(
			"Dónde se abre la sesión. La app de Claude solo abre una ventana nueva en blanco: si la quieres con la "
			"carpeta ya elegida o con una conversación anterior, tiene que ser la ventana principal, y lo que "
			"tuviera esa ventana sigue en la lista de sesiones de la app."))
		self.ventana.SetSelection(1 if config.obtener("app_claude.ventana", "principal") == "nueva" else 0)

		self.escritorio: wx.Choice | None = None
		self.ir_escritorio: wx.CheckBox | None = None
		if len(escritorios) > 1:
			opciones = [_("Donde la deje Windows (sin moverla)")] + [e.describir() for e in escritorios]
			_e, self.escritorio = crear_campo(panel, _("Escri&torio virtual:"), wx.Choice, choices=opciones, sizer=raiz,
				ayuda=_("En qué escritorio virtual de Windows quieres la ventana de Claude. Ctrl+IA la lleva allí en "
					"cuanto la app la abre."))
			guardado = int(config.obtener("app_claude.escritorio", 0) or 0)
			self.escritorio.SetSelection(guardado if 0 <= guardado <= len(escritorios) else 0)
			self.ir_escritorio = wx.CheckBox(panel, label=_("&Ir a ese escritorio"))
			self.ir_escritorio.SetHelpText(_("Además de llevar allí la ventana de Claude, cambia a ese escritorio. Si no "
				"lo marcas, sigues en este y la ventana te espera allí."))
			self.ir_escritorio.SetValue(bool(config.obtener("app_claude.ir_escritorio", True)))
			raiz.Add(self.ir_escritorio, 0, wx.ALL, 5)

		botonera = crear_botonera(panel, wx.OK | wx.CANCEL)
		self.boton_abrir = next(h for h in panel.GetChildren() if isinstance(h, wx.Button) and h.GetId() == wx.ID_OK)
		self.boton_abrir.SetLabel(_("&Abrir en Claude"))
		self.boton_abrir.SetHelpText(_("Abre la sesión en la app de Claude tal como la has preparado."))
		raiz.Add(botonera, 0, wx.EXPAND | wx.ALL, 6)
		panel.SetSizer(raiz)
		marco = wx.BoxSizer(wx.VERTICAL)
		marco.Add(panel, 1, wx.EXPAND)
		self.SetSizerAndFit(marco)

		self.examinar.Bind(wx.EVT_BUTTON, lambda _e: self._examinar())
		self.carpeta.Bind(wx.EVT_COMBOBOX, lambda _e: self._al_cambiar_carpeta())
		self.carpeta.Bind(wx.EVT_KILL_FOCUS, self._al_salir_de_carpeta)
		for control in (self.conversacion, self.forma, self.ventana):
			control.Bind(wx.EVT_CHOICE, lambda _e: self._actualizar())
		if self.escritorio is not None:
			self.escritorio.Bind(wx.EVT_CHOICE, lambda _e: self._actualizar())
		self.modelo.Bind(wx.EVT_CHOICE, lambda _e: self._poner_esfuerzos())
		self.Bind(wx.EVT_BUTTON, lambda _e: self._aceptar(), id=wx.ID_OK)
		self._al_cambiar_carpeta()
		self.Layout()
		self.CentreOnParent()
		preparar_dialogo(self, foco_inicial=self.carpeta)
		self._cargar_modelos_en_vivo()

	# ── Listas ──────────────────────────────────────────────────────────────

	@staticmethod
	def _llenar(control: wx.Choice, opciones: list[OpcionLista], elegido: str = "") -> None:
		control.Set([o.etiqueta for o in opciones])
		if opciones:
			control.SetSelection(next((i for i, o in enumerate(opciones) if o.id == elegido), 0))

	def _elegido(self, control: wx.Choice, opciones: list[OpcionLista]) -> str:
		indice = control.GetSelection()
		return opciones[indice].id if 0 <= indice < len(opciones) else ""

	def _poner_esfuerzos(self, elegido: str | None = None) -> None:
		"""Deja en «Esfuerzo» los niveles que admite el modelo elegido, conservando el elegido por su valor."""
		if elegido is None:
			elegido = self._elegido(self.esfuerzo, self._esfuerzos)
		self._esfuerzos = esfuerzos_para(self.proveedor, self._elegido(self.modelo, self._modelos)) or [
			OpcionLista("", _("Predeterminado"))]
		self._llenar(self.esfuerzo, self._esfuerzos, elegido)
		if hasattr(self, "boton_abrir"):  # al construir, los demás controles aún no existen
			self._actualizar()

	def _cargar_modelos_en_vivo(self) -> None:
		"""Pide a Claude Code su lista real de modelos sin bloquear (no envía nada)."""
		listar = getattr(self.proveedor, "listar_modelos", None)
		if not callable(listar):
			return

		def trabajo() -> None:
			try:
				modelos = listar()
			except Exception:  # noqa: BLE001 - sin lista en vivo se quedan los modelos conocidos
				log.debug("No se pudo leer la lista de modelos de Claude Code", exc_info=True)
				return
			wx.CallAfter(self._poner_modelos, modelos)

		threading.Thread(target=trabajo, name="modelos-app-claude", daemon=True).start()

	def _poner_modelos(self, modelos: list[OpcionLista]) -> None:
		if not self or not modelos:
			return
		elegido = self._elegido(self.modelo, self._modelos)
		if elegido and not any(m.id == elegido for m in modelos):
			modelos = [*modelos, OpcionLista(elegido, elegido)]
		self._modelos = modelos
		self._llenar(self.modelo, self._modelos, elegido)
		self._poner_esfuerzos()

	# ── Carpeta y conversaciones ────────────────────────────────────────────

	def _examinar(self) -> None:
		with wx.DirDialog(self, _("Carpeta de trabajo"), defaultPath=self.carpeta.GetValue(), style=wx.DD_DEFAULT_STYLE) as dialogo:
			if dialogo.ShowModal() == wx.ID_OK:
				self.carpeta.SetValue(dialogo.GetPath())
				self._al_cambiar_carpeta()
		enfocar(self.carpeta)

	def _al_salir_de_carpeta(self, evento: wx.FocusEvent) -> None:
		evento.Skip()
		self._al_cambiar_carpeta()

	def _al_cambiar_carpeta(self) -> None:
		"""Rellena «Conversación» con las de la carpeta escrita; propone seguir la más reciente."""
		conversaciones = app_claude.conversaciones_de_carpeta(self.filas, self.carpeta.GetValue())
		if [f.clave for f in conversaciones] == [f.clave for f in self._conversaciones] and self.conversacion.GetCount():
			return
		self._conversaciones = conversaciones
		opciones = [_("Empezar una conversación nueva")] + [
			_("Seguir: {c}").format(c=describir_conversacion(f)) for f in conversaciones]
		self.conversacion.Set(opciones)
		indice = next((i + 1 for i, f in enumerate(conversaciones) if f.clave == self._elegida), 1 if conversaciones else 0)
		self.conversacion.SetSelection(indice)
		self._actualizar()

	# ── Estado de los controles ─────────────────────────────────────────────

	def _ventana_nueva(self) -> bool:
		return self.ventana.GetSelection() == 1

	def _existente(self) -> Any:
		indice = self.conversacion.GetSelection()
		return self._conversaciones[indice - 1] if 1 <= indice <= len(self._conversaciones) else None

	def _con_ctrlia(self) -> bool:
		return self.forma.GetSelection() == 1

	def _actualizar(self) -> None:
		"""Habilita solo lo que cuenta con lo elegido (la ventana nueva solo admite el escritorio)."""
		nueva_ventana = self._ventana_nueva()
		existente = self._existente() is not None
		nueva = not nueva_ventana and not existente
		habilitar(self.carpeta, not nueva_ventana)
		habilitar(self.examinar, not nueva_ventana)
		habilitar(self.conversacion, not nueva_ventana and self.conversacion.GetCount() > 1)
		habilitar(self.forma, nueva)
		ajustes = nueva and self._con_ctrlia()
		habilitar(self.modelo, ajustes and len(self._modelos) > 1)
		habilitar(self.esfuerzo, ajustes and len(self._esfuerzos) > 1)
		habilitar(self.modo, ajustes and len(self._modos) > 1)
		habilitar(self.remoto, ajustes)
		habilitar(self.mensaje, nueva)
		if self.ir_escritorio is not None and self.escritorio is not None:
			habilitar(self.ir_escritorio, self.escritorio.GetSelection() > 0)

	# ── Aceptar ─────────────────────────────────────────────────────────────

	def _aceptar(self) -> None:
		escritorio = self.escritorio.GetSelection() if self.escritorio is not None else 0
		ir = bool(self.ir_escritorio.GetValue()) if self.ir_escritorio is not None else True
		cambios: dict[str, Any] = {"app_claude.ventana": "nueva" if self._ventana_nueva() else "principal"}
		if self.escritorio is not None:
			cambios["app_claude.escritorio"] = escritorio
			cambios["app_claude.ir_escritorio"] = ir
		if self._ventana_nueva():
			self._terminar(ResultadoAppClaude(VENTANA_NUEVA, escritorio=escritorio, ir_escritorio=ir), cambios)
			return
		texto = self.carpeta.GetValue().strip().strip('"')
		try:
			carpeta = Path(texto)
			valida = bool(texto) and carpeta.is_absolute() and carpeta.is_dir()
		except OSError:
			valida = False
		if not valida:
			mostrar_error(self, _("Escribe o elige una carpeta que exista, con su ruta completa."), _("Carpeta de trabajo"))
			enfocar(self.carpeta)
			return
		fila = self._existente()
		if fila is not None:
			self._terminar(ResultadoAppClaude(ABRIR_EXISTENTE, str(carpeta), fila=fila, escritorio=escritorio,
				ir_escritorio=ir), cambios)
			return
		mensaje = self.mensaje.GetValue().strip()
		cambios["app_claude.forma"] = "ctrlia" if self._con_ctrlia() else "app"
		if not self._con_ctrlia():
			self._terminar(ResultadoAppClaude(NUEVA_EN_APP, str(carpeta), mensaje=mensaje, escritorio=escritorio,
				ir_escritorio=ir), cambios)
			return
		if not mensaje:
			mostrar_error(self, _("Para empezarla con Ctrl+IA escribe el primer mensaje: la app la recibe cuando Claude "
				"lo contesta."), _("Primer mensaje"))
			enfocar(self.mensaje)
			return
		modelo = self._elegido(self.modelo, self._modelos)
		esfuerzo = self._elegido(self.esfuerzo, self._esfuerzos)
		modo = self._elegido(self.modo, self._modos)
		remoto = bool(self.remoto.GetValue())
		cambios.update({"app_claude.modelo": modelo, "app_claude.esfuerzo": esfuerzo, "app_claude.modo": modo,
			"app_claude.remoto": remoto})
		self._terminar(ResultadoAppClaude(NUEVA_CON_CTRLIA, str(carpeta), modelo=modelo, esfuerzo=esfuerzo, modo=modo,
			mensaje=mensaje, remoto=remoto, escritorio=escritorio, ir_escritorio=ir), cambios)

	def _terminar(self, resultado: ResultadoAppClaude, cambios: dict[str, Any]) -> None:
		try:
			self.config.establecer_varias(cambios)
		except (ValueError, KeyError, TypeError):
			log.debug("No se pudo recordar lo elegido en «Nueva sesión en la app de Claude»", exc_info=True)
		self.resultado = resultado
		self.EndModal(wx.ID_OK)
