"""Qué compilación es: commit, rama y fecha, para «Acerca de» y el informe de un fallo.

- **Versión compilada:** ``setup_cx.py`` escribe antes de compilar
  ``app/core/_compilacion.py`` con ``COMMIT``, ``RAMA`` y ``FECHA`` (UTC) y lo borra
  al acabar. Ese archivo nunca se sube (está en ``.gitignore``).
- **Desde el código:** sin ese archivo se lee ``.git/HEAD`` sin llamar a git
  (también una copia aislada, cuyo ``.git`` es un archivo ``gitdir:``, y las
  referencias empaquetadas de ``packed-refs``). Aquí no hay fecha.

Solo biblioteca estándar y sin wx. Todo se valida con su forma conocida (un commit
es hexadecimal, una rama son letras, números y ``._/-``): el informe de un fallo
acaba en una incidencia pública.
"""

from __future__ import annotations

import builtins
import logging
import re
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger(__name__)


def _(texto: str) -> str:
	"""Traduce con el ``_`` de gettext si la aplicación lo instaló en builtins."""
	traducir = getattr(builtins, "_", None)
	return traducir(texto) if callable(traducir) else texto


#: Lo más que se lee de un archivo de git (HEAD, una referencia o ``packed-refs``).
MAX_LECTURA = 4 * 1024 * 1024
_RE_COMMIT = re.compile(r"[0-9a-f]{7,64}")
_RE_RAMA = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,99}")
_RE_FECHA = re.compile(r"\d{4}-\d{2}-\d{2}")
#: Caracteres del commit que se muestran.
LARGO_COMMIT = 7


@dataclass(frozen=True, slots=True)
class DatosCompilacion:
	commit: str
	rama: str = ""
	fecha: str = ""
	#: ``True`` si viene de ``_compilacion.py`` (versión compilada); ``False``, del ``.git`` del código.
	compilada: bool = False


def _commit_valido(valor: object) -> str:
	texto = str(valor or "").strip().lower()
	return texto[:LARGO_COMMIT] if _RE_COMMIT.fullmatch(texto) else ""


def _rama_valida(valor: object) -> str:
	texto = str(valor or "").strip()
	return texto if _RE_RAMA.fullmatch(texto) and ".." not in texto else ""


def _fecha_valida(valor: object) -> str:
	texto = str(valor or "").strip()[:10]
	return texto if _RE_FECHA.fullmatch(texto) else ""


def desde_modulo(modulo: object) -> DatosCompilacion | None:
	"""Los datos de un módulo con ``COMMIT``, ``RAMA`` y ``FECHA``; ``None`` si no hay commit válido."""
	commit = _commit_valido(getattr(modulo, "COMMIT", ""))
	if not commit:
		return None
	return DatosCompilacion(commit, _rama_valida(getattr(modulo, "RAMA", "")), _fecha_valida(getattr(modulo, "FECHA", "")),
		compilada=True)


def _leer(ruta: Path) -> str:
	try:
		if ruta.stat().st_size > MAX_LECTURA:
			return ""
		return ruta.read_text(encoding="utf-8", errors="replace")
	except OSError:
		return ""


def carpeta_git(raiz: Path) -> Path | None:
	"""La carpeta de git de ``raiz``: ``.git`` o, en una copia aislada, la que dice su ``gitdir:``."""
	punto = raiz / ".git"
	try:
		if punto.is_dir():
			return punto
		if not punto.is_file():
			return None
	except OSError:
		return None
	texto = _leer(punto).strip()
	if not texto.startswith("gitdir:"):
		return None
	destino = Path(texto[len("gitdir:"):].strip())
	if not destino.is_absolute():
		destino = raiz / destino
	return destino if destino.is_dir() else None


def _carpeta_comun(gitdir: Path) -> Path:
	"""Donde están las referencias compartidas (en una copia aislada, la del repositorio principal)."""
	texto = _leer(gitdir / "commondir").strip()
	if not texto:
		return gitdir
	comun = Path(texto)
	if not comun.is_absolute():
		comun = gitdir / comun
	return comun if comun.is_dir() else gitdir


def _resolver(referencia: str, gitdir: Path, comun: Path) -> str:
	"""El commit de ``refs/heads/x``: primero el archivo suelto y luego ``packed-refs``."""
	if not referencia.startswith("refs/") or ".." in referencia:
		return ""
	for carpeta in (gitdir, comun):
		valor = _leer(carpeta / referencia).strip()
		if valor:
			return valor
	for linea in _leer(comun / "packed-refs").splitlines():
		if not linea or linea.startswith(("#", "^")):
			continue
		partes = linea.split(" ", 1)
		if len(partes) == 2 and partes[1].strip() == referencia:
			return partes[0].strip()
	return ""


def desde_git(raiz: Path) -> DatosCompilacion | None:
	"""Commit y rama del ``.git`` de ``raiz`` sin llamar a git; ``None`` si no se puede saber."""
	gitdir = carpeta_git(raiz)
	if gitdir is None:
		return None
	cabeza = _leer(gitdir / "HEAD").strip()
	if cabeza.startswith("ref:"):
		referencia = cabeza[len("ref:"):].strip()
		rama = referencia.removeprefix("refs/heads/") if referencia.startswith("refs/heads/") else ""
		commit = _commit_valido(_resolver(referencia, gitdir, _carpeta_comun(gitdir)))
	else:
		rama, commit = "", _commit_valido(cabeza)  # HEAD suelto: el commit tal cual
	if not commit:
		return None
	return DatosCompilacion(commit, _rama_valida(rama))


def datos_compilacion() -> DatosCompilacion | None:
	"""Los de la versión compilada o, desde el código, los del ``.git``; ``None`` si no hay ninguno."""
	try:
		from app.core import _compilacion  # type: ignore[attr-defined]  # lo escribe setup_cx.py
	except ImportError:
		_compilacion = None
	if _compilacion is not None:
		datos = desde_modulo(_compilacion)
		if datos is not None:
			return datos
	from app.core import paths

	try:
		return desde_git(paths.ruta_base())
	except Exception:  # noqa: BLE001 - es informativo: nunca debe romper «Acerca de» ni el informe
		log.debug("No se pudo leer el commit del código", exc_info=True)
		return None


def describir(datos: DatosCompilacion | None) -> str:
	"""«commit 1a2b3c4 de main, 2026-11-29» (sin rama ni fecha, lo que no se sepa); ``""`` sin datos."""
	if datos is None:
		return ""
	texto = _("commit {commit}").format(commit=datos.commit)
	if datos.rama:
		texto = _("commit {commit} de {rama}").format(commit=datos.commit, rama=datos.rama)
	if datos.fecha:
		texto = _("{texto}, {fecha}").format(texto=texto, fecha=datos.fecha)
	return texto


def linea_compilacion(datos: DatosCompilacion | None = None) -> str:
	"""La línea para «Acerca de» y el informe: «Compilación: …» o, desde el código, «Código: …»."""
	datos = datos if datos is not None else datos_compilacion()
	if datos is None:
		return ""
	if datos.compilada:
		return _("Compilación: {descripcion}").format(descripcion=describir(datos))
	return _("Código fuente: {descripcion}").format(descripcion=describir(datos))
