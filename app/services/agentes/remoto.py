"""Agentes en otro equipo por SSH.

Ctrl+IA habla con los agentes por su entrada y su salida de texto. En lugar de
arrancar el agente en Windows, se arranca ``ssh.exe`` (incluido en Windows 10
y 11) y se le pide que arranque el agente en el otro equipo (macOS, Linux o
Windows):

	ssh -T -o BatchMode=yes ... -- destino 'exec "$SHELL" -l -c "..."'

En un Windows con el servidor OpenSSH, el shell del otro lado es cmd.exe (o
PowerShell, si se cambió ``DefaultShell``). Ahí se manda una sola orden que
vale en los dos: ``powershell ... -Command "iex(...)"`` con el guion de
PowerShell comprimido y en base64 (sin espacios, comillas ni «$» que
interpretar). El guion arranca el agente con ``System.Diagnostics.Process``
y los argumentos citados como los entiende Windows (``subprocess.list2cmdline``),
heredando la entrada y la salida, que van por SSH tal cual.

Reglas de seguridad:

- Solo claves SSH (``BatchMode=yes``): Ctrl+IA nunca pide, escribe ni guarda
  contraseñas, y nunca acepta por su cuenta la huella de un equipo nuevo.
- Cada parte de la orden remota va entre comillas POSIX (``shlex.quote``): un
  título o un modelo con comillas o «;» no puede ejecutar nada en el otro
  equipo. Lo que la persona escribe al agente nunca va en la orden: va por la
  entrada estándar.
- Las claves de API se quitan también en el otro equipo (``env -u``).
- Nada de tokens en la orden (se verían en la lista de procesos del otro equipo).

Estabilidad: Claude Code y Codex están probados y documentados por sus
fabricantes para este uso; Gemini CLI, Antigravity CLI, los agentes ACP
personalizados y el túnel de Ollama son experimentales (ver ``EXPERIMENTALES``).
"""

from __future__ import annotations

import base64
import gzip
import logging
import os
import re
import shlex
import shutil
import subprocess
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path, PurePath, PurePosixPath, PureWindowsPath
from typing import Any

from app.services.agentes import procesos

log = logging.getLogger(__name__)

#: Clave de la configuración con la lista de equipos.
CLAVE_CONFIG = "agentes.equipos_ssh"

#: Agentes que funcionan en otro equipo: id → programa por defecto en ese equipo.
PROGRAMAS = {"claude": "claude", "codex": "codex", "gemini": "gemini", "antigravity": "agy", "ollama": "ollama"}
#: Agentes estables por SSH (documentados por su fabricante para este uso).
ESTABLES = frozenset({"claude", "codex"})
#: Agentes que funcionan por SSH, pero de forma experimental.
EXPERIMENTALES = frozenset({"gemini", "antigravity", "acp", "ollama"})

#: Carpetas habituales de los agentes que el shell de SSH no siempre tiene en el PATH.
PATH_EXTRA = "$HOME/.local/bin:$HOME/.npm-global/bin:$HOME/.bun/bin:/opt/homebrew/bin:/usr/local/bin"

_RE_DESTINO = re.compile(r"^[A-Za-z0-9_.@\-\[\]:%]+$")
_RE_VARIABLE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
TIEMPO_CONEXION = 15
TIEMPO_COMPROBACION = 40

#: Carpetas habituales de los agentes en un Windows remoto (expresión de PowerShell).
PATH_EXTRA_WINDOWS = r"$env:USERPROFILE\.local\bin;$env:APPDATA\npm;$env:USERPROFILE\.bun\bin"
#: cmd.exe, el shell de SSH de Windows de fábrica, no admite órdenes más largas (8191 caracteres).
LIMITE_ORDEN_WINDOWS = 8000

#: Sistemas admitidos en el otro equipo.
SISTEMAS = (("macos", "macOS"), ("linux", "Linux"), ("windows", "Windows"))


class ErrorRemoto(Exception):
	"""Problema con el equipo remoto; el mensaje es para la persona usuaria."""


@dataclass(frozen=True)
class EquipoSSH:
	"""Un equipo al que se entra por SSH."""

	id: str
	nombre: str
	destino: str
	puerto: int = 22
	sistema: str = "macos"
	#: Ruta del programa de cada agente en ese equipo, si no está en el PATH.
	rutas: dict[str, str] = field(default_factory=dict)
	#: Variables que se ponen al arrancar los agentes en ese equipo.
	variables: dict[str, str] = field(default_factory=dict)
	#: Usar el Ollama de este equipo por un túnel SSH (experimental).
	ollama: bool = False
	#: Mostrar en la lista las sesiones que ya tiene este equipo (``historial/equipos.py``).
	historial: bool = True

	@classmethod
	def desde_dict(cls, datos: dict[str, Any]) -> EquipoSSH:
		puerto = datos.get("puerto", 22)
		return cls(
			id=str(datos.get("id") or ""),
			nombre=str(datos.get("nombre") or datos.get("destino") or ""),
			destino=str(datos.get("destino") or ""),
			puerto=puerto if isinstance(puerto, int) and not isinstance(puerto, bool) else 22,
			sistema=str(datos.get("sistema") or "macos"),
			rutas={str(k): str(v) for k, v in (datos.get("rutas") or {}).items() if str(v).strip()},
			variables={str(k): str(v) for k, v in (datos.get("variables") or {}).items()},
			ollama=datos.get("ollama") is True,
			historial=datos.get("historial") is not False,
		)

	def a_dict(self) -> dict[str, Any]:
		return {"id": self.id, "nombre": self.nombre, "destino": self.destino, "puerto": self.puerto,
			"sistema": self.sistema, "rutas": dict(self.rutas), "variables": dict(self.variables), "ollama": self.ollama,
			"historial": self.historial}

	def programa(self, agente: str) -> str:
		return self.rutas.get(agente) or PROGRAMAS.get(agente, agente)

	@property
	def nombre_sistema(self) -> str:
		"""«macOS», «Linux» o «Windows»."""
		return dict(SISTEMAS).get(self.sistema, self.sistema)

	@property
	def es_windows(self) -> bool:
		return self.sistema == "windows"


