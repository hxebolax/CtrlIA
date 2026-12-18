"""Contrato común de los agentes de IA (Claude Code, Codex, Antigravity, ACP...).

Ctrl+IA no habla con ningún modelo directamente: lanza en local el programa
oficial de cada agente con la sesión que el usuario ya tiene iniciada y
conversa con él por su protocolo de línea de comandos. Cada agente se adapta
a este módulo, de modo que la interfaz solo conoce tres cosas:

- :class:`Proveedor`: un agente instalable (detectarlo, sus modelos, sus
  modos de permiso) y la fábrica de conversaciones.
- :class:`Conversacion`: una sesión viva con ese agente (enviar, detener,
  responder a un permiso, cerrar).
- :class:`Evento`: todo lo que la conversación cuenta mientras trabaja.

Reglas que cumplen TODAS las implementaciones:

- Los eventos se emiten desde hilos de fondo; quien los recibe (la interfaz)
  es responsable de volver al hilo principal con ``wx.CallAfter``.
- Una petición de permiso nunca se responde sola por tiempo agotado: espera
  al usuario. Si la conversación se detiene, se retira con
  ``PERMISO_RETIRADO``.
- Un mensaje cuyo envío quedó en duda nunca se reenvía automáticamente.
- Ningún módulo de este paquete importa wx.
"""

from __future__ import annotations

import enum
import logging
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)


#: Códigos de salida de Windows que tienen explicación (se comparan sin signo).
CODIGOS_WINDOWS = {
	0x40010004: N_("Windows lo cerró al apagarse, reiniciarse o cerrar la sesión"),
	0xC000013A: N_("se cerró con Control+C o al cerrar su ventana"),
	0xC0000005: N_("falló por un error de memoria del propio programa"),
	0xC00000FD: N_("falló por desbordamiento de pila del propio programa"),
	0xC0000409: N_("falló de forma grave y Windows lo detuvo"),
}


def texto_codigo(codigo: object) -> str:
	"""«1073807364: Windows lo cerró al apagarse…» si el código tiene explicación; si no, el número tal cual."""
	if isinstance(codigo, int):
		explicacion = CODIGOS_WINDOWS.get(codigo & 0xFFFFFFFF)
		if explicacion:
			return "{0}: {1}".format(codigo, _(explicacion))
	return str(codigo)


class TipoEvento(enum.StrEnum):
	"""Clases de evento que una conversación puede emitir."""

	#: El agente ha arrancado; ``datos``: ``id_externo``, ``modelo``, ``modo``.
	INICIADO = "iniciado"
	#: Trozo de texto de la respuesta que se está escribiendo; ``datos["id"]``.
	TEXTO_PARCIAL = "texto_parcial"
	#: Mensaje completo del asistente (fuente autorizada); ``datos["id"]``.
	MENSAJE = "mensaje"
	#: Razonamiento visible del modelo (solo si el agente lo publica).
	RAZONAMIENTO = "razonamiento"
	#: Empieza una herramienta; ``datos``: ``herramienta``, ``detalle``, ``id``.
	HERRAMIENTA = "herramienta"
	#: Termina una herramienta; ``datos``: ``herramienta``, ``salida``, ``error``, ``id``.
	HERRAMIENTA_FIN = "herramienta_fin"
	#: Cambio de un archivo; ``datos``: ``ruta``, ``tipo``, ``diff``.
	ARCHIVO = "archivo"
	#: El agente pide permiso o pregunta algo; ``datos["solicitud"]``.
	PERMISO = "permiso"
	#: Una solicitud ya no necesita respuesta; ``datos["id"]``.
	PERMISO_RETIRADO = "permiso_retirado"
	#: Plan o lista de tareas actualizada; ``datos["pasos"]`` = [(texto, estado)].
	PLAN = "plan"
	#: Consumo; ``datos``: ``entrada``, ``salida``, ``contexto_usado``, ``contexto_total``, ``coste``.
	USO = "uso"
	#: Límites de la cuenta; ``datos``: ``porcentaje``, ``ventana``, ``reinicio``.
	LIMITES = "limites"
	#: Comandos de barra disponibles; ``datos["comandos"]`` = [(nombre, descripción)].
	COMANDOS = "comandos"
	#: Aviso informativo (acción denegada, contexto compactado, reintento...).
	AVISO = "aviso"
	#: Error que el usuario debe conocer.
	ERROR = "error"
	#: Cambio de estado (``Estado``) en ``datos["estado"]``.
	ESTADO = "estado"
	#: Fin del turno; ``datos``: ``correcto``, ``interrumpido``, ``resumen``.
	FIN_TURNO = "fin_turno"
	#: Algo que corre junto a la conversación (subagente, orden en segundo plano...): ver :data:`CAMPOS_ACTIVIDAD`.
	ACTIVIDAD = "actividad"


