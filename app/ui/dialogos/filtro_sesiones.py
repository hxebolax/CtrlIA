"""Ver, «Filtrar las sesiones por categorías» (Ctrl+Alt+Mayús+V).

Una lista de casillas por categoría (``services/filtro_sesiones``). Debajo, de
solo lectura, cuántas sesiones se verían con lo marcado, que se pone al día al
marcar o desmarcar. «Filtrar» guarda lo desmarcado; «Volver a mostrar todas»
marca todas las casillas y quita el filtro.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import wx

from app.services import filtro_sesiones
from app.ui.accesibilidad.casillas import CheckListBoxAccesible
from app.ui.accesibilidad.dialogos import crear_botonera, preparar_dialogo
from app.ui.accesibilidad.nombres import crear_campo
from app.ui.accesibilidad.teclado import vincular_menu_contextual
from app.ui.comun import _

#: Etiquetas de cada lista, con su letra de acceso (en el orden de ``filtro_sesiones.CATEGORIAS``).
ETIQUETAS = {
	"agente": N_("&Agente:"),
	"estado": N_("&Estado:"),
	"origen": N_("&Origen:"),
	"equipo": N_("E&quipo:"),
	"grupo": N_("&Grupo:"),
}


class DialogoFiltroSesiones(wx.Dialog):
	"""Lo elegido queda en ``self.quitados`` (categoría → valores desmarcados) si se acepta."""

	def __init__(self, padre: wx.Window | None, opciones: Mapping[str, list[str]], quitados: Mapping[str, list[str]],
			contar: Callable[[dict[str, list[str]]], tuple[int, int]], nombre_agente: Callable[[str], str] | None = None) -> None:
		super().__init__(padre, title=_("Filtrar las sesiones por categorías"), style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
		self._opciones = {c: list(v) for c, v in opciones.items()}
		self._contar = contar
		self.quitados: dict[str, list[str]] = {}
		raiz = wx.BoxSizer(wx.VERTICAL)
		self.listas: dict[str, CheckListBoxAccesible] = {}
		for categoria, nombre in filtro_sesiones.CATEGORIAS:
			valores = self._opciones.get(categoria, [])
			raiz.Add(wx.StaticText(self, label=_(ETIQUETAS[categoria])), 0, wx.LEFT | wx.TOP, 6)
			lista = CheckListBoxAccesible(self, _(nombre), [filtro_sesiones.nombre_valor(categoria, v, nombre_agente)
				for v in valores], recordar_posicion=False)
			lista.SetHelpText(_("Marca lo que quieres ver de esta categoría; Espacio marca o desmarca, Ctrl+A marca todas y "
				"Ctrl+Mayús+A ninguna. Una sesión se ve si coincide con alguna casilla marcada de cada lista."))
			fuera = set(quitados.get(categoria, ()))
			for indice, valor in enumerate(valores):
				lista.Check(indice, valor not in fuera)
			lista.SetMinSize(self.FromDIP(wx.Size(380, max(60, min(140, 22 * len(valores) + 8)))))
			lista.Bind(wx.EVT_CHECKLISTBOX, lambda _e: self._actualizar())
			vincular_menu_contextual(lista, lambda lista=lista: self._menu_lista(lista))
			raiz.Add(lista, 0, wx.EXPAND | wx.ALL, 6)
			self.listas[categoria] = lista
		_e, self.resultado = crear_campo(self, _("&Resultado:"), wx.TextCtrl, style=wx.TE_READONLY, sizer=raiz,
			ayuda=_("Cuántas sesiones se verían con lo marcado, contando también la vista de Ver, Mostrar y el filtro de texto."))
		self.todas = wx.Button(self, label=_("&Volver a mostrar todas"))
		self.todas.SetHelpText(_("Marca todas las casillas: la lista vuelve a enseñar todo lo de la vista elegida."))
		raiz.Add(self.todas, 0, wx.ALL, 6)
		botonera = crear_botonera(self, wx.OK | wx.CANCEL)
		boton = next(h for h in self.GetChildren() if isinstance(h, wx.Button) and h.GetId() == wx.ID_OK)
		boton.SetLabel(_("&Filtrar"))
		boton.SetHelpText(_("Guarda lo marcado y filtra la lista de sesiones."))
		raiz.Add(botonera, 0, wx.EXPAND | wx.ALL, 6)
		self.SetSizerAndFit(raiz)
		self.todas.Bind(wx.EVT_BUTTON, lambda _e: self._marcar_todas())
		self.Bind(wx.EVT_BUTTON, lambda _e: self._aceptar(), id=wx.ID_OK)
		self._actualizar()
		self.CentreOnParent()
		primera = next(iter(self.listas.values()))
		preparar_dialogo(self, foco_inicial=primera)

	def elegidos(self) -> dict[str, list[str]]:
		"""Los valores desmarcados de cada categoría (las que lo tienen todo marcado no salen)."""
		resultado = {}
		for categoria, lista in self.listas.items():
			valores = self._opciones.get(categoria, [])
			fuera = [v for i, v in enumerate(valores) if not lista.IsChecked(i)]
			if fuera:
				resultado[categoria] = fuera
		return resultado

	def _actualizar(self) -> None:
		visibles, total = self._contar(self.elegidos())
		self.resultado.SetValue(_("Se verían {n} de {t} sesiones.").format(n=visibles, t=total))

	def _menu_lista(self, lista: CheckListBoxAccesible) -> wx.Menu:
		"""Menú contextual de una categoría: marcar o desmarcar todas sus casillas."""
		menu = wx.Menu()
		for etiqueta, marcar in ((_("&Marcar todas\tCtrl+A"), True), (_("&Desmarcar todas\tCtrl+Mayús+A"), False)):
			elemento = menu.Append(wx.ID_ANY, etiqueta)
			lista.Bind(wx.EVT_MENU, lambda _e, m=marcar: self._marcar_lista(lista, m), elemento)
		return menu

	def _marcar_lista(self, lista: CheckListBoxAccesible, marcar: bool) -> None:
		for indice in range(lista.GetCount()):
			lista.Check(indice, marcar)
		self._actualizar()

	def _marcar_todas(self) -> None:
		for lista in self.listas.values():
			for indice in range(lista.GetCount()):
				lista.Check(indice, True)
		self._actualizar()
		from app.ui import avisos

		avisos.anunciar(self.resultado.GetValue(), interrumpir=True)

	def _aceptar(self) -> None:
		self.quitados = self.elegidos()
		self.EndModal(wx.ID_OK)


def contar_con(filas: list[Any], pasa_vista: Callable[[Any], bool]) -> Callable[[dict[str, list[str]]], tuple[int, int]]:
	"""Función que cuenta cuántas de ``filas`` se verían con unos desmarcados (y cuántas hay en la vista)."""
	en_vista = [f for f in filas if pasa_vista(f)]

	def contar(quitados: dict[str, list[str]]) -> tuple[int, int]:
		return sum(1 for f in en_vista if filtro_sesiones.pasa(f, quitados)), len(en_vista)

	return contar