def validar_equipo(equipo: EquipoSSH) -> str | None:
	"""Mensaje de error para la persona, o ``None`` si el equipo vale."""
	if not equipo.nombre.strip():
		return _("Escribe un nombre para el equipo.")
	if not equipo.destino or equipo.destino.startswith("-") or not _RE_DESTINO.match(equipo.destino):
		return _("Escribe el destino como un nombre de tu archivo .ssh/config (por ejemplo «mac-estudio») o como "
			"usuario@equipo (por ejemplo «ana@192.168.1.40»), sin espacios.")
	if not 1 <= equipo.puerto <= 65535:
		return _("El puerto debe estar entre 1 y 65535 (normalmente 22).")
	if equipo.sistema not in dict(SISTEMAS):
		return _("Elige el sistema del otro equipo: macOS, Linux o Windows.")
	for nombre in equipo.variables:
		if not _RE_VARIABLE.match(nombre):
			return _("«{nombre}» no es un nombre de variable válido (letras, números y guion bajo).").format(nombre=nombre)
	return None


# ── Equipos guardados ────────────────────────────────────────────────────────


def _opcion(clave: str, defecto: Any) -> Any:
	from app.core.configuracion import obtener_configuracion

	return obtener_configuracion().obtener(clave, defecto)


def equipos(opcion=None) -> dict[str, EquipoSSH]:
	"""Equipos guardados en Herramientas, «Equipos por SSH», por id."""
	datos = (opcion or _opcion)(CLAVE_CONFIG, []) or []
	resultado = {}
	for elemento in datos if isinstance(datos, list) else []:
		if isinstance(elemento, dict):
			equipo = EquipoSSH.desde_dict(elemento)
			if equipo.id:
				resultado[equipo.id] = equipo
	return resultado


def datos_remotos(extra: dict[str, Any] | None) -> dict[str, Any] | None:
	"""Los datos de equipo remoto de una sesión (``extra["remoto"]``), o ``None`` si es local."""
	datos = (extra or {}).get("remoto")
	return datos if isinstance(datos, dict) and datos.get("equipo") else None


def es_remota(extra: dict[str, Any] | None) -> bool:
	return datos_remotos(extra) is not None


def equipo_de(extra: dict[str, Any] | None, opcion=None) -> EquipoSSH | None:
	"""El equipo de una sesión, o ``None`` si es local. Lanza ``ErrorRemoto`` si ya no existe."""
	datos = datos_remotos(extra)
	if datos is None:
		return None
	equipo = equipos(opcion).get(str(datos["equipo"]))
	if equipo is None:
		raise ErrorRemoto(
			_("El equipo «{equipo}» de esta sesión ya no está en Herramientas, "
			"«Equipos por SSH». Vuelve a añadirlo para seguir con la sesión.").format(
				equipo=datos.get("nombre") or datos["equipo"])
		)
	return equipo


def carpeta_remota(extra: dict[str, Any] | None) -> str:
	"""Carpeta de trabajo en el otro equipo (ruta POSIX, o de Windows si ese equipo es Windows), o ``""``."""
	datos = datos_remotos(extra)
	return str(datos.get("carpeta") or "") if datos else ""


def rutas_posix(extra: dict[str, Any] | None, opcion=None) -> bool:
	"""``True`` si la sesión trabaja por SSH en un Mac o un Linux (rutas POSIX); ``False`` si es local o Windows."""
	datos = datos_remotos(extra)
	if datos is None:
		return False
	if datos.get("sistema"):
		return datos.get("sistema") != "windows"
	try:
		equipo = equipos(opcion).get(str(datos["equipo"]))
	except Exception:  # noqa: BLE001 - sin configuración legible, lo de siempre: POSIX
		log.debug("No se pudo saber el sistema del equipo de la sesión", exc_info=True)
		return True
	return equipo is None or not equipo.es_windows


def ruta_pura(carpeta: str, sistema: str) -> PurePath:
	"""La carpeta de otro equipo como ruta pura de su sistema (no se comprueba desde aquí)."""
	return PureWindowsPath(carpeta) if sistema == "windows" else PurePosixPath(carpeta)