#: Campos de ``datos`` de un evento ``ACTIVIDAD``.
#: Cada evento trae solo lo que cambia; la interfaz (``services/actividad.py``) los acumula por ``id``.
#:
#: - ``id`` (obligatorio): identificador estable de la tarea dentro de la sesión (``task_id`` de Claude Code,
#:   ``processId`` o hilo hijo de Codex).
#: - ``clase``: ``"subagente"``, ``"orden"`` (una orden o shell en segundo plano) u ``"otra"``.
#: - ``estado``: ``"en_marcha"``, ``"completada"``, ``"fallida"`` o ``"detenida"``.
#: - ``titulo``: lo que hace, en una línea (``description``).
#: - ``tipo_agente``: tipo del subagente (``general-purpose``, uno propio...).
#: - ``encargo``: lo que se le pidió (``prompt``).
#: - ``orden``: la orden de una ``"orden"``.
#: - ``paso``: lo que hace ahora (sustituye al anterior).
#: - ``paso_nuevo``: un paso que se añade a su historial («Lee x.py», «Dice: ...», «Resultado: ...»).
#: - ``salida``: trozo de salida que se añade (las órdenes); ``archivo_salida``: archivo donde escribe su salida.
#: - ``tokens``, ``usos_herramientas``, ``duracion_ms``: números, si el agente los da.
#: - ``resumen``: su resumen final.
#: - ``segundo_plano``: si corre en segundo plano (la conversación sigue sin esperarla).
#: - ``detenible``: si ``Conversacion.detener_tarea`` puede pararla.
CAMPOS_ACTIVIDAD = ("id", "clase", "estado", "titulo", "tipo_agente", "encargo", "orden", "paso", "paso_nuevo",
	"salida", "archivo_salida", "tokens", "usos_herramientas", "duracion_ms", "resumen", "segundo_plano", "detenible")

#: Claves de ``datos`` de un ``AVISO`` que la interfaz trata de forma especial (además de las que ya existían):
#:
#: - ``servicio=True``: problema del servicio del agente (reintentos, sobrecarga); suena «problema del servicio».
#: - ``uso_extra=True``: el agente está gastando uso adicional DE PAGO (Claude ``isUsingOverage``): aviso importante.
#: - ``modo_cambiado="<id del modo>"``: el agente ha cambiado su modo de permisos por su cuenta (al aprobar un plan,
#:   EnterPlanMode...); el gestor lo guarda en la sesión.
#: - ``modelo_cambiado="<modelo>"``: el turno sigue con otro modelo (``model_fallback``).
#: - ``compactando=True``: empieza a compactar la conversación; ``compactado=True``: ha terminado.
#: - ``memoria_guardada=True``: el agente ha guardado algo en su memoria (solo se dice con la narración completa).
#: - ``detalle_tecnico="..."``: lo que dijo el agente tal cual (también en ``ERROR``), para leerlo con Intro.
#: - ``limite_alcanzado=True`` (también en ``ERROR``): un límite de uso ha cortado el turno; ``reinicio`` es la hora
#:   (segundos desde 1970) a la que se reinicia, si el agente la da. El gestor guarda el mensaje y lo vuelve a enviar
#:   entonces (``agentes.seguir_al_reiniciar_limite``).
#: - ``creditos_detenido=True``: el turno se ha detenido porque iba a cobrarse en créditos de uso (Claude).
#: - ``sugerencia="..."``: el siguiente mensaje que sugiere el agente (Claude ``prompt_suggestion``); no se guarda.
#: - ``plan_sin_empezar=True``: la persona ha aprobado el plan, pero el agente no debe empezarlo todavía.
#: - ``no_enviado_creditos=True`` con ``devolver_texto``: un mensaje en cola no ha salido porque se cobraría en
#:   créditos de uso; vuelve al cuadro de respuesta.
AVISOS_ESPECIALES = ("servicio", "uso_extra", "modo_cambiado", "modelo_cambiado", "compactando", "compactado",
	"memoria_guardada", "detalle_tecnico", "limite_alcanzado", "creditos_detenido", "sugerencia", "plan_sin_empezar",
	"no_enviado_creditos")


