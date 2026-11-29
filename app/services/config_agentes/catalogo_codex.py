"""Opciones de ``config.toml`` de Codex.

Fuente: https://learn.chatgpt.com/docs/config-file/config-reference (Codex
0.163, consultada el 18 de octubre de 2026). El archivo se edita con
``tomlkit``: comentarios, proyectos de confianza, servidores MCP y complementos
se conservan tal cual.
"""

from __future__ import annotations

from app.services.config_agentes.modelo import (
	BOOL,
	DICCIONARIO,
	ENTERO,
	LISTA,
	OPCION,
	TEXTO,
	AgenteConfigurable,
	Ajuste,
	Ambito,
)

USUARIO, PROYECTO = "usuario", "proyecto"
SOLO_USUARIO = (USUARIO,)


def _raiz():
	from app.services.memoria import raiz_codex

	return raiz_codex()


AMBITOS = (
	Ambito(USUARIO, N_("Tu usuario (todas las carpetas)"),
		N_("~/.codex/config.toml (o CODEX_HOME): vale para todos tus proyectos."), lambda _carpeta: _raiz() / "config.toml"),
	Ambito(PROYECTO, N_("Proyecto"),
		N_("<proyecto>/.codex/config.toml: solo se lee si el proyecto es de confianza. Algunas claves, como notify o "
		"model_provider, se ignoran aquí."),
		lambda carpeta: carpeta / ".codex" / "config.toml" if carpeta else None, necesita_carpeta=True),
)

ESFUERZOS = (("low", N_("Bajo")), ("medium", N_("Medio")), ("high", N_("Alto")), ("xhigh", N_("Muy alto")), ("max", N_("Máximo")))
M, P, H, I, AU, F, O = (
	N_("Modelo y razonamiento"), N_("Permisos y sandbox"), N_("Herramientas y entorno"), N_("Interfaz de la terminal"),
	N_("Autenticación"), N_("Funciones"), N_("Claves que ya no tienen efecto"),
)