def normalizar_carpeta(texto: str, sistema: str = "macos") -> str:
	"""Ruta limpia del otro equipo («~» y rutas absolutas). Lanza ``ErrorRemoto`` si no lo es."""
	texto = texto.strip().strip('"').strip("'")
	if sistema == "windows":
		return _normalizar_carpeta_windows(texto)
	if not texto:
		raise ErrorRemoto(_("Escribe la carpeta de trabajo del otro equipo, por ejemplo /Users/ana/proyectos/web."))
	if "\\" in texto or re.match(r"^[A-Za-z]:", texto):
		raise ErrorRemoto(_("Esa ruta es de Windows. En el otro equipo las carpetas son como /Users/ana/proyectos/web "
			"(macOS) o /home/ana/proyectos/web (Linux)."))
	if not (texto.startswith("/") or texto == "~" or texto.startswith("~/")):
		raise ErrorRemoto(_("La carpeta debe empezar por / o por ~/, por ejemplo ~/proyectos/web."))
	return str(PurePosixPath(texto)) if texto.startswith("/") else texto.rstrip("/") or "~"


def _normalizar_carpeta_windows(texto: str) -> str:
	"""Ruta de un Windows remoto: ``C:\\...`` o ``~\\...`` (vale también con barras normales)."""
	if not texto:
		raise ErrorRemoto(_("Escribe la carpeta de trabajo del otro equipo, por ejemplo C:\\Users\\ana\\proyectos\\web."))
	if any(c in texto for c in "\r\n\0"):
		raise ErrorRemoto(_("La carpeta no puede tener saltos de línea."))
	texto = texto.replace("/", "\\")
	if texto == "~" or texto.startswith("~\\"):
		return texto.rstrip("\\") or "~"
	if texto.startswith("\\\\"):
		raise ErrorRemoto(_("Por SSH no se puede trabajar en una carpeta de red (\\\\servidor\\...). Usa una carpeta de un "
			"disco del otro equipo, por ejemplo C:\\Users\\ana\\proyectos\\web."))
	if not re.match(r"^[A-Za-z]:\\", texto):
		raise ErrorRemoto(_("En un equipo con Windows, la carpeta debe ser como C:\\Users\\ana\\proyectos\\web o "
			"~\\proyectos\\web."))
	return str(PureWindowsPath(texto))


def _citar_carpeta(carpeta: str) -> str:
	"""Comillas para ``cd``: «~» se deja fuera de las comillas para que el shell lo expanda."""
	if carpeta == "~":
		return '"$HOME"'
	if carpeta.startswith("~/"):
		return '"$HOME"/' + shlex.quote(carpeta[2:])
	return shlex.quote(carpeta)


# ── La orden ─────────────────────────────────────────────────────────────────


def buscar_ssh() -> Path | None:
	"""``ssh.exe`` de Windows (OpenSSH), o ``None``."""
	sistema = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "OpenSSH" / "ssh.exe"
	if sistema.is_file():
		return sistema
	encontrado = shutil.which("ssh")
	return Path(encontrado) if encontrado else None


def opciones_ssh(equipo: EquipoSSH, terminal: bool = False) -> list[str]:
	"""Opciones de ``ssh``: sin terminal (``-T``) y sin preguntar nunca nada (``BatchMode``)."""
	return [
		"-t" if terminal else "-T",
		*([] if terminal else ["-e", "none", "-o", "BatchMode=yes"]),
		"-o", f"ConnectTimeout={TIEMPO_CONEXION}",
		"-o", "ServerAliveInterval=15",
		"-o", "ServerAliveCountMax=3",
		"-o", "LogLevel=ERROR",
		"-p", str(equipo.puerto),
	]


def guion_remoto(equipo: EquipoSSH, agente: str, argumentos: Iterable[str], carpeta: str = "",
		quitar: Iterable[str] = (), anadir: dict[str, str] | None = None, programa: str | None = None) -> str:
	"""El guion que ejecuta el shell del otro equipo, con cada parte entre comillas."""
	partes = [f'export PATH="{PATH_EXTRA}:$PATH";']
	if carpeta:
		partes.append(f"cd {_citar_carpeta(carpeta)} &&")
	partes.append("exec env")
	for nombre in dict.fromkeys(quitar):
		if _RE_VARIABLE.match(nombre):
			partes += ["-u", nombre]
	for nombre, valor in {**equipo.variables, **(anadir or {})}.items():
		if _RE_VARIABLE.match(nombre):
			partes.append(shlex.quote(f"{nombre}={valor}"))
	partes.append(shlex.quote(equipo.rutas.get(agente) or programa or equipo.programa(agente)))
	partes += [shlex.quote(str(argumento)) for argumento in argumentos]
	return " ".join(partes)


def orden_remota(equipo: EquipoSSH, agente: str, argumentos: Iterable[str], carpeta: str = "",
		quitar: Iterable[str] = (), anadir: dict[str, str] | None = None, terminal: bool = False,
		programa: str | None = None) -> list[str]:
	"""La orden de ``ssh.exe`` que arranca ``agente`` en ``carpeta`` del otro equipo.

	Se usa el shell de inicio de sesión del otro equipo (``$SHELL -l``), como la
	app oficial de Codex, y además se añaden las carpetas habituales de los
	agentes al PATH: por SSH, zsh no lee ~/.zshrc.
	"""
	if equipo.es_windows:
		guion = guion_remoto_windows(equipo, agente, argumentos, carpeta, quitar, anadir, programa)
		return orden_powershell(equipo, guion, terminal)
	ssh = _ssh_valido(equipo)
	guion = guion_remoto(equipo, agente, argumentos, carpeta, quitar, anadir, programa)
	return [str(ssh), *opciones_ssh(equipo, terminal), "--", equipo.destino, 'exec "$SHELL" -l -c ' + shlex.quote(guion)]


