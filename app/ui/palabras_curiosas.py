"""Palabras curiosas para la barra de estado mientras el agente escribe.

Solo por gusto y desactivado de fábrica (Preferencias, Anuncios): en lugar de
«Claude está escribiendo...», la barra de estado dice «Claude: Cavilando…» y la
palabra cambia cada pocos segundos. Nunca se dice por voz ni interrumpe nada:
Alt+4 sigue diciendo «está escribiendo» y el estado de verdad está en «Estado
del turno» (Control+Mayúsculas+T).

La lista es propia de Ctrl+IA (no es la de Claude Code).
"""

from __future__ import annotations

import random
from collections.abc import Callable

from app.ui.comun import N_, _

#: Cada cuánto cambia la palabra (milisegundos).
INTERVALO_MS = 3500

#: Gerundios (y alguna expresión) para «el agente está en ello». Se traducen al elegirlos.
# Traductores: palabras curiosas para «el agente está en ello»; no hace falta traducirlas al pie de la letra.
PALABRAS: tuple[str, ...] = (
	N_("Cavilando…"), N_("Tramando…"), N_("Hilvanando…"), N_("Rumiando…"), N_("Urdiendo…"), N_("Maquinando…"), N_("Barruntando…"),
	N_("Elucubrando…"), N_("Pergeñando…"), N_("Fraguando…"), N_("Entretejiendo…"), N_("Destilando…"), N_("Amasando…"), N_("Sopesando…"),
	N_("Husmeando…"), N_("Escudriñando…"), N_("Zurciendo…"), N_("Bordando…"), N_("Puliendo…"), N_("Cincelando…"), N_("Calibrando…"),
	N_("Ensamblando…"), N_("Enhebrando…"), N_("Trasteando…"), N_("Apañando…"), N_("Afinando…"), N_("Macerando…"), N_("Desenredando…"),
	N_("Ovillando…"), N_("Garabateando…"), N_("Rebuscando…"), N_("Conjeturando…"), N_("Engarzando…"), N_("Atando cabos…"),
	N_("Echando cuentas…"), N_("Dándole vueltas…"), N_("Hurgando…"), N_("Tejiendo…"), N_("Aderezando…"), N_("Remendando…"),
	N_("Zascandileando…"),
)


def siguiente(anterior: str = "", elegir: Callable[[tuple[str, ...]], str] = random.choice) -> str:
	"""Una palabra al azar (traducida) distinta de ``anterior``."""
	palabras = tuple(_(palabra) for palabra in PALABRAS)
	candidatas = tuple(p for p in palabras if p != anterior) or palabras
	return elegir(candidatas)
