"""Filtro de la lista de sesiones por categorías combinadas (sin wx).

Ver, «Filtrar las sesiones por categorías» (Ctrl+Alt+Mayús+V). Cada categoría
(agente, estado, origen, equipo y grupo) es una lista de casillas; una sesión se
ve si en CADA categoría coincide con alguna casilla marcada. Se guarda lo que se
desmarca (``lista.filtro_categorias``: categoría → valores quitados), así un
agente, un origen o un grupo nuevos aparecen marcados sin tocar nada.
Se suma a la vista de Ver, Mostrar y al filtro de texto.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

#: Categorías en el orden del diálogo: (id, etiqueta marcada con ``N_``).
CATEGORIAS: tuple[tuple[str, str], ...] = (
	("agente", N_("Agente")),
	("estado", N_("Estado")),
	("origen", N_("Origen")),
	("equipo", N_("Equipo")),
	("grupo", N_("Grupo")),
)

#: Valores fijos de «Estado», en su orden.
ESTADOS: tuple[tuple[str, str], ...] = (
	("te_necesita", N_("Te necesita")),
	("trabajando", N_("Trabajando")),
	("inactiva", N_("Inactiva")),
	("terminada", N_("Terminada")),
)

#: Nombres de los orígenes conocidos; los demás se dicen tal cual.
ORIGENES: dict[str, str] = {
	"ctrlia": N_("Creada en Ctrl+IA"),
	"importada": N_("Importada de otro equipo"),
	"terminal": N_("Terminal"),
	"escritorio": N_("App de Claude (escritorio y Cowork)"),
	"codex": N_("Codex"),
	"antigravity": N_("Antigravity"),
	"otra": N_("Otros programas"),
}

#: Valor de «Equipo» para las de este equipo y de «Grupo» para las que no tienen grupo.
ESTE_EQUIPO = ""
SIN_GRUPO = ""


def valores_de(fila: Any, categoria: str) -> set[str]:
	"""Los valores de ``fila`` en ``categoria`` (en «Grupo», todos sus grupos o ``SIN_GRUPO``)."""
	if categoria == "agente":
		return {str(fila.proveedor)}
	if categoria == "estado":
		if fila.terminada:
			return {"terminada"}
		estado = str(fila.estado)
		if estado == "esperando":
			return {"te_necesita"}
		if estado in ("trabajando", "segundo_plano"):
			return {"trabajando"}
		return {"inactiva"}
	if categoria == "origen":
		if fila.propia:
			return {"ctrlia"}
		if fila.importada:
			return {"importada"}
		origen = str(fila.origen or "otra")
		return {"escritorio" if origen == "cowork" else origen}
	if categoria == "equipo":
		return {str(fila.equipo or ESTE_EQUIPO)}
	if categoria == "grupo":
		return set(fila.grupos) or {SIN_GRUPO}
	return set()


def opciones(filas: Iterable[Any], grupos: Iterable[str] = ()) -> dict[str, list[str]]:
	"""Los valores que se ofrecen en cada categoría: los fijos y los que tienen las sesiones, sin repetir."""
	filas = list(filas)
	resultado: dict[str, list[str]] = {}
	for categoria, _etiqueta in CATEGORIAS:
		vistos: list[str] = [e for e, _n in ESTADOS] if categoria == "estado" else []
		if categoria == "grupo":
			vistos = [SIN_GRUPO, *grupos]
		if categoria == "equipo":
			vistos = [ESTE_EQUIPO]
		for fila in filas:
			for valor in sorted(valores_de(fila, categoria)):
				if valor not in vistos:
					vistos.append(valor)
		resultado[categoria] = vistos
	return resultado


def pasa(fila: Any, quitados: Mapping[str, Iterable[str]]) -> bool:
	"""Si ``fila`` coincide con alguna casilla marcada de cada categoría."""
	for categoria, valores in quitados.items():
		fuera = set(valores)
		if fuera and not (valores_de(fila, categoria) - fuera):
			return False
	return True


def limpiar(datos: Any) -> dict[str, list[str]]:
	"""``lista.filtro_categorias`` leído de la configuración, sin categorías ni valores raros."""
	if not isinstance(datos, dict):
		return {}
	validas = {c for c, _e in CATEGORIAS}
	return {c: [str(v) for v in valores if isinstance(v, str)][:200]
		for c, valores in datos.items() if c in validas and isinstance(valores, list) and valores}


def activo(quitados: Mapping[str, Iterable[str]]) -> bool:
	return any(list(v) for v in quitados.values())


def nombre_valor(categoria: str, valor: str, nombre_agente: Any = None) -> str:
	"""Cómo se lee un valor en su casilla."""
	if categoria == "agente":
		return nombre_agente(valor) if nombre_agente is not None else valor
	if categoria == "estado":
		return next((_(n) for e, n in ESTADOS if e == valor), valor)
	if categoria == "origen":
		return _(ORIGENES[valor]) if valor in ORIGENES else valor
	if categoria == "equipo":
		return _("Este equipo (Windows)") if valor == ESTE_EQUIPO else _("{e} (por SSH)").format(e=valor)
	if categoria == "grupo":
		return _("Sin grupo") if valor == SIN_GRUPO else valor
	return valor


def resumen(quitados: Mapping[str, Iterable[str]], nombre_agente: Any = None) -> str:
	"""«Agente: sin Codex; Estado: sin Terminada» para la etiqueta de la lista y los anuncios."""
	partes = []
	for categoria, etiqueta in CATEGORIAS:
		fuera = list(quitados.get(categoria, ()))
		if fuera:
			nombres = ", ".join(nombre_valor(categoria, v, nombre_agente) for v in fuera)
			partes.append(_("{categoria}: sin {valores}").format(categoria=_(etiqueta), valores=nombres))
	return "; ".join(partes)