def _ssh_valido(equipo: EquipoSSH) -> Path:
	"""``ssh.exe`` si el equipo está bien escrito. Lanza ``ErrorRemoto``."""
	ssh = buscar_ssh()
	if ssh is None:
		raise ErrorRemoto(_("No se encuentra ssh.exe. Instala «Cliente OpenSSH» en Configuración de Windows, "
			"Sistema, Características opcionales."))
	error = validar_equipo(equipo)
	if error is not None:
		raise ErrorRemoto(error)
	return ssh


# ── Windows en el otro lado ──────────────────────────────────────────────────


def ps_texto(valor: str) -> str:
	"""Texto literal de PowerShell entre comillas simples (también las tipográficas, que PowerShell trata igual)."""
	return "'" + re.sub("['‘’‚‛]", lambda m: m.group(0) * 2, valor) + "'"


def ps_ruta(ruta: str) -> str:
	"""Expresión de PowerShell con una ruta del Windows remoto («~» es la carpeta personal)."""
	if ruta == "~":
		return "$HOME"
	if ruta.startswith(("~\\", "~/")):
		return f"(Join-Path $HOME {ps_texto(ruta[2:])})"
	return ps_texto(ruta)


#: Escribe texto UTF-8 en la salida estándar tal cual, sin la página de códigos de la consola.
PS_ESCRIBIR = ("$o=[Console]::OpenStandardOutput();"
	"function W([string]$t){$b=[Text.Encoding]::UTF8.GetBytes($t+[char]10);$o.Write($b,0,$b.Length);$o.Flush()}")


def orden_powershell(equipo: EquipoSSH, guion: str, terminal: bool = False) -> list[str]:
	"""La orden de ``ssh.exe`` que ejecuta ``guion`` (PowerShell) en un Windows remoto.

	El guion va comprimido y en base64 dentro de una sola palabra, que cmd.exe y
	PowerShell (los dos posibles shells del servidor OpenSSH de Windows) dejan
	tal cual. Lanza ``ErrorRemoto`` si la orden no cabe en cmd.exe.
	"""
	ssh = _ssh_valido(equipo)
	datos = base64.b64encode(gzip.compress(guion.encode("utf-8"), mtime=0)).decode("ascii")
	orden = ("powershell -NoLogo -NoProfile -NonInteractive -Command \"iex([IO.StreamReader]::new("
		"[IO.Compression.GZipStream]::new([IO.MemoryStream]::new([Convert]::FromBase64String('" + datos + "')),"
		"[IO.Compression.CompressionMode]::Decompress)).ReadToEnd())\"")
	if len(orden) > LIMITE_ORDEN_WINDOWS:
		raise ErrorRemoto(_("La orden para «{equipo}» es demasiado larga para Windows. Quita skills, reglas o "
			"instrucciones de la sesión y vuelve a intentarlo.").format(equipo=equipo.nombre))
	return [str(ssh), *opciones_ssh(equipo, terminal), "--", equipo.destino, orden]


def guion_remoto_windows(equipo: EquipoSSH, agente: str, argumentos: Iterable[str], carpeta: str = "",
		quitar: Iterable[str] = (), anadir: dict[str, str] | None = None, programa: str | None = None) -> str:
	"""Guion de PowerShell que arranca el agente en un Windows remoto, heredando la entrada y la salida.

	Los argumentos no pasan por PowerShell (que los cita mal en la 5.1): van ya
	citados para Windows en ``ProcessStartInfo.Arguments``.
	"""
	nombre = equipo.rutas.get(agente) or programa or equipo.programa(agente)
	lineas = [
		"$ProgressPreference='SilentlyContinue'",
		f'$env:PATH="{PATH_EXTRA_WINDOWS};$env:PATH"',
	]
	for variable in dict.fromkeys(quitar):
		if _RE_VARIABLE.match(variable):
			lineas.append(f"Remove-Item -LiteralPath Env:{variable} -ErrorAction SilentlyContinue")
	for variable, valor in {**equipo.variables, **(anadir or {})}.items():
		if _RE_VARIABLE.match(variable):
			lineas.append(f"Set-Item -LiteralPath Env:{variable} -Value {ps_texto(valor)}")
	lineas += [
		f"$c=Get-Command -Name {ps_texto(nombre)} -CommandType Application -ErrorAction SilentlyContinue|Select-Object -First 1",
		"if(-not $c){[Console]::Error.WriteLine(" + ps_texto(f"ctrlia: no se encuentra {nombre} en el otro equipo") + ");exit 127}",
		# Como en este equipo (``procesos.buscar_ejecutable``), nunca un lanzador .cmd o .bat de npm: pasaría los
		# argumentos por cmd.exe, que los reinterpreta. Se arranca el .exe al que llama o node.exe con su script.
		"$f=$c.Path;$pre=''",
		"if($c.Extension -in '.cmd','.bat'){",
		"  $t=[IO.File]::ReadAllText($f);$b=Split-Path -Parent $f",
		r"""  $m=[regex]::Match($t,'"%~?dp0%?\\([^"]*?\.exe)"','IgnoreCase')""",
		"  $e=if($m.Success){Join-Path $b $m.Groups[1].Value}",
		"  if($e -and (Test-Path -LiteralPath $e -PathType Leaf)){$f=$e}",
		"  else{",
		r"""    $m=[regex]::Match($t,'"%~?dp0%?\\([^"]*?\.[cm]?js)"','IgnoreCase')""",
		"    $n=Get-Command -Name node -CommandType Application -ErrorAction SilentlyContinue|"
		"Where-Object{$_.Extension -eq '.exe'}|Select-Object -First 1",
		"    if(-not ($m.Success -and $n)){[Console]::Error.WriteLine("
		+ ps_texto(f"ctrlia: {nombre} es un lanzador .cmd que Ctrl+IA no arranca; escribe la ruta de su .exe") + ");exit 126}",
		"    $pre='\"'+(Join-Path $b $m.Groups[1].Value)+'\" ';$f=$n.Path",
		"  }",
		"}",
		"$i=New-Object System.Diagnostics.ProcessStartInfo",
		"$i.FileName=$f",
		"$i.Arguments=$pre+" + ps_texto(subprocess.list2cmdline([str(a) for a in argumentos])),
		"$i.UseShellExecute=$false",
	]
	if carpeta:
		lineas += [
			f"$d={ps_ruta(carpeta)}",
			"if(-not (Test-Path -LiteralPath $d -PathType Container)){[Console]::Error.WriteLine('ctrlia: no existe la carpeta '+$d);exit 2}",
			"$i.WorkingDirectory=$d",
		]
	lineas += [
		"try{$p=[System.Diagnostics.Process]::Start($i)}catch{[Console]::Error.WriteLine("
		"'ctrlia: no se pudo arrancar '+$f+': '+$_.Exception.Message);exit 126}",
		"$p.WaitForExit()", "exit $p.ExitCode",
	]
	return "\n".join(lineas)