class Estado(enum.StrEnum):
	"""Estado de una conversación tal como lo ve el usuario."""

	INACTIVA = "inactiva"
	TRABAJANDO = "trabajando"
	ESPERANDO_USUARIO = "esperando"
	SEGUNDO_PLANO = "segundo_plano"
	ERROR = "error"
	CERRADA = "cerrada"


#: Texto en español de cada estado (para listas y anuncios). Se traduce con ``_()`` al mostrarlo.
NOMBRES_ESTADO: dict[Estado, str] = {
	Estado.INACTIVA: N_("Inactiva"),
	Estado.TRABAJANDO: N_("Trabajando"),
	Estado.ESPERANDO_USUARIO: N_("Te necesita"),
	Estado.SEGUNDO_PLANO: N_("Trabajo en segundo plano"),
	Estado.ERROR: N_("Error"),
	Estado.CERRADA: N_("Cerrada"),
}


@dataclass(slots=True)
class Evento:
	"""Algo que ha pasado en una conversación."""

	tipo: TipoEvento
	texto: str = ""
	datos: dict[str, Any] = field(default_factory=dict)


class ClaseOpcion(enum.StrEnum):
	"""Qué significa cada botón de una petición de permiso."""

	PERMITIR = "permitir"
	PERMITIR_SESION = "permitir_sesion"
	PERMITIR_SIEMPRE = "permitir_siempre"
	DENEGAR = "denegar"
	DENEGAR_SIEMPRE = "denegar_siempre"
	CANCELAR = "cancelar"


@dataclass(slots=True)
class OpcionPermiso:
	"""Una respuesta posible a una petición de permiso."""

	id: str
	etiqueta: str
	clase: ClaseOpcion
	ayuda: str = ""


@dataclass(slots=True)
class Pregunta:
	"""Pregunta del agente al usuario (con opciones o de respuesta libre)."""

	id: str
	texto: str
	encabezado: str = ""
	opciones: list[tuple[str, str]] = field(default_factory=list)
	multiple: bool = False
	admite_otra: bool = True
	secreta: bool = False
	#: Vista previa de cada opción (un borrador, código...), en el mismo orden; «» si no tiene.
	vistas_previas: list[str] = field(default_factory=list)


class TipoSolicitud(enum.StrEnum):
	HERRAMIENTA = "herramienta"
	PREGUNTA = "pregunta"
	PLAN = "plan"


@dataclass(slots=True)
class SolicitudPermiso:
	"""Petición del agente que espera una decisión del usuario."""

	id: str
	tipo: TipoSolicitud
	titulo: str
	detalle: str = ""
	herramienta: str = ""
	opciones: list[OpcionPermiso] = field(default_factory=list)
	preguntas: list[Pregunta] = field(default_factory=list)
	plan: str = ""
	datos: dict[str, Any] = field(default_factory=dict)
	#: Lo que el agente escribió justo antes de preguntar (un borrador, un plan...).
	contexto: str = ""
	#: Id de la opción inofensiva cuando no es la primera que deniega (un plan: «Seguir planificando»).
	predeterminada: str = ""

	def opcion_segura(self) -> OpcionPermiso | None:
		"""La opción que no hace nada peligroso (botón por defecto del diálogo)."""
		if self.predeterminada:
			elegida = next((o for o in self.opciones if o.id == self.predeterminada), None)
			if elegida is not None and elegida.clase in (ClaseOpcion.DENEGAR, ClaseOpcion.CANCELAR, ClaseOpcion.DENEGAR_SIEMPRE):
				return elegida
		for clase in (ClaseOpcion.DENEGAR, ClaseOpcion.CANCELAR, ClaseOpcion.DENEGAR_SIEMPRE):
			for opcion in self.opciones:
				if opcion.clase is clase:
					return opcion
		return None


@dataclass(slots=True)
class RespuestaPermiso:
	"""Lo que el usuario decidió ante una :class:`SolicitudPermiso`."""

	opcion: str
	mensaje: str = ""
	respuestas: dict[str, list[str]] = field(default_factory=dict)


@dataclass(slots=True)
class OpcionLista:
	"""Elemento de un desplegable (modelo, esfuerzo, modo de permisos)."""

	id: str
	etiqueta: str
	ayuda: str = ""


