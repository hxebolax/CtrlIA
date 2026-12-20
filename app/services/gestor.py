"""Gestor de sesiones: el centro de Ctrl+IA, sin interfaz.

Une tres fuentes en una sola lista:

- Las sesiones propias (creadas o continuadas desde Ctrl+IA), guardadas en la
  base de datos con todo lo que se ha dicho.
- Las sesiones que ya existen en los agentes (historial de Claude Code, hilos
  de Codex, conversaciones de la app Antigravity), que solo se leen. También
  las de Claude Code y Codex de los equipos por SSH (``historial/equipos.py``),
  leídas en segundo plano: la lista nunca espera a otro equipo.
- Las conversaciones vivas con cada agente.

Los eventos de las conversaciones llegan desde hilos de fondo: el gestor los
guarda y los reenvía tal cual a ``al_evento(clave, evento)``. La interfaz es la
responsable de volver al hilo principal.
"""

from __future__ import annotations

import logging
import re
import threading
import time
import unicodedata
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from app.services.agentes import remoto
from app.services.agentes.base import (
	Adjunto,
	AjustesSesion,
	BloqueoCreditos,
	ClaseOpcion,
	Conversacion,
	Estado,
	Evento,
	OpcionPermiso,
	Proveedor,
	RespuestaPermiso,
	SolicitudPermiso,
	TipoEvento,
	TipoSolicitud,
)
from app.services.almacen import LEIDA_NUNCA, PREFIJO_IMPORTADA, Almacen, SesionPropia, nueva_clave
from app.services.puntos import MixinPuntos

log = logging.getLogger(__name__)

#: De dónde viene cada sesión (texto para la columna «Origen»; se traduce al mostrarlo, con ``_()``).
NOMBRES_ORIGEN = {
	"propia": "Ctrl+IA",
	"terminal": N_("Terminal"),
	"escritorio": N_("App de Claude"),
	"cowork": "Cowork",
	"ctrlia": "Ctrl+IA",
	"codex": "Codex",
	"antigravity": N_("App Antigravity"),
	"antigravity_cli": "Antigravity CLI",
	"ollama_app": N_("App de Ollama"),
	# Traductores: origen de una sesión (traída de un archivo de otro equipo).
	"importada": N_("Importada"),
	# Traductores: origen de una sesión (otro programa).
	"otra": N_("Otra"),
}

#: Margen (segundos) al comparar la actividad con «leída hasta» o «terminada»:
#: abrir una sesión justo cuando el agente escribe no debe dejarla como nueva.
MARGEN_ACTIVIDAD = 2.0
#: Si la sesión original tuvo actividad hace menos de esto (segundos), se da por «en uso» y no se sigue.
RECIENTE_EN_USO = 120.0
#: Agentes cuya sesión original se puede seguir (``--resume`` sin copia, ``thread/resume``).
AGENTES_CON_ORIGINAL = ("claude", "codex")
#: Por qué no se pueden leer los mensajes de una sesión de otro programa (``FilaSesion.sin_conversacion``).
#: Estos textos se traducen al usarlos, con ``_()``.
TEXTO_SIN_CONVERSACION = N_(
	"El otro programa ya no guarda los mensajes de esta sesión: Claude Code borra las "
	"conversaciones antiguas pasado un tiempo (30 días, si no se ha cambiado), o la sesión se creó y no llegó "
	"a tener mensajes. Se conservan su título, su carpeta y sus fechas."
)
#: Primer mensaje de una sesión cuyo original ya no está y se lee de la copia de ``data/conservadas``.
TEXTO_CONSERVADA = N_(
	"Claude Code ya ha borrado esta conversación: lo que ves es la copia que conservó Ctrl+IA, solo para leer. "
	"Claude Code ya no la recuerda: para seguirla, Ctrl+IA crea una sesión nueva y le cuenta la conversación anterior."
)
#: ``id`` de ese mensaje: es de Ctrl+IA, así que no se copia al continuar la sesión.
ID_AVISO_CONSERVADA = "ctrlia-conservada"


#: Lo que se le cuenta al agente de por qué recibe una conversación que no recuerda (``intercambio.contexto_para_continuar``).
MOTIVO_CONSERVADA = N_(
	"Claude Code ya borró esta conversación de su historial, así que tú no la tienes en tu memoria, pero Ctrl+IA conservó "
	"una copia."
)
MOTIVO_SIN_TRANSCRIPCION = N_(
	"Esta sesión de Ctrl+IA se hizo contigo, pero Claude Code ya borró su conversación de su historial, así que tú no la "
	"tienes en tu memoria."
)


class SesionEnUso(ValueError):
	"""La sesión original está abierta o se ha usado hace muy poco en otro programa: seguirla a la vez las mezclaría."""


class CreditosDeUso(ValueError):
	"""El mensaje no se ha enviado: se cobraría en créditos de uso y la persona no lo ha elegido (``bloqueo``)."""

	def __init__(self, bloqueo: BloqueoCreditos) -> None:
		super().__init__(bloqueo.motivo)
		self.bloqueo = bloqueo


#: Mensaje que espera a que se reinicie el límite de uso que cortó su turno.
@dataclass(slots=True)
class Retenido:
	texto: str
	adjuntos: list[Adjunto]
	proveedor: str
	id_externo: str
	#: Hora de reinicio del límite (segundos desde 1970).
	reinicio: float


#: Cada cuánto se mira si se ha reiniciado el límite (comparando la hora: así aguanta la suspensión del equipo).
INTERVALO_RETENIDOS = 30.0
#: Margen tras la hora de reinicio antes de volver a enviar.
MARGEN_REINICIO = 5.0


def es_limite_de_uso(texto: str) -> bool:
	"""Si un error o aviso de un agente que no da datos dice que se ha llegado a un límite de uso (en inglés)."""
	minusculas = (texto or "").lower()
	if "usage limit" in minusculas or "you've hit your limit" in minusculas or "you have hit your limit" in minusculas:
		return True
	return "rate limit" in minusculas and re.search(r"\b(hit|reached)\b", minusculas) is not None


def hora_reinicio(epoca: float) -> str:
	"""«18:30», o «18:30 del 14/11» si no es hoy."""
	momento = time.localtime(epoca)
	hora = time.strftime("%H:%M", momento)
	hoy = time.localtime()
	if (momento.tm_year, momento.tm_yday) == (hoy.tm_year, hoy.tm_yday):
		return hora
	# Traductores: {hora} es «18:30» y {fecha}, día/mes («14/11»).
	return _("{hora} del {fecha}").format(hora=hora, fecha=time.strftime("%d/%m", momento))

#: Quién dice cada mensaje (se traduce al mostrarlo: ``_(mensaje.nombre_rol)``).
ROLES = {
	"usuario": N_("Tú"),
	"asistente": N_("Agente"),
	"herramienta": N_("Herramienta"),
	"sistema": N_("Aviso"),
	"error": N_("Error"),
	"cambio": N_("Cambio"),
	"plan": N_("Plan"),
	"razonamiento": N_("Razonamiento"),
}


@dataclass(slots=True)
class FilaSesion:
	"""Una sesión tal como aparece en la lista principal."""

	clave: str
	proveedor: str
	titulo: str
	carpeta: str = ""
	origen: str = "propia"
	estado: str = Estado.INACTIVA
	actividad: float = 0.0
	creada: float = 0.0
	no_leidas: int = 0
	oculta: bool = False
	favorita: bool = False
	archivada: bool = False
	grupos: list[str] = field(default_factory=list)
	ultimo_mensaje: str = ""
	id_externo: str = ""
	modelo: str = ""
	#: Dada por terminada: ya no sale en «Te necesitan» ni cuenta como respuesta nueva.
	terminada: bool = False
	#: Equipo del que viene una sesión importada o, si no, equipo por SSH al que pertenece (vacío: este equipo).
	equipo: str = ""
	#: Sistema de ese equipo por SSH: «macOS» o «Linux».
	sistema: str = ""
	#: Sesión de otro programa cuya conversación ya no está en el disco (solo quedan sus datos).
	sin_conversacion: bool = False
	#: Claude Code ya borró el original: se lee la copia que conservó Ctrl+IA (solo lectura).
	conservada: bool = False

	@property
	def propia(self) -> bool:
		return self.clave.startswith("ctrlia:")

	@property
	def importada(self) -> bool:
		return self.clave.startswith(PREFIJO_IMPORTADA)

	@property
	def remota(self) -> bool:
		"""Sesión de otro equipo por SSH: propia que trabaja allí o que ya existía allí."""
		return bool(self.equipo) and self.origen != "importada"

	@property
	def nombre_origen(self) -> str:
		"""El origen ya traducido («Terminal», «Importada de PORTATIL»...)."""
		if self.origen == "importada" and self.equipo:
			return _("Importada de {equipo}").format(equipo=self.equipo)
		origen = _(NOMBRES_ORIGEN.get(self.origen, self.origen))
		if self.remota:
			return _("{origen} en {equipo} (SSH)").format(origen=origen, equipo=self.equipo)
		if self.conservada:
			return _("{origen}, copia conservada").format(origen=origen)
		return origen

	@property
	def nombre_equipo(self) -> str:
		"""A qué equipo pertenece: «Este equipo (Windows)», «Mac del estudio (macOS)»..."""
		if not self.equipo:
			return _("Este equipo (Windows)")
		return f"{self.equipo} ({self.sistema})" if self.sistema else self.equipo


@dataclass(slots=True)
class MensajeVista:
	"""Un mensaje listo para mostrar."""

	rol: str
	texto: str
	fecha: float
	detalle: str = ""
	herramienta: str = ""
	id: int | str = 0
	cambios: list[dict[str, str]] = field(default_factory=list)
	#: Datos guardados con el mensaje (solo en las sesiones de Ctrl+IA): ``solicitudes``
	#: (preguntas, permisos y planes que pidió el agente y lo que respondiste), ``adjuntos``,
	#: ``detenido``... No cuenta al comparar mensajes.
	datos: dict[str, Any] = field(default_factory=dict, compare=False)

	@property
	def nombre_rol(self) -> str:
		if self.rol == "herramienta" and self.herramienta:
			return "Herramienta"
		return ROLES.get(self.rol, self.rol)


def es_de_herramientas(rol: str, datos: dict[str, Any] | None) -> bool:
	"""Si un mensaje solo se ve con «Mostrar las herramientas» (Ctrl+T): acciones, razonamiento y lo que Codex
	permitió solo con su revisión automática (rutina; lo no permitido se ve siempre)."""
	if rol in ("herramienta", "razonamiento"):
		return True
	revision = (datos or {}).get("revision_automatica") if isinstance(datos, dict) else None
	return rol == "sistema" and isinstance(revision, dict) and str(revision.get("estado") or "") == "approved"


def normalizar(texto: str) -> str:
	"""Minúsculas y sin acentos (para buscar «canción» con «cancion»)."""
	descompuesto = unicodedata.normalize("NFD", texto.casefold())
	return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def coincide(texto: str, consulta: str) -> bool:
	"""Todas las palabras de ``consulta`` aparecen en ``texto``."""
	texto_n = normalizar(texto)
	return all(palabra in texto_n for palabra in normalizar(consulta).split())