def entorno_ssh() -> dict[str, str]:
	"""Entorno de ``ssh.exe`` en Windows (sin claves de API, que no le hacen falta)."""
	return procesos.entorno_hijo(
		quitar=("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"),
	)


# ── Comprobar un equipo ──────────────────────────────────────────────────────


@dataclass
class Resultado:
	"""Resultado de una prueba de «Comprobar el equipo»."""

	nombre: str
	correcto: bool
	detalle: str


def _ejecutar(orden: list[str], tiempo: float) -> tuple[int, str, str]:
	banderas = getattr(subprocess, "CREATE_NO_WINDOW", 0)
	try:
		resultado = subprocess.run(  # noqa: S603 - orden construida por la aplicación, sin shell
			orden, capture_output=True, timeout=tiempo, env=entorno_ssh(), creationflags=banderas, check=False,
			stdin=subprocess.DEVNULL,
		)
	except subprocess.TimeoutExpired:
		return -1, "", "tiempo agotado"
	except OSError as error:
		return -1, "", str(error)
	salida = resultado.stdout.decode("utf-8", "replace")
	errores = resultado.stderr.decode("utf-8", "replace")
	return resultado.returncode, salida, errores


def explicar_error_ssh(errores: str) -> str:
	"""Traduce los errores habituales de SSH a una explicación con la solución."""
	texto = errores.lower()
	if "permission denied" in texto:
		return _("El otro equipo no acepta tu clave SSH. Crea una clave con «ssh-keygen» y copia el contenido de "
			"tu archivo .ssh\\id_ed25519.pub al final de ~/.ssh/authorized_keys del otro equipo. Si la clave "
			"tiene contraseña, añádela al agente de claves de Windows con «ssh-add».")
	if "host key verification failed" in texto or "no matching host key" in texto:
		return _("Es la primera conexión (o la huella del equipo ha cambiado). Abre una terminal, escribe "
			"«ssh destino» y acepta la huella escribiendo «yes». Ctrl+IA no la acepta por su cuenta.")
	if "could not resolve hostname" in texto or "name or service not known" in texto:
		return _("No se encuentra el equipo. Revisa el nombre o la dirección IP del destino.")
	if "connection refused" in texto:
		return _("El otro equipo rechaza la conexión. En el Mac, activa «Sesión remota» en Ajustes del Sistema, "
			"General, Compartir; en Linux, instala y arranca el servidor OpenSSH; en Windows, instala «Servidor "
			"OpenSSH» en Características opcionales y arranca el servicio sshd.")
	# «tiempo agotado» lo pone _ejecutar como marca interna: no se traduce.
	if "timed out" in texto or "tiempo agotado" in texto:
		return _("El otro equipo no responde. Comprueba que está encendido y en la misma red (o el puerto).")
	return _("No se pudo conectar: {error}").format(
		error=errores.strip().splitlines()[-1] if errores.strip() else _("error desconocido"))


