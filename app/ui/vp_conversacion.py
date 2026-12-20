"""Conversar con los agentes desde la ventana principal.

Aquí llegan, ya en el hilo de la interfaz, los eventos de todas las sesiones
vivas. Qué se dice por voz depende de Preferencias, Anuncios:

- Nivel «completo»: se lee la respuesta del agente según llega.
- Nivel «resumen»: solo «Claude ha respondido en tal sesión».
- Nivel «silencio»: nada (los avisos importantes siguen su propia opción).

Los avisos importantes (errores y peticiones de permiso) no dependen del
nivel: siguen la opción «Avisos importantes». Las peticiones de permiso
suenan, se anuncian y, si Ctrl+IA no está en primer plano, aparecen como
notificación de Windows. Se responden con Control+Mayúsculas+A.
"""

from __future__ import annotations

import logging
import mimetypes
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any

import wx

from app.services.agentes.base import Adjunto, Evento, SolicitudPermiso, TipoEvento
from app.services.gestor import CreditosDeUso, MensajeVista
from app.ui import avisos
from app.ui.accesibilidad.dialogos import confirmar, elegir_opcion, mostrar_error, mostrar_mensaje
from app.ui.comun import _, duracion, ngettext, nombre_agente, nombre_estado

if TYPE_CHECKING:
	from app.services.gestor import FilaSesion

log = logging.getLogger(__name__)

MAX_ANUNCIO = 4000


def _dolares(valor: Any) -> str:
	"""Un importe en dólares con coma decimal y como mucho cuatro decimales («0,0123»)."""
	try:
		texto = f"{float(valor):.4f}".rstrip("0").rstrip(".")
	except (TypeError, ValueError):
		return str(valor)
	return texto.replace(".", ",") or "0"


def normalizar_saltos(texto: str) -> str:
	"""Los saltos de línea del cuadro de respuesta como ``\\n``.

	En un cuadro rico (``TE_RICH2``), Mayús+Intro mete un tabulador vertical (``\\v``) que llegaría al agente como
	un carácter raro (``ui/accesibilidad/composicion.py`` lo limpia igual para la voz).
	"""
	return texto.replace("\r\n", "\n").replace("\r", "\n").replace("\v", "\n")


def _insertado(antes: str, despues: str) -> str:
	"""Lo que se ha metido en ``despues`` respecto a ``antes`` (el trozo entre lo común del principio y del final)."""
	inicio = 0
	limite = min(len(antes), len(despues))
	while inicio < limite and antes[inicio] == despues[inicio]:
		inicio += 1
	fin = 0
	while fin < limite - inicio and antes[len(antes) - 1 - fin] == despues[len(despues) - 1 - fin]:
		fin += 1
	return despues[inicio:len(despues) - fin]


class SoltarArchivos(wx.FileDropTarget):
	"""Archivos arrastrados del Explorador a la ventana: se adjuntan al próximo mensaje."""

	def __init__(self, ventana: Any) -> None:
		super().__init__()
		self._ventana = ventana

	def OnDropFiles(self, x: int, y: int, nombres: list[str]) -> bool:  # noqa: N802 - API de wx
		del x, y
		wx.CallAfter(self._ventana.adjuntar_rutas, [Path(n) for n in nombres])
		return True