@dataclass(slots=True)
class AjustesSesion:
	"""Cómo se abre o se continúa una conversación."""

	carpeta: Path
	modelo: str = ""
	esfuerzo: str = ""
	modo_permiso: str = ""
	titulo: str = ""
	#: Identificador de la conversación en el propio agente (para retomarla).
	id_externo: str = ""
	#: Si no está vacío, se crea una conversación nueva copiando esta.
	bifurcar_de: str = ""
	#: Reglas «permitir durante esta sesión» ya concedidas.
	reglas_permitidas: list[str] = field(default_factory=list)
	#: Opciones propias de cada agente. Claves comunes (ver ``Capacidades``):
	#:
	#: - ``instrucciones``: instrucciones de la sesión (texto, como mucho :data:`MAX_INSTRUCCIONES` caracteres).
	#: - ``carpetas_adicionales``: otras carpetas en las que puede trabajar (nunca una unidad entera).
	#: - ``cortar_en``: con ``bifurcar_de``, ``{"modo": "bifurcar"|"reintentar", "ancla": "..."}``: la sesión nueva
	#:   recuerda la de origen solo hasta ese mensaje. ``ancla`` es la de ``datos["ancla"]`` del mensaje (Claude:
	#:   ``uuid`` del registro; Codex: ``"<turnId>:<itemId>"``). «bifurcar» incluye el mensaje; «reintentar», que se
	#:   hace sobre un mensaje TUYO, corta justo antes de él.
	extra: dict[str, Any] = field(default_factory=dict)


#: Máximo de caracteres de ``extra["instrucciones"]``.
MAX_INSTRUCCIONES = 8000


@dataclass(slots=True)
class Adjunto:
	"""Archivo que acompaña a un mensaje."""

	ruta: Path
	tipo_mime: str = ""

	@property
	def es_imagen(self) -> bool:
		return self.tipo_mime.startswith("image/")


@dataclass(slots=True)
class EstadoProveedor:
	"""Resultado de detectar un agente en el equipo."""

	disponible: bool
	ruta: str = ""
	version: str = ""
	mensaje: str = ""
	sesion_iniciada: bool | None = None
	cuenta: str = ""
	#: Plan de la suscripción, tal como lo da el agente (Claude ``subscriptionType``: «max», «pro»...); «» si no se sabe.
	plan: str = ""


@dataclass(slots=True)
class BloqueoCreditos:
	"""Un mensaje a esa sesión se cobraría en créditos de uso, por encima de lo que incluye el plan.

	:param preguntar: ``True``: se puede enviar si la persona elige usar créditos de uso (vale solo para ese
		mensaje); ``False``: no se envía (el plan no incluye ese modelo, o no se sabe).
	:param motivo: explicación para la persona.
	:param modelo: nombre del modelo para la persona («Fable»).
	"""

	preguntar: bool
	motivo: str
	modelo: str = ""


@dataclass(slots=True)
class Capacidades:
	"""Qué sabe hacer un agente (la interfaz oculta lo que no aplica)."""

	adjuntar_imagenes: bool = False
	adjuntar_archivos: bool = True
	bifurcar: bool = False
	permisos_interactivos: bool = True
	cambiar_modelo_en_marcha: bool = True
	comandos_barra: bool = False
	enviar_ahora: bool = False
	#: Puede recibir un mensaje dentro del turno en marcha sin detenerlo.
	anadir_al_turno: bool = False
	#: Carga las skills del catálogo como habilidades propias (si no, se le presentan en el mensaje).
	skills_nativas: bool = False
	leer_historial_externo: bool = False
	#: ``Conversacion.compactar`` resume la conversación para liberar contexto.
	compactar: bool = False
	#: ``Conversacion.detener_tarea`` para una sola tarea en segundo plano (subagente u orden).
	detener_tareas: bool = False
	#: ``Conversacion.mandar_al_fondo`` pasa a segundo plano lo que bloquea el turno (el Ctrl+B de Claude Code).
	mandar_al_fondo: bool = False
	#: ``Proveedor.preguntar_aparte``: una pregunta rápida sobre la sesión que no se añade a ella.
	preguntar_aparte: bool = False
	#: Sabe empezar una conversación nueva que recuerda otra solo hasta un mensaje (``extra["cortar_en"]``).
	bifurcar_en_mensaje: bool = False
	#: Admite ``extra["instrucciones"]`` (instrucciones de la sesión) y ``extra["carpetas_adicionales"]``.
	instrucciones_sesion: bool = False
	#: ``Conversacion.uso_contexto`` da el desglose del contexto por partes.
	desglose_contexto: bool = False


ReceptorEventos = Callable[[Evento], None]

#: Lo que se dice de un mensaje añadido al turno que el agente no ha confirmado (``AVISO`` con ``sin_confirmar``).
#: Se traduce con ``_()`` al usarlo.
NOTA_SIN_CONFIRMAR = N_("Sigue en la conversación, marcado «Sin confirmar»: revisa lo que responda antes de enviarlo otra vez. "
	"Ctrl+IA no lo reenviará.")