def comprobar(equipo: EquipoSSH, agentes: Iterable[str] = ("claude", "codex", "gemini", "antigravity", "ollama")) -> list[Resultado]:
	"""Prueba la conexión, qué agentes encuentra con su versión y si tienen la sesión iniciada."""
	try:
		orden = orden_guion(equipo, "W 'ctrlia-conexion-ok'" if equipo.es_windows else "echo ctrlia-conexion-ok")
	except ErrorRemoto as error:
		return [Resultado(_("Conexión"), False, str(error))]
	codigo, salida, errores = _ejecutar(orden, TIEMPO_COMPROBACION)
	if "ctrlia-conexion-ok" not in salida:
		return [Resultado(_("Conexión"), False, explicar_error_ssh(errores or salida))]
	resultados = [Resultado(_("Conexión"), True, _("Conectado con {destino} sin contraseña.").format(destino=equipo.destino))]
	lista = list(agentes)
	pruebas = []
	for agente in lista:
		if equipo.es_windows:
			programa = ps_texto(equipo.programa(agente))
			pruebas.append(f"W ('@@'+{ps_texto(agente)});$c=Get-Command -Name {programa} -CommandType Application "
				"-ErrorAction SilentlyContinue|Select-Object -First 1;if($c){W $c.Path;"
				"try{W ([string](& $c.Path --version 2>&1|Select-Object -First 1))}catch{}}")
		else:
			programa = shlex.quote(equipo.programa(agente))
			pruebas.append(f"printf '@@%s\\n' {shlex.quote(agente)}; command -v {programa} && {programa} --version 2>&1 | head -n 1")
	if equipo.es_windows:
		pruebas.insert(0, f'$env:PATH="{PATH_EXTRA_WINDOWS};$env:PATH"')
	codigo, salida, errores = _ejecutar(orden_guion(equipo, ("\n" if equipo.es_windows else "; ").join(pruebas)),
		TIEMPO_COMPROBACION)
	bloques = {}
	for trozo in salida.split("@@")[1:]:
		nombre, _sep, resto = trozo.partition("\n")
		bloques[nombre.strip()] = [linea for linea in resto.strip().splitlines() if linea.strip()]
	encontrados = []
	for agente in lista:
		lineas = bloques.get(agente, [])
		nombre = _NOMBRES.get(agente, agente)
		if not lineas:
			if equipo.es_windows:
				explicacion = _("No se encuentra «{programa}» en el otro equipo. Si está instalado, escribe su ruta "
					"completa en el equipo (por ejemplo C:\\Users\\ana\\.local\\bin\\claude.exe) o añade su carpeta a la "
					"variable PATH de tu usuario en ese Windows.")
			else:
				explicacion = _("No se encuentra «{programa}» en el otro equipo. Si está instalado, escribe su ruta completa "
					"en el equipo (por ejemplo /Users/ana/.local/bin/claude) o añade su carpeta al PATH en ~/.zshenv.")
			resultados.append(Resultado(nombre, False, explicacion.format(programa=equipo.programa(agente))))
			continue
		version = lineas[1] if len(lineas) > 1 else ""
		encontrados.append(agente)
		if version:
			detalle = _("Encontrado en {ruta}, versión {version}.").format(ruta=lineas[0], version=version)
		else:
			detalle = _("Encontrado en {ruta}.").format(ruta=lineas[0])
		resultados.append(Resultado(nombre, True, detalle))
	resultados.extend(_comprobar_sesiones(equipo, encontrados))
	return resultados


_NOMBRES = {"claude": "Claude Code", "codex": "Codex", "gemini": "Gemini CLI", "antigravity": "Antigravity CLI", "ollama": "Ollama"}


def _comprobar_sesiones(equipo: EquipoSSH, agentes: list[str]) -> list[Resultado]:
	resultados = []
	if "codex" in agentes:
		codigo, salida, errores = _ejecutar(orden_remota(equipo, "codex", ["login", "status"]), TIEMPO_COMPROBACION)
		if codigo == 0:
			resultados.append(Resultado(_("Sesión de Codex"), True, _("Codex tiene la sesión iniciada.")))
		else:
			resultados.append(Resultado(_("Sesión de Codex"), False,
				_("Codex no tiene la sesión iniciada en el otro equipo. Pulsa «Abrir una consola en el equipo» y escribe "
				"«codex login --device-auth»: te da una dirección y un código para entrar desde el navegador de Windows. "
				"Conviene poner cli_auth_credentials_store = \"file\" en ~/.codex/config.toml del otro equipo.")))
	if "claude" in agentes:
		argumentos = ["-p", _("Responde solo con la palabra ok."), "--output-format", "json", "--max-turns", "1"]
		codigo, salida, errores = _ejecutar(orden_remota(equipo, "claude", argumentos,
			quitar=("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")), 90)
		texto = (salida + errores).lower()
		if codigo == 0 and '"is_error":false' in texto.replace(" ", ""):
			resultados.append(Resultado(_("Sesión de Claude Code"), True, _("Claude Code tiene la sesión iniciada.")))
		elif "not logged in" in texto or "login" in texto or "api key" in texto or "keychain" in texto:
			resultados.append(Resultado(_("Sesión de Claude Code"), False, _(EXPLICACION_LOGIN_CLAUDE_WINDOWS)
				if equipo.es_windows else _(EXPLICACION_LLAVERO_CLAUDE)))
		else:
			ultima = (errores or salida).strip().splitlines()[-1:] or [_("sin respuesta")]
			resultados.append(Resultado(_("Sesión de Claude Code"), False,
				_("Claude Code no respondió bien: {detalle}").format(detalle=ultima[0][:300])))
	return resultados


EXPLICACION_LLAVERO_CLAUDE = N_(
	"Claude Code no tiene la sesión iniciada por SSH. En un Mac es lo normal: guarda la sesión en el llavero, que "
	"por SSH está bloqueado. Soluciones: en una terminal de Windows, «ssh -t destino claude» y dentro escribe /login "
	"(la sesión queda en ~/.claude/.credentials.json); o en el Mac, «claude setup-token» y pon el token en "
	"~/.zshenv como export CLAUDE_CODE_OAUTH_TOKEN=...; o desbloquea el llavero con «security unlock-keychain»."
)

