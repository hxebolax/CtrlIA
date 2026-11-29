"""Opciones de ``settings.json`` de Claude Code.

Fuente: https://code.claude.com/docs/en/settings-reference (consultada el
18 de octubre de 2026), más permissions, env-vars y hooks. Se omiten las claves
que solo admite la configuración gestionada por una organización.

Ámbitos (de menos a más prioridad): usuario, proyecto compartido y proyecto
local. Las listas de permisos de los distintos archivos se suman.
"""

from __future__ import annotations

from pathlib import Path

from app.services.config_agentes.modelo import (
	BOOL,
	DICCIONARIO,
	ENTERO,
	JSON,
	LISTA,
	OPCION,
	TEXTO,
	AgenteConfigurable,
	Ajuste,
	Ambito,
)

USUARIO, PROYECTO, LOCAL = "usuario", "proyecto", "local"
SOLO_USUARIO = (USUARIO, LOCAL)


def _raiz() -> Path:
	from app.services.historial.claude import raiz_claude

	return raiz_claude()


AMBITOS = (
	Ambito(USUARIO, N_("Tu usuario (todas las carpetas)"),
		N_("~/.claude/settings.json: vale para todos tus proyectos."), lambda _carpeta: _raiz() / "settings.json"),
	Ambito(PROYECTO, N_("Proyecto, compartido"),
		N_("<proyecto>/.claude/settings.json: se comparte con quien use el repositorio."),
		lambda carpeta: carpeta / ".claude" / "settings.json" if carpeta else None, necesita_carpeta=True),
	Ambito(LOCAL, N_("Proyecto, solo tú"),
		N_("<proyecto>/.claude/settings.local.json: solo para ti en ese proyecto; manda sobre el compartido."),
		lambda carpeta: carpeta / ".claude" / "settings.local.json" if carpeta else None, necesita_carpeta=True),
)

MODOS = (
	("default", N_("Preguntar (lo normal)")),
	("acceptEdits", N_("Aceptar las ediciones de archivos sin preguntar")),
	("plan", N_("Solo planificar (no cambia nada)")),
	("auto", N_("Automático (un clasificador decide)")),
	("dontAsk", N_("No preguntar: deniega lo que habría preguntado")),
	("bypassPermissions", N_("Saltarse los permisos (todo sin preguntar)")),
)
MODELOS = (
	("default", N_("Predeterminado de tu cuenta")), ("opus", "Opus"), ("sonnet", "Sonnet"), ("haiku", "Haiku"),
	("fable", "Fable"), ("opusplan", N_("Opus para planificar y Sonnet para ejecutar")),
)
ESFUERZOS = (("low", N_("Bajo")), ("medium", N_("Medio")), ("high", N_("Alto")), ("xhigh", N_("Muy alto")))
MAX_ESFUERZOS = (*ESFUERZOS, ("max", N_("Máximo")))

M, P, I, MC, G, H, R, A, PL, PR, AC = (
	N_("Modelo y respuestas"), N_("Permisos"), N_("Interfaz de la terminal"), N_("Memoria y contexto"), N_("Git y atribución"),
	N_("Hooks y automatización"), N_("Remoto y notificaciones"), N_("Actualizaciones"), N_("Plugins y skills"), N_("Privacidad"),
	N_("Accesibilidad"),
)