class Conversacion(ABC):
	"""Sesión viva con un agente. Todos los métodos son seguros desde la interfaz."""

	def __init__(self, ajustes: AjustesSesion, al_evento: ReceptorEventos) -> None:
		self.ajustes = ajustes
		self._al_evento = al_evento
		#: Skills del catálogo elegidas para la sesión (``catalogo_skills.datos_para_sesion``); las pone el gestor.
		self.skills: list[dict[str, Any]] = []
		#: Identificador (uuid) del último mensaje del usuario enviado; solo lo dan los agentes que saben deshacer
		#: los cambios de archivos de un mensaje (Claude Code, ``deshacer_archivos``).
		self.ultimo_uuid_usuario = ""
		#: Herramientas propias de Ctrl+IA de esta sesión (``herramientas_propias.SesionHerramientas``), si se dieron.
		self.herramientas_ctrlia: Any = None
		#: Comandos de sesión (``herramientas_sesiones.HerramientasSesiones``); los pone el gestor y solo los usa Claude Code.
		self.herramientas_sesiones: Any = None
		self._estado = Estado.INACTIVA
		self._candado_estado = threading.Lock()

	# -- Lo que implementa cada agente ---------------------------------------

	@abstractmethod
	def enviar(self, texto: str, adjuntos: Sequence[Adjunto] = ()) -> None:
		"""Envía un mensaje del usuario. Si hay un turno en marcha, lo pone en cola."""

	@abstractmethod
	def detener(self) -> None:
		"""Interrumpe el turno en curso (no reenvía nada)."""

	@abstractmethod
	def responder(self, solicitud_id: str, respuesta: RespuestaPermiso) -> None:
		"""Contesta a una :class:`SolicitudPermiso` pendiente."""

	@abstractmethod
	def cerrar(self) -> None:
		"""Libera procesos y conexiones. Idempotente."""

	def enviar_ahora(self, texto: str) -> None:
		"""Interrumpe y envía de inmediato (solo si ``Capacidades.enviar_ahora``)."""
		self.detener()
		self.enviar(texto)

	def inventario(self) -> Any:
		"""Herramientas, servidores MCP, complementos y habilidades cargados (``inventario.Inventario``), o ``None``.

		Puede bloquear (Codex pregunta a su servidor): llamar desde un hilo.
		"""
		return None

	def servidores_mcp(self) -> Any:
		"""Servidores MCP de la sesión (``list[servidores_mcp.ServidorMcp]``), o ``None`` si el agente no los gestiona.

		Puede bloquear: llamar desde un hilo. Solo Claude Code los gestiona de momento.
		"""
		return None

	def mcp_en_vivo(self) -> bool:
		"""Si ``servidores_mcp`` es el estado de ahora y no el de la última vez que el agente estuvo abierto."""
		return False

	def reconectar_mcp(self, nombre: str) -> None:
		"""Reconecta un servidor MCP. Puede bloquear; ``RuntimeError`` con el motivo si no se puede."""
		raise NotImplementedError(_("Este agente no reconecta sus servidores MCP desde Ctrl+IA"))

	def activar_mcp(self, nombre: str, activo: bool, solo_sesion: bool = False) -> None:
		"""Activa o desactiva un servidor MCP. Puede bloquear; ``RuntimeError`` con el motivo si no se puede.

		Con ``solo_sesion`` el cambio vale solo para esta sesión de Ctrl+IA y no se escribe en la configuración
		del agente (Claude Code ``deniedMcpServers`` por ``--settings``); sin él, el agente lo guarda en la suya.
		"""
		raise NotImplementedError(_("Este agente no activa ni desactiva sus servidores MCP desde Ctrl+IA"))

	def orden_inicio_sesion_mcp(self, nombre: str) -> list[str] | None:
		"""Orden para iniciar sesión en un servidor MCP en una consola, o ``None`` si no se puede desde aquí."""
		return None

	def url_inicio_sesion_mcp(self, nombre: str) -> str | None:
		"""Dirección web para iniciar sesión en un servidor MCP o conector (la abre la persona en su navegador).

		``None`` si este agente no la da (entonces se usa ``orden_inicio_sesion_mcp``). Puede bloquear: llamar
		desde un hilo. ``RuntimeError`` con el motivo si debería darla y no puede.
		"""
		return None

	def compactar(self) -> None:
		"""Resume la conversación para liberar contexto (solo si ``Capacidades.compactar``).

		Lo que pase llega como eventos normales (``AVISO`` con ``compactando``/``compactado``, ``FIN_TURNO``).
		"""
		raise NotImplementedError(_("Este agente no sabe compactar la conversación desde Ctrl+IA"))

	def detener_tarea(self, id_tarea: str) -> None:
		"""Para una sola tarea en segundo plano (``ACTIVIDAD`` con ``detenible``). ``RuntimeError`` si no se puede.

		Puede bloquear un momento: llamar desde un hilo. El final llega como un ``ACTIVIDAD`` con su estado.
		"""
		raise NotImplementedError(_("Este agente no detiene tareas sueltas"))

	def mandar_al_fondo(self) -> None:
		"""Pasa a segundo plano las órdenes y los subagentes que bloquean el turno; el turno sigue sin esperarlos."""
		raise NotImplementedError(_("Este agente no sabe pasar a segundo plano lo que está en marcha"))

	def uso_contexto(self) -> list[tuple[str, int, str]] | None:
		"""Desglose del contexto: ``[(parte, tokens, nota)]`` o ``None`` si no se sabe ahora.

		``nota`` es «» o una aclaración («se carga cuando hace falta», «reservado para compactar»). Bloquea:
		llamar desde un hilo.
		"""
		return None

	def control_remoto(self, activar: bool) -> str:
		"""Activa o quita el control remoto del agente (Claude Remote Control). Devuelve la dirección para seguirla.

		Bloquea: llamar desde un hilo. ``RuntimeError`` con el motivo si no se puede.
		"""
		raise NotImplementedError(_("Este agente no tiene control remoto"))

	def anadir_al_turno(self, texto: str) -> None:
		"""Mete el mensaje en el turno en marcha sin detenerlo (solo si ``Capacidades.anadir_al_turno``).

		Nunca se convierte por su cuenta en un mensaje normal. Lo que pase con él
		llega como un ``AVISO`` (la interfaz nunca reenvía nada):

		- ``devolver_texto``: NO lo recibió (no salió de Ctrl+IA o el agente lo rechazó
		  de forma explícita). Vuelve al cuadro de respuesta y la persona decide.
		- ``sin_confirmar``: cualquier otra cosa (tiempo agotado, otro error, el proceso
		  murió con el mensaje ya escrito). Puede tenerlo: no vuelve al cuadro como si
		  no se hubiera enviado, y se queda en la conversación marcado.
		- ``anadido`` con ``texto_anadido``: lo ha recibido.
		"""
		raise NotImplementedError(_("Este agente no admite añadir mensajes al turno en marcha"))

	def permitir_creditos(self, texto: str) -> None:
		"""El próximo mensaje con este texto puede cobrarse en créditos de uso: la persona lo ha elegido para él.

		Vale solo para ese mensaje (nunca se recuerda). Los agentes que no distinguen los créditos lo ignoran.
		"""
		del texto

	def cambiar_ajustes(self, **cambios: Any) -> None:
		"""Cambia modelo, esfuerzo o modo de permisos para los turnos siguientes."""
		for nombre, valor in cambios.items():
			if hasattr(self.ajustes, nombre):
				setattr(self.ajustes, nombre, valor)

	def pendientes(self) -> list[str]:
		"""Mensajes en cola que aún no se han enviado (para devolverlos al cuadro)."""
		return []

	def retirar_de_cola(self, texto: str) -> bool:
		"""Saca de la cola un mensaje que aún no ha salido. ``True`` si estaba.

		Vale para los adaptadores cuya cola es ``self._cola`` (textos, o tuplas con el texto primero) protegida por
		``self._candado``; Claude Code lleva además ``_uuids_cola`` en paralelo. El texto de la cola puede llevar
		delante lo que añade el gestor (skills, la conversación anterior), así que basta con que acabe igual.
		"""
		candado = getattr(self, "_candado", None)
		cola = getattr(self, "_cola", None)
		if candado is None or cola is None or not texto.strip():
			return False
		with candado:
			for indice, elemento in enumerate(list(cola)):
				en_cola = elemento[0] if isinstance(elemento, tuple) else elemento
				if not isinstance(en_cola, str) or not (en_cola == texto or en_cola.endswith("\n\n" + texto)):
					continue
				del cola[indice]
				paralela = getattr(self, "_uuids_cola", None)
				if isinstance(paralela, list) and indice < len(paralela):
					del paralela[indice]
				return True
		return False

	def deshacer_archivos(self, uuid_mensaje: str, prueba: bool = False) -> dict[str, Any] | None:
		"""Devuelve los archivos al estado de antes del mensaje ``uuid_mensaje`` (Claude Code).

		Con ``prueba`` solo dice qué cambiaría. Devuelve ``{"canRewind", "error",
		"filesChanged", "insertions", "deletions"}``, o ``None`` si este agente no
		sabe deshacer. Bloquea: llamar desde un hilo y con el agente parado.
		"""
		return None

	# -- Herramientas propias de Ctrl+IA (servidor MCP «ctrlia») ---------------

	def _preparar_herramientas_ctrlia(self, agente: str) -> Any:
		"""Las herramientas de Ctrl+IA de esta sesión (las crea la primera vez); ``None`` si están desactivadas."""
		from app.services import herramientas_propias

		if not herramientas_propias.activadas():
			if self.herramientas_ctrlia is not None:
				# Se han desactivado en Preferencias: su token deja de valer.
				herramientas_propias.retirar(self.herramientas_ctrlia)
				self.herramientas_ctrlia = None
			return None
		if self.herramientas_ctrlia is None or self.herramientas_ctrlia.retirada:
			self.herramientas_ctrlia = herramientas_propias.registrar(self._uso_herramienta_ctrlia, agente)
		return self.herramientas_ctrlia

	def _retirar_herramientas_ctrlia(self) -> None:
		from app.services import herramientas_propias

		herramientas_propias.retirar(self.herramientas_ctrlia)
		if self.herramientas_sesiones is not None:
			self.herramientas_sesiones.retirada = True

	def _uso_herramienta_ctrlia(self, accion: str, datos: dict[str, Any]) -> None:
		"""El agente ha usado una herramienta de Ctrl+IA: queda como aviso (mensaje de sistema) y la interfaz actúa."""
		agente = getattr(self.herramientas_ctrlia, "agente", "") or _("El agente")
		if accion == "avisar":
			texto = _("{agente} te avisa: {texto}").format(agente=agente, texto=datos.get("texto", ""))
		elif accion == "dar_por_terminada":
			motivo = str(datos.get("motivo") or "")
			if motivo:
				texto = _("{agente} ha dado la sesión por terminada: {motivo}.").format(agente=agente, motivo=motivo.rstrip("."))
			else:
				texto = _("{agente} ha dado la sesión por terminada.").format(agente=agente)
		elif accion == "renombrar_sesion":
			texto = _("{agente} ha renombrado la sesión: «{titulo}».").format(agente=agente, titulo=datos.get("titulo", ""))
		elif accion == "ocultar_sesion":
			motivo = str(datos.get("motivo") or "")
			if motivo:
				texto = _("{agente} ha ocultado la sesión «{titulo}»: {motivo}. Está en Ver, Mostrar, Ocultas.").format(
					agente=agente, titulo=datos.get("titulo", ""), motivo=motivo.rstrip("."))
			else:
				texto = _("{agente} ha ocultado la sesión «{titulo}». Está en Ver, Mostrar, Ocultas.").format(
					agente=agente, titulo=datos.get("titulo", ""))
		elif accion == "mostrar_sesion":
			texto = _("{agente} ha vuelto a mostrar la sesión «{titulo}».").format(agente=agente, titulo=datos.get("titulo", ""))
		else:
			return
		self._emitir(TipoEvento.AVISO, texto, herramienta_ctrlia=accion, **datos)

	# -- Comunes --------------------------------------------------------------

	@property
	def id_externo(self) -> str:
		return self.ajustes.id_externo

	@property
	def estado(self) -> Estado:
		return self._estado

	@property
	def ocupada(self) -> bool:
		return self._estado in (Estado.TRABAJANDO, Estado.ESPERANDO_USUARIO, Estado.SEGUNDO_PLANO)

	def _emitir(self, tipo_evento: TipoEvento, texto_evento: str = "", /, **datos: Any) -> None:
		# Solo posicionales: así ``datos`` puede llevar claves «tipo» o «texto».
		try:
			self._al_evento(Evento(tipo_evento, texto_evento, datos))
		except Exception:  # noqa: BLE001 - un receptor roto no debe matar el lector del agente
			log.exception("El receptor de eventos falló con %s", tipo_evento)

	def _cambiar_estado(self, estado: Estado) -> None:
		with self._candado_estado:
			if estado is self._estado:
				return
			self._estado = estado
		self._emitir(TipoEvento.ESTADO, _(NOMBRES_ESTADO[estado]), estado=estado)