EXPLICACION_LOGIN_CLAUDE_WINDOWS = N_(
	"Claude Code no tiene la sesión iniciada en el otro Windows. Pulsa «Abrir una consola en el equipo», escribe "
	"«claude» y dentro /login (abre la dirección en el navegador de este equipo y pega el código); o, en ese Windows, "
	"«claude setup-token» y guarda el token en la variable de usuario CLAUDE_CODE_OAUTH_TOKEN."
)


def orden_guion(equipo: EquipoSSH, guion: str) -> list[str]:
	"""Orden que ejecuta un guion pequeño en el otro equipo: ``sh -c`` o, en Windows, PowerShell (con ``W``)."""
	if equipo.es_windows:
		return orden_powershell(equipo, PS_ESCRIBIR + "\n" + guion)
	return orden_remota(equipo, "sh", ["-c", guion])


# ── Túnel para Ollama (experimental) ─────────────────────────────────────────

#: Túneles abiertos: id del equipo → (proceso de ssh, puerto local).
_tuneles: dict[str, tuple[procesos.ProcesoLineas, int]] = {}


def _puerto_libre() -> int:
	import socket

	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as enchufe:
		enchufe.bind(("127.0.0.1", 0))
		return int(enchufe.getsockname()[1])


def equipo_ollama(opcion=None) -> EquipoSSH | None:
	"""El equipo marcado para usar su Ollama, o ``None``."""
	return next((e for e in equipos(opcion).values() if e.ollama), None)


def orden_tunel(equipo: EquipoSSH, puerto_local: int, puerto_remoto: int = 11434) -> list[str]:
	"""``ssh -N -L``: reenvía un puerto de Windows al Ollama del otro equipo, sin abrirlo a la red."""
	ssh = buscar_ssh()
	if ssh is None:
		raise ErrorRemoto(_("No se encuentra ssh.exe."))
	error = validar_equipo(equipo)
	if error is not None:
		raise ErrorRemoto(error)
	return [str(ssh), "-N", "-o", "BatchMode=yes", "-o", "ExitOnForwardFailure=yes", "-o", f"ConnectTimeout={TIEMPO_CONEXION}",
		"-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=3", "-o", "LogLevel=ERROR", "-p", str(equipo.puerto),
		"-L", f"127.0.0.1:{puerto_local}:127.0.0.1:{puerto_remoto}", "--", equipo.destino]


def direccion_ollama(opcion=None) -> str:
	"""Dirección local del túnel al Ollama del equipo marcado (lo abre si hace falta), o ``""``."""
	try:
		equipo = equipo_ollama(opcion)
	except Exception:  # noqa: BLE001 - sin configuración legible no hay túnel
		log.debug("No se pudieron leer los equipos SSH", exc_info=True)
		return ""
	if equipo is None:
		return ""
	existente = _tuneles.get(equipo.id)
	if existente is not None and existente[0].vivo:
		return f"http://127.0.0.1:{existente[1]}"
	try:
		puerto = _puerto_libre()
		proceso = procesos.ProcesoLineas(orden_tunel(equipo, puerto), lambda _linea: None, nombre="tunel-ollama",
			entorno=entorno_ssh())
		proceso.iniciar()
	except (ErrorRemoto, OSError):
		log.warning("No se pudo abrir el túnel SSH a Ollama en %s", equipo.nombre, exc_info=True)
		return ""
	_tuneles[equipo.id] = (proceso, puerto)
	import time

	time.sleep(1.5)  # el reenvío tarda un momento en estar listo
	if not proceso.vivo:
		# Se devuelve igualmente la dirección: mejor un error de conexión que usar en silencio otro Ollama.
		log.warning("El túnel SSH a Ollama en %s se cerró: %s", equipo.nombre, " | ".join(proceso.errores_recientes(5)))
		return f"http://127.0.0.1:{puerto}"
	log.info("Túnel SSH a Ollama abierto: %s → puerto local %d", equipo.nombre, puerto)
	return f"http://127.0.0.1:{puerto}"


def cerrar_tuneles() -> None:
	"""Cierra los túneles abiertos (al salir de Ctrl+IA; el Job Object lo haría igualmente)."""
	for proceso, _puerto in list(_tuneles.values()):
		proceso.terminar(espera=1)
	_tuneles.clear()


# ── Archivos del otro equipo ─────────────────────────────────────────────────


def _citar_ruta(ruta: str) -> str:
	return _citar_carpeta(ruta) if ruta == "~" or ruta.startswith("~/") else shlex.quote(ruta)


def leer_archivo(equipo: EquipoSSH, ruta: str) -> str | None:
	"""Contenido de un archivo de texto del otro equipo, o ``None`` si no existe. Lanza ``ErrorRemoto``."""
	if equipo.es_windows:
		guion = (f"$f={ps_ruta(ruta)}\n"
			"if(-not (Test-Path -LiteralPath $f -PathType Leaf)){[Console]::Error.WriteLine('ctrlia-no-existe');exit 3}\n"
			"$b=[IO.File]::ReadAllBytes($f);$o.Write($b,0,$b.Length);$o.Flush()")
	else:
		guion = f"if [ -f {_citar_ruta(ruta)} ]; then cat {_citar_ruta(ruta)}; else echo ctrlia-no-existe >&2; exit 3; fi"
	codigo, salida, errores = _ejecutar(orden_guion(equipo, guion), TIEMPO_COMPROBACION)
	if "ctrlia-no-existe" in errores and (codigo == 3 or equipo.es_windows):
		return None
	if codigo != 0:
		raise ErrorRemoto(_("No se pudo leer {ruta} en «{equipo}»: {error}").format(
			ruta=ruta, equipo=equipo.nombre, error=explicar_error_ssh(errores)))
	return salida


