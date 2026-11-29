"""Lo que se prepara antes de compilar con cx_Freeze (lo llama ``entorno.bat compilar``).

1. Comprueba que todos los textos del código se pueden extraer (``extraer_cadenas.py`` sin errores).
2. Comprueba que cada catálogo ``.po`` de ``data/locales`` tiene todos los textos del código: un texto nuevo
   sin traducir saldría en español en la versión de otro idioma.
3. Compila los ``.po`` a ``.mo`` (``compilar_traducciones.py``), que son los que viajan en la compilación.

Termina con código 1 si algo falla, para que la compilación se pare.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))

import catalogo_po  # noqa: E402
import compilar_traducciones  # noqa: E402
import extraer_cadenas  # noqa: E402


def textos_sin_traducir(pot: Path, po: Path) -> list[str]:
	"""Los textos de ``pot`` que ``po`` no tiene traducidos (o tiene como «fuzzy»)."""
	traducidas = {e.clave for e in catalogo_po.leer_po(po).entradas if e.traducida and not e.aproximada}
	return [e.msgid for e in catalogo_po.leer_po(pot).entradas if e.clave not in traducidas]


def main() -> int:
	with tempfile.TemporaryDirectory(prefix="ctrlia-pot-") as carpeta:
		pot = Path(carpeta) / "ctrlia.pot"
		if extraer_cadenas.main(["--raiz", str(RAIZ), "--salida", str(pot)]) != 0:
			print("ERROR: hay textos que no se pueden extraer para traducir.")
			return 1
		fallo = False
		for po in sorted((RAIZ / "data" / "locales").glob("*/LC_MESSAGES/*.po")):
			faltan = textos_sin_traducir(pot, po)
			if faltan:
				fallo = True
				print(f"ERROR: {po.relative_to(RAIZ)} no tiene traducidos {len(faltan)} textos del código, por ejemplo:")
				for texto in faltan[:10]:
					print(f"  - {texto[:100]!r}")
				print("  Actualízalo con «python tools/actualizar_po.py» y tradúcelos.")
	if compilar_traducciones.main([]) != 0:
		return 1
	return 1 if fallo else 0


if __name__ == "__main__":
	sys.exit(main())
