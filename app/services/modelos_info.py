"""«Acerca de los modelos de los agentes» (sin wx): qué modelos ofrece cada agente, su versión y sus esfuerzos.

Cada agente da su lista de la forma que puede: Claude Code con ``initialize``
(nombre, para qué sirve, versión que hay detrás y esfuerzos que admite), Codex
con ``model/list``, Antigravity con ``agy models`` y Ollama con los modelos que
tienes. Ninguna consulta envía mensajes ni gasta cuota. Lo usa Ayuda, «Acerca de
los modelos de los agentes», y la ayuda (Ctrl+H) del campo «Modelo».
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor, wait
from typing import Any

from app.services.agentes.base import OpcionLista, esfuerzos_para

log = logging.getLogger(__name__)

#: Segundos que se espera, como mucho, a que todos los agentes den su lista.
ESPERA_LISTAS = 45.0


def describir_modelo(proveedor: Any, modelo: OpcionLista) -> str:
	"""«Para qué sirve. Esfuerzos: bajo, medio y alto.» (lo que se sepa) de un modelo de ``proveedor``."""
	partes = []
	if modelo.ayuda:
		partes.append(modelo.ayuda.rstrip(".") + ".")
	esfuerzos = [e.etiqueta for e in esfuerzos_para(proveedor, modelo.id) if e.id]
	todos = [e.id for e in proveedor.esfuerzos() if e.id] if hasattr(proveedor, "esfuerzos") else []
	if todos and not esfuerzos:
		partes.append(_("No tiene esfuerzo: siempre piensa lo mismo."))
	elif esfuerzos:
		partes.append(_("Esfuerzos: {lista}.").format(lista=", ".join(e.lower() for e in esfuerzos)))
	return " ".join(partes)


def _lista_de(proveedor: Any) -> list[OpcionLista]:
	listar = getattr(proveedor, "listar_modelos", None)
	if callable(listar):
		try:
			return list(listar() or [])
		except Exception:  # noqa: BLE001 - sin lista en vivo quedan los modelos conocidos
			log.info("No se pudo leer la lista de modelos de %s", getattr(proveedor, "id", "?"), exc_info=True)
	return list(proveedor.modelos() or [])


def leer_listas(proveedores: Iterable[Any], espera: float = ESPERA_LISTAS) -> list[tuple[Any, list[OpcionLista]]]:
	"""Los modelos de cada agente, preguntados a la vez (bloquea: llamar desde un hilo)."""
	proveedores = list(proveedores)
	if not proveedores:
		return []
	grupo = ThreadPoolExecutor(max_workers=len(proveedores), thread_name_prefix="modelos")
	try:
		futuros = [(p, grupo.submit(_lista_de, p)) for p in proveedores]
		wait([f for _p, f in futuros], timeout=espera)
	finally:
		grupo.shutdown(wait=False, cancel_futures=True)
	resultado = []
	for proveedor, futuro in futuros:
		modelos = futuro.result() if futuro.done() and futuro.exception() is None else list(proveedor.modelos() or [])
		resultado.append((proveedor, modelos))
	return resultado


def documento(listas: Iterable[tuple[Any, list[OpcionLista]]]) -> str:
	"""El documento con un encabezado por agente y otro por modelo (con NVDA, 2 y 3 saltan entre ellos)."""
	partes = ["# " + _("Acerca de los modelos de los agentes"), "",
		_("Qué modelos puedes elegir con cada agente en «Nueva sesión» y en «Opciones de la sesión» (Ctrl+Mayús+O), para "
			"qué sirve cada uno y qué esfuerzos admite. «Predeterminado» deja que el agente decida. Leer estas listas no "
			"envía mensajes ni gasta cuota. Lo que dice cada agente de sus modelos puede venir en inglés."), ""]
	for proveedor, modelos in listas:
		partes += ["## " + _(proveedor.nombre), ""]
		elegibles = [m for m in modelos if m.id]
		if not elegibles:
			partes += [_("Este agente no da su lista de modelos: usa el suyo predeterminado."), ""]
			continue
		for modelo in elegibles:
			titulo = modelo.etiqueta if modelo.etiqueta == modelo.id else f"{modelo.etiqueta} ({modelo.id})"
			partes += ["### " + titulo, ""]
			descripcion = describir_modelo(proveedor, modelo)
			partes += [descripcion or _("El agente no dice nada más de este modelo."), ""]
	return "\n".join(partes).rstrip() + "\n"