def escribir_archivo(equipo: EquipoSSH, ruta: str, contenido: str) -> None:
	"""Escribe un archivo de texto en el otro equipo de forma atómica (temporal y ``mv``). Lanza ``ErrorRemoto``."""
	if equipo.es_windows:
		guion = (f"$ErrorActionPreference='Stop'\n$f={ps_ruta(ruta)}\n$t=$f+'.ctrlia-tmp'\n"
			"$d=Split-Path -Parent $f\n"
			"if(-not (Test-Path -LiteralPath $d)){New-Item -ItemType Directory -Force -Path $d|Out-Null}\n"
			"$m=New-Object IO.MemoryStream\n[Console]::OpenStandardInput().CopyTo($m)\n"
			"[IO.File]::WriteAllBytes($t,$m.ToArray())\nMove-Item -LiteralPath $t -Destination $f -Force")
	else:
		destino = _citar_ruta(ruta)
		temporal = _citar_ruta(ruta + ".ctrlia-tmp")
		guion = f'mkdir -p "$(dirname {destino})" && cat > {temporal} && mv -f {temporal} {destino}'
	orden = orden_guion(equipo, guion)
	banderas = getattr(subprocess, "CREATE_NO_WINDOW", 0)
	try:
		resultado = subprocess.run(  # noqa: S603 - orden construida por la aplicación, sin shell
			orden, input=contenido.encode("utf-8"), capture_output=True, timeout=TIEMPO_COMPROBACION,
			env=entorno_ssh(), creationflags=banderas, check=False,
		)
	except (subprocess.TimeoutExpired, OSError) as error:
		raise ErrorRemoto(_("No se pudo escribir {ruta} en «{equipo}»: {error}").format(
			ruta=ruta, equipo=equipo.nombre, error=error)) from error
	if resultado.returncode != 0:
		raise ErrorRemoto(_("No se pudo escribir {ruta} en «{equipo}»: {error}").format(
			ruta=ruta, equipo=equipo.nombre, error=explicar_error_ssh(resultado.stderr.decode("utf-8", "replace"))))


def orden_consola(equipo: EquipoSSH, agente: str, argumentos: Iterable[str] = ()) -> list[str]:
	"""Orden para abrir el agente en una consola de Windows, con terminal (para iniciar sesión)."""
	return orden_remota(equipo, agente, argumentos, terminal=True)


def orden_terminal(equipo: EquipoSSH) -> list[str]:
	"""``ssh -t destino``: una consola normal en el otro equipo.

	Sin ``BatchMode``: ahí es la persona quien escribe, y puede aceptar la huella
	del equipo la primera vez o iniciar sesión en los agentes.
	"""
	ssh = buscar_ssh()
	if ssh is None:
		raise ErrorRemoto(_("No se encuentra ssh.exe. Instala «Cliente OpenSSH» en Configuración de Windows, "
			"Sistema, Características opcionales."))
	error = validar_equipo(equipo)
	if error is not None:
		raise ErrorRemoto(error)
	return [str(ssh), "-t", "-o", f"ConnectTimeout={TIEMPO_CONEXION}", "-p", str(equipo.puerto), "--", equipo.destino]


# ── Ayudas para la interfaz ──────────────────────────────────────────────────


def nuevo_id(nombre: str, existentes: Iterable[str] = ()) -> str:
	"""Identificador estable a partir del nombre («Mac del estudio» → «mac-del-estudio»)."""
	base = re.sub(r"[^a-z0-9]+", "-", nombre.casefold()).strip("-") or "equipo"
	usados = set(existentes)
	ident, numero = base, 2
	while ident in usados:
		ident, numero = f"{base}-{numero}", numero + 1
	return ident


def leer_variables(texto: str) -> dict[str, str]:
	"""Variables escritas una por línea como ``NOMBRE=valor``. Lanza ``ErrorRemoto`` si una está mal."""
	variables: dict[str, str] = {}
	for linea in texto.splitlines():
		linea = linea.strip()
		if not linea or linea.startswith("#"):
			continue
		nombre, igual, valor = linea.partition("=")
		nombre = nombre.strip().removeprefix("export ").strip()
		if not igual or not _RE_VARIABLE.match(nombre):
			raise ErrorRemoto(_("«{linea}» no es una variable válida. Escribe una por línea, como NOMBRE=valor.").format(linea=linea))
		variables[nombre] = valor.strip()
	return variables


def admite_agente(proveedor: Any) -> bool:
	"""``True`` si el agente se puede usar en otro equipo por SSH (Ollama va aparte, por túnel)."""
	ident = getattr(proveedor, "id", "")
	if ident in ("claude", "codex", "antigravity"):
		return True
	orden = getattr(proveedor, "orden_para_remoto", None)
	if not callable(orden):
		return False
	try:
		return bool(orden())
	except Exception:  # noqa: BLE001 - un agente raro no debe romper la lista
		log.debug("orden_para_remoto falló en %s", ident, exc_info=True)
		return False


def es_experimental(agente: str) -> bool:
	"""Los agentes que no son Claude Code ni Codex funcionan por SSH de forma experimental."""
	return agente not in ESTABLES