class MixinConversacion:
	"""Envío de mensajes, permisos y eventos de los agentes."""

	def iniciar_conversacion(self) -> None:
		self._adjuntos: list[Adjunto] = []
		#: Sesiones con la pregunta de «seguir con el contexto» abierta: con mensajes en cola fallarían varios a la vez.
		self._ofreciendo_contexto: set[str] = set()
		self._anunciado: dict[tuple[str, Any], int] = {}
		self._turnos: dict[str, dict[str, Any]] = {}
		self._avisos_uso: set[tuple[str, str, int]] = set()
		#: Lo último que escribió el agente en cada sesión desde su última acción (para las preguntas).
		self._texto_reciente: dict[str, str] = {}
		#: Textos no entregados al agente de sesiones que no están abiertas, con el id de su mensaje: vuelven al abrirlas.
		self._devueltos: dict[str, list[tuple[str, int]]] = {}
		#: Última lista de tareas conocida de cada sesión (para decir solo las que se acaban de hacer).
		self._tareas: dict[str, list[Any]] = {}
		self.respuesta.Bind(wx.EVT_TEXT, lambda e: (self._actualizar_estado_respuesta(), e.Skip()))
		#: Palabras curiosas en la barra de estado (Preferencias, Anuncios; #314): lo último que se escribió.
		self._texto_curioso = ""
		self._palabra_curiosa = ""
		self._agente_curioso = ""
		self._temporizador_palabras = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, lambda _e: self._cambiar_palabra_curiosa(), self._temporizador_palabras)
		#: Lectura por frases de cada respuesta que llega: (sesión, id del mensaje) → ``frases.LectorFrases``.
		self._lectores_frases: dict[tuple[str, Any], Any] = {}
		#: Sonido «trabajando»: se mira cada segundo; suena cada «sonidos.segundos_trabajando».
		self._ultimo_latido = 0.0
		self._temporizador_trabajando = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, lambda _e: self._latido_trabajando(), self._temporizador_trabajando)
		# Arranca en ``mostrar`` (como los demás temporizadores): una ventana que nunca se muestra no late.
		#: Lo dictado o insertado de golpe en el cuadro de respuesta se lee al dejar de dictar.
		self._valor_respuesta = ""
		self._dictado = ""
		self._temporizador_dictado = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, lambda _e: self._leer_dictado(), self._temporizador_dictado)
		self._pegando = False
		# Una ventana destruida sin pasar por su cierre (las pruebas) no puede dejar temporizadores latiendo.
		self.Bind(wx.EVT_WINDOW_DESTROY, self._parar_temporizadores_conversacion)
		self.respuesta.Bind(wx.EVT_TEXT, self._al_cambiar_respuesta)
		self.respuesta.Bind(wx.EVT_KEY_DOWN, self._al_tecla_respuesta)
		for zona in (self.panel, self.respuesta, self.lista_mensajes):
			zona.SetDropTarget(SoltarArchivos(self))

	# ------------------------------------------------------------------
	# Cuadro de respuesta
	# ------------------------------------------------------------------

	def preparar_cuadro_respuesta(self) -> None:
		self._quitar_sugerencia_ajena()
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None:
			nombre = _("Respuesta (abre o crea una sesión primero)")
		elif fila.propia:
			nombre = _("Respuesta para {a}").format(a=nombre_agente(fila.proveedor))
		else:
			nombre = _("Respuesta (sesión de solo lectura: al enviar se te ofrecerá continuarla aquí)")
		self.respuesta.SetName(nombre)
		devueltos = self._devueltos.pop(self.sesion_actual, []) if fila is not None else []
		if devueltos:
			self._devolver_al_cuadro("\n\n".join(texto for texto, _id in devueltos))
			# Antes de leer los mensajes de la sesión (``abrir_sesion``): la lista ya llega sin ellos.
			for _texto, id_mensaje in devueltos:
				self.gestor.retirar_no_entregado(id_mensaje)

	# ------------------------------------------------------------------
	# Dictado (Windows+H) y lo insertado de golpe en el cuadro de respuesta
	# ------------------------------------------------------------------

	def _parar_temporizadores_conversacion(self, evento: wx.WindowDestroyEvent) -> None:
		if evento.GetEventObject() is self:
			for temporizador in (self._temporizador_trabajando, self._temporizador_dictado, self._temporizador_palabras):
				temporizador.Stop()
			for llamada in self.__dict__.get("_mas_tarde", ()):
				llamada.Stop()
		evento.Skip()

	def _al_tecla_respuesta(self, evento: wx.KeyEvent) -> None:
		tecla, modificadores = evento.GetKeyCode(), evento.GetModifiers()
		# Lo que pegas tú no se relee: el lector ya sabe qué has pegado.
		if modificadores == wx.MOD_CONTROL and tecla == ord("V"):
			self._pegando = True
			self.mas_tarde(300, setattr, self, "_pegando", False)
		if tecla in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER) and modificadores in (wx.MOD_NONE, wx.MOD_SHIFT):
			# Intro no envía (eso es Control+Intro): empieza una línea nueva. Con Mayús, el cuadro rico metería un
			# tabulador vertical que llegaría al agente; se escribe el salto de línea a mano, igual con las dos.
			self.respuesta.WriteText("\n")
			return
		evento.Skip()

	def _al_cambiar_respuesta(self, evento: wx.CommandEvent) -> None:
		"""Un cambio de más de un carácter que no viene del teclado (el dictado de Windows) se acumula y se lee luego."""
		evento.Skip()
		valor = self.respuesta.GetValue()
		antes, self._valor_respuesta = self._valor_respuesta, valor
		# El dictado escribe donde está el foco: lo que pone el propio programa con el foco en otro sitio no se lee.
		if not self.opcion("anuncios.releer_dictado", True) or self._pegando or wx.Window.FindFocus() is not self.respuesta:
			self._dictado = ""
			return
		if len(valor) - len(antes) <= 1:
			# Tecleo normal (o borrado): el lector ya lo dice; lo que esperaba leerse se olvida.
			self._dictado = ""
			self._temporizador_dictado.Stop()
			return
		insertado = _insertado(antes, valor)
		if insertado.strip():
			self._dictado += insertado
			self._temporizador_dictado.StartOnce(1500)

	def _leer_dictado(self) -> None:
		texto, self._dictado = self._dictado.strip(), ""
		if texto and self and not getattr(self, "_saliendo", False):
			avisos.anunciar(texto[:1000])

	def _devolver_al_cuadro(self, texto: str) -> None:
		"""Pone delante del cuadro de respuesta un texto que no llegó al agente."""
		actual = self.respuesta.GetValue()
		self.respuesta.SetValue("\n\n".join(t for t in (texto, actual) if t.strip()))
		self.respuesta.SetInsertionPointEnd()

	def _actualizar_estado_respuesta(self) -> None:
		if self._adjuntos:
			self.poner_estado(_("{n} adjuntos preparados").format(n=len(self._adjuntos)), 1)

	def pegar_imagen(self, aunque_haya_texto: bool = False) -> bool:
		"""Adjunta la imagen o los archivos copiados. ``True`` si lo hizo (si no, Ctrl+V pega el texto).

		Con texto en el portapapeles no se adjunta nada salvo con ``aunque_haya_texto``
		(«Adjuntar lo copiado»): una celda de Excel o un párrafo de Word traen
		también una imagen y Ctrl+V debe pegar su texto.
		"""
		from app.core.paths import ruta_temporales
		from app.ui.portapapeles import leer_adjuntables

		copiado = leer_adjuntables(ruta_temporales() / "imagenes", aunque_haya_texto)
		if copiado is None or not copiado.adjuntos:
			if copiado is not None and copiado.hay_texto and copiado.hay_adjuntable:
				wx.CallAfter(avisos.anunciar,
					_("Lo copiado trae también una imagen o archivos: Ctrl+Alt+V los adjunta."))
			return False
		self._adjuntos.extend(copiado.adjuntos)
		if len(copiado.adjuntos) == 1:
			adjunto = copiado.adjuntos[0]
			texto = _("Imagen adjuntada.") if adjunto.es_imagen and adjunto.ruta.name.startswith("pegada_") \
				else _("Adjuntado {a}.").format(a=adjunto.ruta.name)
		else:
			texto = _("{n} archivos adjuntados.").format(n=len(copiado.adjuntos))
		avisos.anunciar(texto + " " + _("Hay {n} adjuntos; se enviarán con tu próximo mensaje.").format(
			n=len(self._adjuntos)), interrumpir=True)
		self._actualizar_estado_respuesta()
		return True

	def accion_pegar_adjunto(self) -> None:
		"""Adjunta la imagen o los archivos copiados aunque lo copiado traiga también texto."""
		if not self.pegar_imagen(aunque_haya_texto=True):
			avisos.anunciar(_("El portapapeles no tiene ninguna imagen ni archivos que adjuntar."), interrumpir=True)
			return
		self.ir_a_respuesta()

	def accion_adjuntar(self) -> None:
		if self._adjuntos:
			eleccion = elegir_opcion(self, _("Hay {n} archivos adjuntos: {lista}").format(
				n=len(self._adjuntos), lista=", ".join(a.ruta.name for a in self._adjuntos)),
				_("Adjuntos"), [_("Añadir más"), _("Quitar uno..."), _("Quitar todos")])
			if eleccion is None:
				return
			if eleccion == 1:
				self._quitar_un_adjunto()
				return
			if eleccion == 2:
				self._adjuntos.clear()
				avisos.anunciar(_("Adjuntos quitados."), interrumpir=True)
				self.poner_estado("", 1)
				return
		with wx.FileDialog(self, _("Adjuntar archivos"), style=wx.FD_OPEN | wx.FD_MULTIPLE | wx.FD_FILE_MUST_EXIST) as dialogo:
			if dialogo.ShowModal() != wx.ID_OK:
				return
			rutas = [Path(r) for r in dialogo.GetPaths()]
		self.adjuntar_rutas(rutas)
		self.ir_a_respuesta()

	def adjuntar_rutas(self, rutas: list[Path]) -> int:
		"""Prepara esos archivos para el próximo mensaje (sin repetir los ya adjuntos). Devuelve cuántos ha añadido."""
		ya = {str(a.ruta).casefold() for a in self._adjuntos}
		nuevos = 0
		for ruta in rutas:
			if not ruta.is_file() or str(ruta).casefold() in ya:
				continue
			tipo = mimetypes.guess_type(ruta.name)[0] or "application/octet-stream"
			self._adjuntos.append(Adjunto(ruta, tipo))
			ya.add(str(ruta).casefold())
			nuevos += 1
		if nuevos == 1:
			texto = _("Adjuntado {a}.").format(a=self._adjuntos[-1].ruta.name)
		elif nuevos:
			texto = _("{n} archivos adjuntados.").format(n=nuevos)
		else:
			texto = _("No se ha adjuntado nada: son carpetas o ya estaban adjuntos.")
		avisos.anunciar(texto + " " + _("Hay {n} adjuntos; se enviarán con tu próximo mensaje.").format(n=len(self._adjuntos)),
			interrumpir=True)
		self._actualizar_estado_respuesta()
		return nuevos

	def _quitar_un_adjunto(self) -> None:
		nombres = [a.ruta.name for a in self._adjuntos]
		eleccion = elegir_opcion(self, _("¿Qué adjunto quitas?"), _("Quitar un adjunto"), nombres)
		if eleccion is None or not 0 <= eleccion < len(self._adjuntos):
			return
		quitado = self._adjuntos.pop(eleccion)
		avisos.anunciar(_("Quitado {a}. Quedan {n} adjuntos.").format(a=quitado.ruta.name, n=len(self._adjuntos)),
			interrumpir=True)
		if self._adjuntos:
			self._actualizar_estado_respuesta()
		else:
			self.poner_estado("", 1)

	def accion_plantillas(self) -> None:
		from app.ui.dialogos.plantillas import DialogoPlantillas

		dialogo = DialogoPlantillas(self, self.almacen, normalizar_saltos(self.respuesta.GetValue()))
		try:
			if dialogo.ShowModal() != wx.ID_OK:
				return
			texto = normalizar_saltos(getattr(dialogo, "texto_elegido", ""))
		finally:
			dialogo.Destroy()
		if texto:
			self.respuesta.WriteText(texto)
			self.ir_a_respuesta()

	def accion_comando(self) -> None:
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None:
			avisos.anunciar(_("Primero abre una sesión."), interrumpir=True)
			return
		comandos = self.gestor.comandos(fila.proveedor)
		proveedor = self.gestor.proveedor(fila.proveedor)
		if comandos or not hasattr(proveedor, "obtener_comandos"):
			self._elegir_comando(comandos)
			return
		avisos.anunciar(_("Consultando los comandos del agente..."))
		carpeta = Path(fila.carpeta) if fila.carpeta and Path(fila.carpeta).is_dir() else Path.home()
		self.en_segundo_plano(proveedor.obtener_comandos, carpeta, al_terminar=self._elegir_comando)

	def _elegir_comando(self, comandos: list[tuple[str, str]]) -> None:
		if not comandos:
			mostrar_mensaje(self, _("Este agente no ha informado de comandos disponibles."), _("Comandos"))
			return
		from app.ui.dialogos.selector import elegir

		indice = elegir(self, _("Comandos y habilidades"), _("Co&mandos:"), [(c, d) for c, d in comandos],
			[_("Comando"), _("Descripción")])
		if indice is None:
			return
		comando = comandos[indice][0]
		actual = self.respuesta.GetValue()
		self.respuesta.SetValue(comando + " " + actual if not actual.startswith("/") else comando + " ")
		self.ir_a_respuesta()

	# ------------------------------------------------------------------
	# Enviar, detener, responder
	# ------------------------------------------------------------------

	def accion_enviar(self) -> None:
		self._enviar_desde_cuadro(ahora=False)

	def accion_enviar_ahora(self) -> None:
		self._enviar_desde_cuadro(ahora=True)

	def accion_anadir_al_turno(self) -> None:
		"""Mete lo escrito en el turno en marcha sin detener al agente (si el agente lo admite)."""
		texto = normalizar_saltos(self.respuesta.GetValue())
		if not texto.strip():
			avisos.anunciar(_("Escribe primero un mensaje en el cuadro de respuesta."), interrumpir=True)
			self.ir_a_respuesta()
			return
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None or not fila.propia:
			avisos.anunciar(_("Solo se puede añadir un mensaje al turno en las sesiones de Ctrl+IA."), interrumpir=True)
			return
		agente = nombre_agente(fila.proveedor)
		proveedor = self.gestor.proveedor(fila.proveedor)
		if proveedor is None or not proveedor.capacidades.anadir_al_turno:
			avisos.anunciar(_(
				"{a} no admite añadir mensajes a un turno en marcha. Usa Control+Intro para dejarlo en cola o "
				"Control+Mayúsculas+Intro para detenerlo y enviarlo ahora."
			).format(a=agente), interrumpir=True)
			return
		conversacion = self.gestor.conversacion(fila.clave, crear=False)
		if conversacion is None or not self.gestor.ocupada(fila.clave):
			avisos.anunciar(_("{a} no está trabajando. Usa Control+Intro para enviar el mensaje.").format(a=agente), interrumpir=True)
			return
		if self._adjuntos:
			avisos.anunciar(_("Los archivos adjuntos no se pueden añadir a un turno en marcha. Usa Control+Intro para dejar "
				"el mensaje en cola con sus adjuntos."), interrumpir=True)
			return
		try:
			guardado = self.gestor.anadir_al_turno(fila.clave, texto)
		except Exception as error:  # noqa: BLE001 - se explica y se registra; el texto sigue en el cuadro
			log.exception("No se pudo añadir el mensaje al turno")
			mostrar_error(self, _("No se pudo añadir el mensaje al turno: {e}").format(e=error), _("Añadir al turno"))
			return
		self.respuesta.Clear()
		avisos.sonar("enviado")
		self._refrescar_fila_mensaje(fila.clave, guardado)
		if self.opcion("anuncios.mis_mensajes", False):
			avisos.anunciar(_("Añadiendo al turno de {a}: {t}").format(a=agente, t=texto[:300]), interrumpir=True)
		else:
			avisos.anunciar(_("Añadiendo al turno de {a}, sin detenerlo.").format(a=agente), interrumpir=True)

	def ofrecer_seguir_con_contexto(self, clave: str) -> bool:
		"""Claude Code ya no tiene la conversación de una sesión propia: ofrece seguir contándosela.

		Lo que no llegó al agente vuelve al cuadro de respuesta si está vacío: nunca se reenvía solo.
		Devuelve si se ha seguido.
		"""
		if not self or clave in self._ofreciendo_contexto:
			return False
		pregunta = _("¿Quieres seguir con el contexto? El agente empezará una conversación nueva y, con tu próximo mensaje, "
			"recibirá lo que hay guardado en esta sesión. Es una copia de lo dicho: no recuerda lo demás que hizo.")
		self._ofreciendo_contexto.add(clave)
		try:
			if confirmar(self, pregunta, _("Seguir con el contexto")) != wx.ID_YES:
				return False
		finally:
			self._ofreciendo_contexto.discard(clave)
		pendiente = self.gestor.seguir_con_contexto(clave)
		if clave == self.sesion_actual:
			self.recargar_mensajes()
			if pendiente and not self.respuesta.GetValue().strip():
				self.respuesta.SetValue(pendiente)
				self.respuesta.SetInsertionPointEnd()
		avisos.anunciar(_("Lista para seguir. Tu mensaje está en el cuadro de respuesta: envíalo cuando quieras.") if pendiente
			else _("Lista para seguir: escribe tu mensaje."), interrumpir=True)
		return True

	def _enviar_desde_cuadro(self, ahora: bool) -> None:
		texto = normalizar_saltos(self.respuesta.GetValue())
		if not texto.strip() and not self._adjuntos:
			avisos.anunciar(_("Escribe primero un mensaje en el cuadro de respuesta."), interrumpir=True)
			self.ir_a_respuesta()
			return
		if not self.sesion_actual:
			if confirmar(self, _("No hay ninguna sesión abierta. ¿Crear una sesión nueva con este mensaje?"),
					_("Enviar")) == wx.ID_YES and self.accion_nueva_sesion(mensaje=texto):
				self.respuesta.Clear()
			return
		fila = self.fila_de(self.sesion_actual)
		if fila is not None and not fila.propia:
			if fila.importada or fila.conservada:
				# La importada o conservada no se toca: se ofrece una sesión nueva que le cuenta la conversación al agente.
				if fila.conservada:
					pregunta = _("Claude Code ya ha borrado esta conversación: lo que ves es la copia que conservó Ctrl+IA, solo "
						"para leer. ¿Quieres continuarla en una sesión nueva? Elegirás el agente y la carpeta; la nueva tendrá "
						"sus mensajes y tu mensaje le llegará al agente con la conversación anterior delante.")
				else:
					pregunta = _("Esta sesión se importó de otro equipo y es de solo lectura: el agente de este equipo no la "
						"tiene. ¿Quieres continuarla en una sesión nueva de este equipo? Elegirás el agente y la carpeta; la "
						"nueva tendrá sus mensajes y tu mensaje le llegará al agente con la conversación anterior delante.")
				if confirmar(self, pregunta, _("Continuar aquí")) != wx.ID_YES:
					return
				self.continuar_con_contexto(fila, texto)
				return
			if fila.proveedor == "antigravity" or self.seguira_la_original(fila):
				pregunta = _("Esta sesión es de {a}. ¿Quieres seguirla desde Ctrl+IA? Es la misma conversación, no una "
					"copia: lo que escribas aquí aparecerá también allí. Se le enviará tu mensaje.")
			else:
				pregunta = _("Esta sesión es de {a} y Ctrl+IA solo puede leerla. ¿Quieres continuarla aquí? Se creará "
					"una copia que recuerda toda la conversación y se le enviará tu mensaje. Si prefieres seguir la "
					"original, activa en Preferencias, Historial, «Al continuar una sesión de otro programa, seguir la "
					"original sin copiarla».")
			if confirmar(self, pregunta.format(a=fila.nombre_origen), _("Continuar aquí")) != wx.ID_YES:
				return
			adjuntos = list(self._adjuntos)

			def creada(clave: str, _original: bool) -> None:
				if self.enviar_mensaje(clave, texto, adjuntos, ahora=False):
					if normalizar_saltos(self.respuesta.GetValue()) == texto:
						self.respuesta.Clear()
					self._adjuntos.clear()
					self.poner_estado("", 1)

			self.continuar_sesion(fila, "", creada)
			return
		if "_conversacion_sesiones" in self.__dict__ and self._enviar_dirigido(texto):
			return
		if self.enviar_mensaje(self.sesion_actual, texto, list(self._adjuntos), ahora=ahora):
			self.respuesta.Clear()
			self._adjuntos.clear()
			self.poner_estado("", 1)

	def _enviar_dirigido(self, texto: str) -> bool:
		"""Mientras dos sesiones hablan: «@Codex ...» o «Codex, ...» va a esa, aparte del relevo."""
		from app.ui.dialogos import dialogo_agentes

		dirigido = dialogo_agentes.a_quien_va(self, texto)
		if dirigido is None:
			return False
		claves, cuerpo = dirigido
		if not cuerpo.strip():
			avisos.anunciar(_("Escribe el mensaje después del nombre."), interrumpir=True)
			return True
		adjuntos = list(self._adjuntos)
		enviados = [clave for clave in claves if self.enviar_mensaje(clave, cuerpo, adjuntos, anunciar=False)]
		if enviados:
			self.respuesta.Clear()
			self._adjuntos.clear()
			self.poner_estado("", 1)
			filas = [self.fila_de(clave) for clave in enviados]
			nombres = _(" y ").join(f"«{fila.titulo}»" for fila in filas if fila is not None)
			avisos.anunciar(_("Enviado a {n}, aparte: esa contestación no se pasará a la otra sesión.").format(n=nombres),
				interrumpir=True)
		return True

	def enviar_mensaje(self, clave: str, texto: str, adjuntos: list[Adjunto] | None = None, ahora: bool = False,
			anunciar: bool = True, relevo: bool = False) -> bool:
		"""Envía ``texto`` a la sesión ``clave``.

		:param anunciar: ``False``: sin «Enviado» (lo anuncia quien llama).
		:param relevo: lo envía la conversación automática entre sesiones. Si no, y esa sesión está en una,
			el turno que abre se queda fuera del relevo.
		"""
		adjuntos = adjuntos or []
		con_creditos = False
		bloqueo = self.gestor.creditos(clave)
		if bloqueo is not None:
			con_creditos = self._decidir_creditos(clave, texto, bloqueo, relevo)
			if not con_creditos:
				return False
		ocupada = self.gestor.ocupada(clave)
		if ahora and ocupada and adjuntos:
			# «Enviar ahora» interrumpe y pasa solo texto: con adjuntos, el mensaje va a la cola.
			avisos.anunciar(_("Con archivos adjuntos no se puede enviar ahora; el mensaje queda en cola."), interrumpir=True)
			ahora = False
		aparte = False
		if not relevo and "_conversacion_sesiones" in self.__dict__:
			from app.ui.dialogos import dialogo_agentes

			# Antes de enviar: el fin de turno puede llegar enseguida.
			aparte = dialogo_agentes.apartar(self, clave, texto)
		try:
			# ``con_creditos`` y ``relevo`` solo si hacen falta: así vale con quien sustituya ``gestor.enviar`` (las pruebas).
			self.gestor.enviar(clave, texto, adjuntos, ahora=ahora and ocupada, **({"con_creditos": True} if con_creditos else {}),
				**({"relevo": True} if relevo else {}))
		except CreditosDeUso as error:
			# Ha cambiado entre la pregunta y el envío (otro turno lo acaba de pasar a créditos): no ha salido nada.
			if aparte:
				dialogo_agentes.retirar_aparte(self, clave)
			mostrar_mensaje(self, error.bloqueo.motivo, _("Créditos de uso"))
			return False
		except Exception as error:  # noqa: BLE001 - el error se explica al usuario y se registra
			log.exception("No se pudo enviar el mensaje")
			if aparte:
				dialogo_agentes.retirar_aparte(self, clave)
			mostrar_error(self, _("No se pudo enviar el mensaje: {e}").format(e=error), _("Enviar"))
			return False
		avisos.sonar("enviado")
		self._turnos.setdefault(clave, {}).update({"inicio": time.time(), "herramienta": "", "escribiendo": False})
		if clave not in self._tareas:
			self._tareas[clave] = self._tareas_de(clave)
		if clave == self.sesion_actual:
			ultimo = self.almacen.mensajes(clave, max(0, (self._mensajes[-1].id if self._mensajes and isinstance(self._mensajes[-1].id, int) else 0)))
			for guardado in ultimo:
				self.anadir_o_actualizar_mensaje(self._vista_de(guardado))
		if anunciar:
			if ocupada and not ahora:
				avisos.anunciar(_("En cola. Se enviará cuando el agente termine."), interrumpir=True)
			elif ahora and ocupada:
				avisos.anunciar(_("Enviado ahora."), interrumpir=True)
			elif self.opcion("anuncios.mis_mensajes", False):
				avisos.anunciar(_("Enviado: {t}").format(t=texto[:300]), interrumpir=True)
			else:
				avisos.anunciar(_("Enviado."), interrumpir=True)
		self.actualizar_barra_estado()
		return True

	def _decidir_creditos(self, clave: str, texto: str, bloqueo: Any, relevo: bool) -> bool:
		"""El mensaje se cobraría en créditos de uso: ``True`` si la persona elige enviarlo así (solo este mensaje).

		Nunca se recuerda la respuesta. El relevo entre sesiones no pregunta: no se manda con créditos y el texto
		se queda en el cuadro de respuesta con el motivo.
		"""
		fila = self.fila_de(clave)
		titulo = fila.titulo if fila is not None else ""
		if relevo:
			from app.ui.dialogos import dialogo_agentes

			dialogo_agentes.conservar(self, clave, texto, _("No se ha pasado el mensaje del relevo: {m}").format(m=bloqueo.motivo))
			return False
		if not bloqueo.preguntar:
			proveedor = self.gestor.proveedor(fila.proveedor) if fila is not None else None
			if (proveedor is not None and getattr(proveedor, "plan", None) == ""
					and self.gestor.estado_proveedor(fila.proveedor) is None):
				# Aún no se ha preguntado a Claude Code por el plan (acaba de arrancar): se pregunta ahora.
				avisos.anunciar(_("Comprobando tu plan de Claude antes de enviar con Fable. Vuelve a enviar el mensaje "
					"dentro de unos segundos."), interrumpir=True)
				self.en_segundo_plano(self.gestor.detectar, fila.proveedor, clave="detectar_" + fila.proveedor,
					al_terminar=lambda _estado: self._plan_comprobado(fila.proveedor))
				return False
			mostrar_mensaje(self, bloqueo.motivo, _("Créditos de uso"), icono=wx.ICON_WARNING)
			return False
		pregunta = bloqueo.motivo + " " + _("¿Enviar este mensaje a «{sesion}» con créditos de uso, cambiar de modelo o "
			"cancelar?").format(sesion=titulo)
		eleccion = elegir_opcion(self, pregunta, _("Créditos de uso"),
			# Sin letra de acceso: que nadie lo elija sin querer.
			[_("Usar créditos de uso"), _("Cambiar de &modelo")], cancelar_predeterminado=True)
		if eleccion == 0:
			return True
		if eleccion == 1:
			if clave != self.sesion_actual:
				self.abrir_sesion(clave, mover_foco=False)
			wx.CallAfter(self.accion_ajustes_sesion)
		else:
			avisos.anunciar(_("No se ha enviado. Tu mensaje sigue en el cuadro de respuesta."), interrumpir=True)
		return False

	def _plan_comprobado(self, proveedor: str) -> None:
		agente = self.gestor.proveedor(proveedor)
		plan = getattr(agente, "plan", "")
		if getattr(agente, "plan_incluye_fable", lambda: False)():
			avisos.anunciar(_("Tu plan de Claude incluye Fable: ya puedes enviar el mensaje."), interrumpir=True)
		elif plan:
			avisos.anunciar(_("Tu plan de Claude no incluye Fable: cambia de modelo en Opciones de la sesión "
				"(Control+Mayúsculas+O)."), interrumpir=True)
		else:
			avisos.anunciar(_("Claude Code no ha dicho qué plan tienes: no se enviarán mensajes con Fable. Cambia de modelo "
				"en Opciones de la sesión (Control+Mayúsculas+O)."), interrumpir=True)

	def accion_detener(self) -> None:
		if self.sesion_actual and not self.gestor.ocupada(self.sesion_actual):
			from app.ui.dialogos import dialogo_agentes

			# Parada mientras la otra sesión trabaja: Control+punto detiene la conversación entre sesiones.
			if dialogo_agentes.detener_si_participa(self, self.sesion_actual):
				return
			if self.gestor.cancelar_retenido(self.sesion_actual, "detener"):
				# El mensaje que esperaba a que se reiniciara el límite de uso ya no se volverá a enviar.
				avisos.anunciar(_("Cancelado: Ctrl+IA ya no volverá a enviar tu mensaje cuando se reinicie el límite de uso."),
					interrumpir=True)
				return
		if not self.sesion_actual or not self.gestor.ocupada(self.sesion_actual):
			if self.sesion_actual and self.gestor.desconectar(self.sesion_actual):
				# Estaba en línea para el control remoto: ya no se le puede escribir desde claude.ai hasta tu próximo mensaje.
				fila = self.fila_de(self.sesion_actual)
				avisos.anunciar(_("«{t}» está desconectada: el control remoto vuelve con tu próximo mensaje.").format(
					t=fila.titulo if fila else ""), interrumpir=True)
				return
			avisos.anunciar(_("El agente no está trabajando."), interrumpir=True)
			return
		retenido = self.gestor.retenido(self.sesion_actual) is not None
		self._callar_frases(self.sesion_actual)
		pendientes = self.gestor.detener(self.sesion_actual)
		if pendientes:
			actual = self.respuesta.GetValue()
			self.respuesta.SetValue("\n\n".join([*pendientes, actual]).strip())
			avisos.anunciar(ngettext("Deteniendo. {n} mensaje en cola vuelve al cuadro de respuesta.",
				"Deteniendo. {n} mensajes en cola vuelven al cuadro de respuesta.", len(pendientes)).format(n=len(pendientes)), interrumpir=True)
		else:
			avisos.anunciar(_("Deteniendo..."), interrumpir=True)
		if retenido:
			avisos.anunciar(_("Ya no se volverá a enviar tu mensaje cuando se reinicie el límite de uso."))

	def accion_responder(self) -> None:
		pendientes = self.gestor.solicitudes(self.sesion_actual) if self.sesion_actual else []
		if not pendientes:
			pendientes = self.gestor.solicitudes()
		if not pendientes:
			avisos.anunciar(_("Ningún agente está esperando una respuesta. Si te ha preguntado algo en su respuesta, "
				"contéstale en el cuadro de respuesta."), interrumpir=True)
			return
		clave, solicitud = pendientes[0]
		self._responder(clave, solicitud)

	def _responder(self, clave: str, solicitud: SolicitudPermiso) -> None:
		from app.ui.dialogos.solicitud import pedir_respuesta

		fila = self.fila_de(clave)
		if not solicitud.contexto:
			solicitud.contexto = self._texto_reciente.get(clave, "")
		respuesta = pedir_respuesta(self, solicitud, fila.titulo if fila else "")
		if respuesta is None:
			avisos.anunciar(_("Sin responder. El agente sigue esperando."))
			return
		conversacion = self.gestor.conversacion(clave, crear=False)
		antes = set(conversacion.ajustes.reglas_permitidas) if conversacion is not None else set()
		try:
			id_mensaje = self.gestor.responder(clave, solicitud.id, respuesta)
		except Exception as error:  # noqa: BLE001 - se explica y se registra
			log.exception("No se pudo responder al agente")
			mostrar_error(self, _("No se pudo enviar la respuesta: {e}").format(e=error))
			return
		if isinstance(id_mensaje, int) and id_mensaje:
			# El indicador de la fila pasa de «por responder» a lo que has respondido.
			self._refrescar_fila_mensaje(clave, id_mensaje)
		if conversacion is not None:
			nuevas = [r for r in conversacion.ajustes.reglas_permitidas if r not in antes]
			if nuevas:
				self._apuntar_fechas_reglas(clave, nuevas)
		elegida = next((o.etiqueta for o in solicitud.opciones if o.id == respuesta.opcion), respuesta.opcion)
		if solicitud.datos.get("pregunta_escrita"):
			# La pregunta estaba escrita en la respuesta: lo contestado va como tu siguiente mensaje.
			from app.services.preguntas_escritas import texto_respuesta

			texto = texto_respuesta(solicitud, respuesta.respuestas, respuesta.mensaje) if respuesta.opcion == "responder" else ""
			if texto and self.enviar_mensaje(clave, texto, anunciar=False):
				avisos.anunciar(_("Respuesta enviada como tu mensaje."), interrumpir=True)
			else:
				avisos.anunciar(_("Pregunta cerrada sin enviar nada."), interrumpir=True)
			return
		avisos.anunciar(_("Respondido: {o}.").format(o=elegida), interrumpir=True)
		restantes = self.gestor.solicitudes()
		if restantes:
			avisos.anunciar(_("Quedan {n} peticiones pendientes.").format(n=len(restantes)))

	# ------------------------------------------------------------------
	# Permisos de la sesión
	# ------------------------------------------------------------------

	def _apuntar_fechas_reglas(self, clave: str, reglas: list[str]) -> None:
		"""Guarda cuándo se permitió cada regla (en ``sesiones.extra``, sin tocar el esquema)."""
		sesion = self.almacen.sesion(clave)
		if sesion is None:
			return
		extra = dict(sesion.extra or {})
		fechas = dict(extra.get("reglas_fechas") or {})
		ahora = time.time()
		for regla in reglas:
			fechas.setdefault(regla, ahora)
		extra["reglas_fechas"] = fechas
		self.almacen.actualizar_sesion(clave, extra=extra)

	def accion_permisos_sesion(self) -> None:
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else self.fila_seleccionada()
		if fila is None or not fila.propia:
			mostrar_mensaje(self, _("Abre primero una sesión de Ctrl+IA. Las sesiones de otros programas son de solo lectura "
				"y no tienen permisos que cambiar aquí."), _("Permisos de la sesión"))
			return
		from app.ui.dialogos.permisos_sesion import ID_CAMBIAR_MODO, DialogoPermisosSesion

		sesion = self.almacen.sesion(fila.clave)
		proveedor = self.gestor.proveedor(fila.proveedor)
		if sesion is None:
			return
		conversacion = self.gestor.conversacion(fila.clave, crear=False)
		reglas = list(conversacion.ajustes.reglas_permitidas) if conversacion is not None else list(sesion.reglas)
		modos = proveedor.modos_permiso() if proveedor is not None else []
		modo_actual = conversacion.ajustes.modo_permiso if conversacion is not None else sesion.modo_permiso
		elegido = next((m for m in modos if m.id == modo_actual), None)
		if elegido is None and modos and not modo_actual:
			elegido = modos[0]
		nombre_modo = elegido.etiqueta if elegido else (modo_actual or _("Predeterminado del agente"))
		cuando = _("Lo que quites se aplica desde el próximo mensaje.")
		if fila.proveedor == "codex":
			cuando = _("Con Codex es Ctrl+IA quien contesta por ti: lo que quites se aplica en la siguiente petición. "
				"Las reglas guardadas en los archivos de Codex son suyas y se cambian en Codex.")
		dialogo = DialogoPermisosSesion(
			self, fila.titulo, nombre_agente(fila.proveedor), nombre_modo, elegido.ayuda if elegido else "", reglas,
			fechas=dict((sesion.extra or {}).get("reglas_fechas") or {}), cuando=cuando,
			trabajando=fila.proveedor != "codex" and self.gestor.ocupada(fila.clave),
			reglas_agente=self._reglas_del_agente(fila, modo_actual),
			decisiones=self._decisiones_revision(fila, modo_actual),
		)
		try:
			resultado = dialogo.ShowModal()
			cambiado, finales, fechas = dialogo.cambiado, list(dialogo.reglas), dict(dialogo.fechas)
		finally:
			dialogo.Destroy()
		if cambiado:
			self.quitar_reglas(fila.clave, finales, fechas)
		if resultado == ID_CAMBIAR_MODO:
			self.accion_ajustes_sesion()

	def _decisiones_revision(self, fila: FilaSesion, modo: str) -> str:
		"""Lo que Codex decidió sin preguntar en esta sesión; vacío si nunca ha usado la revisión automática."""
		if fila.proveedor != "codex":
			return ""
		from app.ui.dialogos.permisos_sesion import texto_decisiones

		texto = texto_decisiones(self.gestor.revisiones_automaticas(fila.clave))
		if not texto and str(modo).endswith("_auto"):
			return _("Codex todavía no ha decidido nada por su cuenta en esta sesión.")
		return texto

	def _reglas_del_agente(self, fila: FilaSesion, modo: str = "") -> str:
		"""Las reglas de la propia configuración del agente para la carpeta de la sesión, para leerlas."""
		try:
			if fila.proveedor == "claude":
				if fila.remota:
					return _("Esta sesión trabaja en otro equipo: sus reglas de Claude Code están allí y no se leen desde aquí.")
				from app.services.config_agentes import reglas_claude
				from app.ui.dialogos.permisos_sesion import describir_regla

				encontradas, ilegibles = reglas_claude.reglas_de(fila.carpeta)
				return reglas_claude.describir(encontradas, ilegibles, describir_regla)
			if fila.proveedor == "codex":
				if fila.remota:
					return _("Esta sesión trabaja en otro equipo: sus reglas de Codex están allí y no se leen desde aquí.")
				from app.services.config_agentes import reglas_codex

				reglas, ilegibles, otras = reglas_codex.reglas_de(reglas_codex.archivos_de_reglas(fila.carpeta))
				return reglas_codex.describir(reglas, ilegibles, otras, nunca_pregunta=modo == "sin_preguntas")
		except Exception:  # noqa: BLE001 - leer reglas ajenas nunca debe impedir abrir el diálogo
			log.warning("No se pudieron leer las reglas de la configuración del agente", exc_info=True)
			return _("No se han podido leer las reglas de la configuración del agente.")
		return ""

	def quitar_reglas(self, clave: str, reglas: list[str], fechas: dict[str, float]) -> None:
		"""Deja la sesión con solo ``reglas`` (en la base de datos y en la conversación viva)."""
		conversacion = self.gestor.conversacion(clave, crear=False)
		if conversacion is not None:
			# Se cambia la misma lista: Codex la consulta en cada petición.
			conversacion.ajustes.reglas_permitidas[:] = reglas
		sesion = self.almacen.sesion(clave)
		extra = dict(sesion.extra or {}) if sesion is not None else {}
		extra["reglas_fechas"] = {r: f for r, f in fechas.items() if r in reglas}
		self.almacen.actualizar_sesion(clave, reglas=list(reglas), extra=extra)
		log.info("Permisos de la sesión cambiados: quedan %d reglas", len(reglas))
		avisos.anunciar(_("Permisos guardados. Quedan {n} reglas en esta sesión.").format(n=len(reglas)) if reglas
			else _("Permisos guardados. No queda nada permitido más allá del modo de permisos."), interrumpir=True)

	# ------------------------------------------------------------------
	# Opciones de la sesión, estado y uso
	# ------------------------------------------------------------------

	def accion_ajustes_sesion(self) -> None:
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None or not fila.propia:
			mostrar_mensaje(self, _("Abre primero una sesión de Ctrl+IA. Las sesiones de otros programas no se pueden cambiar desde aquí."),
				_("Opciones de la sesión"))
			return
		from app.ui.dialogos.ajustes_sesion import DialogoAjustesSesion

		sesion = self.almacen.sesion(fila.clave)
		proveedor = self.gestor.proveedor(fila.proveedor)
		if sesion is None or proveedor is None:
			return
		dialogo = DialogoAjustesSesion(self, proveedor, sesion)
		try:
			if dialogo.ShowModal() != wx.ID_OK:
				return
			cambios = dialogo.cambios
		finally:
			dialogo.Destroy()
		if not cambios:
			return
		self.gestor.cambiar_ajustes(fila.clave, **cambios)
		elegidas = {clave: cambios[clave] for clave in ("modelo", "esfuerzo", "estilo") if clave in cambios}
		if elegidas:
			from app.ui.dialogos.nueva_sesion import recordar_opciones

			# La próxima sesión nueva con este agente propone lo último que elegiste.
			recordar_opciones(self.config, fila.proveedor, **elegidas)
		if "titulo" in cambios:
			fila.titulo = cambios["titulo"]
		if "modelo" in cambios:
			fila.modelo = cambios["modelo"]
		self.mostrar_sesiones(False)
		self.actualizar_titulo_ventana()
		self.actualizar_barra_estado()
		avisos.anunciar(_("Opciones guardadas. Se aplican desde el próximo mensaje."), interrumpir=True)

	def accion_herramientas_agente(self) -> None:
		"""Ctrl+Alt+H: lo que tiene cargado el agente de la sesión. Pregunta en segundo plano."""
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None or not fila.propia:
			mostrar_mensaje(self, _("Abre primero una sesión de Ctrl+IA: las de otros programas no se pueden consultar desde "
				"aquí."), _("Herramientas del agente"))
			return
		conversacion = self.gestor.conversacion(fila.clave)
		if conversacion is None:
			return
		avisos.anunciar(_("Preguntando a {a} qué tiene cargado...").format(a=nombre_agente(fila.proveedor)), interrumpir=True)

		def mostrar(inventario: Any) -> None:
			from app.services import inventario as modulo
			from app.ui.dialogo_texto import mostrar_texto

			if inventario is None:
				mostrar_mensaje(self, _("{a} no dice qué herramientas tiene cargadas.").format(a=nombre_agente(fila.proveedor)),
					_("Herramientas del agente"))
				return
			mostrar_texto(self, _("Herramientas del agente"), _("&Herramientas de la sesión:"),
				modulo.describir(inventario, fila.titulo), copiable=True)

		def fallo(error: BaseException) -> None:
			mostrar_error(self, _("No se ha podido saber qué tiene cargado el agente: {e}").format(e=error),
				_("Herramientas del agente"))

		self.en_segundo_plano(conversacion.inventario, al_terminar=mostrar, al_fallar=fallo, clave="inventario")

	def accion_servidores_mcp(self) -> None:
		"""Ctrl+Alt+M: estado de los servidores MCP de la sesión y qué hacer con ellos. Pregunta en segundo plano."""
		titulo = _("Servidores MCP de la sesión")
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None or not fila.propia:
			mostrar_mensaje(self, _("Abre primero una sesión de Ctrl+IA: las de otros programas no se pueden consultar desde "
				"aquí."), titulo)
			return
		conversacion = self.gestor.conversacion(fila.clave)
		if conversacion is None:
			return

		def mostrar(servidores: Any) -> None:
			from app.ui.dialogos.servidores_mcp import DialogoServidoresMcp

			if servidores is None:
				mostrar_mensaje(self, _("{a} no deja gestionar sus servidores desde Ctrl+IA. Su estado está en Sesión, «Herramientas "
					"del agente» (Control+Alt+H).").format(a=nombre_agente(fila.proveedor)), titulo)
				return
			dialogo = DialogoServidoresMcp(self, conversacion, servidores, self.en_segundo_plano)
			dialogo.ShowModal()
			dialogo.Destroy()

		def fallo(error: BaseException) -> None:
			mostrar_error(self, _("No se ha podido saber cómo están los servidores: {e}").format(e=error), titulo)

		self.en_segundo_plano(conversacion.servidores_mcp, al_terminar=mostrar, al_fallar=fallo, clave="servidores_mcp")

	def accion_estado_turno(self) -> None:
		if not self.sesion_actual:
			avisos.anunciar(_("No hay ninguna sesión abierta."), interrumpir=True)
			return
		fila = self.fila_de(self.sesion_actual)
		turno = self._turnos.get(self.sesion_actual, {})
		partes = []
		if self.gestor.ocupada(self.sesion_actual):
			partes.append(_("El agente está trabajando desde hace {d}.").format(d=duracion(time.time() - turno.get("inicio", time.time()))))
			if turno.get("herramienta"):
				partes.append(_("Última acción: {h}.").format(h=turno["herramienta"]))
		else:
			partes.append(_("Estado: {e}.").format(e=nombre_estado(fila.estado if fila else "inactiva")))
			if turno.get("duracion"):
				partes.append(_("El último turno duró {d}.").format(d=duracion(turno["duracion"])))
		actividad = self.gestor.actividad.resumen(self.sesion_actual)
		if actividad:
			partes.append(actividad + " " + _("Detalles con Control+Alt+A."))
		revisiones = self._recuento_revisiones(self.sesion_actual)
		if revisiones:
			partes.append(revisiones)
		conversacion = self.gestor.conversacion(self.sesion_actual, crear=False)
		if conversacion is not None:
			cola = getattr(conversacion, "_cola", None)
			if cola:
				partes.append(ngettext("{n} mensaje en cola.", "{n} mensajes en cola.", len(cola)).format(n=len(cola)))
			anadidos = getattr(conversacion, "anadidos_pendientes", 0)
			if anadidos:
				partes.append(_("{n} mensajes añadidos al turno, esperando a que el agente confirme que los ha recibido.").format(
					n=anadidos))
		pendientes = self.gestor.solicitudes(self.sesion_actual)
		if pendientes:
			partes.append(_("Te espera una respuesta: pulsa Control+Mayúsculas+A."))
		retenido = self.gestor.retenido(self.sesion_actual)
		if retenido is not None:
			from app.services.gestor import hora_reinicio

			partes.append(_("Tu último mensaje se volverá a enviar cuando se reinicie el límite de uso, a las {hora}. "
				"Control+punto lo cancela.").format(hora=hora_reinicio(retenido.reinicio)))
		from app.services.extraccion import resumen_tareas

		progreso = resumen_tareas(self._tareas_de(self.sesion_actual))
		if progreso:
			partes.append(progreso)
		frase_pr = self.frase_pr(fila) if fila is not None and hasattr(self, "frase_pr") else ""
		if frase_pr:
			partes.append(frase_pr)
		avisos.anunciar(" ".join(partes), interrumpir=True)

	# ------------------------------------------------------------------
	# Lista de tareas y hallazgos de revisión del agente
	# ------------------------------------------------------------------

	def _mensajes_para_listas(self, clave: str) -> list[MensajeVista]:
		"""La conversación entera con las acciones del agente (aunque estén ocultas en la lista)."""
		if clave.startswith("ctrlia:"):
			return [self._vista_de(m) for m in self.almacen.mensajes(clave)]
		if clave == self.sesion_actual:
			return self.mensajes_completos()
		return []

	def _tareas_de(self, clave: str) -> list[Any]:
		from app.services.extraccion import tareas

		try:
			return tareas(self._mensajes_para_listas(clave))
		except Exception:  # noqa: BLE001 - leer las tareas nunca debe romper la conversación
			log.exception("No se pudo leer la lista de tareas")
			return []

	def _revisar_tareas(self, clave: str, fila: FilaSesion | None, datos: dict[str, Any]) -> None:
		"""Si el agente acaba de dar tareas por hechas, lo dice (si está activado en Preferencias)."""
		from app.services.extraccion import anuncio_cambio_tareas, tareas_de_pasos

		despues = self._tareas_de(clave)
		if not despues and datos.get("pasos"):
			despues = tareas_de_pasos(datos["pasos"])
		antes = self._tareas.get(clave)
		self._tareas[clave] = despues
		if antes is None or not self.opcion("anuncios.tareas", False):
			return
		if self.opcion("anuncios.nivel", "completo") != "completo" or not self._debe_anunciar(clave):
			return
		texto = anuncio_cambio_tareas(antes, despues)
		if texto:
			# Sin interrumpir: nunca corta una respuesta que se esté leyendo.
			avisos.anunciar(self._prefijo(clave, fila) + texto)

	def _anunciar_hallazgos(self, clave: str, fila: FilaSesion | None) -> None:
		"""Al terminar un turno que ha informado de hallazgos de revisión: «Revisión: 5 hallazgos, 2 confirmados»."""
		from app.services.extraccion import hallazgos, resumen_hallazgos

		try:
			mensajes = self._mensajes_para_listas(clave)
			inicio = max((i for i, m in enumerate(mensajes) if m.rol == "usuario"), default=0)
			texto = resumen_hallazgos(hallazgos(mensajes[inicio:]))
		except Exception:  # noqa: BLE001 - un formato raro no debe romper el fin de turno
			log.exception("No se pudieron leer los hallazgos de la revisión")
			return
		if texto:
			avisos.anunciar(self._prefijo(clave, fila) + texto)

	def accion_limites(self) -> None:
		"""Herramientas, «Límites de uso de tus cuentas» (Ctrl+Mayús+Y): 5 horas y semana de cada agente."""
		avisos.anunciar(_("Preguntando tus límites a los agentes. Tarda unos segundos..."))

		def mostrar(resultados) -> None:
			from app.services import limites as servicio_limites
			from app.ui import visor_ayuda

			titulo = _("Límites de uso de tus cuentas")
			anterior = visor_ayuda._abiertos.get(titulo)
			if anterior:
				anterior.Close()  # el de la consulta anterior tiene datos viejos
			texto = servicio_limites.documento(resultados)
			contexto = self._contexto_para_limites()
			if contexto:
				texto += "\n\n" + contexto
			visor_ayuda.mostrar_documento(self, titulo, texto)

		self.en_segundo_plano(self.gestor.leer_limites_todos, al_terminar=mostrar, clave="limites")

	def _contexto_para_limites(self) -> str:
		"""El apartado «Contexto de la sesión abierta» del documento de límites (vacío sin sesión abierta)."""
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None:
			return ""
		uso = self.gestor.uso(fila.clave)
		usado, total = uso.get("contexto_usado"), uso.get("contexto_total")
		lineas = ["## " + _("Contexto de la sesión abierta: {t}").format(t=fila.titulo), ""]
		if usado and total:
			lineas.append(_("- {p} % usado ({u} de {t} unidades de texto). Quedan {q}.").format(
				p=round(100 * usado / total), u=usado, t=total, q=max(0, total - usado)))
		elif usado:
			lineas.append(_("- Contexto usado: {u} unidades de texto.").format(u=usado))
		else:
			lineas.append(_("- Todavía no hay datos de contexto: aparecen tras la primera respuesta."))
		if fila.modelo:
			lineas.append(_("- Modelo: {m}.").format(m=fila.modelo))
		return "\n".join(lineas)

	def accion_uso(self) -> None:
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else self.fila_seleccionada()
		if fila is None:
			avisos.anunciar(_("No hay ninguna sesión elegida."), interrumpir=True)
			return
		uso = self.gestor.uso(fila.clave)
		lineas = ["# " + _("Uso de «{t}»").format(t=fila.titulo), ""]
		usado, total = uso.get("contexto_usado"), uso.get("contexto_total")
		if usado and total:
			lineas.append(_("- Contexto: {p} % usado ({u} de {t} unidades de texto).").format(p=round(100 * usado / total), u=usado, t=total))
		elif usado:
			lineas.append(_("- Contexto usado: {u} unidades de texto.").format(u=usado))
		else:
			lineas.append(_("- Todavía no hay datos de contexto: aparecen tras la primera respuesta."))
		if uso.get("entrada") or uso.get("salida"):
			lineas.append(_("- Último turno: {e} de entrada y {s} de salida.").format(e=uso.get("entrada", 0), s=uso.get("salida", 0)))
		coste_turno = uso.get("coste_turno")
		if isinstance(coste_turno, (int, float)) and not isinstance(coste_turno, bool):
			lineas.append(_("- Coste equivalente de la última respuesta: {c} dólares.").format(c=_dolares(coste_turno)))
		if uso.get("coste"):
			lineas.append(_("- Coste equivalente acumulado de la sesión: {c} dólares (con suscripción no se te cobra "
				"aparte).").format(c=_dolares(uso["coste"])))
		from app.services import limites as servicio_limites

		cuenta = self.gestor.limites_cuenta(fila.proveedor)
		limites = self.gestor.limites(fila.proveedor)
		if cuenta is not None or limites:
			lineas.append("")
			lineas.append("## " + _("Límites de tu cuenta de {a}").format(a=nombre_agente(fila.proveedor)))
			if cuenta is not None:
				lineas += ["- " + linea for linea in servicio_limites.lineas(cuenta)]
			else:
				lineas += ["- " + str(datos.get("texto") or "") for datos in limites.values()]
		lineas.append("")
		lineas.append(_("Para preguntar ahora tus límites de 5 horas y semanales de todos los agentes: Herramientas, "
			"«Límites de uso de tus cuentas» (Control+Mayúsculas+Y)."))
		lineas.append("")
		lineas.append(_("Cuando el contexto se llena, el agente resume la conversación (la «compacta») y sigue trabajando. "
			"También puedes pedírselo con Sesión, «Compactar la conversación» (Control+Alt+K)."))
		from app.ui.visor_ayuda import _abiertos, mostrar_documento

		titulo = _("Uso de «{t}»").format(t=fila.titulo)

		def mostrar(desglose: Any = None) -> None:
			texto = list(lineas)
			if desglose:
				# En qué se va el contexto, parte por parte (Claude Code ``get_context_usage``).
				parte = ["", "## " + _("En qué se va el contexto"), ""]
				for nombre, tokens, nota in desglose:
					parte.append(_("- {n}: {t} unidades de texto{a}.").format(n=nombre, t=tokens, a=f" ({nota})" if nota else ""))
				texto[3:3] = parte + [""]  # tras la línea del contexto usado
			anterior = _abiertos.get(titulo)
			if anterior:
				anterior.Close()  # el de antes tiene datos viejos
			mostrar_documento(self, titulo, "\n".join(texto), forzar_texto=True)

		conversacion = self.gestor.conversacion(fila.clave, crear=False) if fila.propia else None
		proveedor = self.gestor.proveedor(fila.proveedor)
		if conversacion is not None and proveedor is not None and proveedor.capacidades.desglose_contexto:
			self.en_segundo_plano(conversacion.uso_contexto, al_terminar=mostrar,
				al_fallar=lambda error: (log.info("Sin desglose del contexto: %s", error), mostrar()), clave="uso_contexto")
			return
		mostrar()

	# ------------------------------------------------------------------
	# Palabras curiosas en la barra de estado (#314)
	# ------------------------------------------------------------------

	def _texto_escribiendo(self, agente: str) -> str:
		"""«Claude está escribiendo...» o, con la opción de Anuncios, «Claude: Cavilando…» (y arranca el cambio)."""
		if not self.opcion("anuncios.palabras_curiosas", False):
			self._texto_curioso = ""
			return _("{a} está escribiendo...").format(a=agente)
		from app.ui import palabras_curiosas

		self._palabra_curiosa = palabras_curiosas.siguiente(self._palabra_curiosa)
		self._agente_curioso = agente
		self._texto_curioso = _("{a}: {p}").format(a=agente, p=self._palabra_curiosa)
		if not self._temporizador_palabras.IsRunning():
			self._temporizador_palabras.Start(palabras_curiosas.INTERVALO_MS)
		return self._texto_curioso

	def _cambiar_palabra_curiosa(self) -> None:
		"""Cada pocos segundos, otra palabra; solo si la barra sigue diciendo la anterior (nada se pisa)."""
		if not self or getattr(self, "_saliendo", False):
			self._temporizador_palabras.Stop()
			return
		turno = self._turnos.get(self.sesion_actual) or {}
		barra = self.GetStatusBar()
		if (not self._texto_curioso or not turno.get("escribiendo") or barra is None
				or barra.GetStatusText(0) != self._texto_curioso):
			# Terminó, cambió de sesión o la barra ya dice otra cosa (una acción, el estado): se para.
			self._temporizador_palabras.Stop()
			self._texto_curioso = ""
			return
		self.poner_estado(self._texto_escribiendo(self._agente_curioso), 0)

	def estado_para_leer(self, texto: str) -> str:
		"""Lo que dice Alt+4 de la primera parte de la barra: nunca la palabra curiosa, sino «está escribiendo»."""
		if self._texto_curioso and texto == self._texto_curioso:
			return _("{a} está escribiendo...").format(a=self._agente_curioso)
		return texto

	def actualizar_barra_estado(self) -> None:
		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else None
		if fila is None:
			self.poner_estado(_("Ninguna sesión abierta"), 0)
			self.poner_estado("", 1)
			self.poner_estado("", 2)
			return
		estado = nombre_estado(fila.estado)
		if self.gestor.solicitudes(fila.clave):
			estado = _("Te necesita (Control+Mayúsculas+A)")
		self.poner_estado(_("{t}: {e}").format(t=fila.titulo, e=estado), 0)
		self.poner_estado(_("{a}, modelo {m}").format(a=nombre_agente(fila.proveedor), m=fila.modelo or _("predeterminado")), 1)
		uso = self.gestor.uso(fila.clave)
		usado, total = uso.get("contexto_usado"), uso.get("contexto_total")
		self.poner_estado(_("Contexto: {p} %").format(p=round(100 * usado / total)) if usado and total else "", 2)

	# ------------------------------------------------------------------
	# Eventos de los agentes
	# ------------------------------------------------------------------

	def _evento_desde_hilo(self, clave: str, evento: Evento) -> None:
		"""Receptor del gestor: llega desde hilos de fondo."""
		wx.CallAfter(self._al_evento_seguro, clave, evento)

	def _al_evento_seguro(self, clave: str, evento: Evento) -> None:
		if not self or self._saliendo:
			return
		try:
			self._al_evento(clave, evento)
		except Exception:  # noqa: BLE001 - un evento mal tratado no debe cerrar la ventana
			log.exception("Error al procesar el evento %s", evento.tipo)

	def _vista_de(self, guardado: Any) -> MensajeVista:
		return MensajeVista(guardado.rol, guardado.texto, guardado.fecha, guardado.detalle, guardado.herramienta,
			guardado.id, list(guardado.datos.get("cambios", [])), self.gestor.datos_para_vista(guardado.sesion, guardado.datos))

	def _refrescar_fila_mensaje(self, clave: str, id_mensaje: int) -> None:
		if clave != self.sesion_actual or not id_mensaje:
			return
		for guardado in self.almacen.mensajes(clave, id_mensaje - 1):
			if guardado.id == id_mensaje:
				from app.services.gestor import es_de_herramientas

				if es_de_herramientas(guardado.rol, guardado.datos) and not self.opcion("mensajes.herramientas", True):
					return
				self.anadir_o_actualizar_mensaje(self._vista_de(guardado))
				return

	def _debe_anunciar(self, clave: str) -> bool:
		return clave == self.sesion_actual or bool(self.opcion("anuncios.todas_las_sesiones", False))

	def _prefijo(self, clave: str, fila: FilaSesion | None) -> str:
		if clave == self.sesion_actual or fila is None:
			return ""
		return _("En «{t}»: ").format(t=fila.titulo)

	def _al_evento(self, clave: str, evento: Evento) -> None:
		tipo, datos = evento.tipo, evento.datos
		fila = self.fila_de(clave)
		agente = nombre_agente(fila.proveedor) if fila else _("El agente")
		turno = self._turnos.setdefault(clave, {"inicio": time.time(), "herramienta": "", "escribiendo": False})
		if datos.get("id_mensaje"):
			self._refrescar_fila_mensaje(clave, int(datos["id_mensaje"]))

		if tipo is TipoEvento.ESTADO:
			if fila is not None:
				fila.estado = str(datos.get("estado") or fila.estado)
				fila.actividad = time.time()
				self.mostrar_sesiones(False)
			if clave == self.sesion_actual:
				self.actualizar_barra_estado()
		elif tipo is TipoEvento.INICIADO:
			if fila is not None and datos.get("id_externo"):
				fila.id_externo = str(datos["id_externo"])
			if fila is not None and datos.get("modelo") and not fila.modelo:
				# Sin modelo elegido, se muestra el que el agente dice estar usando.
				fila.modelo = str(datos["modelo"])
				if clave == self.sesion_actual:
					self.actualizar_barra_estado()
		elif tipo is TipoEvento.TEXTO_PARCIAL:
			if clave == self.sesion_actual and not turno.get("escribiendo"):
				turno["escribiendo"] = True
				self.poner_estado(self._texto_escribiendo(agente), 0)
			self._leer_por_frases(clave, fila, datos.get("id"), evento.texto)
		elif tipo is TipoEvento.MENSAJE:
			turno["escribiendo"] = False
			self._texto_reciente[clave] = evento.texto
			if self._debe_anunciar(clave) and self.opcion("anuncios.nivel", "completo") == "completo":
				identificador = (clave, datos.get("id") or datos.get("id_mensaje"))
				lector = self._lectores_frases.pop(identificador, None)
				ya = self._anunciado.get(identificador, 0)
				if lector is not None:
					# Lo leído por frases ya se dijo: queda lo que faltaba (lo de después del último corte).
					ya = max(ya, lector.consumido)
				nuevo = evento.texto[ya:].strip()
				self._anunciado[identificador] = len(evento.texto)
				if nuevo:
					avisos.anunciar(self._prefijo(clave, fila) + self._para_voz(nuevo)[:MAX_ANUNCIO])
		elif tipo is TipoEvento.ACTIVIDAD:
			self._al_actividad(clave, fila, datos)
		elif tipo is TipoEvento.HERRAMIENTA:
			self._soltar_frases(clave, fila)
			from app.ui.textos_guardados import traducir

			# El texto de la herramienta puede venir en español porque se guarda así (ver textos_guardados).
			visible = traducir(evento.texto)
			turno["herramienta"] = visible
			if clave == self.sesion_actual:
				self.poner_estado(visible, 0)
			if self._debe_anunciar(clave) and self.opcion("anuncios.herramientas", False):
				avisos.anunciar(self._prefijo(clave, fila) + visible[:300])
		elif tipo is TipoEvento.HERRAMIENTA_FIN:
			self._texto_reciente.pop(clave, None)
			if datos.get("herramienta") in ("TaskCreate", "TaskUpdate", "TodoWrite"):
				self._revisar_tareas(clave, fila, datos)
		elif tipo is TipoEvento.PLAN:
			self._revisar_tareas(clave, fila, datos)
		elif tipo is TipoEvento.PERMISO:
			solicitud: SolicitudPermiso = datos["solicitud"]
			if not solicitud.contexto:
				# Agentes que no lo adjuntan: lo último que escribió desde su última acción.
				solicitud.contexto = self._texto_reciente.get(clave, "")
			if self._peticion_repetida(clave, solicitud):
				# Varias llamadas en paralelo a la misma herramienta: se avisa una vez; al responder
				# la primera con una regla, el agente retira las demás.
				if clave == self.sesion_actual:
					self.actualizar_barra_estado()
			else:
				self._avisar_peticion(clave, fila, agente, solicitud)
		elif tipo is TipoEvento.AVISO and datos.get("solicitud") is not None:
			self._avisar_peticion(clave, fila, agente, datos["solicitud"])
		elif tipo is TipoEvento.AVISO and datos.get("sugerencia"):
			self._poner_sugerencia(clave, str(datos["sugerencia"]))
		elif tipo is TipoEvento.AVISO and datos.get("devolver_texto"):
			self._texto_no_entregado(clave, fila, str(datos["devolver_texto"]), evento.texto, int(datos.get("id_anadido") or 0))
		elif tipo is TipoEvento.AVISO and datos.get("sin_confirmar"):
			self._mensaje_sin_confirmar(clave, fila, evento.texto, int(datos.get("id_anadido") or 0))
		elif tipo is TipoEvento.AVISO and datos.get("solo_estado"):
			if clave == self.sesion_actual:
				self.poner_estado(evento.texto, 0)
		elif tipo is TipoEvento.AVISO and datos.get("revision_automatica"):
			self._decision_revision(clave, fila, evento.texto, datos["revision_automatica"])
		elif tipo is TipoEvento.AVISO and datos.get("herramienta_ctrlia"):
			self._herramienta_ctrlia(clave, fila, agente, evento)
		elif tipo is TipoEvento.AVISO and datos.get("uso_extra"):
			# El agente gasta créditos de uso (DE PAGO, por encima del plan), o se ha detenido por eso: siempre se dice,
			# como aviso importante.
			avisos.sonar("limite")
			avisos.notificar(self._prefijo(clave, fila) + evento.texto, _("Créditos de uso"), padre=self)
			titulo = (_("{a}: detenido por los créditos de uso") if datos.get("creditos_detenido")
				else _("{a}: créditos de uso")).format(a=agente)
			avisos.notificacion_sistema(titulo, evento.texto[:200], al_pulsar=self._llevar_a(clave))
		elif tipo is TipoEvento.AVISO and datos.get("mensaje_retenido"):
			# Un límite de uso ha cortado el turno y Ctrl+IA lo seguirá solo: se dice siempre.
			avisos.sonar("limite")
			avisos.notificar(self._prefijo(clave, fila) + evento.texto, _("Límite de uso"), padre=self)
		elif tipo is TipoEvento.AVISO:
			if datos.get("mensaje_reenviado"):
				# El límite se ha reiniciado y el gestor ha vuelto a enviar el mensaje: se ve en la lista y cuenta el turno.
				self._refrescar_fila_mensaje(clave, int(datos["mensaje_reenviado"]))
				self._turnos.setdefault(clave, {}).update({"inicio": time.time(), "herramienta": "", "escribiendo": False})
				avisos.sonar("enviado")
			if datos.get("compactado"):
				avisos.sonar("compactado")
			if datos.get("servicio"):
				avisos.sonar("servicio")
			if datos.get("compactando") and clave == self.sesion_actual:
				self.poner_estado(evento.texto, 0)
			callar = datos.get("memoria_guardada") and self.opcion("anuncios.nivel", "completo") != "completo"
			if self._debe_anunciar(clave) and not datos.get("en_cola") and not callar:
				avisos.anunciar(self._prefijo(clave, fila) + evento.texto)
		elif tipo is TipoEvento.PERMISO_RETIRADO:
			if clave == self.sesion_actual:
				self.actualizar_barra_estado()
		elif tipo is TipoEvento.ERROR:
			avisos.sonar("error")
			avisos.notificar(self._prefijo(clave, fila) + evento.texto, _("Error de {a}").format(a=agente), padre=self)
			if self.opcion("notificaciones.modo", "te_necesita") != "nunca":
				avisos.notificacion_sistema(_("Error de {a}").format(a=agente), evento.texto[:200], al_pulsar=self._llevar_a(clave))
			if datos.get("sin_transcripcion"):
				wx.CallAfter(self.ofrecer_seguir_con_contexto, clave)
		elif tipo is TipoEvento.USO:
			self._comprobar_contexto(clave, fila)
			if clave == self.sesion_actual:
				self.actualizar_barra_estado()
		elif tipo is TipoEvento.LIMITES:
			porcentaje = int(datos.get("porcentaje") or 0)
			umbral = int(self.opcion("anuncios.aviso_limite", 90))
			marca = (fila.proveedor if fila else clave, str(datos.get("ventana")), porcentaje // 5)
			if umbral and porcentaje >= umbral and marca not in self._avisos_uso:
				self._avisos_uso.add(marca)
				avisos.sonar("limite")
				avisos.notificar(evento.texto, _("Límite de uso"), padre=self)
		elif tipo is TipoEvento.FIN_TURNO:
			self._al_fin_turno(clave, fila, agente, evento)
			self.pasar_a_app_claude_si_toca(clave, dict(evento.datos))
		if "_conversacion_sesiones" in self.__dict__:
			from app.ui.dialogos import dialogo_agentes

			# Después de lo de siempre: el aviso del turno siguiente va tras el de la respuesta.
			dialogo_agentes.al_evento(self, clave, evento)

	def _herramienta_ctrlia(self, clave: str, fila: FilaSesion | None, agente: str, evento: Evento) -> None:
		"""El agente ha usado una herramienta de Ctrl+IA (``herramientas_propias``); el aviso ya es un mensaje de sistema."""
		datos = evento.datos
		accion = datos.get("herramienta_ctrlia")
		texto = self._prefijo(clave, fila) + evento.texto
		if accion == "avisar":
			titulo = _("Aviso de {a}").format(a=agente)
			if datos.get("importante"):
				avisos.notificar(texto, titulo, padre=self)
			else:
				avisos.anunciar(texto)
			if not avisos.aplicacion_activa():
				avisos.sonar("permiso")
				avisos.notificacion_sistema(titulo, texto[:200], al_pulsar=self._llevar_a(clave))
		elif accion == "dar_por_terminada":
			avisos.anunciar(texto)
			if self.gestor.ocupada(clave):
				# Se aplica al acabar el turno: la actividad de este turno la volvería a activar.
				self.__dict__.setdefault("_terminar_al_acabar", set()).add(clave)
			else:
				self._terminar_por_agente(clave)
		elif accion == "renombrar_sesion":
			titulo_nuevo = str(datos.get("titulo") or "").strip()
			if titulo_nuevo and clave.startswith("ctrlia:"):
				self.gestor.renombrar(clave, titulo_nuevo)
				if fila is not None:
					fila.titulo = titulo_nuevo
				self.mostrar_sesiones(False)
				if clave == self.sesion_actual:
					self.actualizar_titulo_ventana()
					self.actualizar_barra_estado()
			avisos.anunciar(texto)
		elif accion in ("ocultar_sesion", "mostrar_sesion"):
			# Ya está guardado (lo hizo la herramienta): aquí solo se pone al día la lista, sin mover el foco.
			objetivo = self.fila_de(str(datos.get("sesion") or ""))
			if objetivo is not None:
				objetivo.oculta = accion == "ocultar_sesion"
				self.mostrar_sesiones(False)
			avisos.anunciar(texto)

	def _terminar_por_agente(self, clave: str) -> None:
		"""Da la sesión por terminada porque lo pidió su agente (como Control+D)."""
		if not self or getattr(self, "_saliendo", False):
			return
		self.__dict__.setdefault("_terminar_al_acabar", set()).discard(clave)
		self.gestor.marcar_terminada(clave, True)
		fila = self.fila_de(clave)
		if fila is not None:
			fila.terminada = True
			fila.no_leidas = 0
		self.mostrar_sesiones(False)

	def _texto_no_entregado(self, clave: str, fila: FilaSesion | None, texto: str, motivo: str, id_mensaje: int = 0) -> None:
		"""Un mensaje que el agente no recibió vuelve al cuadro de respuesta y sale de la lista (nunca se reenvía solo).

		Con la sesión cerrada, el texto espera en memoria y su mensaje guardado sigue,
		marcado «No entregado»: si se cierra el programa, es lo que queda de él.
		"""
		avisos.sonar("error")
		if clave == self.sesion_actual:
			self._devolver_al_cuadro(texto)
			if self.gestor.retirar_no_entregado(id_mensaje):
				self.quitar_mensaje_de_la_lista(id_mensaje)
			else:
				self._refrescar_fila_mensaje(clave, id_mensaje)
			avisos.anunciar(motivo, interrumpir=True)
			return
		self._devueltos.setdefault(clave, []).append((texto, id_mensaje))
		titulo = fila.titulo if fila else ""
		avisos.notificar(_("En «{t}»: {m} Al abrir la sesión lo encontrarás en el cuadro de respuesta.").format(t=titulo, m=motivo),
			_("Mensaje no entregado"), padre=self)

	def _mensaje_sin_confirmar(self, clave: str, fila: FilaSesion | None, motivo: str, id_mensaje: int) -> None:
		"""No se sabe si el agente lo recibió: sigue en la lista, marcado, sin volver al cuadro y sin reenviarse."""
		avisos.sonar("error")
		self._refrescar_fila_mensaje(clave, id_mensaje)
		if clave == self.sesion_actual:
			avisos.anunciar(motivo, interrumpir=True)
			return
		avisos.notificar(_("En «{t}»: {m}").format(t=fila.titulo if fila else "", m=motivo), _("Mensaje sin confirmar"), padre=self)

	def _decision_revision(self, clave: str, fila: FilaSesion | None, texto: str, revision: dict[str, Any]) -> None:
		"""Codex ha decidido una petición por sí mismo porque así lo eligió la persona.

		Lo permitido es rutina (un turno con 30 órdenes daba 30 anuncios y la respuesta quedaba
		enterrada): solo se dice con «Mostrar las herramientas» (Ctrl+T), como una acción más, y el Estado del
		turno da los recuentos. Lo que no se permitió se dice siempre, una vez y sin cortar lo que estés oyendo:
		el agente se queda sin hacer algo que quizá esperabas (se puede cambiar de modo y pedírselo otra vez).
		Todas siguen en Permisos de la sesión y en Listas, «Aprobaciones».
		"""
		if str(revision.get("estado") or "") == "approved":
			if self.opcion("mensajes.herramientas", True) and self._debe_anunciar(clave) \
					and self.opcion("anuncios.herramientas", False):
				avisos.anunciar(self._prefijo(clave, fila) + texto)
			return
		avisos.sonar("aviso")
		avisos.anunciar(self._prefijo(clave, fila) + texto)
		avisos.notificacion_sistema(_("Revisión automática de Codex"), texto[:200], al_pulsar=self._llevar_a(clave))

	def _recuento_revisiones(self, clave: str) -> str:
		"""«12 peticiones permitidas automáticamente. 1 no permitida.» de la revisión automática de Codex («» si no hubo)."""
		try:
			decisiones = self.gestor.revisiones_automaticas(clave)
		except Exception:  # noqa: BLE001 - el recuento es un extra del Estado del turno
			log.debug("No se pudieron contar las decisiones de la revisión automática", exc_info=True)
			return ""
		if not decisiones:
			return ""
		estados = [str((mensaje.datos.get("revision_automatica") or {}).get("estado") or "") for mensaje in decisiones]
		permitidas = sum(1 for e in estados if e == "approved")
		otras = len(estados) - permitidas
		partes = []
		if permitidas:
			partes.append(_("{n} peticiones permitidas automáticamente.").format(n=permitidas))
		if otras:
			partes.append(_("{n} no permitidas.").format(n=otras))
		return " ".join(partes)

	def _peticion_repetida(self, clave: str, solicitud: SolicitudPermiso) -> bool:
		"""Si esa sesión espera otra petición igual (misma herramienta y título) que ya se avisó."""
		# (sesión, id): Codex numera sus peticiones desde 0 en cada servidor.
		avisadas: set[tuple[str, str]] = self.__dict__.setdefault("_peticiones_avisadas", set())
		avisadas.intersection_update({(c, otra.id) for c, otra in self.gestor.solicitudes()})
		repetida = any(
			otra.id != solicitud.id and (clave, otra.id) in avisadas
			and otra.herramienta == solicitud.herramienta and otra.titulo == solicitud.titulo
			for _clave, otra in self.gestor.solicitudes(clave)
		)
		if not repetida:
			avisadas.add((clave, solicitud.id))
		return repetida

	def _avisar_peticion(self, clave: str, fila: FilaSesion | None, agente: str, solicitud: SolicitudPermiso) -> None:
		avisos.sonar("permiso")
		titulo = fila.titulo if fila else ""
		texto = _("{a} te necesita en «{s}»: {t}. Pulsa Control+Mayúsculas+A para responder.").format(
			a=agente, s=titulo, t=solicitud.titulo)
		avisos.notificar(texto, _("{a} te necesita").format(a=agente), padre=self)
		if self.opcion("notificaciones.modo", "te_necesita") != "nunca":
			avisos.notificacion_sistema(_("{a} te necesita").format(a=agente), "{s}: {t}".format(s=titulo, t=solicitud.titulo), al_pulsar=self._llevar_a(clave))
		if clave == self.sesion_actual:
			self.actualizar_barra_estado()

	# ------------------------------------------------------------------
	# La respuesta, para la voz: sin formato y por frases mientras llega
	# ------------------------------------------------------------------

	def _para_voz(self, texto: str) -> str:
		"""El texto del agente como se dice: sin marcas de Markdown y, si se pide, sin el código (Preferencias, Anuncios)."""
		if not self.opcion("anuncios.quitar_formato", True):
			return texto
		from app.services.frases import para_voz

		return para_voz(texto, self.opcion("anuncios.codigo_en_voz", "leer") == "avisar") or texto

	def _leer_por_frases(self, clave: str, fila: FilaSesion | None, identificador: Any, trozo: str) -> None:
		"""Con «Leer la respuesta mientras llega», dice cada frase en cuanto está completa."""
		if (not trozo or not self.opcion("anuncios.leer_mientras_llega", False) or not self._debe_anunciar(clave)
				or self.opcion("anuncios.nivel", "completo") != "completo"):
			return
		from app.services.frases import LectorFrases

		marca = (clave, identificador)
		lector = self._lectores_frases.get(marca)
		if lector is None:
			# Las frases salen siempre sin marcas de Markdown: a trozos, «**» o «|» solo estorban al oído.
			lector = self._lectores_frases[marca] = LectorFrases(self.opcion("anuncios.codigo_en_voz", "leer") == "avisar")
			lector.primera = True
		for frase in lector.anadir(trozo):
			# Sin interrumpir, como la respuesta entera: nunca corta lo que estés oyendo.
			avisos.anunciar(((self._prefijo(clave, fila) if lector.primera else "") + frase)[:MAX_ANUNCIO])
			lector.primera = False

	def _soltar_frases(self, clave: str, fila: FilaSesion | None) -> None:
		"""Lo que quedaba por decir de la respuesta (al empezar una herramienta o terminar el turno)."""
		for marca in [m for m in self._lectores_frases if m[0] == clave]:
			lector = self._lectores_frases[marca]
			resto = lector.terminar()
			if resto:
				avisos.anunciar(((self._prefijo(clave, fila) if lector.primera else "") + resto)[:MAX_ANUNCIO])
				lector.primera = False
			# El mensaje entero llegará después: ``_anunciado`` evita repetir lo ya dicho.
			self._anunciado[marca] = max(self._anunciado.get(marca, 0), lector.consumido)
			del self._lectores_frases[marca]

	def _callar_frases(self, clave: str) -> None:
		"""Se ha detenido: lo que faltaba por leer ya no se dice."""
		for marca in [m for m in self._lectores_frases if m[0] == clave]:
			lector = self._lectores_frases.pop(marca)
			lector.callar()
			self._anunciado[marca] = max(self._anunciado.get(marca, 0), lector.consumido)

	# ------------------------------------------------------------------
	# Actividad en segundo plano y sonido de «trabajando»
	# ------------------------------------------------------------------

	def _al_actividad(self, clave: str, fila: FilaSesion | None, datos: dict[str, Any]) -> None:
		"""Un subagente o una orden en segundo plano empieza, avanza o termina."""
		cambio = datos.get("_cambio")
		if cambio is None:
			return
		tarea = cambio.tarea
		anunciar = self._debe_anunciar(clave) and self.opcion("anuncios.actividad", True)
		if cambio.empezada:
			avisos.sonar("tarea_inicio")
			if anunciar:
				avisos.anunciar(self._prefijo(clave, fila) + _("Empieza: {t}.").format(t=tarea.nombre()))
		elif cambio.terminada:
			avisos.sonar("tarea_fin" if tarea.estado == "completada" else "error" if tarea.estado == "fallida" else "detenido")
			if anunciar:
				textos = {"completada": _("Ha terminado: {t}."), "fallida": _("Ha fallado: {t}."), "detenida": _("Se ha detenido: {t}.")}
				avisos.anunciar(self._prefijo(clave, fila) + textos.get(tarea.estado, textos["completada"]).format(t=tarea.nombre()))
		elif tarea.en_marcha and tarea.paso and clave == self.sesion_actual:
			self.poner_estado(_("{t}: {p}").format(t=tarea.nombre(), p=tarea.paso), 0)

	def _latido_trabajando(self) -> None:
		"""Cada pocos segundos, un toque suave mientras el agente de la sesión abierta trabaja sin pedirte nada."""
		if not self or getattr(self, "_saliendo", False):
			return
		clave = self.sesion_actual
		if not clave or not avisos.sonido_activo("trabajando"):
			return
		if not self.gestor.ocupada(clave) or self.gestor.solicitudes(clave):
			return
		turno = self._turnos.get(clave) or {}
		ahora = time.time()
		intervalo = max(2, int(self.opcion("sonidos.segundos_trabajando", 10) or 10))
		if ahora - float(turno.get("inicio") or ahora) < intervalo or ahora - self._ultimo_latido < intervalo:
			return
		if avisos.segundos_desde_ultimo_sonido() < 1.5:
			return  # un sonido que acaba de empezar no se corta (Windows solo suena uno a la vez)
		self._ultimo_latido = ahora
		avisos.sonar("trabajando")

	def _llevar_a(self, clave: str):
		"""Lo que hace pulsar una notificación de Windows: trae Ctrl+IA y abre la sesión que avisó."""

		def ir() -> None:
			if not self or getattr(self, "_saliendo", False):
				return
			self.restaurar()
			if clave != self.sesion_actual and self.fila_de(clave) is not None:
				self.abrir_sesion(clave)
			if self.gestor.solicitudes(clave):
				wx.CallLater(700, avisos.anunciar, _("Te espera una respuesta: pulsa Control+Mayúsculas+A."), True)

		return lambda: wx.CallAfter(ir)

	def _comprobar_contexto(self, clave: str, fila: FilaSesion | None) -> None:
		uso = self.gestor.uso(clave)
		usado, total = uso.get("contexto_usado"), uso.get("contexto_total")
		umbral = int(self.opcion("anuncios.aviso_contexto", 80))
		if not (usado and total and umbral):
			return
		porcentaje = round(100 * usado / total)
		marca = (clave, "contexto", 1)
		if porcentaje >= umbral and marca not in self._avisos_uso:
			self._avisos_uso.add(marca)
			avisos.notificar(_("{p} % del contexto de «{t}» usado. Cuando se llene, el agente resumirá la conversación.").format(
				p=porcentaje, t=fila.titulo if fila else ""), _("Contexto"), padre=self)

	def _al_fin_turno(self, clave: str, fila: FilaSesion | None, agente: str, evento: Evento) -> None:
		datos = evento.datos
		turno = self._turnos.get(clave, {})
		turno["escribiendo"] = False
		if datos.get("interrumpido"):
			self._callar_frases(clave)
		else:
			self._soltar_frases(clave, fila)
		if turno.get("inicio"):
			# «Hecho en 12 segundos»: en el Estado del turno y en la barra de estado.
			turno["duracion"] = time.time() - float(turno["inicio"])
			turno["fin"] = time.time()
		self._texto_reciente.pop(clave, None)
		correcto = bool(datos.get("correcto"))
		if datos.get("interrumpido"):
			avisos.anunciar(self._prefijo(clave, fila) + _("{a} se ha detenido.").format(a=agente))
		elif (not correcto and clave == self.sesion_actual and fila is not None and fila.propia
				and self.gestor.retenido(clave) is None):
			# Si espera al reinicio del límite de uso, ya se ha dicho que Ctrl+IA lo volverá a enviar.
			avisos.anunciar(_("Tu mensaje sigue en la conversación. Para repetirlo, elige «Volver a enviar» en su menú "
				"contextual de la lista de mensajes."))
		elif correcto:
			avisos.sonar("respuesta")
			nivel = self.opcion("anuncios.nivel", "completo")
			if nivel == "resumen" or (nivel == "completo" and not self._debe_anunciar(clave)):
				avisos.anunciar(_("{a} ha respondido en «{t}».").format(a=agente, t=fila.titulo if fila else ""))
			if self.opcion("notificaciones.modo", "te_necesita") == "todas":
				avisos.notificacion_sistema(_("{a} ha terminado").format(a=agente), fila.titulo if fila else "", al_pulsar=self._llevar_a(clave))
			if nivel != "silencio" and self._debe_anunciar(clave):
				self._anunciar_hallazgos(clave, fila)
		if fila is not None and not datos.get("interrumpido"):
			# Detenido por ti: ni sube en la lista ni cuenta como respuesta nueva.
			if clave != self.sesion_actual:
				fila.no_leidas += 1
			fila.actividad = time.time()
		if clave == self.sesion_actual:
			self.actualizar_barra_estado()
		if clave in self.__dict__.get("_terminar_al_acabar", ()):
			# El agente la dio por terminada durante el turno: después de su última actividad.
			self.mas_tarde(1500, self._terminar_por_agente, clave)
		self.mas_tarde(400, self.refrescar_sesiones)

	# ------------------------------------------------------------------
	# Mensaje sugerido por el agente (Claude ``prompt_suggestion``)
	# ------------------------------------------------------------------

	def _poner_sugerencia(self, clave: str, texto: str) -> None:
		"""Pone en el cuadro de respuesta, seleccionado entero, el siguiente mensaje que sugiere el agente.

		Solo en la sesión abierta y con el cuadro vacío, sin adjuntos ni texto devuelto que esperar: nunca sustituye
		lo que hayas escrito. Escribir lo sustituye y Control+Intro lo envía.
		"""
		texto = normalizar_saltos(texto).strip()
		if (not texto or clave != self.sesion_actual or self.respuesta.GetValue().strip() or self._adjuntos
				or self._devueltos.get(clave)):
			return
		self.__dict__["_sugerencia"] = (clave, texto)
		# Sin evento de texto: no es un dictado que leer.
		self.respuesta.ChangeValue(texto)
		self._valor_respuesta = texto
		self.respuesta.SetSelection(-1, -1)
		avisos.anunciar(_("Mensaje sugerido en el cuadro de respuesta."))

	def seleccionar_sugerencia(self) -> bool:
		"""Al ir al cuadro de respuesta con un mensaje sugerido sin tocar: se selecciona entero. ``True`` si lo había."""
		sugerencia = self.__dict__.get("_sugerencia")
		if not sugerencia or self.respuesta.GetValue() != sugerencia[1] or sugerencia[0] != self.sesion_actual:
			return False
		self.respuesta.SetSelection(-1, -1)
		return True

	def _quitar_sugerencia_ajena(self) -> None:
		"""Al cambiar de sesión, el mensaje sugerido para otra (sin tocar) sale del cuadro: no es para esta."""
		sugerencia = self.__dict__.get("_sugerencia")
		if not sugerencia or sugerencia[0] == self.sesion_actual:
			return
		del self.__dict__["_sugerencia"]
		if self.respuesta.GetValue() == sugerencia[1]:
			self.respuesta.ChangeValue("")
			self._valor_respuesta = ""
