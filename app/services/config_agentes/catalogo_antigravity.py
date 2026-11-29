"""Opciones de ``settings.json`` de Antigravity CLI (``agy``).

Fuente: https://antigravity.google/docs/settings?tab=cli y /docs/permissions
(consultadas el 18 de octubre de 2026). Solo se incluyen las claves
confirmadas en la documentación oficial. El archivo solo guarda lo que
difiere de los valores por defecto.
"""

from __future__ import annotations

from app.services.config_agentes.modelo import BOOL, JSON, LISTA, OPCION, TEXTO, AgenteConfigurable, Ajuste, Ambito


def _ruta():
	from app.services.agentes.antigravity import ruta_ajustes_cli

	return ruta_ajustes_cli()


AMBITOS = (
	Ambito("usuario", N_("Tu usuario"), N_("~/.gemini/antigravity-cli/settings.json: el de Antigravity CLI."), lambda _carpeta: _ruta()),
)

AC, P, I, PR = N_("Accesibilidad"), N_("Permisos y sandbox"), N_("Interfaz de la terminal"), N_("Privacidad")

AJUSTES = (
	Ajuste("runningLightSpeed", N_("Animación de progreso"), OPCION,
		N_("La luz que se mueve mientras trabaja. «Desactivada» evita que el lector la anuncie."), AC,
		(("off", N_("Desactivada")), ("slow", N_("Lenta")), ("medium", N_("Normal")), ("fast", N_("Rápida"))), defecto=N_("Normal")),
	Ajuste("verbosity", N_("Detalle de la salida"), OPCION, "", AC, (("high", N_("Mucho")), ("low", N_("Poco"))), defecto=N_("Mucho")),
	Ajuste("showTips", N_("Mostrar consejos"), BOOL, "", AC, defecto=N_("Activado")),

	Ajuste("toolPermission", N_("Ejecución de órdenes y herramientas"), OPCION,
		N_("Cuánta autonomía tiene con la terminal y las herramientas."), P,
		(("request-review", N_("Pedir revisión")), ("proceed-in-sandbox", N_("Hacerlo dentro del sandbox")),
			("always-proceed", N_("Hacerlo siempre")), ("strict", N_("Estricto"))), defecto=N_("Pedir revisión"),
		riesgo=N_("Con «Hacerlo siempre», ejecuta órdenes sin preguntarte.")),
	Ajuste("artifactReviewPolicy", N_("Revisión de los planes y documentos"), OPCION, "", P,
		(("asks-for-review", N_("Pedir revisión")), ("agent-decides", N_("Decide el agente")), ("always-proceed", N_("Seguir siempre"))),
		defecto=N_("Pedir revisión"), riesgo=N_("Con «Seguir siempre», no te pide revisar sus planes.")),
	Ajuste("agentMode", N_("Modo del agente"), OPCION, "", P,
		(("default", N_("Normal")), ("accept-edits", N_("Aceptar las ediciones solo")), ("plan", N_("Solo planificar"))),
		defecto=N_("Normal"), riesgo=N_("Con «Aceptar las ediciones solo», cambia archivos sin preguntarte.")),
	Ajuste("enableTerminalSandbox", N_("Sandbox de la terminal"), BOOL,
		N_("Las órdenes se ejecutan aisladas (AppContainer en Windows)."), P, defecto=N_("Desactivado")),
	Ajuste("allowNonWorkspaceAccess", N_("Acceso fuera del proyecto"), BOOL, "", P, defecto=N_("Desactivado"),
		riesgo=N_("Podrá leer y cambiar archivos fuera de la carpeta de trabajo.")),
	Ajuste("permissions.allow", N_("Permitido sin preguntar"), LISTA,
		N_("Reglas «acción(objetivo)»: command(git), command(regex:npm run (build|test)), read_file(src/), write_file(src/), "
		"read_url(google.com), mcp(servidor/*). Son las mismas que Ctrl+IA añade con «Permitir y reintentar»."), P,
		riesgo=N_("Lo que pongas aquí se hace sin preguntarte.")),
	Ajuste("permissions.ask", N_("Preguntar siempre"), LISTA, N_("Por ejemplo command(*) pregunta por todas las órdenes."), P),
	Ajuste("permissions.deny", N_("Prohibido"), LISTA, N_("Por ejemplo command(rm -rf), command(sudo), write_file(.git/)."), P),

	Ajuste("colorScheme", N_("Colores"), OPCION, "", I,
		(("terminal", N_("Los de la terminal")), ("light", N_("Claro")), ("dark", N_("Oscuro")), ("solarized light", N_("Solarized claro")),
			("solarized dark", N_("Solarized oscuro")), ("colorblind-friendly light", N_("Claro para daltonismo")),
			("colorblind-friendly dark", N_("Oscuro para daltonismo")), ("tokyo night", "Tokyo Night")), defecto=N_("Los de la terminal")),
	Ajuste("altScreenMode", N_("Pantalla alternativa"), OPCION, "", I,
		(("default", N_("Automática")), ("always", N_("Siempre")), ("never", N_("Nunca"))), defecto=N_("Automática")),
	Ajuste("editor", N_("Editor"), TEXTO, N_("«auto» usa el de la variable EDITOR; también «vim», «emacs»..."), I, defecto="auto"),
	Ajuste("editorMode", N_("Modo del editor"), OPCION, "", I, (("default", N_("Normal")), ("vim", "Vim")), defecto=N_("Normal")),
	Ajuste("notifications", N_("Notificaciones"), BOOL, "", I, defecto=N_("Desactivado")),
	Ajuste("statusLine", N_("Línea de estado personalizada"), JSON, "{\"type\": \"command\", \"command\": \"...\"}", I,
		riesgo=N_("Ejecuta una orden de tu equipo.")),

	Ajuste("enableTelemetry", N_("Telemetría"), BOOL, "", PR, defecto=N_("Activado")),
	Ajuste("showFeedbackSurvey", N_("Encuestas de opinión"), BOOL, "", PR, defecto=N_("Activado")),
)

AGENTE = AgenteConfigurable(
	id="antigravity",
	nombre="Antigravity CLI",
	formato="json",
	ambitos=AMBITOS,
	ajustes=AJUSTES,
	documentacion="https://antigravity.google/docs/settings?tab=cli",
	nota=N_("Antigravity IDE y la app de escritorio se configuran en su propia ventana: no tienen archivo documentado."),
)