AJUSTES = (
	# Accesibilidad primero: lo que más importa con un lector de pantalla.
	Ajuste("axScreenReader", N_("Modo lector de pantalla en la terminal"), BOOL,
		N_("Claude Code escribe texto plano, sin bordes, recuadros ni animaciones, pensado para NVDA y JAWS. "
		"Afecta a Claude Code cuando lo usas en la terminal; en Ctrl+IA no cambia nada."), AC, defecto=N_("Desactivado")),
	Ajuste("prefersReducedMotion", N_("Reducir las animaciones"), BOOL,
		N_("Menos animaciones en la terminal (útil también con lector de pantalla)."), AC, defecto=N_("Desactivado")),
	Ajuste("spinnerTipsEnabled", N_("Consejos mientras trabaja"), BOOL,
		N_("Muestra consejos junto al indicador de «pensando» en la terminal."), AC, defecto=N_("Activado")),
	Ajuste("language", N_("Idioma de las respuestas"), TEXTO,
		N_("Idioma en el que Claude responde, por ejemplo «spanish». Vacío: el de tu mensaje."), AC),

	# Modelo
	Ajuste("model", N_("Modelo"), OPCION, N_("Modelo con el que empieza cada sesión. Se lee al arrancar Claude Code. "
		"Puedes escribir también un identificador completo."), M, MODELOS, defecto=N_("El de tu cuenta"), libre=True),
	Ajuste("effortLevel", N_("Esfuerzo predeterminado"), OPCION,
		N_("Cuánto piensa el modelo antes de responder."), M, ESFUERZOS, defecto=N_("El del modelo")),
	Ajuste("maxEffortLevel", N_("Esfuerzo máximo permitido"), OPCION, N_("Tope del esfuerzo que se puede pedir."), M, MAX_ESFUERZOS),
	Ajuste("alwaysThinkingEnabled", N_("Razonamiento extendido"), BOOL,
		N_("Desactivado: Claude no hace el razonamiento extendido antes de responder (más rápido, menos cuidadoso)."),
		M, defecto=N_("Activado")),
	Ajuste("showThinkingSummaries", N_("Resúmenes del razonamiento"), BOOL, N_("Muestra un resumen de lo que Claude piensa."), M,
		defecto=N_("Desactivado")),
	Ajuste("outputStyle", N_("Estilo de salida"), OPCION, N_("Cómo explica Claude lo que hace: el normal, «Explanatory» "
		"(explica más) o «Learning» (te deja partes para que aprendas). También el nombre de un estilo propio."),
		M, (("default", N_("Normal")), ("Explanatory", N_("Explicativo")), ("Learning", N_("Aprendizaje"))), libre=True),
	Ajuste("fallbackModel", N_("Modelos de reserva"), LISTA,
		N_("Modelos que se usan si el principal está saturado, en orden."), M),
	Ajuste("availableModels", N_("Modelos que se pueden elegir"), LISTA, N_("Limita los modelos del selector /model."), M),
	Ajuste("fastMode", N_("Modo rápido"), BOOL, N_("Respuestas más rápidas del mismo modelo (puede gastar más cuota)."), M,
		defecto=N_("Desactivado")),
	Ajuste("advisorModel", N_("Modelo asesor"), TEXTO, N_("Modelo que revisa el trabajo del principal (fable, opus, sonnet o "
		"un identificador). Vacío: sin asesor."), M),

	# Permisos
	Ajuste("permissions.defaultMode", N_("Modo de permisos inicial"), OPCION,
		N_("Qué puede hacer Claude sin preguntarte al empezar cada sesión."), P, MODOS, defecto=N_("Preguntar"),
		riesgo=N_("«Saltarse los permisos» y «Automático» dejan a Claude ejecutar órdenes y cambiar archivos sin "
			"preguntarte. Desde un proyecto no tienen efecto: solo desde tu usuario.")),
	Ajuste("permissions.allow", N_("Permitido sin preguntar"), LISTA,
		N_("Reglas de lo que Claude hace sin preguntarte, una por línea. Ejemplos: «Bash(npm run test *)», «Read(./docs/**)», "
		"«WebFetch(domain:github.com)», «mcp__servidor». «Bash» a secas permite cualquier orden."), P,
		riesgo=N_("Lo que pongas aquí se ejecuta sin preguntarte.")),
	Ajuste("permissions.ask", N_("Preguntar siempre"), LISTA,
		N_("Reglas de lo que Claude debe preguntar siempre, aunque otra regla lo permita."), P),
	Ajuste("permissions.deny", N_("Prohibido"), LISTA,
		N_("Reglas de lo que Claude no puede hacer nunca, ni en el modo «saltarse los permisos». Ejemplos: «Read(./.env)», "
		"«Bash(git push *)», «WebFetch»."), P),
	Ajuste("permissions.additionalDirectories", N_("Carpetas adicionales"), LISTA,
		N_("Carpetas fuera del proyecto en las que Claude también puede trabajar."), P,
		riesgo=N_("Claude podrá leer y cambiar archivos de esas carpetas.")),
	Ajuste("permissions.blockReadsOutsideWorkingDirectories", N_("No leer fuera de las carpetas de trabajo"), BOOL,
		N_("Impide que Claude lea archivos fuera del proyecto y de las carpetas adicionales."), P),
	Ajuste("permissions.disableBypassPermissionsMode", N_("Prohibir el modo «saltarse los permisos»"), OPCION,
		N_("Impide usar ese modo aunque se pida."), P, (("disable", N_("Prohibido")),)),
	Ajuste("skipDangerousModePermissionPrompt", N_("No confirmar al saltarse los permisos"), BOOL,
		N_("Omite el aviso que pide confirmación antes de entrar en el modo «saltarse los permisos»."), P, ambitos=SOLO_USUARIO,
		riesgo=N_("Sin ese aviso es fácil dejar a Claude sin ningún control.")),
	Ajuste("useAutoModeDuringPlan", N_("Modo automático durante el plan"), BOOL,
		N_("Usa el clasificador del modo automático mientras planifica."), P, defecto=N_("Activado"), ambitos=SOLO_USUARIO),

	# Memoria y contexto
	Ajuste("autoCompactEnabled", N_("Compactar la conversación automáticamente"), BOOL,
		N_("Cuando la conversación llena la memoria del modelo, Claude la resume para seguir."), MC, defecto=N_("Activado")),
	Ajuste("autoCompactWindow", N_("Tamaño de la ventana de compactación"), ENTERO,
		N_("Unidades de texto (tokens) a partir de las que se compacta."), MC, minimo=100000, maximo=1000000),
	Ajuste("idleCompaction", N_("Compactar en reposo"), BOOL, N_("Compacta mientras la sesión está inactiva."), MC, defecto=N_("Activado")),
	Ajuste("autoMemoryEnabled", N_("Memoria automática"), BOOL,
		N_("Claude apunta solo lo que aprende de ti y del proyecto para recordarlo en otras sesiones."), MC, defecto=N_("Activado")),
	Ajuste("autoMemoryDirectory", N_("Carpeta de la memoria automática"), TEXTO, N_("Dónde se guarda esa memoria."), MC,
		defecto="~/.claude/projects/<proyecto>/memory"),
	Ajuste("claudeMdExcludes", N_("Archivos CLAUDE.md que se omiten"), LISTA,
		N_("Patrones de archivos CLAUDE.md que Claude no debe leer."), MC),
	Ajuste("fileCheckpointingEnabled", N_("Instantáneas de archivos"), BOOL,
		N_("Guarda cómo estaban los archivos para poder volver atrás con /rewind."), MC, defecto=N_("Activado")),
	Ajuste("plansDirectory", N_("Carpeta de los planes"), TEXTO, N_("Dónde se guardan los planes."), MC, defecto="~/.claude/plans"),
	Ajuste("bashOutputMaxChars", N_("Salida máxima de las órdenes"), ENTERO,
		N_("Caracteres de la salida de cada orden que recibe Claude."), MC, defecto="30000", minimo=4000, maximo=128000),
	Ajuste("respectGitignore", N_("Respetar .gitignore"), BOOL,
		N_("Los archivos ignorados por git no aparecen al buscar."), MC, defecto=N_("Activado")),
	Ajuste("env", N_("Variables de entorno"), DICCIONARIO,
		N_("Variables para Claude y las órdenes que ejecuta. Útiles: MAX_THINKING_TOKENS, BASH_DEFAULT_TIMEOUT_MS, "
		"BASH_MAX_OUTPUT_LENGTH, MCP_TIMEOUT, DISABLE_TELEMETRY, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC, "
		"DISABLE_AUTOUPDATER, CLAUDE_AX_SCREEN_READER, HTTPS_PROXY. Se guardan en texto plano."), MC,
		riesgo=N_("Se guardan sin cifrar. No pongas aquí ANTHROPIC_API_KEY: se cobraría por uso en lugar de tu suscripción.")),

	# Interfaz de la terminal
	Ajuste("theme", N_("Tema de colores"), OPCION, N_("Colores de Claude Code en la terminal."), I,
		(("auto", N_("Automático")), ("dark", N_("Oscuro")), ("light", N_("Claro")), ("dark-daltonized", N_("Oscuro para daltonismo")),
			("light-daltonized", N_("Claro para daltonismo")), ("dark-ansi", N_("Oscuro con colores de la terminal")),
			("light-ansi", N_("Claro con colores de la terminal"))), defecto=N_("Oscuro")),
	Ajuste("editorMode", N_("Modo del editor"), OPCION, N_("Cómo se edita el cuadro de entrada."), I,
		(("normal", N_("Normal")), ("vim", "Vim")), defecto=N_("Normal")),
	Ajuste("verbose", N_("Mostrar todos los detalles"), BOOL, N_("Muestra la salida completa de las herramientas."), I),
	Ajuste("tui", N_("Interfaz a pantalla completa"), OPCION, N_("Cómo se dibuja la terminal."), I,
		(("default", N_("Normal")), ("fullscreen", N_("Pantalla completa")))),
	Ajuste("showTurnDuration", N_("Decir cuánto ha tardado"), BOOL, N_("Muestra la duración de cada turno."), I, defecto=N_("Activado")),
	Ajuste("terminalProgressBarEnabled", N_("Barra de progreso de la terminal"), BOOL, "", I, defecto=N_("Activado")),
	Ajuste("syntaxHighlightingDisabled", N_("Desactivar el resaltado de código"), BOOL, "", I),
	Ajuste("promptSuggestionEnabled", N_("Sugerencias de mensajes"), BOOL, "", I, defecto=N_("Activado")),
	Ajuste("timeFormat", N_("Formato de la hora"), OPCION, "", I,
		(("auto", N_("Automático")), ("12-hour", N_("12 horas")), ("24-hour", N_("24 horas")), ("24-hour-utc", N_("24 horas, UTC"))), libre=True),
	Ajuste("defaultShell", N_("Intérprete de órdenes"), OPCION, N_("Qué intérprete usa Claude para las órdenes."), I,
		(("bash", "Bash (Git Bash)"), ("powershell", "PowerShell"))),
	Ajuste("statusLine", N_("Línea de estado personalizada"), JSON,
		N_("Objeto JSON {\"type\": \"command\", \"command\": \"...\"}: una orden cuya salida se muestra en la línea de estado."), I,
		riesgo=N_("Ejecuta una orden de tu equipo cada pocos segundos.")),

	# Git
	Ajuste("attribution", N_("Atribución en commits y PR"), JSON,
		N_("Objeto JSON {\"commit\": \"texto\", \"pr\": \"texto\", \"sessionUrl\": true} o false para no añadir ninguna firma."), G),
	Ajuste("includeCoAuthoredBy", N_("Añadir «Co-Authored-By» (antigua)"), BOOL,
		N_("Sustituida por «Atribución en commits y PR»."), G, obsoleta=True),
	Ajuste("includeGitInstructions", N_("Instrucciones de git"), BOOL, N_("Incluye las instrucciones de cómo usar git."), G,
		defecto=N_("Activado")),

	# Hooks
	Ajuste("hooks", N_("Hooks"), JSON,
		N_("Órdenes que se ejecutan en momentos concretos (antes de usar una herramienta, al terminar...). Objeto JSON "
		"{\"PreToolUse\": [{\"matcher\": \"Bash\", \"hooks\": [{\"type\": \"command\", \"command\": \"...\"}]}]}."), H,
		riesgo=N_("Los hooks ejecutan órdenes en tu equipo automáticamente.")),
	Ajuste("disableAllHooks", N_("Desactivar todos los hooks"), BOOL, "", H),
	Ajuste("disableWorkflows", N_("Desactivar los flujos de trabajo"), BOOL, "", H),
	Ajuste("workflowSizeGuideline", N_("Tamaño de los flujos de trabajo"), OPCION, "", H,
		(("small", N_("Pequeño")), ("medium", N_("Medio")), ("large", N_("Grande")), ("unrestricted", N_("Sin límite"))), defecto=N_("Medio")),

	# Plugins y skills
	Ajuste("enabledPlugins", N_("Plugins activados"), JSON, N_("Objeto JSON {\"plugin@marketplace\": true}."), PL),
	Ajuste("extraKnownMarketplaces", N_("Marketplaces adicionales"), JSON, N_("Fuentes de plugins de terceros."), PL,
		riesgo=N_("Permite instalar código de terceros.")),
	Ajuste("disableBundledSkills", N_("Desactivar las skills incluidas"), BOOL, "", PL),
	Ajuste("enableAllProjectMcpServers", N_("Aprobar todos los servidores MCP del proyecto"), BOOL,
		N_("Acepta sin preguntar todos los servidores de .mcp.json."), PL,
		riesgo=N_("Un repositorio podría arrancar programas en tu equipo sin preguntarte.")),
	Ajuste("enabledMcpjsonServers", N_("Servidores MCP del proyecto aprobados"), LISTA, "", PL),
	Ajuste("disabledMcpjsonServers", N_("Servidores MCP del proyecto rechazados"), LISTA, "", PL),

	# Remoto y notificaciones
	Ajuste("preferredNotifChannel", N_("Canal de notificaciones"), OPCION, "", R,
		(("auto", N_("Automático")), ("terminal_bell", N_("Campana de la terminal")), ("notifications_disabled", N_("Desactivadas"))),
		defecto=N_("Automático"), libre=True),
	Ajuste("agentPushNotifEnabled", N_("Avisos al móvil cuando termina"), BOOL, "", R, defecto=N_("Desactivado")),
	Ajuste("inputNeededNotifEnabled", N_("Avisos al móvil cuando te necesita"), BOOL, "", R, defecto=N_("Desactivado")),
	Ajuste("remoteControlAtStartup", N_("Control remoto al arrancar"), BOOL, "", R),
	Ajuste("disableRemoteControl", N_("Desactivar el control remoto"), BOOL, "", R),

	# Actualizaciones y privacidad
	Ajuste("autoUpdatesChannel", N_("Canal de actualizaciones"), OPCION, "", A,
		(("latest", N_("Lo último")), ("stable", N_("Estable"))), defecto=N_("Lo último")),
	Ajuste("cleanupPeriodDays", N_("Días que se guardan las conversaciones"), ENTERO,
		N_("Las transcripciones más antiguas se borran solas."), PR, defecto="30", minimo=1,
		riesgo=N_("Al bajarlo, Claude borrará en silencio las conversaciones más antiguas.")),
	Ajuste("forceLoginMethod", N_("Forzar el método de inicio de sesión"), OPCION, "", PR,
		(("claudeai", N_("Cuenta de Claude (suscripción)")), ("console", N_("Consola (de pago por uso)")))),
	Ajuste("apiKeyHelper", N_("Programa que da la clave de API"), TEXTO,
		N_("Orden que devuelve una clave de API."), PR,
		riesgo=N_("Ejecuta una orden y hace que Claude use una clave de API, que se cobra por uso en lugar de tu suscripción.")),
)

AGENTE = AgenteConfigurable(
	id="claude",
	nombre="Claude Code",
	formato="json",
	ambitos=AMBITOS,
	ajustes=AJUSTES,
	documentacion="https://code.claude.com/docs/en/settings-reference",
	nota=N_("Los cambios valen para Claude Code en la terminal, en Ctrl+IA y en las demás apps que lo usan. "
		"El modelo y el esfuerzo se leen al empezar cada sesión."),
)