class Proveedor(ABC):
	"""Un agente de IA que Ctrl+IA sabe manejar."""

	#: Identificador estable (se guarda en la base de datos).
	id: str = ""
	#: Nombre visible.
	nombre: str = ""
	#: Frase que explica qué es (se muestra en «Agentes instalados»).
	descripcion: str = ""
	#: Página oficial con instrucciones de instalación.
	web: str = ""
	capacidades: Capacidades = Capacidades()

	@abstractmethod
	def detectar(self) -> EstadoProveedor:
		"""Busca el programa del agente. Puede tardar: llamar desde un hilo."""

	@abstractmethod
	def crear_conversacion(self, ajustes: AjustesSesion, al_evento: ReceptorEventos) -> Conversacion:
		"""Crea una conversación (no envía nada hasta ``enviar``)."""

	def modelos(self) -> list[OpcionLista]:
		"""Modelos conocidos. El primero, vacío, significa «el predeterminado del agente»."""
		return [OpcionLista("", _("Predeterminado del agente"))]

	def esfuerzos(self) -> list[OpcionLista]:
		return []

	def esfuerzos_de(self, modelo: str) -> list[OpcionLista]:
		"""Los esfuerzos que admite ``modelo`` («» = el predeterminado). De serie, todos los de :meth:`esfuerzos`."""
		return self.esfuerzos()

	def modos_permiso(self) -> list[OpcionLista]:
		return []

	def estilos(self) -> list[OpcionLista]:
		"""Estilos de respuesta que se pueden elegir por sesión (``extra["estilo"]``); vacío si el agente no tiene."""
		return []

	def modo_de_serie(self) -> str:
		"""Modo de permisos que se propone si la configuración del agente no dice otro (el primero)."""
		modos = self.modos_permiso()
		return modos[0].id if modos else ""

	def modo_predeterminado(self, carpeta: Path | None = None) -> str:
		"""Modo de permisos que se propone al crear una sesión en ``carpeta``.

		Los agentes con archivo de configuración proponen su modo de permisos
		inicial; los demás, ``modo_de_serie``.
		"""
		return self.modo_de_serie()

	def modo_sin_dialogo(self, carpeta: Path | None = None) -> str:
		"""Modo de una sesión que se crea sin enseñar el modo a la persona («Continuar aquí»)."""
		return self.modo_predeterminado(carpeta)

	def preguntar_aparte(self, ajustes: AjustesSesion, pregunta: str, al_texto: Callable[[str], None] | None = None,
			cancelar: threading.Event | None = None) -> str:
		"""Pregunta rápida sobre la sesión de ``ajustes`` que NO se añade a ella (solo si ``Capacidades.preguntar_aparte``).

		Usa una copia de solo lectura de la conversación hasta su última respuesta terminada, sin herramientas
		que cambien nada ni servidores MCP, y que no se guarda. ``al_texto`` recibe los trozos según llegan.
		Devuelve la respuesta completa. Bloquea: llamar desde un hilo. ``RuntimeError`` con el motivo para la
		persona si no se puede (nada terminado todavía, el agente no responde...). ``cancelar`` la corta.
		"""
		raise NotImplementedError(_("Este agente no admite preguntas aparte"))

	def creditos_para(self, modelo: str) -> BloqueoCreditos | None:
		"""Si un mensaje con ``modelo`` se cobraría en créditos de uso (``None``: no, o este agente no lo sabe)."""
		return None

	def leer_limites(self) -> Any:
		"""Límites de uso de la cuenta (5 horas y semanal) sin enviar mensajes ni gastar cuota.

		Devuelve un ``app.services.limites.LimitesCuenta`` o ``None`` si este agente
		no sabe decirlos. Lanza ``app.services.limites.ErrorLimites`` con un mensaje
		para la persona si debería saberlos y no puede. Bloquea: llamar desde un hilo.
		"""
		return None

	def instrucciones_instalacion(self) -> str:
		"""Texto para el usuario con los pasos para instalar el agente."""
		return ""

	def orden_instalacion(self) -> list[str] | None:
		"""Orden que instala el agente en una consola nueva, si existe."""
		return None

	def orden_inicio_sesion(self) -> list[str] | None:
		"""Orden que abre el inicio de sesión del agente en una consola nueva."""
		return None


def esfuerzos_para(proveedor: Any, modelo: str) -> list[OpcionLista]:
	"""``proveedor.esfuerzos_de(modelo)``, o todos sus esfuerzos si no lo tiene (agentes de fuera o de prueba)."""
	por_modelo = getattr(proveedor, "esfuerzos_de", None)
	return por_modelo(modelo) if callable(por_modelo) else proveedor.esfuerzos()