class GestorSesiones(MixinPuntos):
	"""Orquesta sesiones, agentes y almacenamiento. Seguro desde varios hilos.

	Los puntos de restauración («Deshacer los cambios de archivos desde este
	mensaje») están en ``MixinPuntos`` (``app/services/puntos.py``).
	"""

	def __init__(
		self,
		almacen: Almacen,
		proveedores: dict[str, Proveedor],
		al_evento: Callable[[str, Evento], None],
		opciones: Callable[[str, Any], Any] | None = None,
	) -> None:
		self.almacen = almacen
		self.proveedores = proveedores
		self._al_evento = al_evento
		self._opcion = opciones or (lambda clave, defecto: defecto)
		self._candado = threading.RLock()
		self._conversaciones: dict[str, Conversacion] = {}
		self._solicitudes: dict[str, dict[str, SolicitudPermiso]] = {}
		self._ids_mensaje: dict[tuple[str, str], int] = {}
		#: Mensaje en el que se apuntó cada petición del agente: (sesión, id de la petición) → id del mensaje.
		self._mensaje_de_solicitud: dict[tuple[str, str], int] = {}
		#: Lo que se lee y reescribe en ``datos["solicitudes"]`` no se pisa entre hilos.
		self._candado_solicitudes = threading.Lock()
		self._parciales: dict[str, str] = {}
		#: Mensajes añadidos al turno cuya suerte aún no se sabe: sesión → [(id del mensaje, texto)], el más antiguo primero.
		self._anadidos: dict[str, list[tuple[int, str]]] = {}
		self._uso: dict[str, dict[str, Any]] = {}
		self._limites: dict[str, dict[str, Any]] = {}
		#: Lo último preguntado con «Límites de uso de tus cuentas» (``LimitesCuenta`` por agente).
		self._limites_cuenta: dict[str, Any] = {}
		self._comandos: dict[str, list[tuple[str, str]]] = {}
		self._lectores: dict[str, Any] = {}
		self._externas: dict[str, Any] = {}
		self._estados_proveedor: dict[str, Any] = {}
		#: Sesión que el usuario tiene abierta (no suma «sin leer»).
		self.sesion_abierta = ""
		from app.services.historial.equipos import HistorialEquipos

		#: Sesiones que ya existen en los equipos por SSH, leídas en segundo plano.
		self.historial_equipos = HistorialEquipos(self._opcion, listar_codex=self._listar_codex_equipo,
			al_cambiar=lambda: self.al_cambiar_equipos() if self.al_cambiar_equipos is not None else None)
		#: La interfaz lo fija para volver a pintar la lista cuando llegan sesiones de otro equipo (desde un hilo).
		self.al_cambiar_equipos: Callable[[], None] | None = None
		self._forzar_equipos = False
		from app.services.actividad import RegistroActividad

		#: Subagentes y órdenes en segundo plano de cada sesión (``TipoEvento.ACTIVIDAD``).
		self.actividad = RegistroActividad()
		#: Última respuesta de cada turno y si en él hubo una pregunta de verdad (para las preguntas escritas).
		self._ultima_respuesta: dict[str, str] = {}
		self._turno_con_pregunta: dict[str, bool] = {}
		#: Lo último que escribió la persona en cada sesión (texto tal cual y adjuntos): es lo que se retiene si un
		#: límite de uso corta su turno.
		self._ultimo_enviado: dict[str, tuple[str, list[Adjunto]]] = {}
		#: Mensajes que esperan a que se reinicie el límite de uso que cortó su turno (``agentes.seguir_al_reiniciar_limite``).
		self._retenidos: dict[str, Retenido] = {}
		#: Sesiones en las que un límite cortó el turno sin decir cuándo se reinicia (se dice al acabar el turno).
		self._limite_sin_hora: set[str] = set()
		self._vigia_retenidos: threading.Thread | None = None
		self._parar_vigia = threading.Event()
		#: Lo que es de cada hilo: ``reenviando`` (el reenvío tras el límite no se cancela a sí mismo).
		self._local = threading.local()
		self._iniciar_puntos()

	# ------------------------------------------------------------------
	# Agentes
	# ------------------------------------------------------------------

	def proveedor(self, identificador: str) -> Proveedor | None:
		return self.proveedores.get(identificador)

	def detectar(self, identificador: str) -> Any:
		"""Detecta un agente (bloquea): llamar desde un hilo."""
		proveedor = self.proveedores.get(identificador)
		if proveedor is None:
			return None
		try:
			estado = proveedor.detectar()
		except Exception:  # noqa: BLE001 - un detector roto no debe impedir ver los demás
			log.exception("Falló la detección de %s", identificador)
			return None
		self._estados_proveedor[identificador] = estado
		return estado

	def estado_proveedor(self, identificador: str) -> Any:
		return self._estados_proveedor.get(identificador)

	def comandos(self, proveedor: str) -> list[tuple[str, str]]:
		return list(self._comandos.get(proveedor, []))

	def uso(self, clave: str) -> dict[str, Any]:
		return dict(self._uso.get(clave, {}))

	def limites(self, proveedor: str) -> dict[str, Any]:
		return dict(self._limites.get(proveedor, {}))

	def limites_cuenta(self, proveedor: str) -> Any:
		"""Lo último que se preguntó con :meth:`leer_limites_todos` (un ``LimitesCuenta``) o ``None``."""
		return self._limites_cuenta.get(proveedor)

	def leer_limites_todos(self, tiempo: float = 90.0, solo: Iterable[str] | None = None) -> list[Any]:
		"""Pregunta a la vez los límites de todos los agentes que saben darlos (bloquea: llamar desde un hilo).

		Devuelve un ``app.services.limites.ResultadoAgente`` por agente, en el
		orden de la lista de agentes. Un agente que no informa (``None``) no sale.

		:param solo: identificadores de los agentes que se preguntan; sin él, todos.
		"""
		from concurrent.futures import ThreadPoolExecutor, wait

		from app.services import limites

		def leer(proveedor: Proveedor) -> Any:
			try:
				return proveedor.leer_limites()
			except limites.ErrorLimites as error:
				return error
			except Exception as error:  # noqa: BLE001 - un agente roto no debe impedir ver los demás
				log.exception("No se pudieron leer los límites de %s", proveedor.id)
				return limites.ErrorLimites(_("No se han podido leer: {error}").format(error=error))

		elegidos = set(solo) if solo is not None else None
		proveedores = [p for p in self.proveedores.values() if elegidos is None or p.id in elegidos]
		grupo = ThreadPoolExecutor(max_workers=max(1, len(proveedores)), thread_name_prefix="limites")
		try:
			futuros = {proveedor.id: grupo.submit(leer, proveedor) for proveedor in proveedores}
			wait(futuros.values(), timeout=tiempo)
		finally:
			grupo.shutdown(wait=False, cancel_futures=True)
		resultados = []
		for proveedor in proveedores:
			futuro = futuros[proveedor.id]
			if not futuro.done():
				valor: Any = limites.ErrorLimites(_("No ha contestado a tiempo."))
			else:
				valor = futuro.result()
			if valor is None:
				continue
			pasivos = [str(datos.get("texto") or "") for datos in self.limites(proveedor.id).values() if datos.get("texto")]
			if isinstance(valor, limites.ErrorLimites):
				resultados.append(limites.ResultadoAgente(_(proveedor.nombre), error=str(valor), durante_sesion=pasivos))
			else:
				self._limites_cuenta[proveedor.id] = valor
				resultados.append(limites.ResultadoAgente(_(proveedor.nombre), valor))
		return resultados

	def texto_parcial(self, clave: str) -> str:
		return self._parciales.get(clave, "")

	def solicitudes(self, clave: str | None = None) -> list[tuple[str, SolicitudPermiso]]:
		"""Peticiones de permiso pendientes (de una sesión o de todas)."""
		with self._candado:
			if clave is not None:
				return [(clave, s) for s in self._solicitudes.get(clave, {}).values()]
			return [(c, s) for c, pendientes in self._solicitudes.items() for s in pendientes.values()]

	# ------------------------------------------------------------------
	# Lista de sesiones
	# ------------------------------------------------------------------

	def leer_equipos_ya(self) -> None:
		"""La próxima ``listar`` vuelve a leer los equipos por SSH sin esperar su intervalo (F5)."""
		self._forzar_equipos = True

	def listar(self) -> list[FilaSesion]:
		"""Todas las sesiones conocidas (bloquea: lee disco y agentes)."""
		metadatos = self.almacen.metadatos()
		equipos = remoto.equipos(self._opcion)
		grupos = self.almacen.grupos_por_sesion()
		filas: list[FilaSesion] = []
		with self._candado:
			vivas = {clave: conv.estado for clave, conv in self._conversaciones.items()}
			con_solicitudes = {clave for clave, pendientes in self._solicitudes.items() if pendientes}
		for sesion in self.almacen.sesiones():
			estado = vivas.get(sesion.clave, Estado.INACTIVA)
			if sesion.clave in con_solicitudes:
				estado = Estado.ESPERANDO_USUARIO
			importada = sesion.clave.startswith(PREFIJO_IMPORTADA)
			datos_importada = sesion.extra.get("importada") if importada else None
			if not isinstance(datos_importada, dict):
				datos_importada = {}
			filas.append(FilaSesion(
				clave=sesion.clave, proveedor=sesion.proveedor, titulo=sesion.titulo or _("Sesión sin título"),
				carpeta=sesion.carpeta, origen="importada" if importada else "propia", estado=estado,
				actividad=sesion.actividad, creada=sesion.creada, no_leidas=0 if importada else sesion.no_leidas,
				id_externo=sesion.id_externo, modelo=sesion.modelo,
				ultimo_mensaje=_recortar(self.almacen.ultimo_mensaje(sesion.clave)),
				equipo=str(datos_importada.get("equipo") or (remoto.datos_remotos(sesion.extra) or {}).get("nombre") or ""),
				sistema=_sistema_de(equipos, sesion.extra),
			))
		filas.extend(self._listar_externas())
		leidas_nuevas: dict[str, float] = {}
		for fila in filas:
			meta = metadatos.get(fila.clave)
			if meta is not None:
				if meta.titulo:
					fila.titulo = meta.titulo
				fila.oculta = meta.oculta
				fila.favorita = meta.favorita
				fila.terminada = bool(meta.terminada) and fila.actividad <= meta.terminada + MARGEN_ACTIVIDAD
			fila.grupos = grupos.get(fila.clave, [])
			if not fila.propia and not fila.importada:
				self._calcular_sin_leer(fila, meta, leidas_nuevas)
			if fila.terminada:
				fila.no_leidas = 0
		if leidas_nuevas:
			try:
				self.almacen.fijar_leida_hasta(leidas_nuevas)
			except Exception:  # noqa: BLE001 - no guardar la marca no debe vaciar la lista
				log.warning("No se pudo guardar hasta cuándo están leídas las sesiones", exc_info=True)
		return filas

	def _calcular_sin_leer(self, fila: FilaSesion, meta: Any, leidas_nuevas: dict[str, float]) -> None:
		"""«Respuesta nueva» de una sesión de otro programa: actividad posterior a la última vez que se leyó aquí.

		Ctrl+IA no puede saber si leíste la respuesta en el otro programa; solo
		compara con la última vez que abriste la sesión aquí (``leida_hasta``).
		La primera vez que ve una sesión la da por leída, para no marcar como
		nuevo todo el historial. Lo apunta en sus propios datos, nunca en los del agente.
		"""
		leida_hasta = meta.leida_hasta if meta is not None else 0.0
		if leida_hasta == LEIDA_NUNCA:
			fila.no_leidas = 1
		elif not leida_hasta or fila.clave == self.sesion_abierta:
			if fila.actividad and fila.actividad > leida_hasta:
				leidas_nuevas[fila.clave] = fila.actividad
		elif fila.actividad > leida_hasta + MARGEN_ACTIVIDAD and fila.estado not in (Estado.TRABAJANDO, Estado.SEGUNDO_PLANO):
			fila.no_leidas = 1

	def _listar_externas(self) -> list[FilaSesion]:
		filas: list[FilaSesion] = []
		externas: dict[str, Any] = {}
		if self._opcion("historial.claude", True) and "claude" in self.proveedores:
			try:
				from app.services.historial import claude as historial_claude

				propios = self.almacen.ids_externos("claude")
				sesiones = historial_claude.listar_sesiones(propios, incluir_archivadas=True)
				# Copia lo que cambia y recupera lo que Claude Code ya ha borrado (nunca espera a las copias).
				sesiones = historial_claude.con_conservadas(sesiones, propios, copiar=bool(self._opcion("historial.conservar", True)))
				for sesion in sesiones:
					if sesion.id in propios:
						continue
					externas[sesion.clave] = sesion
					filas.append(FilaSesion(
						clave=sesion.clave, proveedor="claude", titulo=sesion.titulo or _("Sesión de Claude"),
						carpeta=sesion.carpeta, origen=sesion.origen, estado=sesion.estado, actividad=sesion.actividad,
						creada=sesion.creada, archivada=sesion.archivada, id_externo=sesion.id,
						ultimo_mensaje=_recortar(sesion.ultimo_mensaje), sin_conversacion=sesion.ruta_transcript is None,
						conservada=sesion.conservada,
					))
			except Exception:  # noqa: BLE001 - un historial ilegible no debe vaciar la lista
				log.exception("No se pudo leer el historial de Claude Code")
		proveedor_codex = self.proveedores.get("codex")
		if self._opcion("historial.codex", True) and proveedor_codex is not None and hasattr(proveedor_codex, "listar_hilos"):
			estado = self._estados_proveedor.get("codex")
			if estado is not None and getattr(estado, "disponible", False):
				try:
					propios = self.almacen.ids_externos("codex")
					for hilo in proveedor_codex.listar_hilos():
						identificador = str(hilo.get("id") or "")
						if not identificador or identificador in propios:
							continue
						clave = f"codex:{identificador}"
						externas[clave] = hilo
						filas.append(FilaSesion(
							clave=clave, proveedor="codex", titulo=str(hilo.get("titulo") or _("Hilo de Codex")),
							carpeta=str(hilo.get("carpeta") or ""), origen="codex",
							estado=str(hilo.get("estado") or Estado.INACTIVA), actividad=float(hilo.get("actualizado") or 0),
							creada=float(hilo.get("creado") or 0), id_externo=identificador,
						))
				except Exception:  # noqa: BLE001 - Codex puede no estar disponible o no tener sesión
					log.warning("No se pudieron leer los hilos de Codex", exc_info=True)
		if self._opcion("historial.antigravity", True):
			try:
				from app.services.historial import antigravity as historial_antigravity

				propios = self.almacen.ids_externos("antigravity")
				for conversacion in historial_antigravity.listar_conversaciones(propios=propios):
					identificador = str(conversacion.get("id") or "")
					if not identificador:
						continue
					clave = f"antigravity:{identificador}"
					externas[clave] = conversacion
					filas.append(FilaSesion(
						clave=clave, proveedor="antigravity",
						titulo=str(conversacion.get("titulo") or _("Conversación de Antigravity")),
						carpeta=str(conversacion.get("carpeta") or ""), origen=str(conversacion.get("origen") or "antigravity"),
						actividad=_segundos(conversacion.get("fecha")), creada=_segundos(conversacion.get("fecha")),
						id_externo=identificador,
					))
			except Exception:  # noqa: BLE001 - los datos de Antigravity no tienen formato documentado
				log.warning("No se pudieron leer las conversaciones de Antigravity", exc_info=True)
		if self._opcion("historial.ollama", True) and "ollama" in self.proveedores:
			try:
				from app.services.historial import ollama as historial_ollama

				for chat in historial_ollama.listar_chats():
					clave = f"ollama:{historial_ollama.PREFIJO}{chat['id']}"
					externas[clave] = chat
					filas.append(FilaSesion(
						clave=clave, proveedor="ollama", titulo=str(chat["titulo"]), origen=historial_ollama.ORIGEN,
						actividad=float(chat["actividad"]), creada=float(chat["creada"]), modelo=str(chat["modelo"]),
						id_externo=historial_ollama.PREFIJO + chat["id"], ultimo_mensaje=_recortar(str(chat["ultimo"])),
					))
			except Exception:  # noqa: BLE001 - una base de la app de Ollama ilegible no debe vaciar la lista
				log.warning("No se pudieron leer los chats de la app de Ollama", exc_info=True)
		filas.extend(self._listar_equipos(externas))
		with self._candado:
			self._externas = externas
		return filas

	def _listar_equipos(self, externas: dict[str, Any]) -> list[FilaSesion]:
		"""Lo último leído de los equipos por SSH (nunca espera: la lectura va en segundo plano)."""
		forzar, self._forzar_equipos = self._forzar_equipos, False
		filas: list[FilaSesion] = []
		propios_claude = self.almacen.ids_externos("claude")
		propios_codex = self.almacen.ids_externos("codex")
		for equipo, lectura in self.historial_equipos.lecturas(forzar).values():
			if "claude" in self.proveedores and self._opcion("historial.claude", True):
				for sesion in lectura.claude:
					if sesion.id in propios_claude or sesion.clave in externas:
						continue
					externas[sesion.clave] = sesion
					filas.append(FilaSesion(
						clave=sesion.clave, proveedor="claude", titulo=sesion.titulo or _("Sesión de Claude"),
						carpeta=sesion.carpeta, origen=sesion.origen, estado=sesion.estado, actividad=sesion.actividad,
						creada=sesion.creada, archivada=sesion.archivada, id_externo=sesion.id,
						ultimo_mensaje=_recortar(sesion.ultimo_mensaje), equipo=equipo.nombre, sistema=equipo.nombre_sistema,
						sin_conversacion=not sesion.ruta_remota,
					))
			if "codex" in self.proveedores and self._opcion("historial.codex", True):
				for hilo in lectura.codex:
					identificador = str(hilo.get("id") or "")
					clave = f"codex:{identificador}"
					if not identificador or identificador in propios_codex or clave in externas:
						continue
					externas[clave] = hilo
					filas.append(FilaSesion(
						clave=clave, proveedor="codex", titulo=str(hilo.get("titulo") or _("Hilo de Codex")),
						carpeta=str(hilo.get("carpeta") or ""), origen="codex",
						estado=str(hilo.get("estado") or Estado.INACTIVA), actividad=float(hilo.get("actualizado") or 0),
						creada=float(hilo.get("creado") or 0), id_externo=identificador,
						equipo=equipo.nombre, sistema=equipo.nombre_sistema,
					))
		return filas

	def _listar_codex_equipo(self, equipo: remoto.EquipoSSH) -> list[dict[str, Any]]:
		"""Hilos de Codex de un equipo por SSH (por su servidor en ese equipo). Llamar desde un hilo."""
		proveedor = self.proveedores.get("codex")
		if proveedor is None or not hasattr(proveedor, "listar_hilos"):
			return []
		return proveedor.listar_hilos(extra=_extra_equipo(equipo))

	def estado_equipos(self) -> list[tuple[str, str]]:
		"""``(equipo, explicación)`` de los equipos por SSH cuyas sesiones no se han podido leer."""
		return self.historial_equipos.estado()

	# ------------------------------------------------------------------
	# Mensajes
	# ------------------------------------------------------------------

	def mensajes(self, clave: str) -> list[MensajeVista]:
		"""Todo lo dicho en una sesión (bloquea: puede leer un historial grande)."""
		if clave.startswith(("ctrlia:", PREFIJO_IMPORTADA)):
			mostrar_herramientas = self._opcion("mensajes.herramientas", True)
			return [
				MensajeVista(m.rol, m.texto, m.fecha, m.detalle, m.herramienta, m.id, m.datos.get("cambios", []),
					self.datos_para_vista(clave, m.datos))
				for m in self.almacen.mensajes(clave)
				if mostrar_herramientas or not es_de_herramientas(m.rol, m.datos)
			]
		with self._candado:
			fuente = self._externas.get(clave)
		if clave.startswith("claude:"):
			from app.services.historial import claude as historial_claude

			if getattr(fuente, "equipo", ""):
				ruta = self._copia_remota(fuente)
			else:
				identificador = clave.split(":", 1)[1]
				ruta = getattr(fuente, "ruta_transcript", None) or historial_claude.ruta_transcript(identificador)
				if ruta is None:
					ruta = historial_claude.ruta_conservada(identificador)
					fuente = fuente if ruta is None else SimpleNamespace(conservada=True)
			if ruta is None:
				return [MensajeVista("sistema", _("Conversación no disponible. {motivo}").format(motivo=_(TEXTO_SIN_CONVERSACION)),
					time.time())]
			lector = historial_claude.LectorTranscript(Path(ruta))
			with self._candado:
				self._lectores[clave] = lector
			vista = [self._de_claude(m) for m in lector.leer_todo()]
			if getattr(fuente, "conservada", False):
				vista.insert(0, MensajeVista("sistema", _(TEXTO_CONSERVADA), vista[0].fecha if vista else time.time(),
					id=ID_AVISO_CONSERVADA))
			return vista
		if clave.startswith("codex:"):
			proveedor = self.proveedores.get("codex")
			if proveedor is None or not hasattr(proveedor, "leer_hilo"):
				return []
			equipo = self._equipo_de_fuente(fuente)
			hilo = clave.split(":", 1)[1]
			return [
				MensajeVista(str(m.get("rol") or "asistente"), str(m.get("texto") or ""), float(m.get("fecha") or 0),
					str(m.get("detalle") or ""), str(m.get("herramienta") or ""),
					datos={"ancla": str(m["ancla"])} if m.get("ancla") else {})
				for m in (proveedor.leer_hilo(hilo, extra=_extra_equipo(equipo)) if equipo else proveedor.leer_hilo(hilo))
			]
		if clave.startswith("antigravity:"):
			from app.services.historial import antigravity as historial_antigravity

			datos = fuente if isinstance(fuente, dict) else {}
			return [MensajeVista("sistema", historial_antigravity.texto_de_aviso(datos), _segundos(datos.get("fecha")) or time.time())]
		if clave.startswith("ollama:"):
			from app.services.historial import ollama as historial_ollama

			identificador = clave.split(":", 1)[1].removeprefix(historial_ollama.PREFIJO)
			mostrar_razonamiento = self._opcion("mensajes.razonamiento", False)
			vista: list[MensajeVista] = []
			for mensaje in historial_ollama.leer_mensajes(identificador):
				if mostrar_razonamiento and mensaje["razonamiento"].strip():
					vista.append(MensajeVista("razonamiento", mensaje["razonamiento"], mensaje["fecha"]))
				vista.append(MensajeVista(mensaje["rol"], mensaje["texto"], mensaje["fecha"]))
			return vista
		return []

	def _equipo_de_fuente(self, fuente: Any) -> remoto.EquipoSSH | None:
		"""El equipo por SSH de una sesión externa, o ``None`` si es de Windows. Lanza ``ValueError`` si ya no existe."""
		ident = str(getattr(fuente, "equipo", "") or (fuente.get("equipo") if isinstance(fuente, dict) else "") or "")
		if not ident:
			return None
		equipo = remoto.equipos(self._opcion).get(ident)
		if equipo is None:
			raise ValueError(_("El equipo de esta sesión ya no está en Herramientas, «Equipos por SSH»."))
		return equipo

	def _copia_remota(self, fuente: Any, minimo: float = 0.0) -> Path | None:
		"""Trae (o pone al día) la copia en Windows del transcript de una sesión de otro equipo."""
		from app.services.historial import equipos as historial_equipos

		equipo = self._equipo_de_fuente(fuente)
		if equipo is None or not fuente.ruta_remota or not fuente.id:
			return None
		destino = historial_equipos.ruta_copia(equipo.id, fuente.id)
		try:
			return historial_equipos.copiar_transcript(equipo, fuente.ruta_remota, destino, minimo)
		except remoto.ErrorRemoto as error:
			if minimo and destino.is_file():
				log.debug("No se pudo poner al día la sesión de %s: %s", equipo.nombre, error)
				return destino
			raise ValueError(str(error)) from error

	def mensajes_nuevos(self, clave: str) -> dict[str, Any]:
		"""Cambios de una sesión externa desde la última lectura (para seguirla en vivo).

		Devuelve ``nuevos`` (mensajes añadidos), ``modificados`` (mensajes ya
		mostrados que han cambiado, como una herramienta que recibe su resultado)
		y ``reiniciado`` (el historial se reescribió: hay que recargarlo entero).
		"""
		vacio: dict[str, Any] = {"nuevos": [], "modificados": [], "reiniciado": False}
		with self._candado:
			lector = self._lectores.get(clave)
		if lector is None:
			return vacio
		fuente = self.fuente_externa(clave)
		if getattr(fuente, "equipo", ""):
			from app.services.historial import equipos as historial_equipos

			try:
				self._copia_remota(fuente, historial_equipos.INTERVALO_SEGUIMIENTO)
			except ValueError:
				log.debug("No se pudo seguir la sesión del otro equipo", exc_info=True)
				return vacio
		try:
			nuevos = [self._de_claude(m) for m in lector.leer_nuevo()]
		except OSError:
			log.debug("No se pudo releer el historial", exc_info=True)
			return vacio
		modificados = getattr(lector, "modificados", []) or []
		if callable(modificados):
			modificados = modificados()
		return {
			"nuevos": nuevos,
			"modificados": [self._de_claude(m) for m in modificados],
			"reiniciado": bool(getattr(lector, "reiniciado", False)),
		}

	@staticmethod
	def _de_claude(mensaje: Any) -> MensajeVista:
		datos = dict(getattr(mensaje, "datos", None) or {})
		ancla = str(getattr(mensaje, "ancla", "") or "")
		if ancla:
			datos["ancla"] = ancla
		return MensajeVista(mensaje.rol, mensaje.texto, mensaje.fecha, mensaje.detalle, mensaje.herramienta,
			mensaje.id, list(getattr(mensaje, "cambios", []) or []), datos)

	def buscar(self, consulta: str, cancelado: Callable[[], bool] | None = None,
			maximo: int = 500) -> list[tuple[str, str, MensajeVista]]:
		"""Busca en todas las sesiones: propias, importadas, de Claude Code, de Codex y de la app de Ollama.

		Sin distinguir mayúsculas ni acentos; deben aparecer todas las palabras.
		Devuelve ``(clave, título de la sesión, mensaje)``. Bloquea: llamar desde un hilo.
		"""
		cancelado = cancelado or (lambda: False)
		palabras = normalizar(consulta).split()
		if not palabras:
			return []
		titulos = {sesion.clave: sesion.titulo or _("Sesión sin título") for sesion in self.almacen.sesiones()}
		titulos.update({clave: meta.titulo for clave, meta in self.almacen.metadatos().items() if meta.titulo})
		resultados: list[tuple[str, str, MensajeVista]] = []
		# Se recorre todo en Python (no con LIKE) para que «cancion» encuentre «canción».
		for fila in self.almacen.bd.iterar(
			"SELECT id, sesion, rol, texto, detalle, herramienta, fecha FROM mensajes ORDER BY fecha DESC",
		):
			if cancelado() or len(resultados) >= maximo:
				return resultados
			if coincide(fila["texto"] + "\n" + fila["detalle"], consulta):
				resultados.append((fila["sesion"], titulos.get(fila["sesion"], _("Sesión")),
					MensajeVista(fila["rol"], fila["texto"], fila["fecha"], fila["detalle"], fila["herramienta"], fila["id"])))
		with self._candado:
			externas = [fuente for clave, fuente in self._externas.items() if clave.startswith("claude:")]
		if externas:
			try:
				from app.services.historial import claude as historial_claude

				for sesion, mensaje in historial_claude.buscar_en_sesiones(externas, consulta, maximo - len(resultados), cancelado):
					resultados.append((sesion.clave, titulos.get(sesion.clave, sesion.titulo), self._de_claude(mensaje)))
			except Exception:  # noqa: BLE001 - un historial ilegible no debe anular el resto de resultados
				log.exception("Falló la búsqueda en el historial de Claude Code")
		with self._candado:
			# Las de otros equipos no se buscan: habría que traer sus archivos enteros por SSH.
			hilos = [clave for clave, fuente in self._externas.items()
				if clave.startswith("codex:") and not (isinstance(fuente, dict) and fuente.get("equipo"))]
			chats = [clave for clave in self._externas if clave.startswith("ollama:")]
		if hilos and len(resultados) < maximo and not cancelado():
			try:
				from app.services.historial import codex as historial_codex

				ids = [clave.split(":", 1)[1] for clave in hilos]
				for identificador, mensaje in historial_codex.buscar_en_hilos(
						ids, lambda texto: coincide(texto, consulta), maximo - len(resultados), cancelado):
					clave = f"codex:{identificador}"
					resultados.append((clave, titulos.get(clave) or self._titulo_externa(clave),
						MensajeVista(mensaje["rol"], mensaje["texto"], mensaje["fecha"])))
			except Exception:  # noqa: BLE001 - un historial ilegible no debe anular el resto de resultados
				log.exception("Falló la búsqueda en el historial de Codex")
		if chats and len(resultados) < maximo and not cancelado():
			try:
				from app.services.historial import ollama as historial_ollama

				ids = [clave.split(":", 1)[1].removeprefix(historial_ollama.PREFIJO) for clave in chats]
				for identificador, mensaje in historial_ollama.buscar(
						dict.fromkeys(ids, ""), lambda texto: coincide(texto, consulta), maximo - len(resultados), cancelado):
					clave = f"ollama:{historial_ollama.PREFIJO}{identificador}"
					resultados.append((clave, titulos.get(clave) or self._titulo_externa(clave),
						MensajeVista(mensaje["rol"], mensaje["texto"], mensaje["fecha"])))
			except Exception:  # noqa: BLE001 - un historial ilegible no debe anular el resto de resultados
				log.exception("Falló la búsqueda en los chats de la app de Ollama")
		return resultados

	def _titulo_externa(self, clave: str) -> str:
		fuente = self.fuente_externa(clave)
		if isinstance(fuente, dict):
			return str(fuente.get("titulo") or _("Sesión"))
		return str(getattr(fuente, "titulo", "") or _("Sesión"))

	def fuente_externa(self, clave: str) -> Any:
		with self._candado:
			return self._externas.get(clave)

	# ------------------------------------------------------------------
	# Conversaciones
	# ------------------------------------------------------------------

	def nueva_sesion(self, proveedor_id: str, ajustes: AjustesSesion) -> str:
		"""Registra una sesión propia nueva (todavía sin enviar nada) y devuelve su clave."""
		if proveedor_id not in self.proveedores:
			raise ValueError(_("Agente desconocido"))
		clave = nueva_clave()
		ahora = time.time()
		self.almacen.guardar_sesion(SesionPropia(
			clave=clave, proveedor=proveedor_id, titulo=ajustes.titulo, carpeta=str(ajustes.carpeta),
			id_externo=ajustes.id_externo, modelo=ajustes.modelo, esfuerzo=ajustes.esfuerzo,
			modo_permiso=ajustes.modo_permiso, creada=ahora, actividad=ahora, bifurcada_de=ajustes.bifurcar_de,
			reglas=list(ajustes.reglas_permitidas), extra=dict(ajustes.extra),
		))
		if not remoto.es_remota(ajustes.extra):  # las carpetas de otro equipo no son recientes de Windows
			self.almacen.usar_carpeta(str(ajustes.carpeta))
		return clave

	def puede_seguir_original(self, clave: str) -> bool:
		"""Si una sesión de otro programa se puede seguir tal cual (sin copia): Claude Code y Codex."""
		if clave.startswith(("ctrlia:", PREFIJO_IMPORTADA)) or ":" not in clave:
			return False
		proveedor_id, identificador = clave.split(":", 1)
		if getattr(self.fuente_externa(clave), "conservada", False):
			return False  # Claude Code ya no la tiene: no hay original que seguir
		return proveedor_id in AGENTES_CON_ORIGINAL and proveedor_id in self.proveedores and not identificador.startswith("local_")

	def _comprobar_libre(self, fuente: Any, ahora: float | None = None) -> None:
		"""Lanza ``SesionEnUso`` si la original está abierta en otro programa o se ha usado hace muy poco."""
		ahora = time.time() if ahora is None else ahora
		abierta = bool(getattr(fuente, "abierta", False))
		estado = str(getattr(fuente, "estado", "") or (fuente.get("estado") if isinstance(fuente, dict) else "") or "")
		actividad = getattr(fuente, "actividad", None)
		if actividad is None and isinstance(fuente, dict):
			actividad = fuente.get("actualizado")
		try:
			hace = ahora - float(actividad or 0)
		except (TypeError, ValueError):
			hace = RECIENTE_EN_USO + 1
		if abierta or estado in (Estado.TRABAJANDO, Estado.ESPERANDO_USUARIO, Estado.SEGUNDO_PLANO) or 0 <= hace < RECIENTE_EN_USO:
			raise SesionEnUso(_(
				"La sesión original está abierta o se ha usado hace menos de dos minutos en el otro programa. "
				"Si la siguieras aquí a la vez, las dos conversaciones se mezclarían."
			))

	def continuar_con_historial(self, clave_origen: str, titulo: str = "", original: bool = False) -> str:
		"""«Continuar aquí» desde la interfaz (bloquea: lee el historial, quizá por SSH).

		Crea la sesión (copia o, con ``original``, la misma sesión) y le pone delante
		los mensajes que ya tenía, para leerla entera en Ctrl+IA. Si no se pueden
		leer, la sesión se crea igual y lo dice un aviso.
		"""
		proveedor_id = clave_origen.split(":", 1)[0]
		copiar = not clave_origen.startswith(("ctrlia:", PREFIJO_IMPORTADA)) and proveedor_id in ("claude", "codex", "ollama")
		anteriores: list[MensajeVista] = []
		fallo = ""
		if copiar:
			try:
				anteriores = [m for m in self.mensajes(clave_origen) if m.rol != "anteriores" and m.id != ID_AVISO_CONSERVADA]
			except Exception as error:  # noqa: BLE001 - sin historial se continúa igual: el agente sí lo recuerda
				log.warning("No se pudo copiar el historial de %s", clave_origen, exc_info=True)
				fallo = str(error)
		clave = self.continuar_aqui(clave_origen, titulo, original=original)
		if anteriores:
			self.almacen.reemplazar_mensajes(clave, [
				{"rol": m.rol, "texto": m.texto, "detalle": m.detalle, "herramienta": m.herramienta,
					"fecha": m.fecha, "datos": {"cambios": list(m.cambios or []), "anterior": True}}
				for m in anteriores
			])
		elif fallo:
			self.almacen.anadir_mensaje(clave, "sistema", _("No se ha podido traer aquí la conversación anterior ({error}), "
				"pero el agente la recuerda entera.").format(error=fallo))
		return clave

	def continuar_aqui(self, clave_origen: str, titulo: str = "", original: bool = False) -> str:
		"""Crea una sesión propia que continúa una sesión de un agente.

		De fábrica la bifurca (una copia: la original no cambia). Con ``original``,
		en Claude Code y Codex la sesión de Ctrl+IA ES la original (``--resume`` sin
		copia, ``thread/resume``): lo que hables aquí se verá después en la terminal,
		la app o el otro equipo. Solo si la original no está abierta ni se ha usado
		hace muy poco (``SesionEnUso``).
		"""
		if clave_origen.startswith(PREFIJO_IMPORTADA):
			# Una importada no se sigue: se empieza otra sesión con ``preparar_desde_importada``.
			raise ValueError(_(
				"Esta sesión se importó de otro equipo y es de solo lectura: el agente de este equipo no la tiene. "
				"«Continuar aquí» crea una sesión nueva en este equipo que le cuenta la conversación al agente."
			))
		proveedor_id, identificador = clave_origen.split(":", 1)
		if clave_origen.startswith("ctrlia:"):
			original = self.almacen.sesion(clave_origen)
			if original is None or not original.id_externo:
				raise ValueError(_("Esa sesión todavía no tiene nada que continuar"))
			proveedor_id, identificador = original.proveedor, original.id_externo
			carpeta = original.carpeta
			titulo = titulo or _("{t} (continuación)").format(t=original.titulo)
			modelo, esfuerzo, modo = original.modelo, original.esfuerzo, original.modo_permiso
			datos_remotos = remoto.datos_remotos(original.extra)
			if datos_remotos is not None:
				# En otro equipo: la carpeta no se comprueba desde Windows y la continuación sigue allí.
				if proveedor_id not in self.proveedores:
					raise ValueError(_("Ese agente no está disponible"))
				sistema = "macos" if remoto.rutas_posix(original.extra, self._opcion) else "windows"
				ajustes = AjustesSesion(carpeta=remoto.ruta_pura(str(carpeta), sistema), titulo=titulo, bifurcar_de=identificador,
					modelo=modelo, esfuerzo=esfuerzo, modo_permiso=modo, extra={"remoto": dict(datos_remotos)})
				return self.nueva_sesion(proveedor_id, ajustes)
		else:
			fuente = self.fuente_externa(clave_origen)
			if getattr(fuente, "conservada", False):
				# ``--resume`` fallaría: se sigue con ``preparar_desde_conservada`` (una sesión nueva con el contexto).
				raise ValueError(_(TEXTO_CONSERVADA))
			carpeta = str(getattr(fuente, "carpeta", "") or (fuente.get("carpeta") if isinstance(fuente, dict) else "") or "")
			titulo_original = str(getattr(fuente, "titulo", "") or (fuente.get("titulo") if isinstance(fuente, dict) else "") or "")
			titulo = titulo or _("{t} (continuación)").format(t=titulo_original or _("Sesión"))
			modelo = esfuerzo = modo = ""
			if original and self.puede_seguir_original(clave_origen):
				self._comprobar_libre(fuente)
				# El mismo texto que se añade al título (en el idioma de la interfaz), sin el título.
				sufijo = _("{t} (continuación)").format(t="")
				if sufijo and titulo.endswith(sufijo):
					titulo = titulo_original or titulo.removesuffix(sufijo)
			else:
				original = False
			equipo = self._equipo_de_fuente(fuente)
			if equipo is not None:
				return self._continuar_en_equipo(equipo, proveedor_id, identificador, carpeta, titulo, original, clave_origen)
			if proveedor_id == "ollama":
				# Un chat de la app de Ollama no tiene carpeta: el modelo no entra en ninguna.
				carpeta = carpeta or str(Path.home())
				modelo = str(fuente.get("modelo") or "") if isinstance(fuente, dict) else ""
		if proveedor_id not in self.proveedores:
			raise ValueError(_("Ese agente no está disponible"))
		if proveedor_id == "antigravity" and not clave_origen.startswith("ctrlia:"):
			return self._retomar_antigravity(identificador, carpeta, titulo)
		if not carpeta or not Path(carpeta).is_dir():
			raise ValueError(_("La carpeta de esa sesión ya no existe"))
		if not modo:
			# Una sesión de otro programa no guarda su modo: se usa el inicial de la configuración del agente.
			try:
				modo = self.proveedores[proveedor_id].modo_sin_dialogo(Path(carpeta))
			except Exception:  # noqa: BLE001 - sin modo, el agente usa el suyo
				log.warning("No se pudo leer el modo de permisos inicial de %s", proveedor_id, exc_info=True)
		if original and not clave_origen.startswith("ctrlia:"):
			ajustes = AjustesSesion(carpeta=Path(carpeta), titulo=titulo, id_externo=identificador,
				modelo=modelo, esfuerzo=esfuerzo, modo_permiso=modo, extra={"original": clave_origen})
		else:
			ajustes = AjustesSesion(carpeta=Path(carpeta), titulo=titulo, bifurcar_de=identificador,
				modelo=modelo, esfuerzo=esfuerzo, modo_permiso=modo)
		return self.nueva_sesion(proveedor_id, ajustes)

	def preparar_desde_importada(self, clave: str, clave_importada: str) -> Any:
		"""Convierte la sesión propia recién creada ``clave`` en la continuación de una importada (#228, fase 2).

		Le copia los mensajes de la importada (para leerlos aquí; la importada no se
		toca), añade un aviso que lo explica y deja en ``extra["contexto_importada"]``
		el resumen que irá delante del primer mensaje al agente (``_con_importada``).
		Devuelve el ``ContextoImportada`` (dice si el resumen va recortado).
		"""
		from app.services import intercambio

		if not clave.startswith("ctrlia:") or not clave_importada.startswith(PREFIJO_IMPORTADA):
			raise ValueError(_("Solo una sesión de Ctrl+IA puede continuar una sesión importada"))
		sesion = self.almacen.sesion(clave)
		importada = self.almacen.sesion(clave_importada)
		if sesion is None or importada is None:
			raise ValueError(_("La sesión importada ya no existe"))
		datos_importada = importada.extra.get("importada") if isinstance(importada.extra.get("importada"), dict) else {}
		equipo = str(datos_importada.get("equipo") or "")
		guardados = self.almacen.mensajes(clave_importada)
		contexto = intercambio.contexto_para_continuar(guardados, importada.titulo, equipo, importada.proveedor)
		ya_tenia = self.almacen.mensajes(clave)
		copia = [
			{"rol": m.rol, "texto": m.texto, "detalle": m.detalle, "herramienta": m.herramienta, "fecha": m.fecha,
				"datos": {"cambios": list(m.datos.get("cambios") or []), "anterior": True}}
			for m in guardados
		]
		if contexto.recortada:
			aviso = _(
				"Esta sesión continúa «{titulo}», importada de {equipo}. Arriba están sus "
				"mensajes para leerlos; el agente de este equipo no los tiene, así que con tu primer mensaje le llegará la "
				"conversación anterior, recortada a lo más importante (el primer mensaje y los más recientes). La sesión "
				"importada no cambia.")
		else:
			aviso = _(
				"Esta sesión continúa «{titulo}», importada de {equipo}. Arriba están sus "
				"mensajes para leerlos; el agente de este equipo no los tiene, así que con tu primer mensaje le llegará la "
				"conversación anterior, entera. La sesión importada no cambia.")
		aviso = aviso.format(titulo=importada.titulo, equipo=equipo or _("otro equipo"))
		copia.append({"rol": "sistema", "texto": aviso, "fecha": time.time()})
		copia += [{"rol": m.rol, "texto": m.texto, "detalle": m.detalle, "herramienta": m.herramienta, "fecha": m.fecha,
			"id_origen": m.id_origen, "datos": m.datos} for m in ya_tenia]
		self.almacen.reemplazar_mensajes(clave, copia)
		extra = dict(sesion.extra or {})
		extra["desde_importada"] = clave_importada
		extra["contexto_importada"] = contexto.texto
		self.almacen.actualizar_sesion(clave, extra=extra)
		with self._candado:
			viva = self._conversaciones.get(clave)
		if viva is not None:
			viva.ajustes.extra.update(desde_importada=clave_importada, contexto_importada=contexto.texto)
		return contexto

	def preparar_desde_conservada(self, clave: str, clave_conservada: str, mensajes: Sequence[MensajeVista]) -> Any:
		"""Convierte la sesión propia recién creada ``clave`` en la continuación de una sesión conservada.

		Claude Code ya no tiene esa conversación, así que no se puede bifurcar: como con
		una importada, la sesión nueva recibe los mensajes (``mensajes``, ya leídos desde
		un hilo) y el primero que se envíe al agente lleva delante la conversación anterior.
		Devuelve el ``ContextoImportada``.
		"""
		from app.services import intercambio

		sesion = self.almacen.sesion(clave)
		if not clave.startswith("ctrlia:") or sesion is None:
			raise ValueError(_("Solo una sesión de Ctrl+IA puede continuar una sesión conservada"))
		leidos = [m for m in mensajes if m.id != ID_AVISO_CONSERVADA]
		titulo = self._titulo_externa(clave_conservada)
		contexto = intercambio.contexto_para_continuar(leidos, titulo, "", "claude", motivo=_(MOTIVO_CONSERVADA))
		copia = [
			{"rol": m.rol, "texto": m.texto, "detalle": m.detalle, "herramienta": m.herramienta, "fecha": m.fecha,
				"datos": {"cambios": list(m.cambios or []), "anterior": True}}
			for m in leidos
		]
		if contexto.recortada:
			aviso = _("Esta sesión continúa «{titulo}», de la que Claude Code ya borró la conversación. Arriba están sus "
				"mensajes para leerlos; con tu primer mensaje, al agente le llegará la conversación anterior, recortada a lo "
				"más importante (el primer mensaje y los más recientes).")
		else:
			aviso = _("Esta sesión continúa «{titulo}», de la que Claude Code ya borró la conversación. Arriba están sus "
				"mensajes para leerlos; con tu primer mensaje, al agente le llegará la conversación anterior, entera.")
		copia.append({"rol": "sistema", "fecha": time.time(), "texto": aviso.format(titulo=titulo)})
		self.almacen.reemplazar_mensajes(clave, copia)
		self._dejar_contexto(clave, sesion, contexto.texto, desde_conservada=clave_conservada)
		return contexto

	def seguir_con_contexto(self, clave: str) -> str:
		"""Sigue una sesión propia cuya conversación ya no tiene Claude Code (``--resume`` falló).

		La sesión empieza una conversación nueva en el agente (sin ``--resume``) y el próximo
		mensaje lleva delante lo que hay guardado aquí (o, si es una continuación que aún no
		tiene mensajes, lo de la sesión de la que sale). El mensaje que no llegó al agente se
		quita de ese resumen y se devuelve, para que la persona decida si lo reenvía: nunca se
		reenvía solo. Devuelve su texto, o ``""``.
		"""
		from app.services import intercambio

		sesion = self.almacen.sesion(clave)
		if not clave.startswith("ctrlia:") or sesion is None:
			raise ValueError(_("Solo se puede hacer con una sesión de Ctrl+IA"))
		guardados = list(self.almacen.mensajes(clave))
		pendiente = ""
		for indice in range(len(guardados) - 1, -1, -1):
			if guardados[indice].rol == "usuario":
				pendiente = guardados.pop(indice).texto
				break
			if guardados[indice].rol == "asistente":
				break
		if not any(m.rol in ("usuario", "asistente") for m in guardados) and sesion.bifurcada_de:
			origen = next((s for s in self.almacen.sesiones()
				if s.id_externo == sesion.bifurcada_de and s.clave.startswith("ctrlia:")), None)
			if origen is not None:
				guardados = list(self.almacen.mensajes(origen.clave))
		contexto = intercambio.contexto_para_continuar(guardados, sesion.titulo, "", sesion.proveedor,
			motivo=_(MOTIVO_SIN_TRANSCRIPCION))
		self.cerrar_conversacion(clave)
		self._dejar_contexto(clave, sesion, contexto.texto, id_externo="", bifurcada_de="")
		if contexto.recortada:
			aviso = _("Claude Code ya no tenía esta conversación. A partir de aquí es una conversación nueva para el agente: "
				"con tu próximo mensaje recibirá lo que hay guardado en esta sesión, recortado porque es muy largo.")
		else:
			aviso = _("Claude Code ya no tenía esta conversación. A partir de aquí es una conversación nueva para el agente: "
				"con tu próximo mensaje recibirá lo que hay guardado en esta sesión.")
		self.almacen.anadir_mensaje(clave, "sistema", aviso)
		return pendiente

	def _dejar_contexto(self, clave: str, sesion: SesionPropia, contexto: str, **cambios: Any) -> None:
		"""Deja ``contexto`` en ``extra`` para que ``_con_importada`` lo ponga delante del próximo mensaje."""
		desde = {nombre: cambios.pop(nombre) for nombre in list(cambios) if nombre.startswith("desde_")}
		extra = dict(sesion.extra or {})
		extra.update(desde, contexto_importada=contexto)
		self.almacen.actualizar_sesion(clave, extra=extra, **cambios)
		with self._candado:
			viva = self._conversaciones.get(clave)
		if viva is not None:
			viva.ajustes.extra.update(desde, contexto_importada=contexto)

	def contexto_pendiente(self, clave: str) -> bool:
		"""Si la sesión aún tiene que contarle al agente la conversación importada que continúa."""
		sesion = self.almacen.sesion(clave)
		return sesion is not None and bool(sesion.extra.get("contexto_importada"))

	def _con_importada(self, clave: str, conversacion: Conversacion, texto: str) -> str:
		"""Pone delante del primer mensaje al agente el resumen de la sesión importada que se continúa (una vez)."""
		contexto = str(conversacion.ajustes.extra.pop("contexto_importada", "") or "")
		sesion = self.almacen.sesion(clave)
		if sesion is not None and "contexto_importada" in sesion.extra:
			contexto = contexto or str(sesion.extra.get("contexto_importada") or "")
			guardado = dict(sesion.extra)
			guardado.pop("contexto_importada", None)
			guardado["contexto_importada_enviado"] = time.time()
			self.almacen.actualizar_sesion(clave, extra=guardado)
		return contexto + "\n\n" + texto if contexto else texto

	def _continuar_en_equipo(self, equipo: remoto.EquipoSSH, proveedor_id: str, identificador: str, carpeta: str,
			titulo: str, original: bool = False, clave_origen: str = "") -> str:
		"""Sesión propia que continúa en su mismo equipo por SSH una sesión que ya existía allí (copia u original)."""
		if proveedor_id not in self.proveedores:
			raise ValueError(_("Ese agente no está disponible"))
		if not identificador or identificador.startswith("local_"):
			raise ValueError(_("Esta sesión de la app de Claude todavía no tiene conversación que continuar"))
		if not carpeta:
			raise ValueError(_("Esa sesión no dice en qué carpeta trabajaba"))
		# La carpeta es del otro equipo: no se comprueba desde Windows. Sin modo elegido, el agente usa el suyo.
		extra: dict[str, Any] = {"remoto": {"equipo": equipo.id, "nombre": equipo.nombre, "carpeta": carpeta,
			"sistema": equipo.sistema}}
		ruta = remoto.ruta_pura(carpeta, equipo.sistema)
		if original:
			# La misma sesión del otro equipo: lo que se hable aquí queda allí, en su terminal o su app.
			extra["original"] = clave_origen
			ajustes = AjustesSesion(carpeta=ruta, titulo=titulo, id_externo=identificador, extra=extra)
		else:
			ajustes = AjustesSesion(carpeta=ruta, titulo=titulo, bifurcar_de=identificador, extra=extra)
		return self.nueva_sesion(proveedor_id, ajustes)

	def _retomar_antigravity(self, identificador: str, carpeta: str, titulo: str) -> str:
		"""Sesión propia que sigue una conversación de Antigravity CLI con ``agy --conversation``.

		Antigravity no sabe copiar conversaciones: la sesión sigue la misma, que deja de
		salir aparte en la lista porque ya es de Ctrl+IA.
		"""
		from app.services.historial import antigravity as historial_antigravity

		if not historial_antigravity.se_puede_retomar(identificador):
			raise ValueError(_(
				"Esta conversación es de la app de escritorio de Antigravity, y Antigravity CLI no puede retomarla. "
				"Pulsa Control+O para abrir su carpeta en la app y seguirla allí."
			))
		if not carpeta or not Path(carpeta).is_dir():
			raise ValueError(_("La carpeta de esa sesión ya no existe"))
		ajustes = AjustesSesion(carpeta=Path(carpeta), titulo=titulo, id_externo=identificador)
		return self.nueva_sesion("antigravity", ajustes)

	def conversacion(self, clave: str, crear: bool = True) -> Conversacion | None:
		"""Conversación viva de una sesión propia (la crea si hace falta)."""
		if not clave.startswith("ctrlia:"):
			return None  # las importadas viven en la misma tabla, pero son de solo lectura
		with self._candado:
			existente = self._conversaciones.get(clave)
			if existente is not None or not crear:
				return existente
			sesion = self.almacen.sesion(clave)
			if sesion is None:
				return None
			proveedor = self.proveedores.get(sesion.proveedor)
			if proveedor is None:
				raise ValueError(_("El agente de esta sesión no está disponible"))
			ajustes = AjustesSesion(
				carpeta=Path(sesion.carpeta), modelo=sesion.modelo, esfuerzo=sesion.esfuerzo,
				modo_permiso=sesion.modo_permiso, titulo=sesion.titulo, id_externo=sesion.id_externo,
				# Mientras la copia no exista en el agente (sin id propio), hay que bifurcar;
				# después se retoma la copia como cualquier otra sesión.
				bifurcar_de=sesion.bifurcada_de if not sesion.id_externo else "",
				reglas_permitidas=list(sesion.reglas), extra=dict(sesion.extra),
			)
			if sesion.proveedor == "claude":
				# Preferencias, Agentes: que Claude pregunte con AskUserQuestion (no se guarda en la sesión: vale la de ahora).
				from app.services.agentes.claude import CLAVE_PREGUNTAS_HERRAMIENTA

				ajustes.extra[CLAVE_PREGUNTAS_HERRAMIENTA] = bool(self._opcion("agentes.preguntas_con_herramienta", False))
			conversacion = proveedor.crear_conversacion(ajustes, lambda evento, c=clave: self._recibir(c, evento))
			# Aquí: importa este módulo.
			from app.services.herramientas_sesiones import HerramientasSesiones

			conversacion.herramientas_sesiones = HerramientasSesiones(self, clave)
			self._conversaciones[clave] = conversacion
			return conversacion

	def creditos(self, clave: str) -> BloqueoCreditos | None:
		"""Si un mensaje a esa sesión se cobraría en créditos de uso (``None``: no; ver ``Proveedor.creditos_para``)."""
		if not clave.startswith("ctrlia:"):
			return None
		conversacion = self.conversacion(clave, crear=False)
		sesion = self.almacen.sesion(clave) if conversacion is None else None
		if conversacion is None and sesion is None:
			return None
		proveedor = self.proveedores.get(sesion.proveedor if sesion is not None else self.proveedor_de(clave))
		if proveedor is None:
			return None
		modelo = conversacion.ajustes.modelo if conversacion is not None else sesion.modelo
		creditos_para = getattr(proveedor, "creditos_para", None)
		if not callable(creditos_para):
			return None
		try:
			return creditos_para(modelo)
		except Exception:  # noqa: BLE001 - un agente que falla aquí no impide enviar
			log.exception("No se pudo saber si el mensaje se cobraría en créditos de uso")
			return None

	def enviar(self, clave: str, texto: str, adjuntos: Sequence[Adjunto] = (), ahora: bool = False,
			con_creditos: bool = False, relevo: bool = False) -> int:
		"""Guarda el mensaje de la persona y lo envía al agente. Devuelve el id del mensaje guardado.

		:param relevo: lo pasa la conversación automática entre sesiones, no lo escribe la persona.
		:param con_creditos: la persona ha elegido, para este mensaje y solo para él, enviarlo aunque se cobre en
			créditos de uso. Sin eso, si se cobraría (``creditos``), lanza ``CreditosDeUso`` sin guardar nada.
		"""
		conversacion = self.conversacion(clave)
		if conversacion is None:
			raise ValueError(_("Solo se puede escribir en las sesiones de Ctrl+IA"))
		bloqueo = self.creditos(clave)
		if bloqueo is not None and not (bloqueo.preguntar and con_creditos):
			raise CreditosDeUso(bloqueo)
		# Escribir otra cosa en la sesión cancela el mensaje que esperaba a que se reiniciara el límite.
		if not getattr(self._local, "reenviando", False):
			self.cancelar_retenido(clave, "otro_mensaje")
		datos = {"adjuntos": [str(a.ruta) for a in adjuntos]} if adjuntos else None
		self._retirar_preguntas_escritas(clave)
		with self._candado:
			self._turno_con_pregunta.pop(clave, None)
			self._ultimo_enviado[clave] = (texto, list(adjuntos))
		id_mensaje = self.almacen.anadir_mensaje(clave, "usuario", texto, datos=datos)
		self.almacen.actualizar_sesion(clave, actividad=time.time())
		# Lo que se guarda y se ve es lo que escribió la persona; al agente le puede llegar con la
		# presentación de las skills elegidas delante.
		texto = self._con_skills(clave, conversacion, texto)
		# La continuación de una importada le cuenta antes al agente la conversación anterior (#228).
		texto = self._con_importada(clave, conversacion, texto)
		# Tras deshacer cambios de archivos, el agente lo sabe con este mensaje.
		texto = self._con_deshacer(clave, conversacion, texto)
		if bloqueo is not None:
			log.info("Mensaje enviado con créditos de uso porque así lo ha elegido la persona")
			conversacion.permitir_creditos(texto)
		if relevo and hasattr(conversacion, "marcar_relevo"):
			# Lo pasa la conversación entre sesiones: el agente no debe tomarlo como dicho por la persona.
			conversacion.marcar_relevo(texto)
		# Punto de restauración antes de que el agente toque nada: el mensaje sale tras él, desde un hilo.
		if self._enviar_con_punto(clave, conversacion, id_mensaje, texto, adjuntos, ahora):
			return id_mensaje
		if ahora:
			conversacion.enviar_ahora(texto)
		else:
			conversacion.enviar(texto, adjuntos)
		self._apuntar_uuid_claude(clave, conversacion, id_mensaje)
		return id_mensaje

	def anadir_al_turno(self, clave: str, texto: str) -> int:
		"""Guarda el mensaje y lo mete en el turno en marcha. Devuelve el id del mensaje guardado.

		Se guarda antes de entregarlo para que quede delante de lo que responda el
		agente; lo que pase con él llega después (``_apuntar_entrega``). Si la
		entrega falla aquí mismo, no salió nada: el mensaje se quita y se relanza el
		error, con el texto aún en el cuadro.
		"""
		conversacion = self.conversacion(clave, crear=False)
		if conversacion is None:
			raise ValueError(_("Solo se puede añadir un mensaje al turno de una conversación abierta"))
		id_mensaje = self.almacen.anadir_mensaje(clave, "usuario", texto, datos={"anadido_al_turno": True})
		with self._candado:
			self._anadidos.setdefault(clave, []).append((id_mensaje, texto))
		try:
			conversacion.anadir_al_turno(texto)
		except Exception:
			self._sacar_anadido(clave, texto)
			self.almacen.borrar_mensaje(id_mensaje)
			raise
		return id_mensaje

	def _sacar_anadido(self, clave: str, texto: str) -> int:
		"""Saca de los pendientes el mensaje añadido más antiguo con ese texto; 0 si no estaba."""
		with self._candado:
			pendientes = self._anadidos.get(clave, [])
			for indice, (id_mensaje, escrito) in enumerate(pendientes):
				if escrito == texto:
					del pendientes[indice]
					return id_mensaje
		return 0

	def _apuntar_entrega(self, clave: str, datos: dict[str, Any]) -> None:
		"""Qué pasó con un mensaje añadido al turno, según el aviso del agente.

		``devolver_texto``: no se envió (``no_entregado``); la interfaz lo quita al
		tenerlo en el cuadro de respuesta, nunca antes, porque hasta entonces ese
		mensaje es la única copia que sobrevive a cerrar el programa.
		``sin_confirmar``: puede haberlo recibido; se queda marcado.
		``texto_anadido``: confirmado, no hay nada que apuntar.
		"""
		texto = datos.get("devolver_texto") or datos.get("sin_confirmar") or datos.get("texto_anadido")
		if not texto:
			return
		id_mensaje = self._sacar_anadido(clave, str(texto))
		marca = "no_entregado" if datos.get("devolver_texto") else "sin_confirmar" if datos.get("sin_confirmar") else ""
		if not id_mensaje or not marca:
			return
		with self._candado_solicitudes:  # otro hilo puede estar apuntando una petición en este mismo mensaje
			guardado = self.almacen.mensaje(id_mensaje)
			if guardado is None:
				return
			self.almacen.actualizar_mensaje(id_mensaje, datos=dict(guardado.datos, **{marca: True}))
		datos["id_anadido"] = id_mensaje

	def _mensaje_no_enviado(self, clave: str, datos: dict[str, Any]) -> None:
		"""El agente devuelve un mensaje de su cola sin enviarlo: se busca el guardado para quitarlo de la lista.

		Lo de la cola puede llevar delante lo que añade el gestor (skills, la conversación anterior): vale con que acabe
		igual, como en ``Conversacion.retirar_de_cola``. Al cuadro vuelve el texto de la persona.
		"""
		enviado = str(datos.get("devolver_texto") or "")
		for mensaje in self.almacen.ultimos_mensajes(clave, 50):
			if mensaje.rol != "usuario" or mensaje.datos.get("no_entregado"):
				continue
			if mensaje.texto and (enviado == mensaje.texto or enviado.endswith("\n\n" + mensaje.texto)):
				with self._candado_solicitudes:
					self.almacen.actualizar_mensaje(mensaje.id, datos=dict(mensaje.datos, no_entregado=True))
				datos["devolver_texto"] = mensaje.texto
				datos["id_anadido"] = mensaje.id
				return

	def revisiones_automaticas(self, clave: str) -> list[Any]:
		"""Las decisiones de la revisión automática de Codex en esta sesión (mensajes guardados), de la primera a la última."""
		return self.almacen.mensajes_con_dato(clave, "sistema", "revision_automatica")

	def retirar_de_cola(self, clave: str, id_mensaje: int, texto: str) -> bool:
		"""Saca de la cola del agente un mensaje tuyo que aún no ha salido y lo quita de la conversación.

		``False`` si ya no estaba en la cola (ya lo tiene el agente): entonces no se toca nada.
		"""
		conversacion = self.conversacion(clave, crear=False)
		if conversacion is None or not conversacion.retirar_de_cola(texto):
			return False
		if id_mensaje:
			self.almacen.borrar_mensaje(id_mensaje)
		return True

	def retirar_no_entregado(self, id_mensaje: int) -> bool:
		"""Quita un mensaje rechazado cuyo texto ya está en el cuadro de respuesta. ``True`` si se quitó.

		Si tiene una petición del agente apuntada se queda, marcado «No entregado»:
		borrarlo se llevaría también el rastro de esa petición.
		"""
		guardado = self.almacen.mensaje(id_mensaje) if id_mensaje else None
		if guardado is None or guardado.datos.get("solicitudes"):
			return False
		return self.almacen.borrar_mensaje(id_mensaje)

	def _con_skills(self, clave: str, conversacion: Conversacion, texto: str) -> str:
		"""Da a la conversación las skills del catálogo elegidas para la sesión (``extra["skills"]``).

		Claude Code en este equipo las recibe de forma nativa (``conversacion.skills``,
		que monta su complemento). A los demás se les presentan delante del mensaje
		la primera vez y cada vez que cambia la lista (``extra["skills_presentadas"]``).
		"""
		from app.services import skills_sesion

		extra = conversacion.ajustes.extra
		ids = [i for i in extra.get("skills") or [] if isinstance(i, int)]
		try:
			from app.services import catalogo_skills

			datos = catalogo_skills.datos_para_sesion(self.almacen, ids) if ids else []
		except Exception:  # noqa: BLE001 - un catálogo ilegible no impide enviar el mensaje
			log.warning("No se pudieron leer las skills elegidas para la sesión", exc_info=True)
			datos = []
		datos = [d for d in datos if d.get("existe", True)]
		conversacion.skills = datos
		sesion = self.almacen.sesion(clave)
		proveedor = self.proveedor(sesion.proveedor) if sesion is not None else None
		remota = remoto.es_remota(extra)
		nativo = proveedor is not None and getattr(proveedor.capacidades, "skills_nativas", False) and not remota
		firma = skills_sesion.firma(datos)
		anterior = str(extra.get("skills_presentadas") or "")
		if nativo or firma == anterior:
			return texto
		extra["skills_presentadas"] = firma
		if sesion is not None:
			guardado = dict(sesion.extra or {})
			guardado["skills_presentadas"] = firma
			self.almacen.actualizar_sesion(clave, extra=guardado)
		if not datos:
			return _(skills_sesion.AVISO_SIN_SKILLS) + "\n\n" + texto
		con_contenido = remota or (proveedor is not None and proveedor.id == "ollama")
		return skills_sesion.presentacion(datos, con_contenido) + "\n\n" + texto

	def abrir_en_linea(self, clave: str) -> bool:
		"""Arranca el agente de una sesión sin enviar nada (control remoto desde el principio). ``True`` si lo hizo."""
		conversacion = self.conversacion(clave)
		abrir = getattr(conversacion, "abrir_en_linea", None)
		return bool(callable(abrir) and abrir())

	def desconectar(self, clave: str) -> bool:
		"""Cierra el agente de una sesión parada que sigue en línea para el control remoto. ``True`` si lo estaba."""
		conversacion = self.conversacion(clave, crear=False)
		desconectar = getattr(conversacion, "desconectar", None)
		return bool(callable(desconectar) and desconectar())

	def en_linea_hasta(self, clave: str) -> float:
		"""Hasta cuándo sigue en línea para el control remoto (0: no lo está)."""
		conversacion = self.conversacion(clave, crear=False)
		hasta = getattr(conversacion, "en_linea_hasta", None)
		return float(hasta()) if callable(hasta) else 0.0

	def detener(self, clave: str) -> list[str]:
		"""Detiene el turno y devuelve los mensajes que estaban en cola."""
		self.cancelar_retenido(clave, "detener")
		# Los que esperaban su punto de restauración aún no habían salido: son los más recientes.
		retenidos = self._retirar_envios(clave)
		conversacion = self.conversacion(clave, crear=False)
		if conversacion is None:
			return retenidos
		pendientes = conversacion.pendientes()
		conversacion.detener()
		if pendientes:
			self._sin_punto_en_cola(clave)
		return pendientes + retenidos

	def responder(self, clave: str, solicitud_id: str, respuesta: RespuestaPermiso) -> int | None:
		"""Pasa la respuesta al agente y la apunta junto a la petición.

		Devuelve el identificador del mensaje en el que quedó apuntada (para
		refrescar su fila) o ``None`` si no se apuntó en ninguno.
		"""
		conversacion = self.conversacion(clave, crear=False)
		with self._candado:
			solicitud = self._solicitudes.get(clave, {}).pop(solicitud_id, None)
		if solicitud is not None and solicitud.datos.get("pregunta_escrita"):
			# No la hizo el agente con su herramienta: la interfaz envía lo contestado como el siguiente mensaje
			# de la persona (``preguntas_escritas.texto_respuesta``); aquí solo se apunta.
			return self._apuntar_respuesta(clave, solicitud_id, solicitud, respuesta)
		if conversacion is not None:
			conversacion.responder(solicitud_id, respuesta)
			reglas = list(conversacion.ajustes.reglas_permitidas)
			self.almacen.actualizar_sesion(clave, reglas=reglas, modo_permiso=conversacion.ajustes.modo_permiso)
		try:
			return self._apuntar_respuesta(clave, solicitud_id, solicitud, respuesta)
		except Exception:  # noqa: BLE001 - la respuesta ya ha llegado al agente; apuntarla es secundario
			log.exception("No se pudo guardar la respuesta a una petición del agente")
			return None

	# ------------------------------------------------------------------
	# Peticiones del agente guardadas con los mensajes (indicadores y «Decisiones»)
	# ------------------------------------------------------------------

	def datos_para_vista(self, clave: str, datos: dict[str, Any]) -> dict[str, Any]:
		"""Los datos de un mensaje guardado para mostrarlo.

		Una petición apuntada como pendiente que el agente ya no espera (Ctrl+IA
		se cerró sin responderla, o el turno acabó) se muestra «sin respuesta»:
		el indicador nunca dice que hay algo que contestar si no lo hay.
		"""
		solicitudes = datos.get("solicitudes") if isinstance(datos, dict) else None
		if not isinstance(solicitudes, list) or not solicitudes:
			return datos if isinstance(datos, dict) else {}
		with self._candado:
			vivas = set(self._solicitudes.get(clave, {}))
		copia = []
		for entrada in solicitudes:
			if isinstance(entrada, dict) and entrada.get("estado") == "pendiente" and str(entrada.get("id")) not in vivas:
				entrada = dict(entrada, estado="sin_respuesta")
			copia.append(entrada)
		return dict(datos, solicitudes=copia)

	def _mensaje_para_apuntar(self, clave: str) -> int | None:
		"""El mensaje al que pertenece lo que pasa ahora: la respuesta del agente en este turno.

		Si el agente no ha escrito nada desde tu último mensaje, el último mensaje
		que no es una herramienta (para que se vea aunque las acciones estén
		ocultas); si no hay ninguno, el último mensaje de la sesión.
		"""
		ultimos = self.almacen.ultimos_mensajes(clave, 200)
		for mensaje in ultimos:
			if mensaje.rol == "asistente":
				return mensaje.id
			if mensaje.rol == "usuario":
				break
		for mensaje in ultimos:
			if mensaje.rol not in ("herramienta", "razonamiento"):
				return mensaje.id
		return ultimos[0].id if ultimos else None

	def _apuntar_solicitud(self, clave: str, solicitud: SolicitudPermiso) -> int | None:
		"""Guarda una petición del agente en los datos del mensaje al que pertenece."""
		if not clave.startswith("ctrlia:"):
			return None
		with self._candado_solicitudes:
			if (clave, solicitud.id) in self._mensaje_de_solicitud:
				return None  # la misma petición repetida: se apunta una vez
			id_mensaje = self._mensaje_para_apuntar(clave)
			guardado = self.almacen.mensaje(id_mensaje) if id_mensaje else None
			if guardado is None:
				log.debug("No hay ningún mensaje en el que apuntar la petición %s", solicitud.id)
				return None
			datos = dict(guardado.datos)
			solicitudes = [s for s in datos.get("solicitudes") or [] if isinstance(s, dict)]
			solicitudes.append(resumen_solicitud(solicitud))
			datos["solicitudes"] = solicitudes
			self.almacen.actualizar_mensaje(guardado.id, datos=datos)
			self._mensaje_de_solicitud[(clave, solicitud.id)] = guardado.id
			return guardado.id

	def _cambiar_solicitud(self, clave: str, solicitud_id: str, **cambios: Any) -> int | None:
		"""Actualiza la petición apuntada (``estado``, ``respuesta``...). Devuelve el id del mensaje."""
		with self._candado_solicitudes:
			id_mensaje = self._mensaje_de_solicitud.get((clave, solicitud_id))
			guardado = self.almacen.mensaje(id_mensaje) if id_mensaje else None
			if guardado is None:
				return None
			datos = dict(guardado.datos)
			solicitudes = [dict(s) for s in datos.get("solicitudes") or [] if isinstance(s, dict)]
			cambiada = False
			for entrada in solicitudes:
				if str(entrada.get("id")) == solicitud_id and entrada.get("estado") == "pendiente":
					entrada.update(cambios)
					cambiada = True
			if not cambiada:
				return None
			datos["solicitudes"] = solicitudes
			self.almacen.actualizar_mensaje(guardado.id, datos=datos)
			return guardado.id

	def _apuntar_respuesta(self, clave: str, solicitud_id: str, solicitud: SolicitudPermiso | None,
			respuesta: RespuestaPermiso) -> int | None:
		opcion = None
		if solicitud is not None:
			opcion = next((o for o in solicitud.opciones if o.id == respuesta.opcion), None)
		apuntada = {
			"opcion": respuesta.opcion,
			"etiqueta": opcion.etiqueta if opcion is not None else respuesta.opcion,
			"clase": str(opcion.clase) if opcion is not None else "",
			"mensaje": respuesta.mensaje,
			"respuestas": {str(k): [str(v) for v in valores] for k, valores in (respuesta.respuestas or {}).items()},
		}
		return self._cambiar_solicitud(clave, solicitud_id, estado="respondida", respuesta=apuntada,
			fecha_respuesta=time.time())

	def _apuntar_detenido(self, clave: str) -> int | None:
		"""Marca como «detenido» el mensaje del turno que no llegó a terminar."""
		if not clave.startswith("ctrlia:"):
			return None
		with self._candado_solicitudes:
			id_mensaje = self._mensaje_para_apuntar(clave)
			guardado = self.almacen.mensaje(id_mensaje) if id_mensaje else None
			if guardado is None or guardado.rol not in ("asistente", "usuario"):
				return None
			self.almacen.actualizar_mensaje(guardado.id, datos=dict(guardado.datos, detenido=True))
			return guardado.id

	def cambiar_ajustes(self, clave: str, **cambios: Any) -> None:
		campos = {k: v for k, v in cambios.items() if k in ("modelo", "esfuerzo", "modo_permiso", "titulo")}
		self.almacen.actualizar_sesion(clave, **campos)
		conversacion = self.conversacion(clave, crear=False)
		if conversacion is not None:
			conversacion.cambiar_ajustes(**campos)
		for nombre in ("estilo", "skills", "instrucciones", "carpetas_adicionales"):
			if nombre not in cambios:
				continue
			# El estilo (Claude Code) y las skills del catálogo van en ``extra``: no hace falta tocar el esquema.
			# Las skills se le dicen (o se le cargan) al agente desde el próximo mensaje.
			sesion = self.almacen.sesion(clave)
			extra = dict(sesion.extra or {}) if sesion is not None else {}
			if nombre == "skills":
				valor: Any = [int(i) for i in cambios[nombre] or []]
			elif nombre == "carpetas_adicionales":
				valor = [str(c) for c in cambios[nombre] or [] if str(c).strip()]
			else:
				valor = str(cambios[nombre] or "")
			extra[nombre] = valor
			self.almacen.actualizar_sesion(clave, extra=extra)
			if conversacion is not None:
				conversacion.ajustes.extra[nombre] = valor

	def ocupada(self, clave: str) -> bool:
		if self._envio_pendiente(clave):
			return True  # un mensaje espera su punto de restauración para salir
		conversacion = self.conversacion(clave, crear=False)
		return conversacion is not None and conversacion.ocupada

	def sesiones_ocupadas(self) -> list[str]:
		with self._candado:
			ocupadas = [clave for clave, conv in self._conversaciones.items() if conv.ocupada]
		return ocupadas + [clave for clave in self._sesiones_con_envio() if clave not in ocupadas]

	def cerrar_conversacion(self, clave: str) -> None:
		self.cancelar_retenido(clave, "cerrar")
		try:
			self.guardar_extra_del_agente(clave)
		except Exception:  # noqa: BLE001 - al cerrar se guarda lo que se pueda
			log.exception("No se pudieron guardar los datos del agente en la sesión")
		with self._candado:
			conversacion = self._conversaciones.pop(clave, None)
			self._anadidos.pop(clave, None)
		if conversacion is not None:
			conversacion.cerrar()
			# Lo que seguía en marcha muere con su proceso: nada se queda «en marcha» para siempre.
			self.actividad.terminar_todas(clave)

	# ------------------------------------------------------------------
	# Compactar, tareas sueltas, preguntas aparte y bifurcar desde un mensaje
	# ------------------------------------------------------------------

	def _capacidades(self, clave: str) -> Any:
		proveedor = self.proveedores.get(self.proveedor_de(clave))
		return proveedor.capacidades if proveedor is not None else None

	def proveedor_de(self, clave: str) -> str:
		"""El agente de una sesión (propia, importada o de otro programa)."""
		if clave.startswith(("ctrlia:", PREFIJO_IMPORTADA)):
			sesion = self.almacen.sesion(clave)
			return sesion.proveedor if sesion is not None else ""
		return clave.split(":", 1)[0]

	def compactar(self, clave: str) -> None:
		"""Pide al agente que resuma la conversación para liberar contexto (Claude ``/compact``, Codex ``thread/compact``)."""
		conversacion = self.conversacion(clave)
		if conversacion is None:
			raise ValueError(_("Solo se puede compactar una sesión de Ctrl+IA"))
		if not conversacion.ajustes.id_externo and not conversacion.ajustes.bifurcar_de:
			raise ValueError(_("Todavía no hay nada que compactar: la conversación no ha empezado"))
		capacidades = self._capacidades(clave)
		if capacidades is None or not capacidades.compactar:
			raise ValueError(_("Este agente no deja compactar la conversación desde Ctrl+IA"))
		if conversacion.ocupada:
			raise ValueError(_("El agente está trabajando: espera a que termine o detenlo antes de compactar"))
		self.almacen.anadir_mensaje(clave, "sistema", _("Has pedido compactar la conversación."))
		conversacion.compactar()

	def detener_tarea(self, clave: str, identificador: str) -> None:
		"""Para una sola tarea en segundo plano (bloquea un momento: llamar desde un hilo)."""
		conversacion = self.conversacion(clave, crear=False)
		if conversacion is None:
			raise ValueError(_("La conversación ya no está abierta: sus tareas se detuvieron al cerrarla"))
		conversacion.detener_tarea(identificador)

	def mandar_al_fondo(self, clave: str) -> None:
		"""Pasa a segundo plano lo que bloquea el turno en marcha (Claude Code)."""
		conversacion = self.conversacion(clave, crear=False)
		if conversacion is None:
			raise ValueError(_("La sesión no está trabajando"))
		conversacion.mandar_al_fondo()

	def preguntar_aparte(self, clave: str, pregunta: str, al_texto: Callable[[str], None] | None = None,
			cancelar: threading.Event | None = None) -> str:
		"""Pregunta rápida sobre la sesión que no se añade a ella (bloquea: llamar desde un hilo)."""
		proveedor_id = self.proveedor_de(clave)
		proveedor = self.proveedores.get(proveedor_id)
		if proveedor is None or not proveedor.capacidades.preguntar_aparte:
			raise ValueError(_("Este agente no admite preguntas aparte"))
		ajustes = self._ajustes_de_origen(clave)
		if not ajustes.id_externo:
			raise ValueError(_("Esta sesión todavía no tiene ninguna respuesta del agente"))
		bloqueo = proveedor.creditos_para(ajustes.modelo)
		if bloqueo is not None:
			# Una pregunta aparte nunca se manda con créditos de uso: no hay a quién preguntar antes.
			raise CreditosDeUso(bloqueo)
		return proveedor.preguntar_aparte(ajustes, pregunta, al_texto, cancelar)

	def _ajustes_de_origen(self, clave: str) -> AjustesSesion:
		"""Cómo se llama en su agente la conversación de una sesión, para leerla (preguntar aparte, bifurcar)."""
		if clave.startswith(PREFIJO_IMPORTADA):
			raise ValueError(_("Una sesión importada no existe en el agente de este equipo"))
		if clave.startswith("ctrlia:"):
			sesion = self.almacen.sesion(clave)
			if sesion is None:
				raise ValueError(_("La sesión ya no existe"))
			if remoto.es_remota(sesion.extra):
				raise ValueError(_("Esto todavía no se puede hacer con una sesión de otro equipo"))
			return AjustesSesion(carpeta=Path(sesion.carpeta), modelo=sesion.modelo, esfuerzo=sesion.esfuerzo,
				modo_permiso=sesion.modo_permiso, titulo=sesion.titulo, id_externo=sesion.id_externo,
				extra={k: v for k, v in sesion.extra.items() if k in ("carpetas_adicionales",)})
		fuente = self.fuente_externa(clave)
		if getattr(fuente, "conservada", False):
			raise ValueError(_(TEXTO_CONSERVADA))
		if self._equipo_de_fuente(fuente) is not None:
			raise ValueError(_("Esto todavía no se puede hacer con una sesión de otro equipo"))
		carpeta = str(getattr(fuente, "carpeta", "") or (fuente.get("carpeta") if isinstance(fuente, dict) else "") or "")
		titulo = str(getattr(fuente, "titulo", "") or (fuente.get("titulo") if isinstance(fuente, dict) else "") or "")
		return AjustesSesion(carpeta=Path(carpeta or Path.home()), titulo=titulo, id_externo=clave.split(":", 1)[1])

	@staticmethod
	def ancla_para(mensajes: Sequence[MensajeVista], indice: int, modo: str, proveedor_id: str) -> str:
		"""La ancla con la que se corta la conversación en el mensaje ``indice`` («» si no tiene).

		Claude Code: el ``uuid`` del registro (el de tu mensaje lo guarda Ctrl+IA como ``claude_uuid``). Codex:
		``turno:ítem``; si tu mensaje no la tiene, vale la de lo que te contestó en ese mismo turno.
		"""
		if not 0 <= indice < len(mensajes):
			return ""
		mensaje = mensajes[indice]
		ancla = str(mensaje.datos.get("ancla") or mensaje.datos.get("claude_uuid") or "")
		if ancla or proveedor_id != "codex" or modo != "reintentar":
			return ancla
		for siguiente in mensajes[indice + 1:]:
			if siguiente.rol == "usuario":
				break
			if siguiente.datos.get("ancla"):
				return str(siguiente.datos["ancla"])
		return ""

	def bifurcar_desde_mensaje(self, clave: str, mensajes: Sequence[MensajeVista], indice: int, modo: str) -> str:
		"""Sesión nueva que recuerda la de ``clave`` solo hasta el mensaje ``indice`` (bloquea un poco).

		``modo`` «bifurcar» incluye el mensaje; «reintentar» (sobre un mensaje TUYO) corta justo antes, y quien
		llama pone ese mensaje en el cuadro de respuesta para cambiarlo. La original no cambia nunca. La nueva
		lleva copiados los mensajes hasta ese punto, para leerla entera.
		"""
		if modo not in ("bifurcar", "reintentar"):
			raise ValueError(_("Modo desconocido"))
		proveedor_id = self.proveedor_de(clave)
		proveedor = self.proveedores.get(proveedor_id)
		if proveedor is None or not proveedor.capacidades.bifurcar_en_mensaje:
			raise ValueError(_("Este agente no sabe empezar una conversación desde un mensaje"))
		if modo == "reintentar" and mensajes[indice].rol != "usuario":
			raise ValueError(_("«Reintentar desde aquí» se hace sobre un mensaje tuyo"))
		ancla = self.ancla_para(mensajes, indice, modo, proveedor_id)
		if not ancla:
			raise ValueError(_("Ese mensaje no tiene la marca que necesita el agente para cortar ahí la conversación. "
				"Suele pasar con mensajes de antes de la versión 1.6.0 de Ctrl+IA o que no llegaron al agente."))
		origen = self._ajustes_de_origen(clave)
		if not origen.id_externo:
			raise ValueError(_("Esta sesión todavía no existe en el agente"))
		if not origen.carpeta.is_dir():
			raise ValueError(_("La carpeta de esa sesión ya no existe"))
		sesion = self.almacen.sesion(clave) if clave.startswith("ctrlia:") else None
		titulo = (sesion.titulo if sesion is not None else origen.titulo) or _("Sesión")
		modo_permiso = sesion.modo_permiso if sesion is not None else ""
		if not modo_permiso:
			try:
				modo_permiso = proveedor.modo_sin_dialogo(origen.carpeta)
			except Exception:  # noqa: BLE001 - sin modo, el agente usa el suyo
				log.warning("No se pudo leer el modo de permisos inicial de %s", proveedor_id, exc_info=True)
		extra: dict[str, Any] = {"cortar_en": {"modo": modo, "ancla": ancla}}
		if sesion is not None:
			for nombre in ("estilo", "skills", "instrucciones", "carpetas_adicionales"):
				if sesion.extra.get(nombre):
					extra[nombre] = sesion.extra[nombre]
		if modo == "reintentar":
			titulo = _("{t} (reintento)").format(t=titulo)
		else:
			# Traductores: título de una sesión copiada desde un mensaje de otra.
			titulo = _("{t} (bifurcada)").format(t=titulo)
		ajustes = AjustesSesion(carpeta=origen.carpeta, titulo=titulo, bifurcar_de=origen.id_externo,
			modelo=sesion.modelo if sesion is not None else "", esfuerzo=sesion.esfuerzo if sesion is not None else "",
			modo_permiso=modo_permiso, extra=extra)
		nueva = self.nueva_sesion(proveedor_id, ajustes)
		hasta = indice + 1 if modo == "bifurcar" else indice
		copiados = [m for m in mensajes[:hasta] if m.rol != "anteriores" and m.id != ID_AVISO_CONSERVADA]
		if copiados:
			self.almacen.reemplazar_mensajes(nueva, [
				{"rol": m.rol, "texto": m.texto, "detalle": m.detalle, "herramienta": m.herramienta,
					"fecha": m.fecha, "datos": {"cambios": list(m.cambios or []), "anterior": True}}
				for m in copiados
			])
		return nueva

	def cerrar_todo(self) -> None:
		# Al salir, lo que esperaba al reinicio del límite ya no se envía.
		self._parar_vigia.set()
		with self._candado:
			self._retenidos.clear()
			self._limite_sin_hora.clear()
		for clave in list(self._conversaciones):
			try:
				self.guardar_extra_del_agente(clave)
			except Exception:  # noqa: BLE001 - al salir se guarda lo que se pueda
				log.exception("No se pudieron guardar los datos del agente en la sesión")
		with self._candado:
			conversaciones = list(self._conversaciones.values())
			self._conversaciones.clear()
		for conversacion in conversaciones:
			try:
				conversacion.cerrar()
			except Exception:  # noqa: BLE001 - al salir se cierra todo lo que se pueda
				log.exception("No se pudo cerrar una conversación")
		for proveedor in self.proveedores.values():
			cerrar = getattr(proveedor, "cerrar", None)
			if callable(cerrar):
				try:
					cerrar()
				except Exception:  # noqa: BLE001
					log.exception("No se pudo cerrar el agente %s", proveedor.id)
		from app.services import conservar
		from app.services.agentes import remoto

		remoto.cerrar_tuneles()
		conservar.cerrar_todos()

	# ------------------------------------------------------------------
	# Organización
	# ------------------------------------------------------------------

	def renombrar(self, clave: str, titulo: str) -> None:
		if clave.startswith("ctrlia:"):
			self.almacen.actualizar_sesion(clave, titulo=titulo)
			conversacion = self.conversacion(clave, crear=False)
			if conversacion is not None:
				conversacion.ajustes.titulo = titulo
		else:
			self.almacen.fijar_metadato(clave, titulo=titulo)

	def ocultar(self, clave: str, oculta: bool = True) -> None:
		if oculta:
			self.cancelar_retenido(clave, "archivar")  # archivar es ocultar
		self.almacen.fijar_metadato(clave, oculta=oculta)

	def marcar_favorita(self, clave: str, favorita: bool) -> None:
		self.almacen.fijar_metadato(clave, favorita=favorita)

	def borrar(self, clave: str) -> None:
		"""Borra para siempre una sesión propia o importada de Ctrl+IA (no toca el historial del agente).

		También la copia conservada de una sesión cuyo original ya no existe: esa copia es de Ctrl+IA.
		"""
		if getattr(self.fuente_externa(clave), "conservada", False):
			from app.services import conservar

			conservar.conservador().olvidar(clave.split(":", 1)[1])
			with self._candado:
				self._externas.pop(clave, None)
			return
		if not clave.startswith(("ctrlia:", PREFIJO_IMPORTADA)):
			raise ValueError(_("Solo se pueden borrar las sesiones de Ctrl+IA; las demás se pueden ocultar."))
		sesion = self.almacen.sesion(clave)
		self.cerrar_conversacion(clave)
		self.almacen.borrar_sesion(clave)
		self._borrar_puntos(sesion)  # sus puntos de restauración, en segundo plano
		if sesion is not None and sesion.proveedor == "claude" and sesion.id_externo:
			# El complemento con las skills de la sesión (enlaces); los originales no se tocan.
			from app.services import skills_sesion

			skills_sesion.limpiar_complemento("claude:" + sesion.id_externo)

	def borrar_importadas(self) -> int:
		"""Borra la copia de todas las sesiones importadas. Devuelve cuántas había."""
		claves = [s.clave for s in self.almacen.sesiones() if s.clave.startswith(PREFIJO_IMPORTADA)]
		for clave in claves:
			self.almacen.borrar_sesion(clave)
		return len(claves)

	def sesiones_sin_lista(self) -> list[Any]:
		"""Conversaciones de Claude Code que no salen en la lista y se pueden recuperar (bloquea: lee el disco).

		Las de ``claude -p`` que Ctrl+IA no conoce (suyas si se perdió la carpeta ``data``,
		o de otro programa) y las de la app de Claude que la app ya no lista (borradas en
		ella o perdidas al reinstalarla), de este equipo y de lo ya leído de los equipos por SSH.
		"""
		if "claude" not in self.proveedores or not self._opcion("historial.claude", True):
			return []
		from app.services.historial import claude as historial_claude

		propios = self.almacen.ids_externos("claude")
		resultado = list(historial_claude.sesiones_sin_lista(propios))
		vistos = {s.id for s in resultado}
		for _equipo, lectura in self.historial_equipos.lecturas(False).values():
			for sesion in lectura.claude_sin_lista:
				if sesion.id and sesion.id not in propios and sesion.id not in vistos:
					vistos.add(sesion.id)
					resultado.append(sesion)
		return sorted(resultado, key=lambda s: (-s.actividad, s.clave))

	def recuperar_sesion(self, sesion: Any) -> str:
		"""Convierte en sesión de Ctrl+IA una conversación de ``sesiones_sin_lista`` (bloquea: lee el transcript).

		La sesión sigue la MISMA conversación de Claude Code (``id_externo``, sin copia),
		como antes de perderse, y trae sus mensajes para leerla aquí. Nunca escribe en
		los archivos de Claude Code ni de su app. Lanza ``ValueError`` si no se puede.
		"""
		from app.services.historial import claude as historial_claude

		if "claude" not in self.proveedores:
			raise ValueError(_("Ese agente no está disponible"))
		identificador = str(getattr(sesion, "id", "") or "")
		if not historial_claude.es_id_seguro(identificador):
			raise ValueError(_("Esa conversación no tiene un identificador válido."))
		if identificador in self.almacen.ids_externos("claude"):
			raise ValueError(_("Esa conversación ya es una sesión de Ctrl+IA."))
		titulo = str(getattr(sesion, "titulo", "") or "") or _("Sesión recuperada")
		carpeta = str(getattr(sesion, "carpeta", "") or "")
		extra: dict[str, Any] = {"recuperada": True}
		if getattr(sesion, "equipo", ""):
			equipo = self._equipo_de_fuente(sesion)
			if equipo is None:
				raise ValueError(_("El equipo de esta sesión ya no está en Herramientas, «Equipos por SSH»."))
			if not carpeta:
				raise ValueError(_("Esa sesión no dice en qué carpeta trabajaba"))
			extra["remoto"] = {"equipo": equipo.id, "nombre": equipo.nombre, "carpeta": carpeta, "sistema": equipo.sistema}
			ajustes = AjustesSesion(carpeta=remoto.ruta_pura(carpeta, equipo.sistema), titulo=titulo,
				id_externo=identificador, extra=extra)
			ruta = self._copia_remota(sesion)
		else:
			# Sin carpeta conocida, la de la persona: Claude Code busca la conversación por su identificador.
			ajustes = AjustesSesion(carpeta=Path(carpeta) if carpeta else Path.home(), titulo=titulo,
				id_externo=identificador, extra=extra)
			ruta = getattr(sesion, "ruta_transcript", None) or historial_claude.ruta_transcript(identificador, carpeta)
		mensajes: list[MensajeVista] = []
		if ruta is not None:
			try:
				mensajes = [self._de_claude(m) for m in historial_claude.LectorTranscript(Path(ruta)).leer_todo()]
			except Exception:  # noqa: BLE001 - sin mensajes se recupera igual: Claude Code la recuerda entera
				log.warning("No se pudieron leer los mensajes de la sesión recuperada", exc_info=True)
		clave = self.nueva_sesion("claude", ajustes)
		if mensajes:
			self.almacen.reemplazar_mensajes(clave, [
				{"rol": m.rol, "texto": m.texto, "detalle": m.detalle, "herramienta": m.herramienta,
					"fecha": m.fecha, "datos": {"cambios": list(m.cambios or []), "anterior": True}}
				for m in mensajes
			])
			fin = max((m.fecha for m in mensajes if m.fecha), default=0.0)
			if fin:
				self.almacen.actualizar_sesion(clave, actividad=fin, no_leidas=0)
		return clave

	def marcar_leida(self, clave: str) -> None:
		"""Quita la marca de respuesta nueva (al abrir la sesión o con «Marcar como leída»)."""
		if clave.startswith("ctrlia:"):
			self.almacen.actualizar_sesion(clave, no_leidas=0)
		elif not clave.startswith(PREFIJO_IMPORTADA):
			self.almacen.fijar_metadato(clave, leida_hasta=time.time())

	def marcar_no_leida(self, clave: str) -> None:
		"""Vuelve a marcar la sesión con respuesta nueva, para acordarte de leerla."""
		if clave.startswith("ctrlia:"):
			sesion = self.almacen.sesion(clave)
			if sesion is not None and not sesion.no_leidas:
				self.almacen.actualizar_sesion(clave, no_leidas=1)
		elif not clave.startswith(PREFIJO_IMPORTADA):
			self.almacen.fijar_metadato(clave, leida_hasta=LEIDA_NUNCA)

	def marcar_todas_leidas(self, claves: Sequence[str]) -> None:
		"""Quita la marca de respuesta nueva de todas esas sesiones de una vez."""
		ahora = time.time()
		externas = {c: ahora for c in claves if not c.startswith(("ctrlia:", PREFIJO_IMPORTADA))}
		self.almacen.fijar_leida_hasta(externas)
		for clave in claves:
			if clave.startswith("ctrlia:"):
				self.almacen.actualizar_sesion(clave, no_leidas=0)

	def marcar_terminada(self, clave: str, terminada: bool = True) -> None:
		"""Da la sesión por terminada (o la vuelve a activar).

		Una sesión terminada no sale en «Te necesitan» ni en «Trabajando» y no
		cuenta como respuesta nueva. Si después tiene actividad nueva (le
		escribes, o sigue en otro programa), vuelve a contar como activa sola.
		"""
		self.almacen.fijar_metadato(clave, terminada=time.time() if terminada else 0.0)
		if terminada:
			self.marcar_leida(clave)

	# ------------------------------------------------------------------
	# Eventos de las conversaciones (hilos de fondo)
	# ------------------------------------------------------------------

	#: Lo que un adaptador escribe en ``ajustes.extra`` y debe sobrevivir a cerrar Ctrl+IA (Claude Code: si el prompt de
	#: sistema cambió, servidores MCP desactivados solo en la sesión y su control remoto).
	EXTRA_DEL_AGENTE = ("prompt_fresco", "huella_prompt", "mcp_denegados", "control_remoto")

	def guardar_extra_del_agente(self, clave: str) -> None:
		"""Pasa a la sesión guardada lo que el adaptador ha cambiado en ``ajustes.extra`` (solo esas claves)."""
		conversacion = self.conversacion(clave, crear=False)
		sesion = self.almacen.sesion(clave) if conversacion is not None else None
		if sesion is None:
			return
		extra = dict(sesion.extra or {})
		cambiado = False
		for nombre in self.EXTRA_DEL_AGENTE:
			if nombre in conversacion.ajustes.extra:
				valor = conversacion.ajustes.extra[nombre]
				if extra.get(nombre) != valor:
					extra[nombre] = valor
					cambiado = True
			elif nombre in extra:
				del extra[nombre]
				cambiado = True
		if cambiado:
			self.almacen.actualizar_sesion(clave, extra=extra)

	def _recibir(self, clave: str, evento: Evento) -> None:
		if evento.tipo in (TipoEvento.INICIADO, TipoEvento.FIN_TURNO):
			try:
				self.guardar_extra_del_agente(clave)
			except Exception:  # noqa: BLE001 - guardar esto es secundario: el turno sigue
				log.exception("No se pudieron guardar los datos del agente en la sesión")
		try:
			self._guardar(clave, evento)
		except Exception:  # noqa: BLE001 - un fallo al guardar no debe perder el evento en pantalla
			log.exception("No se pudo guardar un evento de %s", evento.tipo)
		self._al_evento(clave, evento)
		try:
			self._revisar_limite(clave, evento)
		except Exception:  # noqa: BLE001 - guardar el mensaje para el reinicio del límite es un extra
			log.exception("No se pudo revisar si un límite de uso cortó el turno")
		if evento.tipo is TipoEvento.FIN_TURNO:
			try:
				self._pregunta_escrita(clave, evento)
			except Exception:  # noqa: BLE001 - detectar la pregunta es un extra
				log.exception("No se pudo revisar si el agente terminó preguntando")

	# ------------------------------------------------------------------
	# Seguir solo cuando se reinicia el límite de uso
	# ------------------------------------------------------------------

	def retenido(self, clave: str) -> Retenido | None:
		"""El mensaje de esa sesión que espera a que se reinicie el límite de uso, si lo hay."""
		with self._candado:
			return self._retenidos.get(clave)

	def cancelar_retenido(self, clave: str, motivo: str = "") -> bool:
		"""Ya no se vuelve a enviar el mensaje que esperaba al reinicio del límite. ``True`` si había uno."""
		with self._candado:
			quitado = self._retenidos.pop(clave, None)
			self._limite_sin_hora.discard(clave)
		if quitado is not None:
			log.info("Cancelado el reenvío tras el límite de uso (%s)", motivo or "sin motivo")
		return quitado is not None

	def _avisar(self, clave: str, texto: str, **datos: Any) -> None:
		"""Un aviso del propio gestor: se guarda en la conversación y llega a la interfaz como los del agente."""
		self._recibir(clave, Evento(TipoEvento.AVISO, texto, {"retencion": True, **datos}))

	def _revisar_limite(self, clave: str, evento: Evento) -> None:
		"""Un límite de uso ha cortado el turno: se guarda el mensaje para volver a enviarlo cuando se reinicie.

		Lo dicen los adaptadores con ``limite_alcanzado`` (y ``reinicio``) en un ``ERROR`` o ``AVISO``; de los demás
		agentes se reconoce por el texto (sin hora: no se retiene, y se dice al acabar el turno).
		"""
		datos = evento.datos
		if datos.get("retencion") or not clave.startswith("ctrlia:"):
			return
		if evento.tipo is TipoEvento.FIN_TURNO:
			with self._candado:
				sin_hora = clave in self._limite_sin_hora and clave not in self._retenidos
				self._limite_sin_hora.discard(clave)
			if datos.get("correcto") and not datos.get("interrumpido"):
				# El turno ha acabado bien (el agente siguió con otro modelo, por ejemplo): no lo cortó ningún límite.
				if self.cancelar_retenido(clave, "el turno terminó bien"):
					self._avisar(clave, _("El agente ha terminado de responder: ya no hace falta volver a enviar tu mensaje "
						"cuando se reinicie el límite de uso."))
				return
			if sin_hora:
				self._avisar_sin_hora(clave)
			return
		if evento.tipo not in (TipoEvento.ERROR, TipoEvento.AVISO) or datos.get("sugerencia"):
			return
		if not datos.get("limite_alcanzado") and not es_limite_de_uso(evento.texto):
			return
		if not self._opcion("agentes.seguir_al_reiniciar_limite", True):
			return
		if datos.get("buscando_reinicio"):
			return  # el adaptador pregunta la hora y la dice en otro aviso con ``limite_alcanzado``
		reinicio = _segundos(datos.get("reinicio")) if datos.get("limite_alcanzado") else 0.0
		if reinicio > 1e11:
			reinicio /= 1000.0  # en milisegundos
		if reinicio > time.time():
			self._retener(clave, reinicio)
			return
		with self._candado:
			if clave in self._retenidos:
				return  # ya llegó la hora por otro aviso del mismo límite
		if self.ocupada(clave):
			with self._candado:
				self._limite_sin_hora.add(clave)  # puede llegar la hora antes del fin del turno
		else:
			self._avisar_sin_hora(clave)

	def _avisar_sin_hora(self, clave: str) -> None:
		self._avisar(clave, _("Has llegado al límite de uso, pero el agente no ha dicho cuándo se reinicia: Ctrl+IA no "
			"volverá a enviar tu mensaje solo. Envíalo otra vez cuando quieras."))

	def _retener(self, clave: str, reinicio: float) -> None:
		with self._candado:
			ultimo = self._ultimo_enviado.get(clave)
		sesion = self.almacen.sesion(clave)
		if ultimo is None or sesion is None:
			log.info("Un límite de uso ha cortado un turno que no abrió un mensaje de esta sesión: no se retiene nada")
			return
		conversacion = self.conversacion(clave, crear=False)
		id_externo = conversacion.ajustes.id_externo if conversacion is not None else sesion.id_externo
		with self._candado:
			anterior = self._retenidos.get(clave)
			self._retenidos[clave] = Retenido(ultimo[0], list(ultimo[1]), sesion.proveedor, id_externo or "", reinicio)
			self._limite_sin_hora.discard(clave)
		log.info("Mensaje retenido hasta que se reinicie el límite de uso (%s)", time.strftime("%H:%M", time.localtime(reinicio)))
		if anterior is None or anterior.reinicio != reinicio:
			self._avisar(clave, _("Has llegado al límite de uso. Ctrl+IA volverá a enviar tu mensaje cuando se reinicie, a las "
				"{hora}. Control+punto lo cancela.").format(hora=hora_reinicio(reinicio)), mensaje_retenido=True)
		self._arrancar_vigia()

	def _arrancar_vigia(self) -> None:
		with self._candado:
			if self._vigia_retenidos is not None or self._parar_vigia.is_set():
				return
			hilo = self._vigia_retenidos = threading.Thread(target=self._vigilar_retenidos, name="reinicio-limite",
				daemon=True)
		hilo.start()

	def _vigilar_retenidos(self) -> None:
		"""Cada ``INTERVALO_RETENIDOS`` mira la hora (no un temporizador largo: así aguanta la suspensión del equipo)."""
		while not self._parar_vigia.wait(INTERVALO_RETENIDOS):
			try:
				self.revisar_retenidos()
			except Exception:  # noqa: BLE001 - el vigía no puede morir por un fallo
				log.exception("Falló el repaso de los mensajes que esperan al reinicio del límite")
			with self._candado:
				if not self._retenidos:
					self._vigia_retenidos = None
					return
		with self._candado:
			self._vigia_retenidos = None

	def revisar_retenidos(self, ahora: float | None = None) -> None:
		"""Vuelve a enviar los mensajes cuyo límite ya se ha reiniciado (con ``MARGEN_REINICIO`` de margen)."""
		ahora = time.time() if ahora is None else ahora
		with self._candado:
			listos = [(clave, r) for clave, r in self._retenidos.items() if ahora >= r.reinicio + MARGEN_REINICIO]
		for clave, retenido in listos:
			self._reenviar_retenido(clave, retenido)

	def _reenviar_retenido(self, clave: str, retenido: Retenido) -> None:
		with self._candado:
			if self._retenidos.get(clave) is not retenido:
				return  # cancelado mientras tanto
		sesion = self.almacen.sesion(clave)
		conversacion = self.conversacion(clave, crear=False)
		id_externo = conversacion.ajustes.id_externo if conversacion is not None else (sesion.id_externo if sesion else "")
		if sesion is None or sesion.proveedor != retenido.proveedor or (retenido.id_externo and id_externo != retenido.id_externo):
			self.cancelar_retenido(clave, "la sesión ha cambiado")
			if sesion is not None:
				self._avisar(clave, _("El límite de uso se ha reiniciado, pero la sesión ya no es la misma conversación: no se "
					"vuelve a enviar tu mensaje."))
			return
		if self.ocupada(clave):
			return  # hay otro turno en marcha: se mira en el próximo repaso
		with self._candado:
			if self._retenidos.get(clave) is not retenido:
				return
			del self._retenidos[clave]
		self._local.reenviando = True
		try:
			id_mensaje = self.enviar(clave, retenido.texto, retenido.adjuntos)
		except CreditosDeUso as error:
			self._avisar(clave, _("El límite de uso se ha reiniciado, pero tu mensaje no se ha vuelto a enviar: {motivo}").format(
				motivo=error.bloqueo.motivo))
			return
		except Exception as error:  # noqa: BLE001 - se dice y se registra; la persona puede enviarlo a mano
			log.exception("No se pudo volver a enviar el mensaje tras el reinicio del límite")
			self._avisar(clave, _("El límite de uso se ha reiniciado, pero no se ha podido volver a enviar tu mensaje: "
				"{error}").format(error=error))
			return
		finally:
			self._local.reenviando = False
		self._avisar(clave, _("El límite de uso se ha reiniciado: vuelvo a enviar tu mensaje."), mensaje_reenviado=id_mensaje)

	def _pregunta_escrita(self, clave: str, evento: Evento) -> None:
		"""Si el turno acabó con una pregunta escrita en la respuesta (no con su herramienta), se ofrece como pregunta.

		Solo con el turno terminado bien, sin otra pregunta o permiso en él, y con la opción activada. La
		respuesta va como el siguiente mensaje de la persona (``responder``); nunca se contesta sola.
		"""
		with self._candado:
			texto = self._ultima_respuesta.pop(clave, "")
			pregunto = self._turno_con_pregunta.pop(clave, False)
		datos = evento.datos
		if pregunto or not texto or not datos.get("correcto") or datos.get("interrumpido"):
			return
		if not self._opcion("agentes.preguntas_escritas", True) or self.solicitudes(clave):
			return
		from app.services import preguntas_escritas

		solicitud = preguntas_escritas.solicitud_de(texto)
		if solicitud is None:
			return
		with self._candado:
			self._solicitudes.setdefault(clave, {})[solicitud.id] = solicitud
		id_mensaje = self._apuntar_solicitud(clave, solicitud)
		aviso = {"solicitud": solicitud, "pregunta_escrita": True}
		if id_mensaje:
			aviso["id_mensaje"] = id_mensaje
		self._al_evento(clave, Evento(TipoEvento.PERMISO, solicitud.titulo, aviso))

	def _retirar_preguntas_escritas(self, clave: str) -> None:
		"""Al escribir otra cosa, la pregunta escrita pendiente deja de esperar respuesta."""
		from app.services.preguntas_escritas import DATO_ESCRITA

		with self._candado:
			pendientes = self._solicitudes.get(clave, {})
			escritas = [i for i, s in pendientes.items() if s.datos.get(DATO_ESCRITA)]
			for identificador in escritas:
				pendientes.pop(identificador, None)
		for identificador in escritas:
			self._cambiar_solicitud(clave, identificador, estado="retirada")

	def _guardar(self, clave: str, evento: Evento) -> None:
		tipo = evento.tipo
		datos = evento.datos
		almacen = self.almacen
		if tipo is TipoEvento.INICIADO:
			cambios: dict[str, Any] = {"actividad": time.time()}
			if datos.get("id_externo"):
				cambios["id_externo"] = datos["id_externo"]
			almacen.actualizar_sesion(clave, **cambios)
		elif tipo is TipoEvento.TEXTO_PARCIAL:
			self._parciales[clave] = self._parciales.get(clave, "") + evento.texto
		elif tipo is TipoEvento.MENSAJE:
			self._parciales.pop(clave, None)
			with self._candado:
				self._ultima_respuesta[clave] = evento.texto
			id_origen = str(datos.get("id") or "")
			existente = self._ids_mensaje.get((clave, id_origen)) if id_origen else None
			if existente:
				almacen.actualizar_mensaje(existente, texto=evento.texto)
			else:
				# La ancla (Claude: uuid del registro; Codex: turno e ítem) permite bifurcar desde este mensaje.
				nuevo = almacen.anadir_mensaje(clave, "asistente", evento.texto, id_origen=id_origen,
					datos={"ancla": str(datos["ancla"])} if datos.get("ancla") else None)
				if id_origen:
					self._ids_mensaje[(clave, id_origen)] = nuevo
				datos["id_mensaje"] = nuevo
			if existente:
				datos["id_mensaje"] = existente
		elif tipo is TipoEvento.RAZONAMIENTO:
			if self._opcion("mensajes.razonamiento", False):
				almacen.anadir_mensaje(clave, "razonamiento", evento.texto)
		elif tipo is TipoEvento.HERRAMIENTA:
			with self._candado:
				self._ultima_respuesta.pop(clave, None)  # lo escrito antes de una acción no es el final del turno
			id_origen = str(datos.get("id") or "")
			nuevo = almacen.anadir_mensaje(clave, "herramienta", evento.texto, detalle=str(datos.get("detalle") or ""),
				herramienta=str(datos.get("herramienta") or ""), id_origen=id_origen)
			if id_origen:
				self._ids_mensaje[(clave, "herramienta:" + id_origen)] = nuevo
			datos["id_mensaje"] = nuevo
		elif tipo is TipoEvento.HERRAMIENTA_FIN:
			id_origen = str(datos.get("id") or "")
			existente = self._ids_mensaje.get((clave, "herramienta:" + id_origen)) if id_origen else None
			salida = str(datos.get("salida") or "")
			if existente and salida:
				filas = [m for m in almacen.mensajes(clave, existente - 1) if m.id == existente]
				detalle = filas[0].detalle if filas else ""
				# Sin traducir: se guarda y extraccion.py busca «Resultado:» y «Error:» en el detalle; se traduce al mostrarlo
				# (app.ui.textos_guardados).
				encabezado = "Error" if datos.get("error") else "Resultado"
				almacen.actualizar_mensaje(existente, detalle=(detalle + "\n\n" if detalle else "") + f"{encabezado}:\n{salida}")
				datos["id_mensaje"] = existente
		elif tipo is TipoEvento.ARCHIVO:
			ruta = str(datos.get("ruta") or evento.texto)
			# Sin traducir: extraccion.py lee después la ruta de este texto guardado («Archivo ...: ruta (movido a ...)»).
			nombre_tipo = {"nuevo": "Archivo nuevo", "borrado": "Archivo borrado"}.get(str(datos.get("tipo")), "Archivo modificado")
			diff = str(datos.get("diff") or "")
			destino = str(datos.get("destino") or "")
			# Movido o renombrado (Codex): el archivo está ahora en el destino y se recuerda de dónde venía.
			cambio = {"ruta": destino, "diff": diff, "movido_desde": ruta} if destino else {"ruta": ruta, "diff": diff}
			datos["id_mensaje"] = almacen.anadir_mensaje(clave, "cambio",
				f"{nombre_tipo}: {ruta}" + (f" (movido a {destino})" if destino else ""), detalle=diff, datos={"cambios": [cambio]})
		elif tipo is TipoEvento.PLAN:
			pasos = datos.get("pasos") or []
			texto = "\n".join(f"{_marca_paso(estado)} {paso}" for paso, estado in pasos)
			if texto:
				datos["id_mensaje"] = almacen.anadir_mensaje(clave, "plan", texto)
		elif tipo is TipoEvento.ERROR:
			# Lo que dijo el agente tal cual se guarda aparte: el visor del mensaje lo enseña bajo «Detalle técnico».
			detalle = str(datos.get("detalle_tecnico") or "")
			datos["id_mensaje"] = almacen.anadir_mensaje(clave, "error", evento.texto,
				datos={"detalle_tecnico": detalle} if detalle else None)
		elif tipo is TipoEvento.ACTIVIDAD:
			cambio = self.actividad.aplicar(clave, datos)
			if cambio is not None:
				datos["_cambio"] = cambio
		elif tipo is TipoEvento.AVISO and datos.get("sugerencia"):
			pass  # el mensaje que sugiere el agente va al cuadro de respuesta, no a la conversación
		elif tipo is TipoEvento.AVISO:
			if datos.get("no_enviado_creditos") and datos.get("devolver_texto"):
				# Un mensaje en cola que no salió por los créditos de uso: vuelve tal como lo escribió la persona.
				self._mensaje_no_enviado(clave, datos)
			if not datos.get("en_cola") and not datos.get("solo_estado"):
				# La decisión de la revisión automática de Codex se guarda con su aviso: «Permisos de la sesión» la lee de ahí.
				revision = datos.get("revision_automatica")
				guardar = {"revision_automatica": revision} if revision else {}
				if datos.get("detalle_tecnico"):
					guardar["detalle_tecnico"] = str(datos["detalle_tecnico"])
				datos["id_mensaje"] = almacen.anadir_mensaje(clave, "sistema", evento.texto, datos=guardar or None)
			self._apuntar_entrega(clave, datos)
			if datos.get("modo_cambiado") and clave.startswith("ctrlia:"):
				# El agente cambió de modo por su cuenta (al aprobar un plan, por ejemplo): la sesión lo recuerda.
				almacen.actualizar_sesion(clave, modo_permiso=str(datos["modo_cambiado"]))
			if "modelo_sustituido" in datos and clave.startswith("ctrlia:"):
				# Codex cambió un modelo retirado por otro, o Antigravity ya no conoce el suyo (vacío: el
				# predeterminado): se guarda, para no volver a fallar al abrir Ctrl+IA.
				almacen.actualizar_sesion(clave, modelo=str(datos["modelo_sustituido"] or ""))
			if datos.get("reintentable") and datos.get("solicitud_id"):
				# Antigravity no pregunta: deniega y avisa. Se ofrece como una petición más.
				from app.services.agentes.antigravity import OPCION_SERVIDOR_REINTENTAR, regla_servidor_mcp

				regla = str(datos.get("regla") or "")
				opciones = [
					OpcionPermiso("permitir_reintentar", _("Permitir y reintentar"), ClaseOpcion.PERMITIR,
						_("Añade la regla de permiso y pide a Antigravity que lo vuelva a intentar.")),
				]
				servidor = regla_servidor_mcp(regla)
				if servidor and servidor != regla:
					opciones.append(OpcionPermiso(OPCION_SERVIDOR_REINTENTAR, _("Permitir todo el servidor y reintentar"),
						ClaseOpcion.PERMITIR, _("Añade la regla {regla}, que permite todas las herramientas de ese servidor MCP, "
						"y pide a Antigravity que lo vuelva a intentar.").format(regla=servidor)))
				opciones.append(OpcionPermiso("no_permitir", _("No permitir"), ClaseOpcion.DENEGAR))
				solicitud = SolicitudPermiso(
					str(datos["solicitud_id"]), TipoSolicitud.HERRAMIENTA, evento.texto,
					detalle=evento.texto + "\n\n" + _("Regla que se añadiría: {regla}").format(regla=regla),
					herramienta=regla, opciones=opciones,
				)
				with self._candado:
					self._solicitudes.setdefault(clave, {})[solicitud.id] = solicitud
				datos["solicitud"] = solicitud
				# Sin «id_mensaje»: el aviso ya refresca su propia fila.
				self._apuntar_solicitud(clave, solicitud)
		elif tipo is TipoEvento.PERMISO:
			solicitud: SolicitudPermiso = datos["solicitud"]
			with self._candado:
				self._solicitudes.setdefault(clave, {})[solicitud.id] = solicitud
				self._turno_con_pregunta[clave] = True
			id_mensaje = self._apuntar_solicitud(clave, solicitud)
			if id_mensaje:
				datos["id_mensaje"] = id_mensaje  # la interfaz refresca la fila (su indicador)
		elif tipo is TipoEvento.PERMISO_RETIRADO:
			identificador = str(datos.get("id") or "")
			with self._candado:
				self._solicitudes.get(clave, {}).pop(identificador, None)
			id_mensaje = self._cambiar_solicitud(clave, identificador, estado="retirada")
			if id_mensaje:
				datos["id_mensaje"] = id_mensaje
		elif tipo is TipoEvento.ESTADO:
			almacen.actualizar_sesion(clave, estado=str(datos.get("estado") or ""), actividad=time.time())
		elif tipo is TipoEvento.USO:
			actual = self._uso.setdefault(clave, {})
			actual.update({k: v for k, v in datos.items() if v is not None})
		elif tipo is TipoEvento.LIMITES:
			sesion = almacen.sesion(clave)
			if sesion is not None:
				self._limites.setdefault(sesion.proveedor, {})[str(datos.get("ventana") or "")] = dict(datos, texto=evento.texto)
		elif tipo is TipoEvento.COMANDOS:
			sesion = almacen.sesion(clave)
			if sesion is not None:
				self._comandos[sesion.proveedor] = list(datos.get("comandos") or [])
		elif tipo is TipoEvento.FIN_TURNO:
			self._parciales.pop(clave, None)
			if datos.get("interrumpido"):
				id_mensaje = self._apuntar_detenido(clave)
				if id_mensaje and not datos.get("id_mensaje"):
					datos["id_mensaje"] = id_mensaje
			sesion = almacen.sesion(clave)
			if sesion is not None and not datos.get("interrumpido"):
				# Un turno que detuviste tú no trae nada que leer: ni sube en la lista ni cuenta como respuesta nueva.
				no_leidas = sesion.no_leidas + (0 if self.sesion_abierta == clave else 1)
				almacen.actualizar_sesion(clave, actividad=time.time(), no_leidas=no_leidas)
			# Foto de cómo dejó el agente la carpeta (y punto del mensaje que esperaba en cola).
			self._punto_fin_turno(clave)


