"""Opciones de ``settings.json`` de Gemini CLI (formato por categorías).

Fuente: https://github.com/google-gemini/gemini-cli docs/reference/configuration.md
y schemas/settings.schema.json (consultados el 18 de octubre de 2026). Muchas
opciones se aplican al reiniciar Gemini CLI.
"""

from __future__ import annotations

import os
from pathlib import Path

from app.services.config_agentes.modelo import (
	BOOL,
	DECIMAL,
	ENTERO,
	JSON,
	LISTA,
	OPCION,
	TEXTO,
	AgenteConfigurable,
	Ajuste,
	Ambito,
)

USUARIO, PROYECTO = "usuario", "proyecto"


def _raiz() -> Path:
	otra = os.environ.get("GEMINI_CLI_HOME")
	return (Path(otra) if otra else Path.home()) / ".gemini"


AMBITOS = (
	Ambito(USUARIO, N_("Tu usuario (todas las carpetas)"), N_("~/.gemini/settings.json: vale para todos tus proyectos."),
		lambda _carpeta: _raiz() / "settings.json"),
	Ambito(PROYECTO, N_("Proyecto"), N_("<proyecto>/.gemini/settings.json: solo se lee si la carpeta es de confianza."),
		lambda carpeta: carpeta / ".gemini" / "settings.json" if carpeta else None, necesita_carpeta=True),
)

AC, G, M, P, C, H, U, PR = (
	N_("Accesibilidad"), N_("General"), N_("Modelo"), N_("Permisos y seguridad"), N_("Contexto y archivos"), N_("Herramientas"),
	N_("Interfaz de la terminal"), N_("Privacidad"),
)
TEMAS = tuple((t, t) for t in (
	"Default", "ANSI", "Atom One", "Ayu", "Dracula", "GitHub", "Shades Of Purple", "Solarized Dark", "Tokyo Night",
	"Default Light", "ANSI Light", "Ayu Light", "GitHub Light", "Google Code", "Solarized Light", "Xcode",
))