AJUSTES = (
	# Modelo
	Ajuste("model", N_("Modelo"), TEXTO, N_("Modelo con el que trabaja Codex, por ejemplo el que eliges en /model. "
		"Vacío: el predeterminado de Codex."), M),
	Ajuste("model_reasoning_effort", N_("Esfuerzo de razonamiento"), OPCION,
		N_("Cuánto piensa el modelo. Según el modelo, algunos niveles no existen."), M, ESFUERZOS, libre=True),
	Ajuste("plan_mode_reasoning_effort", N_("Esfuerzo en el modo plan"), OPCION, "", M, ESFUERZOS, libre=True),
	Ajuste("model_reasoning_summary", N_("Resumen del razonamiento"), OPCION, N_("Si muestra un resumen de lo que piensa."), M,
		(("auto", N_("Automático")), ("concise", N_("Breve")), ("detailed", N_("Detallado")), ("none", N_("Ninguno")))),
	Ajuste("model_verbosity", N_("Extensión de las respuestas"), OPCION, "", M,
		(("low", N_("Breves")), ("medium", N_("Normales")), ("high", N_("Largas")))),
	Ajuste("review_model", N_("Modelo para las revisiones"), TEXTO, N_("Modelo que usa /review."), M),
	Ajuste("service_tier", N_("Nivel de servicio"), OPCION, N_("«fast» responde más rápido (gasta más cuota)."), M,
		(("fast", N_("Rápido")),), libre=True),
	Ajuste("model_context_window", N_("Ventana de contexto"), ENTERO, N_("Unidades de texto (tokens) de memoria del modelo."), M,
		minimo=1),
	Ajuste("model_auto_compact_token_limit", N_("Compactar a partir de"), ENTERO,
		N_("Unidades de texto a partir de las que la conversación se resume sola."), M, minimo=1),
	Ajuste("developer_instructions", N_("Instrucciones adicionales"), TEXTO,
		N_("Instrucciones que se añaden siempre (las de cada proyecto van mejor en AGENTS.md)."), M),
	Ajuste("model_provider", N_("Proveedor del modelo"), TEXTO, N_("Identificador del proveedor (por defecto «openai»)."), M,
		ambitos=SOLO_USUARIO),
	Ajuste("oss_provider", N_("Proveedor de modelos locales"), OPCION, N_("Para «codex --oss»."), M,
		(("ollama", "Ollama"), ("lmstudio", "LM Studio"))),

	# Permisos y sandbox
	Ajuste("approval_policy", N_("Cuándo pide permiso"), OPCION,
		N_("«on-request»: Codex decide cuándo preguntarte. «never»: nunca pregunta."), P,
		(("on-request", N_("Cuando lo necesita")), ("never", N_("Nunca"))), defecto=N_("Lo decide Codex"),
		riesgo=N_("Con «Nunca», Codex ejecuta órdenes sin preguntarte.")),
	Ajuste("sandbox_mode", N_("Sandbox"), OPCION, N_("Qué puede tocar Codex al ejecutar órdenes."), P,
		(("read-only", N_("Solo lectura")), ("workspace-write", N_("Escribir en el proyecto")),
			("danger-full-access", N_("Acceso total (sin sandbox)"))), defecto=N_("Lo decide Codex"),
		riesgo=N_("«Acceso total» quita la protección: Codex puede cambiar cualquier archivo de tu equipo.")),
	Ajuste("sandbox_workspace_write.network_access", N_("Red dentro del sandbox"), BOOL,
		N_("Permite conexiones a Internet en el modo «Escribir en el proyecto»."), P, defecto=N_("Desactivado"),
		riesgo=N_("Las órdenes podrán descargar o enviar datos.")),
	Ajuste("sandbox_workspace_write.writable_roots", N_("Carpetas adicionales con escritura"), LISTA,
		N_("Otras carpetas en las que Codex también puede escribir."), P, riesgo=N_("Codex podrá cambiar archivos de esas carpetas.")),
	Ajuste("windows.sandbox", N_("Sandbox de Windows"), OPCION,
		N_("Cómo aísla Codex las órdenes en Windows. «mxc» es el recomendado en Windows 11 24H2 o posterior."), P,
		(("mxc", N_("MXC (nativo, recomendado)")), ("elevated", N_("Elevado (usuario aparte)")),
			("unelevated", N_("Sin elevar (aísla menos)"))), defecto=N_("Elevado")),
	Ajuste("features.prefer_mxc", N_("Usar MXC si está disponible"), BOOL, N_("Si MXC no existe, usa otro modo."), P),
	Ajuste("allow_login_shell", N_("Usar un shell de inicio de sesión"), BOOL, "", P, defecto=N_("Activado")),
	Ajuste("approvals_reviewer", N_("Quién revisa las aprobaciones"), OPCION,
		N_("Con «Revisión automática», un subagente de Codex decide las peticiones por ti. En Ctrl+IA manda el modo de cada "
		"sesión: este ajuste solo hace que «Nueva sesión» te proponga ese modo, y vale en Codex fuera de Ctrl+IA."), P,
		(("user", N_("Tú")), ("auto_review", N_("Revisión automática"))), defecto=N_("Tú"),
		riesgo=N_("Con «Revisión automática», Codex permite o deniega sin preguntarte lo que antes te preguntaba.")),

	# Herramientas y entorno
	Ajuste("web_search", N_("Búsqueda web"), OPCION, "", H,
		(("disabled", N_("Desactivada")), ("cached", N_("Resultados guardados")), ("indexed", N_("Índice")), ("live", N_("En vivo"))),
		defecto=N_("Resultados guardados")),
	Ajuste("tools.view_image", N_("Ver imágenes"), BOOL, N_("Herramienta para que Codex mire imágenes."), H),
	Ajuste("shell_environment_policy.inherit", N_("Variables que heredan las órdenes"), OPCION, "", H,
		(("all", N_("Todas")), ("core", N_("Solo las básicas")), ("none", N_("Ninguna")))),
	Ajuste("shell_environment_policy.ignore_default_excludes", N_("Conservar variables con secretos"), BOOL,
		N_("Activado: las variables que contienen KEY, SECRET o TOKEN llegan también a las órdenes."), H, defecto=N_("Activado"),
		riesgo=N_("Las órdenes que ejecute Codex podrán leer tus claves y contraseñas de las variables de entorno.")),
	Ajuste("shell_environment_policy.set", N_("Variables que se fijan"), DICCIONARIO,
		N_("Variables de entorno que Codex pone siempre a las órdenes."), H),
	Ajuste("background_terminal_max_timeout", N_("Tiempo máximo de las órdenes en segundo plano (ms)"), ENTERO, "", H,
		defecto="300000", minimo=1000),
	Ajuste("project_doc_max_bytes", N_("Tamaño máximo de AGENTS.md"), ENTERO, N_("Bytes de AGENTS.md que se leen."), H,
		defecto="32768", minimo=1),
	Ajuste("project_root_markers", N_("Marcadores de la raíz del proyecto"), LISTA, N_("Por defecto «.git»."), H),
	Ajuste("notify", N_("Orden de notificación"), LISTA,
		N_("Programa y argumentos que se ejecutan al terminar cada turno."), H, ambitos=SOLO_USUARIO,
		riesgo=N_("Ejecuta un programa de tu equipo al final de cada turno.")),
	Ajuste("history.persistence", N_("Guardar el historial"), OPCION, "", H,
		(("save-all", N_("Guardar todo")), ("none", N_("No guardar")))),
	Ajuste("history.max_bytes", N_("Tamaño máximo del historial"), ENTERO, "", H, minimo=1),
	Ajuste("check_for_update_on_startup", N_("Buscar actualizaciones al arrancar"), BOOL, "", H),
	Ajuste("analytics.enabled", N_("Estadísticas de uso"), BOOL, "", H),
	Ajuste("feedback.enabled", N_("Enviar comentarios"), BOOL, "", H, defecto=N_("Activado")),

	# Interfaz
	Ajuste("tui.animations", N_("Animaciones"), BOOL, N_("Desactívalas si usas lector de pantalla."), I, defecto=N_("Activado")),
	Ajuste("tui.raw_output_mode", N_("Salida en bruto"), BOOL, N_("Texto sin formato en la terminal."), I, defecto=N_("Desactivado")),
	Ajuste("tui.alternate_screen", N_("Pantalla alternativa"), OPCION, "", I,
		(("auto", N_("Automático")), ("always", N_("Siempre")), ("never", N_("Nunca"))), defecto=N_("Automático")),
	Ajuste("tui.show_tooltips", N_("Mostrar consejos"), BOOL, "", I, defecto=N_("Activado")),
	Ajuste("tui.notification_method", N_("Método de notificación"), OPCION, "", I,
		(("auto", N_("Automático")), ("osc9", "OSC 9"), ("bel", N_("Campana"))), defecto=N_("Automático")),
	Ajuste("tui.notification_condition", N_("Cuándo notificar"), OPCION, "", I,
		(("unfocused", N_("Si la terminal no está delante")), ("always", N_("Siempre")))),
	Ajuste("tui.vim_mode_default", N_("Modo Vim"), BOOL, "", I),
	Ajuste("file_opener", N_("Abrir archivos con"), OPCION, N_("Editor de los enlaces a archivos."), I,
		(("vscode", "Visual Studio Code"), ("vscode-insiders", "VS Code Insiders"), ("cursor", "Cursor"),
			("windsurf", "Windsurf"), ("none", N_("Ninguno"))), defecto="Visual Studio Code"),
	Ajuste("hide_agent_reasoning", N_("Ocultar el razonamiento"), BOOL, "", I),
	Ajuste("show_raw_agent_reasoning", N_("Mostrar el razonamiento en bruto"), BOOL, "", I),

	# Autenticación
	Ajuste("forced_login_method", N_("Forzar el inicio de sesión"), OPCION, "", AU,
		(("chatgpt", N_("Cuenta de ChatGPT (suscripción)")), ("api", N_("Clave de API (de pago)"))),
		riesgo=N_("Con «Clave de API», Codex cobra por uso en lugar de usar tu suscripción.")),
	Ajuste("cli_auth_credentials_store", N_("Dónde se guarda la sesión"), OPCION, "", AU,
		(("auto", N_("Automático")), ("keyring", N_("Almacén de Windows")), ("file", N_("Archivo")), ("ephemeral", N_("Solo mientras está abierto")))),

	# Funciones
	Ajuste("features.memories", N_("Memorias"), BOOL, N_("Codex recuerda cosas entre conversaciones."), F, defecto=N_("Desactivado")),
	Ajuste("features.hooks", N_("Hooks"), BOOL, "", F, defecto=N_("Activado")),
	Ajuste("features.multi_agent", N_("Varios agentes"), BOOL, "", F, defecto=N_("Activado")),
	Ajuste("features.fast_mode", N_("Modo rápido"), BOOL, "", F, defecto=N_("Activado")),
	Ajuste("features.prevent_idle_sleep", N_("Impedir la suspensión mientras trabaja"), BOOL, "", F, defecto=N_("Desactivado")),
	Ajuste("suppress_unstable_features_warning", N_("No avisar de funciones experimentales"), BOOL, "", F),

	# Obsoletas: solo aparecen si están en el archivo, para poder quitarlas.
	Ajuste("profile", N_("Perfil activo (antiguo)"), TEXTO,
		N_("Ya no se lee desde Codex 0.134: los perfiles van en archivos «nombre.config.toml». Puedes quitarla."), O, obsoleta=True),
	Ajuste("preferred_auth_method", N_("Método de inicio de sesión (antiguo)"), TEXTO, N_("Ya no tiene efecto. Puedes quitarla."), O,
		obsoleta=True),
	Ajuste("disable_response_storage", N_("No guardar respuestas (antiguo)"), BOOL, N_("Ya no tiene efecto. Puedes quitarla."), O,
		obsoleta=True),
)

AGENTE = AgenteConfigurable(
	id="codex",
	nombre="Codex",
	formato="toml",
	ambitos=AMBITOS,
	ajustes=AJUSTES,
	documentacion="https://learn.chatgpt.com/docs/config-file/config-reference",
	nota=N_("Los proyectos de confianza, los servidores MCP, los complementos y los proveedores no se listan aquí: se "
		"conservan tal cual. Para cambiarlos, abre el archivo en tu editor."),
	ocultas=("projects", "plugins", "marketplaces", "mcp_servers", "model_providers", "hooks", "apps", "permissions",
		"profiles", "desktop", "agents", "otel", "notice", "skills", "memories", "computer_use", "browser_use"),
)