#: Hasta cuántos caracteres de cada texto de una petición se guardan (un plan puede ser largo).
MAX_TEXTO_SOLICITUD = 20000


def resumen_solicitud(solicitud: SolicitudPermiso) -> dict[str, Any]:
	"""Lo que se guarda de una petición del agente en ``datos["solicitudes"]`` del mensaje.

	Solo texto (se guarda como JSON). ``estado`` empieza en «pendiente» y pasa a
	«respondida» (con ``respuesta``) o «retirada».
	"""
	def corto(texto: Any) -> str:
		return str(texto or "")[:MAX_TEXTO_SOLICITUD]

	return {
		"id": str(solicitud.id),
		"tipo": str(solicitud.tipo),
		"titulo": corto(solicitud.titulo),
		"herramienta": corto(solicitud.herramienta),
		"detalle": corto(solicitud.detalle),
		"plan": corto(solicitud.plan),
		"contexto": corto(solicitud.contexto),
		"preguntas": [
			{
				"id": str(pregunta.id), "texto": corto(pregunta.texto), "encabezado": corto(pregunta.encabezado),
				"opciones": [corto(opcion[0] if isinstance(opcion, (tuple, list)) else opcion) for opcion in pregunta.opciones],
				"multiple": bool(pregunta.multiple),
			}
			for pregunta in solicitud.preguntas
		],
		"opciones": [{"id": o.id, "etiqueta": o.etiqueta, "clase": str(o.clase)} for o in solicitud.opciones],
		"fecha": time.time(),
		"estado": "pendiente",
	}