AJUSTES = (
	Ajuste("ui.accessibility.screenReader", N_("Modo lector de pantalla"), BOOL,
		N_("Gemini CLI escribe texto plano pensado para NVDA y JAWS. Se aplica al reiniciar."), AC, defecto=N_("Desactivado")),
	Ajuste("ui.loadingPhrases", N_("Frases mientras piensa"), OPCION, N_("«Desactivadas» evita frases que el lector repite."), AC,
		(("off", N_("Desactivadas")), ("tips", N_("Consejos")), ("witty", N_("Ingeniosas")), ("all", N_("Todas"))), defecto=N_("Desactivadas")),
	Ajuste("ui.showSpinner", N_("Indicador de actividad"), BOOL, "", AC, defecto=N_("Activado")),

	Ajuste("general.defaultApprovalMode", N_("Modo de aprobación inicial"), OPCION, N_("Qué puede hacer sin preguntarte. "
		"El modo YOLO no se puede poner aquí: solo al arrancar con --yolo."), P,
		(("default", N_("Preguntar")), ("auto_edit", N_("Aprobar las ediciones solo")), ("plan", N_("Solo planificar"))),
		defecto=N_("Preguntar"), riesgo=N_("Con «Aprobar las ediciones solo», Gemini cambia archivos sin preguntarte.")),
	Ajuste("tools.allowed", N_("Herramientas sin confirmación"), LISTA,
		N_("Herramientas que no piden permiso, por ejemplo «run_shell_command(git)»."), P,
		riesgo=N_("Se ejecutan sin preguntarte.")),
	Ajuste("tools.confirmationRequired", N_("Herramientas que piden permiso siempre"), LISTA, "", P),
	Ajuste("tools.exclude", N_("Herramientas desactivadas"), LISTA, "", P),
	Ajuste("tools.core", N_("Herramientas incorporadas permitidas"), LISTA, N_("Si la usas, solo estas están disponibles."), P),
	Ajuste("tools.sandbox", N_("Sandbox"), JSON, N_("true, false o el nombre de un sandbox entre comillas (\"docker\", "
		"\"podman\", \"windows-native\"). Se aplica al reiniciar."), P,
		riesgo=N_("Sin sandbox, las órdenes se ejecutan directamente en tu equipo.")),
	Ajuste("tools.sandboxNetworkAccess", N_("Red dentro del sandbox"), BOOL, "", P, defecto=N_("Desactivado"),
		riesgo=N_("Las órdenes podrán descargar o enviar datos.")),
	Ajuste("security.folderTrust.enabled", N_("Confianza por carpeta"), BOOL,
		N_("Pregunta si confías en una carpeta antes de usar su configuración."), P, defecto=N_("Activado"),
		riesgo=N_("Desactivada, cualquier carpeta podrá aplicar su configuración y ejecutar sus órdenes.")),
	Ajuste("security.disableYoloMode", N_("Prohibir el modo YOLO"), BOOL, "", P, defecto=N_("Desactivado")),
	Ajuste("security.disableAlwaysAllow", N_("Quitar «Permitir siempre»"), BOOL, "", P, defecto=N_("Desactivado")),
	Ajuste("security.enablePermanentToolApproval", N_("Permitir para todas las sesiones futuras"), BOOL, "", P,
		riesgo=N_("Una aprobación quedará para siempre.")),
	Ajuste("security.toolSandboxing", N_("Aislar cada herramienta"), BOOL, "", P, defecto=N_("Desactivado")),
	Ajuste("security.auth.selectedType", N_("Tipo de inicio de sesión"), OPCION, "", P,
		(("oauth-personal", N_("Cuenta de Google")), ("gemini-api-key", N_("Clave de API de Gemini")), ("vertex-ai", "Vertex AI"),
			("cloud-shell", "Cloud Shell"), ("compute-default-credentials", N_("Credenciales de Google Cloud"))),
		riesgo=N_("Con una clave de API, el uso puede cobrarse.")),
	Ajuste("billing.overageStrategy", N_("Uso por encima de tu cuota"), OPCION, "", P,
		(("ask", N_("Preguntar")), ("never", N_("Nunca")), ("always", N_("Siempre"))), defecto=N_("Preguntar"),
		riesgo=N_("Con «Siempre», puede cobrarse el uso extra sin preguntarte.")),

	Ajuste("model.name", N_("Modelo"), TEXTO, N_("Por ejemplo gemini-2.5-pro. Vacío: el predeterminado."), M),
	Ajuste("model.maxSessionTurns", N_("Turnos máximos por sesión"), ENTERO, N_("-1: sin límite."), M, defecto="-1", minimo=-1),
	Ajuste("model.compressionThreshold", N_("Umbral de compresión del historial"), DECIMAL, N_("De 0 a 1."), M, defecto="0.5",
		minimo=0, maximo=1),
	Ajuste("model.disableLoopDetection", N_("Desactivar la detección de bucles"), BOOL, "", M),

	Ajuste("general.preferredEditor", N_("Editor preferido"), OPCION, "", G,
		tuple((e, e) for e in ("vscode", "vscodium", "cursor", "windsurf", "zed", "antigravity", "sublimetext", "vim",
			"neovim", "emacs", "micro")), libre=True),
	Ajuste("general.vimMode", N_("Modo Vim"), BOOL, "", G),
	Ajuste("general.enableAutoUpdate", N_("Actualizarse solo"), BOOL, "", G, defecto=N_("Activado")),
	Ajuste("general.enableAutoUpdateNotification", N_("Avisar de actualizaciones"), BOOL, "", G, defecto=N_("Activado")),
	Ajuste("general.enableNotifications", N_("Notificaciones"), BOOL, "", G, defecto=N_("Desactivado")),
	Ajuste("general.checkpointing.enabled", N_("Puntos de restauración"), BOOL,
		N_("Guarda cómo estaban los archivos antes de cada edición para poder volver atrás."), G, defecto=N_("Desactivado")),
	Ajuste("general.sessionRetention.maxAge", N_("Antigüedad máxima de las sesiones"), TEXTO,
		N_("Por ejemplo «30d» (30 días)."), G, defecto="30d"),
	Ajuste("general.maxAttempts", N_("Reintentos"), ENTERO, "", G, defecto="10", minimo=1, maximo=10),

	Ajuste("context.fileName", N_("Archivos de contexto"), JSON, N_("Nombre (\"GEMINI.md\") o lista de nombres."), C,
		defecto="GEMINI.md"),
	Ajuste("context.includeDirectories", N_("Carpetas adicionales"), LISTA, "", C),
	Ajuste("context.fileFiltering.respectGitIgnore", N_("Respetar .gitignore"), BOOL, "", C, defecto=N_("Activado")),
	Ajuste("context.fileFiltering.respectGeminiIgnore", N_("Respetar .geminiignore"), BOOL, "", C, defecto=N_("Activado")),
	Ajuste("context.includeDirectoryTree", N_("Incluir el árbol de carpetas"), BOOL, "", C, defecto=N_("Activado")),

	Ajuste("tools.shell.enableInteractiveShell", N_("Terminal interactiva"), BOOL, "", H, defecto=N_("Activado")),
	Ajuste("tools.shell.showColor", N_("Colores en la salida"), BOOL, "", H, defecto=N_("Activado")),
	Ajuste("tools.shell.inactivityTimeout", N_("Espera sin actividad (segundos)"), ENTERO, "", H, defecto="300", minimo=1),
	Ajuste("tools.useRipgrep", N_("Buscar con ripgrep"), BOOL, "", H, defecto=N_("Activado")),
	Ajuste("mcp.allowed", N_("Servidores MCP permitidos"), LISTA, "", H),
	Ajuste("mcp.excluded", N_("Servidores MCP excluidos"), LISTA, "", H),
	Ajuste("hooksConfig.enabled", N_("Hooks"), BOOL, "", H, defecto=N_("Activado")),
	Ajuste("skills.enabled", N_("Skills"), BOOL, "", H, defecto=N_("Activado")),

	Ajuste("ui.theme", N_("Tema de colores"), OPCION, "", U, TEMAS, libre=True),
	Ajuste("ui.hideTips", N_("Ocultar los consejos"), BOOL, "", U),
	Ajuste("ui.hideBanner", N_("Ocultar el cartel de inicio"), BOOL, "", U),
	Ajuste("ui.hideFooter", N_("Ocultar el pie"), BOOL, "", U),
	Ajuste("ui.showLineNumbers", N_("Números de línea"), BOOL, "", U, defecto=N_("Activado")),
	Ajuste("ui.showCitations", N_("Mostrar las citas"), BOOL, "", U),
	Ajuste("ui.inlineThinkingMode", N_("Razonamiento en la conversación"), OPCION, "", U,
		(("off", N_("No mostrar")), ("full", N_("Completo"))), defecto=N_("No mostrar")),
	Ajuste("ui.errorVerbosity", N_("Detalle de los errores"), OPCION, "", U, (("low", N_("Poco")), ("full", N_("Todo"))), defecto=N_("Poco")),

	Ajuste("privacy.usageStatisticsEnabled", N_("Estadísticas de uso"), BOOL, "", PR, defecto=N_("Activado")),
	Ajuste("telemetry.enabled", N_("Telemetría"), BOOL, "", PR, defecto=N_("Desactivado")),
	Ajuste("telemetry.logPrompts", N_("Incluir tus mensajes en la telemetría"), BOOL, "", PR, defecto=N_("Activado"),
		riesgo=N_("Tus mensajes quedarán en los registros de telemetría.")),
)

AGENTE = AgenteConfigurable(
	id="gemini",
	nombre="Gemini CLI",
	formato="json",
	ambitos=AMBITOS,
	ajustes=AJUSTES,
	documentacion="https://github.com/google-gemini/gemini-cli/blob/main/docs/reference/configuration.md",
	nota=N_("Gemini CLI solo admite claves que conoce: una clave mal escrita invalida el archivo."),
	ocultas=("mcpServers", "hooks", "modelConfigs", "agents", "ui.customThemes"),
)