def _marca_paso(estado: str) -> str:
	# Sin traducir: extraccion.py reconoce estas marcas en el texto guardado del plan («[hecho] paso»).
	estado = (estado or "").lower()
	if estado in ("completed", "hecho", "done", "completado"):
		return "[hecho]"
	if estado in ("in_progress", "inprogress", "en_curso", "active"):
		return "[en curso]"
	return "[pendiente]"


def _extra_equipo(equipo: remoto.EquipoSSH) -> dict[str, Any]:
	"""Los datos de sesión que llevan a un agente al equipo por SSH (``remoto.equipo_de``)."""
	return {"remoto": {"equipo": equipo.id, "nombre": equipo.nombre}}


def _sistema_de(equipos: dict[str, remoto.EquipoSSH], extra: dict[str, Any] | None) -> str:
	"""«macOS», «Linux» o «Windows» si la sesión trabaja en un equipo por SSH que sigue guardado; si no, ``""``."""
	datos = remoto.datos_remotos(extra)
	equipo = equipos.get(str(datos["equipo"])) if datos else None
	return equipo.nombre_sistema if equipo is not None else ""


def _segundos(valor: Any) -> float:
	"""Fecha como segundos desde 1970, venga como número o como ``datetime``."""
	if valor is None:
		return 0.0
	if hasattr(valor, "timestamp"):
		return float(valor.timestamp())
	try:
		return float(valor)
	except (TypeError, ValueError):
		return 0.0


def _recortar(texto: str, maximo: int = 150) -> str:
	"""El principio de un mensaje para la columna «Último mensaje»: sin marcas de Markdown ni saltos de línea.

	Los asteriscos, almohadillas y vallas de código se leían tal cual; un bloque de código se dice «Bloque de código».
	Solo se limpia el principio (la lista se rehace a menudo).
	"""
	from app.services import frases

	texto = frases.para_voz((texto or "")[: maximo * 8], avisar_codigo=True)
	texto = " ".join(texto.split())
	return texto if len(texto) <= maximo else texto[: maximo - 1] + "…"
