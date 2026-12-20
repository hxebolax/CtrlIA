"""Ventana principal de Ctrl+IA.

Tres zonas, de arriba abajo, sin botones a la vista (cada control visible es
una parada más del tabulador):

1. **Sesiones** (Alt+1): todas las conversaciones con agentes, propias y ajenas.
2. **Mensajes** (Alt+2): lo dicho en la sesión abierta, un mensaje por fila.
3. **Respuesta** (Alt+3): lo que escribes al agente (Control+Intro envía).

F6 y Mayúsculas+F6 recorren las zonas; Escape vuelve a la lista de sesiones.
Todas las acciones están en la barra de menús, en los menús contextuales
(tecla Aplicaciones) y en atajos de teclado.

La lógica vive repartida en mixins para que ningún archivo sea enorme:
``vp_sesiones`` (lista de sesiones y su organización), ``vp_mensajes``
(lista de mensajes y herramientas de lectura) y ``vp_conversacion`` (enviar,
detener, permisos, eventos de los agentes y anuncios).
"""

from __future__ import annotations

import logging
import os
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

import wx

from app.core import tareas
from app.core.configuracion import Configuracion
from app.core.instancia_unica import ORDEN_ABRIR, ORDEN_MOSTRAR, InstanciaUnica, traer_al_frente
from app.core.teclas import Accion, MapaTeclas, comandos_de_menus, etiqueta_con_tecla, nombre_de_etiqueta, tecla_de_etiqueta
from app.core.version import APP_VERSION, NOMBRE_APLICACION
from app.services.almacen import Almacen
from app.services.gestor import GestorSesiones
from app.ui import avisos
from app.ui.accesibilidad import voz
from app.ui.accesibilidad.ayuda import describir_control_enfocado, habilitar_ayuda_contextual
from app.ui.accesibilidad.dialogos import mostrar_error, mostrar_mensaje
from app.ui.bandeja import IconoBandeja
from app.ui.comun import _
from app.ui.vp_avanzado import MixinAvanzado
from app.ui.vp_conversacion import MixinConversacion
from app.ui.vp_copias import INTERVALO_COPIAS_MS, MixinCopias
from app.ui.vp_disposicion import MixinDisposicion
from app.ui.vp_mensajes import MixinMensajes
from app.ui.vp_pr import MixinPR
from app.ui.vp_sesiones import MixinSesiones

log = logging.getLogger(__name__)

TAMANO_MINIMO = (640, 480)
#: Cada cuánto se relee la lista de sesiones (milisegundos).
INTERVALO_LISTA_MS = 5000
#: Cada cuánto se sigue en vivo una sesión externa abierta.
INTERVALO_SEGUIMIENTO_MS = 2000
#: Cada cuánto se mira si otra instancia ha dejado órdenes.
INTERVALO_BUZON_MS = 700

# Tabla de menús: (identificador, etiqueta con atajo, ayuda, método).
# «-» es un separador; ("submenu", etiqueta, método que crea el submenú).
MENUS: list[tuple[str, list[tuple]]] = [
	(N_("&Archivo"), [
		("nueva", N_("&Nueva sesión...\tCtrl+N"), N_("Empieza una conversación nueva con un agente en una carpeta."), "accion_nueva_sesion"),
		("nueva_app_claude", N_("Nueva sesión en la app de C&laude...\tCtrl+Alt+D"), N_("Prepara una sesión de la app de escritorio de Claude: la carpeta, seguir la conversación que ya tiene o empezar otra (con el modelo, el esfuerzo y los permisos que elijas), el primer mensaje, la ventana principal o una nueva y el escritorio virtual en el que la quieres."), "accion_nueva_sesion_app_claude"),
		("continuar", N_("&Continuar aquí...\tCtrl+Shift+N"), N_("Crea una copia de la sesión elegida en Ctrl+IA para seguir conversando."), "accion_continuar_aqui"),
		("nueva_desde_mensaje", N_("Nueva sesión a partir del mensa&je...\tCtrl+Alt+N"), N_("Empieza otra sesión con el mensaje elegido (o lo que hayas seleccionado de él) como punto de partida, para explorar esa idea aparte."), "accion_nueva_desde_mensaje"),
		("bifurcar", N_("Bifurcar desde el mensaje..."), N_("Empieza una sesión nueva que recuerda la conversación solo hasta el mensaje elegido, incluido. La original no cambia (Claude Code y Codex)."), "accion_bifurcar_desde_mensaje"),
		("reintentar", N_("Reintentar desde tu mensaje..."), N_("Empieza una sesión nueva que recuerda la conversación hasta justo antes de tu mensaje elegido, y te lo deja en el cuadro de respuesta para cambiarlo y enviarlo. La original no cambia (Claude Code y Codex)."), "accion_reintentar_desde_mensaje"),
		("clonar", N_("Clonar un repositorio de &GitHub..."), N_("Descarga un repositorio de GitHub y empieza una sesión en él."), "accion_clonar_github"),
		("-",),
		("exportar", N_("&Exportar la sesión...\tCtrl+E"), N_("Guarda la conversación en Markdown, HTML o texto."), "accion_exportar"),
		("exportar_varias", N_("Exportar &varias sesiones..."), N_("Guarda las sesiones que elijas, un grupo o todas: en un archivo para leerlas en otro equipo o cada una en su propio archivo (Markdown, HTML o texto) dentro de una carpeta."), "accion_exportar_varias"),
		("importar", N_("I&mportar sesiones..."), N_("Trae las sesiones de un archivo exportado en otro equipo, o conversaciones de BasiliskLLM (.bskc) o de VoLlama (.json), para leerlas, buscar en ellas y seguirlas."), "accion_importar"),
		("borrar_importadas", N_("Borrar las sesiones im&portadas..."), N_("Quita de Ctrl+IA todas las copias importadas de otros equipos."), "accion_borrar_importadas"),
		("carpeta", N_("Abrir la carpeta en el E&xplorador\tCtrl+Shift+E"), N_("Abre en el Explorador de Windows la carpeta de trabajo de la sesión."), "accion_abrir_explorador"),
		("abrir_app", N_("Abrir en la app del &agente\tCtrl+O"), N_("Abre la sesión en la app de escritorio de Claude o de Codex, o la carpeta en Antigravity. Las sesiones de Ctrl+IA también: la app de Claude las importa la primera vez."), "accion_abrir_en_agente"),
		("abrir_app_claude", N_("Abrir en la app de Claude con opciones...\tCtrl+Alt+Shift+O"), N_("Abre la sesión de Claude elegida en la app de Claude con el diálogo de «Nueva sesión en la app de Claude»: su carpeta y su conversación ya puestas, y eliges la ventana y el escritorio virtual (o, si prefieres, otra conversación de la carpeta o una nueva)."), "accion_abrir_en_app_claude_con_opciones"),
		("abrir_ide", N_("Abrir la carpeta en Antigravity &IDE\tCtrl+Shift+G"), N_("Abre la carpeta de la sesión en el editor Antigravity IDE de Google."), "accion_abrir_en_antigravity"),
		("editor", N_("Abrir la carpeta en el editor de có&digo"), N_("Abre la carpeta en el editor configurado en Preferencias."), "accion_abrir_en_editor"),
		("-",),
		("salir", N_("&Salir"), N_("Cierra Ctrl+IA. Si hay agentes trabajando, se te pedirá confirmación."), "salir"),
	]),
	(N_("&Sesión"), [
		("enviar", N_("&Enviar\tCtrl+Enter"), N_("Envía lo que has escrito. Si el agente está trabajando, queda en cola."), "accion_enviar"),
		("enviar_ahora", N_("Enviar &ahora\tCtrl+Shift+Enter"), N_("Interrumpe al agente y le pasa tu mensaje en este mismo momento."), "accion_enviar_ahora"),
		("anadir_turno", N_("Añadir al tur&no en marcha\tCtrl+Alt+Enter"), N_("Mete tu mensaje en lo que está haciendo el agente sin detenerlo (Codex y Claude Code). Si no le llega, vuelve al cuadro de respuesta; si no confirma que lo tiene, se queda en la lista marcado «Sin confirmar» y nunca se reenvía solo."), "accion_anadir_al_turno"),
		("detener", N_("&Detener\tCtrl+."), N_("Detiene lo que esté haciendo el agente. Los mensajes en cola vuelven al cuadro de respuesta."), "accion_detener"),
		("responder", N_("&Responder al agente...\tCtrl+Shift+A"), N_("Abre la petición de permiso o la pregunta pendiente del agente."), "accion_responder"),
		("al_fondo", N_("Pasar a segundo plano lo que está en marcha\tCtrl+Alt+Shift+A"), N_("Las órdenes y los subagentes que hacen esperar al agente siguen en segundo plano y el turno continúa sin ellos, como Ctrl+B en la terminal de Claude Code. Útil ante unas pruebas que no acaban: no se pierde lo hecho."), "accion_mandar_al_fondo"),
		("actividad", N_("Actividad en segundo plano...\tCtrl+Alt+A"), N_("Los subagentes y las órdenes que trabajan junto a la conversación, en vivo: qué hace cada uno, sus pasos y su resultado. Desde ahí puedes detener uno."), "accion_actividad"),
		("preguntar_aparte", N_("Preguntar aparte...\tCtrl+Alt+S"), N_("Una pregunta rápida sobre la sesión que no se añade a ella, incluso mientras el agente trabaja (Claude Code y Codex)."), "accion_preguntar_aparte"),
		("compactar", N_("Compactar la conversación\tCtrl+Alt+K"), N_("Pide al agente que resuma la conversación para liberar contexto (Claude Code y Codex)."), "accion_compactar"),
		("-",),
		("comando", N_("Insertar un &comando o habilidad...\tCtrl+/"), N_("Elige un comando de barra del agente (como /compact) para insertarlo."), "accion_comando"),
		("adjuntar", N_("Ad&juntar archivos...\tCtrl+Shift+F"), N_("Adjunta archivos o imágenes al próximo mensaje."), "accion_adjuntar"),
		("pegar_adjunto", N_("Adjuntar lo copiado (imagen o archi&vos)\tCtrl+Alt+V"), N_("Adjunta al próximo mensaje la imagen o los archivos que hayas copiado, aunque lo copiado traiga también texto."), "accion_pegar_adjunto"),
		("plantillas", N_("&Plantillas de mensajes...\tCtrl+Shift+P"), N_("Mensajes guardados para reutilizar."), "accion_plantillas"),
		("reenviar", N_("Enviar la respuesta a otra sesión...\tCtrl+Alt+R"), N_("Pasa la respuesta elegida, o la última del agente, a otra sesión de Ctrl+IA de cualquier agente o a una nueva, para que la revise o la conteste. Puedes cambiarla antes de enviarla y arrancar con ella una conversación automática."), "accion_reenviar"),
		("conversacion_sesiones", N_("Conversación automática entre sesiones...\tCtrl+Alt+Shift+R"), N_("Dos sesiones de Ctrl+IA, de cualquier agente, se hablan solas unos turnos: la abierta recibe la tarea y cada respuesta pasa a la otra. Los permisos y las preguntas te siguen llegando a ti."), "accion_conversacion_sesiones"),
		("revisar_relevo", N_("Revisar el relevo de la conversación...\tCtrl+Alt+Shift+E"), N_("Con «Aprobar cada relevo a mano»: enseña la respuesta que espera para pasar a la otra sesión, para seguir, cambiarla o parar."), "accion_revisar_relevo"),
		("detener_conversacion_sesiones", N_("Detener la conversación entre sesiones"), N_("Para la conversación automática: la respuesta del turno en marcha ya no se pasa a la otra sesión. Control+punto en una de las dos también la detiene."), "accion_detener_conversacion_sesiones"),
		("ver_conversacion_sesiones", N_("Ver la conversación entre sesiones\tCtrl+Alt+Shift+C"), N_("Muestra la conversación automática, en marcha o la última, también la de antes de cerrar Ctrl+IA, con las respuestas de las dos sesiones intercaladas y quién dice qué."), "accion_ver_conversacion_sesiones"),
		("conversaciones_guardadas", N_("Conversaciones entre sesiones guardadas..."), N_("Todas las conversaciones automáticas guardadas: para volver a leerlas o borrarlas."), "accion_conversaciones_guardadas"),
		("citar", N_("Citar el mensaje o el fra&gmento en la respuesta\tCtrl+R"), N_("Añade al cuadro de respuesta, como cita, el mensaje elegido o lo seleccionado en el panel de lectura, para contestar punto por punto."), "accion_citar"),
		("deshacer_archivos", N_("Deshacer los cam&bios de archivos desde el mensaje...\tCtrl+Alt+Z"), N_("Devuelve los archivos de la carpeta a como estaban antes de tu mensaje elegido (o del último tuyo): enseña antes qué pasará con cada archivo. Con el agente parado."), "accion_deshacer_archivos"),
		("rehacer_archivos", N_("Rehacer los cambios de archivos deshechos...\tCtrl+Alt+Shift+Z"), N_("Vuelve a poner los cambios del último deshacer de la sesión, como los dejó el agente."), "accion_rehacer_archivos"),
		("-",),
		("ajustes", N_("&Opciones de la sesión...\tCtrl+Shift+O"), N_("Cambia el título, el modelo, el esfuerzo y el modo de permisos de la sesión."), "accion_ajustes_sesion"),
		("permisos", N_("Permisos de &la sesión...\tCtrl+Shift+M"), N_("Lo que el agente puede hacer sin preguntarte en esta sesión: verlo y quitarlo."), "accion_permisos_sesion"),
		("estado_turno", N_("Estado del &turno\tCtrl+Shift+T"), N_("Dice qué está haciendo el agente y desde cuándo."), "accion_estado_turno"),
		("uso", N_("&Uso y límites...\tCtrl+Shift+U"), N_("Cuánto contexto y cuánto de tu límite se ha usado."), "accion_uso"),
		("propiedades", N_("Propiedade&s...\tAlt+Enter"), N_("Todos los datos de la sesión: agente, carpeta, identificadores, fechas."), "accion_propiedades"),
		("submenu", N_("PR y co&mprobaciones"), "crear_menu_pr"),
		("herramientas_agente", N_("&Herramientas del agente...\tCtrl+Alt+H"), N_("Los servidores MCP y conectores, complementos, habilidades y herramientas que tiene cargados el agente en esta sesión, con su estado."), "accion_herramientas_agente"),
		("servidores_mcp", N_("Servidores MCP de la sesión...\tCtrl+Alt+M"), N_("El estado de ahora de los servidores MCP y conectores de Claude Code en esta sesión y por qué falla cada uno: reconectarlos, activarlos o desactivarlos e iniciar sesión en ellos."), "accion_servidores_mcp"),
		("control_remoto", N_("Seguir en claude.ai (control remoto)..."), N_("Activa o quita el control remoto de Claude Code: la sesión se puede seguir y continuar también desde claude.ai o la app del móvil."), "accion_control_remoto"),
		("memoria",N_("Lo que el agente sabe de t&i...\tCtrl+Shift+K"), N_("Instrucciones y memoria que lee el agente: CLAUDE.md, AGENTS.md, GEMINI.md..."), "accion_memoria"),
	]),
	(N_("&Ver"), [
		("ir_sesiones", N_("Ir a la lista de &sesiones\tAlt+1"), N_("Lleva el foco a la lista de sesiones."), "ir_a_sesiones"),
		("ir_sesion_abierta", N_("Ir a la sesión abierta en la lista\tAlt+Shift+1"), N_("Lleva el foco a la lista de sesiones, justo a la sesión que tienes abierta, aunque estuvieras en otra fila."), "ir_a_sesion_abierta"),
		("ir_mensajes", N_("Ir a la lista de &mensajes\tAlt+2"), N_("Lleva el foco a los mensajes de la sesión abierta."), "ir_a_mensajes"),
		("ir_respuesta", N_("Ir al cuadro de &respuesta\tAlt+3"), N_("Lleva el foco al cuadro donde escribes al agente."), "ir_a_respuesta"),
		("leer_estado", N_("Leer la &barra de estado\tAlt+4"), N_("Dice el estado de la sesión, el agente y el uso de contexto."), "leer_barra_estado"),
		("ir_visor", N_("Volver al visor del mensaje\tAlt+6"), N_("Vuelve al visor del último mensaje que abriste, si sigue abierto: para leerlo mientras escribes tu respuesta."), "accion_ir_al_visor"),
		("submenu", N_("Distrib&ución de la ventana"), "crear_menu_disposicion"),
		("submenu", N_("Vista de los mensajes"), "crear_menu_vistas_mensajes"),
		("-",),
		("submenu", N_("M&ostrar"), "crear_menu_vistas"),
		("submenu", N_("Or&denar por"), "crear_menu_orden"),
		("filtrar_categorias", N_("Filtrar las sesiones por categorías...\tCtrl+Alt+Shift+V"), N_("Combina agente, estado, origen, equipo y grupo: una sesión se ve si coincide con alguna casilla marcada de cada lista. Se suma a Mostrar y al filtro de texto, y se recuerda."), "accion_filtrar_categorias"),
		("columnas", N_("&Columnas de la lista..."), N_("Elige qué columnas tiene la lista de sesiones y en qué orden."), "accion_columnas"),
		("filtrar", N_("&Filtrar o buscar...\tCtrl+F"), N_("En la lista de sesiones filtra por texto; en los mensajes busca dentro de la sesión."), "accion_buscar"),
		("siguiente", N_("Buscar si&guiente\tF3"), N_("Siguiente mensaje que contiene el texto buscado."), "accion_buscar_siguiente"),
		("anterior", N_("Buscar a&nterior\tShift+F3"), N_("Mensaje anterior que contiene el texto buscado."), "accion_buscar_anterior"),
		("buscar_todo", N_("Buscar en &todas las sesiones...\tCtrl+Shift+S"), N_("Busca un texto en los mensajes de todas las sesiones."), "accion_buscar_todo"),
		("leer_conversacion", N_("Leer la conversación entera como una página\tCtrl+Alt+L"), N_("Abre toda la conversación en una página: cada mensaje es un encabezado, para saltar de uno a otro."), "accion_leer_conversacion"),
		("respuesta_siguiente", N_("Ir a la respuesta siguiente del agente\tF12"), N_("Lleva el foco a la siguiente respuesta del agente en la lista de mensajes."), "accion_respuesta_siguiente"),
		("respuesta_anterior", N_("Ir a la respuesta anterior del agente\tShift+F12"), N_("Lleva el foco a la respuesta anterior del agente en la lista de mensajes."), "accion_respuesta_anterior"),
		("leer_ultima", N_("Leer la última respuesta\tCtrl+Alt+U"), N_("Lee la última respuesta del agente sin moverte de donde estás. En la lista de sesiones, la de la sesión elegida, aunque no esté abierta."), "accion_leer_ultima_respuesta"),
		("resumen_sesiones", N_("Cuántas sesiones te necesitan o trabajan\tCtrl+Alt+Shift+T"), N_("Dice, sin moverte de donde estás, qué sesiones te necesitan, cuáles están trabajando y cuántas tienen mensajes sin leer."), "accion_resumen_sesiones"),
		("copiar_ultima", N_("Copiar la última respuesta\tCtrl+Alt+C"), N_("Copia al portapapeles la última respuesta del agente."), "accion_copiar_ultima_respuesta"),
		("cargar_anteriores", N_("Cargar mensa&jes anteriores\tAlt+Home"), N_("En una sesión larga, pone en la lista el siguiente grupo de mensajes más antiguos sin mover el foco."), "accion_cargar_anteriores"),
		("cargar_todos", N_("Cargar todos los mensajes de la sesión"), N_("Pone en la lista toda la conversación de la sesión abierta."), "accion_cargar_todos"),
		("favorito_mensaje", N_("Marcar el mensaje como favorito o quitarlo\tCtrl+Alt+F"), N_("Marca el mensaje elegido como favorito para volver a él enseguida (Alt+flecha arriba y Alt+flecha abajo en la lista de mensajes) o, si ya lo era, lo quita."), "accion_favorito_mensaje"),
		("nota_favorito", N_("Escribir una nota en el favorito...\tCtrl+Alt+Shift+N"), N_("Pone, cambia o quita (vacía) una nota corta en el mensaje favorito elegido, para recordar por qué lo marcaste. Si el mensaje aún no es favorito, lo marca con la nota."), "accion_nota_favorito"),
		("favoritos", N_("Mensajes favoritos...\tCtrl+Alt+Shift+F"), N_("Todos los mensajes favoritos de todas las sesiones: Intro lleva al mensaje en su sesión."), "accion_mensajes_favoritos"),
		("-",),
		("listas", N_("L&istas de la sesión...\tCtrl+Shift+I"), N_("Bloques de código, enlaces, archivos cambiados, órdenes, tareas, subagentes y hallazgos de revisión de la sesión."), "accion_listas"),
		("tareas", N_("Tareas del agente...\tCtrl+Shift+J"), N_("La lista de tareas del agente con su progreso: pendientes, en curso y hechas."), "accion_tareas"),
		("enlaces", N_("&Enlaces...\tCtrl+L"), N_("Enlaces que aparecen en la sesión."), "accion_enlaces"),
		("codigo", N_("Blo&ques de código...\tCtrl+Shift+B"), N_("Bloques de código de la sesión."), "accion_bloques"),
		("archivos", N_("&Archivos cambiados...\tCtrl+Shift+D"), N_("Archivos que el agente ha creado o modificado, con sus cambios."), "accion_archivos"),
		("copiar_codigo", N_("Copiar el &último bloque de código\tCtrl+Shift+C"), N_("Copia al portapapeles el último bloque de código de la sesión."), "accion_copiar_ultimo_bloque"),
		("herramientas", N_("Mostrar las &herramientas\tCtrl+T"), N_("Muestra u oculta en los mensajes las acciones del agente (leer, editar, ejecutar)."), "accion_alternar_herramientas"),
		("actualizar", N_("Actuali&zar\tF5"), N_("Vuelve a leer y ordenar la lista de sesiones."), "accion_actualizar"),
		("-",),
		("repetir", N_("Re&petir el último aviso\tCtrl+Shift+R"), N_("Vuelve a decir el último aviso de Ctrl+IA."), "accion_repetir_aviso"),
		("historial_avisos", N_("Historial de a&visos...\tCtrl+Shift+H"), N_("Lista de los últimos avisos, con su hora."), "accion_historial_avisos"),
		("silenciar", N_("Si&lenciar la voz de Ctrl+IA\tCtrl+Shift+V"), N_("Activa o desactiva los anuncios hablados de Ctrl+IA (tu lector sigue funcionando)."), "accion_silenciar"),
	]),
	(N_("&Organizar"), [
		("renombrar", N_("&Renombrar...\tF2"), N_("Cambia el título de la sesión (solo en Ctrl+IA)."), "accion_renombrar"),
		("favorita", N_("Marcar como &favorita\tCtrl+Shift+X"), N_("Marca o desmarca la sesión como favorita."), "accion_favorita"),
		("ocultar", N_("&Ocultar"), N_("Quita la sesión de la lista sin borrar nada (tecla Suprimir)."), "accion_ocultar"),
		("mostrar_oculta", N_("&Volver a mostrar"), N_("Devuelve a la lista una sesión oculta."), "accion_mostrar_oculta"),
		("borrar", N_("&Borrar para siempre"), N_("Borra una sesión de Ctrl+IA y todos sus mensajes (Mayúsculas+Suprimir)."), "accion_borrar"),
		("ocultar_varias", N_("Ocultar varia&s sesiones..."), N_("Marca varias sesiones, por ejemplo las que no tienen carpeta o cuya carpeta ya no existe, y quítalas de la lista de una vez sin borrar nada."), "accion_ocultar_varias"),
		("borrar_varias", N_("Borrar varias sesio&nes de Ctrl+IA..."), N_("Marca varias sesiones de Ctrl+IA y bórralas para siempre de una vez. Las de los agentes no se tocan: esas solo se ocultan."), "accion_borrar_varias"),
		("-",),
		("terminada", N_("Dar por &terminada o volver a activar\tCtrl+D"), N_("Una sesión terminada deja de salir en «Te necesitan» y «Trabajando». Vuelve a activarse sola si tiene actividad nueva."), "accion_terminada"),
		("leida", N_("Marcar como &leída o no leída\tCtrl+Q"), N_("Quita la marca de respuesta nueva de la sesión o, si no la tenía, se la pone para acordarte de leerla."), "accion_marcar_leida"),
		("todas_leidas", N_("Marcar todas como l&eídas\tCtrl+Shift+Q"), N_("Quita la marca de respuesta nueva de todas las sesiones."), "accion_marcar_todas_leidas"),
		("-",),
		("al_grupo", N_("&Añadir a un grupo...\tCtrl+G"), N_("Pone la sesión en un grupo para encontrarla rápido."), "accion_anadir_a_grupo"),
		("sacar_grupo", N_("&Quitar de un grupo..."), N_("Saca la sesión de uno de sus grupos."), "accion_quitar_de_grupo"),
		("mover_grupo", N_("&Mover a otro grupo..."), N_("Saca la sesión de uno de sus grupos y la mete en otro en un solo paso."), "accion_mover_a_grupo"),
		("grupos", N_("&Grupos...\tCtrl+Shift+L"), N_("Lista de grupos: ábrelos para ver y trabajar sus sesiones, y créalos, edítalos, ordénalos o expórtalos."), "accion_gestionar_grupos"),
	]),
	(N_("&Herramientas"), [
		("agentes", N_("&Agentes instalados..."), N_("Comprueba qué agentes tienes, instálalos e inicia sesión."), "accion_agentes"),
		("config_agentes", N_("Configuración de los agen&tes...\tCtrl+Shift+W"), N_("Cambia las opciones propias de Claude Code, Codex, Gemini CLI y Antigravity (sus settings.json y config.toml) de forma accesible."), "accion_config_agentes"),
		("reglas", N_("&Reglas de permisos de Antigravity..."), N_("Qué puede hacer Antigravity sin preguntar."), "accion_reglas_antigravity"),
		("acp_propios", N_("Agentes A&CP personalizados..."), N_("Añade otros agentes compatibles con el protocolo ACP indicando la orden que los arranca."), "accion_acp_personalizados"),
		("gestor_skills", N_("Gestor de s&kills...\tCtrl+Alt+G"), N_("Tu catálogo de skills (habilidades con su SKILL.md): añádelas desde sus carpetas, créalas, clasifícalas por categorías y edítalas, para elegir después cuáles usa cada sesión."), "accion_gestor_skills"),
		("equipos_ssh", N_("&Equipos por SSH..."),N_("Añade un Mac o un equipo Linux al que entras por SSH para que los agentes trabajen allí."), "accion_equipos_ssh"),
		("lanzador", N_("Lanzador de proyectos para el móvil..."), N_("Carpetas en las que puedes empezar sesiones de Claude Code desde la app de Claude del móvil o desde claude.ai/code, que trabajan en este equipo mientras Ctrl+IA está abierto."), "accion_lanzador_remoto"),
		("limites", N_("Lí&mites de uso de tus cuentas...\tCtrl+Shift+Y"), N_("Pregunta a Claude Code, Codex y Antigravity cuánto llevas gastado del límite de 5 horas y del semanal, sin enviar mensajes ni gastar cuota."), "accion_limites"),
		("recuperar", N_("Recuperar sesio&nes de Claude Code..."), N_("Busca las conversaciones de Claude Code que están en el disco pero no salen en la lista (las de Ctrl+IA si perdiste su carpeta de datos, las de otros programas y las que la app de Claude ya no muestra) para recuperarlas en Ctrl+IA o volver a abrirlas en la app de Claude."), "accion_recuperar_sesiones"),
		("informe", N_("&Informe de sesiones...\tCtrl+I"), N_("Todas las sesiones con su tamaño, sus mensajes y los totales, para decidir qué ocultar o archivar."), "accion_informe"),
		("submenu", N_("Copias de seg&uridad"), "crear_menu_copias"),
		("-",),
		("preferencias", N_("&Preferencias...\tCtrl+,"), N_("Configura Ctrl+IA."), "accion_preferencias"),
		("atajos_teclado", N_("Atajos de tec&lado..."), N_("Elige tus propias teclas para cualquier acción de los menús: cámbialas, quítalas o vuelve a las de fábrica. Valen al momento."), "accion_atajos_teclado"),
		("sonidos", N_("S&onidos..."), N_("Prueba cada sonido, actívalo o desactívalo y abre la carpeta de tus sonidos propios."), "accion_sonidos"),
		("sonidos_activos", N_("Sonidos acti&vados\tF9"), N_("Activa o desactiva todos los sonidos de Ctrl+IA."), "accion_alternar_sonidos"),
		("datos", N_("Abrir la carpeta de &datos"), N_("Carpeta donde Ctrl+IA guarda tu configuración y tus sesiones."), "accion_carpeta_datos"),
		("registros", N_("Abrir la carpeta de re&gistros"), N_("Carpeta con los registros de funcionamiento (útiles si algo falla)."), "accion_carpeta_registros"),
		("diagnostico", N_("Crear un paquete de diagnó&stico..."), N_("Prepara un archivo con los registros, sin datos personales, para enviarlo si algo falla."), "accion_diagnostico"),
	]),
	(N_("Ay&uda"), [
		("manual", N_("&Manual de usuario\tF1"), N_("Abre el manual completo de Ctrl+IA."), "accion_manual"),
		("teclas", N_("&Lista de teclas\tCtrl+F1"), N_("Todos los atajos de teclado de Ctrl+IA."), "accion_teclas"),
		("buscar_accion", N_("Busca&r una acción...\tCtrl+Shift+F10"), N_("Escribe parte del nombre de cualquier acción del programa, o su tecla, y ejecútala con Intro."), "accion_buscar_accion"),
		("novedades", N_("&Novedades de la versión"), N_("Qué ha cambiado en esta versión."), "accion_novedades"),
		("acerca_modelos", N_("Acerca de los m&odelos de los agentes..."), N_("Qué modelos puedes elegir con cada agente instalado, la versión que hay detrás de cada nombre, para qué sirve cada uno y qué esfuerzos admite. No envía mensajes ni gasta cuota."), "accion_acerca_de_modelos"),
		("ayuda_control", N_("Ayuda del control &enfocado\tCtrl+H"), N_("Explica para qué sirve el control donde está el foco."), "accion_ayuda_control"),
		("-",),
		("informar_fallo", N_("&Informar de un fallo..."), N_("Prepara un informe con lo que ha pasado y los datos del programa, sin datos personales, para copiarlo o abrir una incidencia en GitHub."), "accion_informar_fallo"),
		("actualizaciones", N_("&Buscar actualizaciones..."), N_("Comprueba si hay una versión nueva de Ctrl+IA."), "accion_buscar_actualizaciones"),
		("cafe", N_("Invítame a un &café si te gusta mi trabajo"), N_("Abre la página de donaciones de PayPal en el navegador."), "accion_invitar_cafe"),
		("acerca", N_("&Acerca de Ctrl+IA..."), N_("Versión y datos del programa."), "accion_acerca_de"),
	]),
]


def menus_traducidos() -> list[tuple[str, list[tuple]]]:
	"""``MENUS`` con los títulos, las etiquetas y las ayudas traducidos al idioma de la interfaz.

	``MENUS`` guarda los textos marcados con ``N_`` (se evalúa al importar); se traducen aquí, al crear los menús.
	"""
	traducidos: list[tuple[str, list[tuple]]] = []
	for titulo, elementos in MENUS:
		lista: list[tuple] = []
		for elemento in elementos:
			if elemento[0] == "-":
				lista.append(elemento)
			elif elemento[0] == "submenu":
				lista.append((elemento[0], _(elemento[1]), *elemento[2:]))
			else:
				clave, etiqueta, ayuda, metodo = elemento
				lista.append((clave, _(etiqueta), _(ayuda), metodo))
		traducidos.append((_(titulo), lista))
	return traducidos


class VentanaPrincipal(MixinDisposicion, MixinSesiones, MixinMensajes, MixinConversacion, MixinAvanzado, MixinPR, MixinCopias,
		wx.Frame):
	"""Ventana principal: sesiones, mensajes y respuesta."""

	def __init__(self, configuracion: Configuracion, instancia: InstanciaUnica | None = None,
			almacen: Almacen | None = None, proveedores: dict | None = None) -> None:
		super().__init__(None, title=NOMBRE_APLICACION, name="ventana_principal")
		self.config = configuracion
		self._instancia = instancia
		self._bandeja: IconoBandeja | None = None
		self._forzar_salida = False
		# True tras «Reiniciar ahora» del actualizador: el cierre no pregunta nada.
		self._salir_sin_preguntar = False
		self._saliendo = False
		#: Llamadas diferidas pendientes (``mas_tarde``): se detienen al cerrar.
		self._mas_tarde: list[wx.CallLater] = []
		self._rect_normal: wx.Rect | None = None
		self.tareas = tareas.GestorTareas(max_hilos=4, nombre="ctrlia", ejecutor_interfaz=tareas.ejecutor_wx)
		self.almacen = almacen or Almacen()
		if almacen is None:
			self._preparar_skills_ejemplo()
		if proveedores is None:
			from app.services.agentes import crear_proveedores

			proveedores = crear_proveedores({
				"permitir_clave_api": self.opcion("agentes.permitir_clave_api", False),
				"acp_adaptadores": self.opcion("agentes.adaptadores_acp", False),
				"acp_personalizados": self.opcion("agentes.personalizados", []),
			})
		self.gestor = GestorSesiones(self.almacen, proveedores, self._evento_desde_hilo, self.opcion)
		avisos.configurar(self.opcion, self)

		self.SetMinSize(self.FromDIP(wx.Size(*TAMANO_MINIMO)))
		self._aplicar_icono()
		self._crear_menus()
		self._crear_contenido()
		# Cuarta parte: el último aviso, escrito (nada existe solo como voz).
		self.CreateStatusBar(4)
		self.SetStatusWidths([-2, -2, -2, -3])
		self._restaurar_geometria()
		habilitar_ayuda_contextual(self)
		self._instalar_teclas()
		self.iniciar_sesiones()
		self.iniciar_mensajes()
		self.iniciar_conversacion()
		self.iniciar_disposicion()

		self.Bind(wx.EVT_CLOSE, self._al_cerrar)
		self.Bind(wx.EVT_ICONIZE, self._al_minimizar)
		self.Bind(wx.EVT_SIZE, self._al_cambiar_geometria)
		self.Bind(wx.EVT_MOVE, self._al_cambiar_geometria)
		self._temporizador_lista = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, lambda _e: self.refrescar_sesiones(), self._temporizador_lista)
		self._temporizador_seguimiento = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, lambda _e: self.seguir_sesion_externa(), self._temporizador_seguimiento)
		self._temporizador_buzon = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, self._al_revisar_buzon, self._temporizador_buzon)
		self._temporizador_copias = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, lambda _e: self.comprobar_copia_programada(), self._temporizador_copias)
		self.config.suscribir(self._al_cambiar_configuracion)

	# ------------------------------------------------------------------
	# Construcción
	# ------------------------------------------------------------------

	def _aplicar_icono(self) -> None:
		from app.core.paths import ruta_iconos

		ruta = ruta_iconos() / "app.ico"
		if ruta.is_file():
			icono = wx.Icon(str(ruta), wx.BITMAP_TYPE_ICO)
			if icono.IsOk():
				self.SetIcon(icono)

	def _crear_menus(self) -> None:
		barra = wx.MenuBar()
		self._elementos_menu: dict[str, wx.MenuItem] = {}
		#: Etiqueta de fábrica de cada orden (con su tecla tras el tabulador).
		self._etiquetas_menu: dict[str, str] = {}
		for titulo, elementos in menus_traducidos():
			menu = wx.Menu()
			for elemento in elementos:
				if elemento[0] == "-":
					menu.AppendSeparator()
				elif elemento[0] == "submenu":
					menu.AppendSubMenu(getattr(self, elemento[2])(), elemento[1])
				else:
					clave, etiqueta, ayuda, metodo = elemento
					tipo = wx.ITEM_CHECK if clave in ("herramientas", "silenciar", "favorita", "sonidos_activos") else wx.ITEM_NORMAL
					item = menu.Append(wx.ID_ANY, etiqueta, ayuda, tipo)
					self._elementos_menu[clave] = item
					self._etiquetas_menu[clave] = etiqueta
					self.Bind(wx.EVT_MENU, lambda _e, m=metodo: self._ejecutar_accion(m), item)
			barra.Append(menu, titulo)
		self.SetMenuBar(barra)
		self._elementos_menu["herramientas"].Check(bool(self.opcion("mensajes.herramientas", True)))
		self._elementos_menu["sonidos_activos"].Check(bool(self.opcion("anuncios.sonidos", True)))
		self.sincronizar_menu_disposicion()
		self._preparar_teclas()

	# ------------------------------------------------------------------
	# Atajos de teclado propios y «Buscar una acción»
	# ------------------------------------------------------------------

	def _elementos_de_menu(self) -> list[tuple[wx.MenuItem, str]]:
		"""Todos los elementos de la barra de menús (también los de los submenús), con su menú («Ver, Mostrar»)."""
		elementos: list[tuple[wx.MenuItem, str]] = []

		def recorrer(menu: wx.Menu, ruta: str) -> None:
			for item in menu.GetMenuItems():
				if item.IsSeparator():
					continue
				submenu = item.GetSubMenu()
				if submenu is not None:
					recorrer(submenu, f"{ruta}, {nombre_de_etiqueta(item.GetItemLabel())}")
				else:
					elementos.append((item, ruta))

		barra = self.GetMenuBar()
		for indice in range(barra.GetMenuCount()):
			recorrer(barra.GetMenu(indice), nombre_de_etiqueta(barra.GetMenuLabel(indice)))
		return elementos

	def _preparar_teclas(self) -> None:
		"""Lee ``teclas.json`` y pone en los menús las teclas de la persona (al arrancar)."""
		propios = {item.GetId() for item in self._elementos_menu.values()}
		# Las teclas de los submenús no se pueden cambiar (no tienen clave estable): nadie más puede cogerlas.
		ocupadas = {}
		for item, _ruta in self._elementos_de_menu():
			tecla = tecla_de_etiqueta(item.GetItemLabel())
			if tecla and item.GetId() not in propios:
				ocupadas[tecla] = nombre_de_etiqueta(item.GetItemLabel())
		self.mapa_teclas = MapaTeclas(comandos_de_menus(menus_traducidos()), ocupadas=ocupadas)
		if self.mapa_teclas.aviso:
			aviso = self.mapa_teclas.aviso
			self.mas_tarde(2000, avisos.notificar, aviso, _("Atajos de teclado"), self)
		self.aplicar_teclas()

	def aplicar_teclas(self) -> None:
		"""Pone en el texto de cada menú su tecla de ahora: wx actualiza con él el acelerador, sin reiniciar."""
		for clave, item in self._elementos_menu.items():
			if not self.mapa_teclas.es_personalizable(clave):
				continue
			etiqueta = self._etiquetas_menu[clave]
			if self.mapa_teclas.cambiada(clave):
				etiqueta = etiqueta_con_tecla(etiqueta, self.mapa_teclas.tecla(clave))
			if item.GetItemLabel() != etiqueta:
				item.SetItemLabel(etiqueta)

	def accion_atajos_teclado(self) -> None:
		"""Herramientas, «Atajos de teclado...»."""
		from app.ui.dialogos.atajos import DialogoAtajos

		dialogo = DialogoAtajos(self, self.mapa_teclas, self.aplicar_teclas)
		try:
			dialogo.ShowModal()
		finally:
			dialogo.Destroy()

	def acciones_para_buscar(self) -> tuple[list[Accion], dict[str, Callable[[], None]]]:
		"""Las acciones de todos los menús y submenús para «Buscar una acción», y cómo ejecutar cada una.

		Las de ``MENUS`` se ejecutan con ``_ejecutar_accion``; las de los submenús, con
		la misma orden de menú que al elegirlas (sus manejadores ya pasan por él).
		"""
		if hasattr(self, "_rellenar_menu_vistas"):
			self._rellenar_menu_vistas()  # los grupos de Ver, Mostrar, al día
		metodos = {e[0]: e[3] for _t, elementos in MENUS for e in elementos if e[0] not in ("-", "submenu")}
		claves = {item.GetId(): clave for clave, item in self._elementos_menu.items()}
		acciones: list[Accion] = []
		ejecutores: dict[str, Callable[[], None]] = {}
		for orden, (item, ruta) in enumerate(self._elementos_de_menu()):
			clave = claves.get(item.GetId())
			if clave == "buscar_accion":
				continue
			marcable = item.GetKind() in (wx.ITEM_CHECK, wx.ITEM_RADIO)
			if clave is not None:
				identificador = clave
				tecla = self.mapa_teclas.tecla(clave)
				ejecutores[clave] = lambda m=metodos[clave]: self._ejecutar_accion(m)
			else:
				identificador = f"menu:{ruta}/{item.GetItemLabelText()}"
				tecla = tecla_de_etiqueta(item.GetItemLabel())
				ejecutores[identificador] = lambda i=item.GetId(): self._ejecutar_elemento_menu(i)
			acciones.append(Accion(identificador, nombre_de_etiqueta(item.GetItemLabel()), tecla, ruta, item.GetHelp(),
				item.IsEnabled(), item.IsChecked() if marcable else None, orden))
		return acciones, ejecutores

	def _ejecutar_elemento_menu(self, identificador: int) -> None:
		"""Elige un elemento de un submenú como si se hubiera pulsado en el menú."""
		item = self.GetMenuBar().FindItemById(identificador)
		if item is None:
			return
		if item.GetKind() == wx.ITEM_RADIO:
			item.Check(True)
		evento = wx.CommandEvent(wx.wxEVT_MENU, identificador)
		evento.SetEventObject(self)
		evento.SetInt(int(item.IsChecked()))
		self.GetEventHandler().ProcessEvent(evento)

	def accion_buscar_accion(self) -> None:
		"""Ayuda, «Buscar una acción...» (Ctrl+Mayús+F10): la elegida se ejecuta después de cerrar el cuadro."""
		from app.ui.dialogos.buscar_accion import DialogoBuscarAccion

		acciones, ejecutores = self.acciones_para_buscar()
		dialogo = DialogoBuscarAccion(self, acciones, self.mapa_teclas.recientes)
		try:
			elegida = dialogo.resultado if dialogo.ShowModal() == wx.ID_OK else None
		finally:
			dialogo.Destroy()
		if elegida is None:
			return
		self.mapa_teclas.anotar_reciente(elegida.id)
		if not self.mapa_teclas.guardar():
			log.warning("No se pudieron guardar las acciones recientes: %s", self.mapa_teclas.aviso)
		wx.CallAfter(ejecutores[elegida.id])

	def _ejecutar_accion(self, metodo: str) -> None:
		"""Ejecuta una acción de menú; un fallo se registra y se explica, nunca cierra la ventana."""
		try:
			getattr(self, metodo)()
		except Exception as error:  # noqa: BLE001 - una acción que falla no debe tumbar la aplicación
			if not self or self._saliendo:
				# La ventana se cerró mientras la acción tenía un diálogo abierto (por ejemplo, al
				# instalar una actualización): no hay dónde explicarlo y no es un fallo de la acción.
				log.warning("La acción %s se interrumpió porque la ventana principal se estaba cerrando: %s", metodo, error)
				return
			log.exception("Falló la acción %s", metodo)
			mostrar_error(self, _("No se pudo completar la acción: {error}").format(error=error))

	def _crear_contenido(self) -> None:
		panel = wx.Panel(self)
		self.panel = panel
		raiz = wx.BoxSizer(wx.VERTICAL)

		self.etiqueta_sesiones = wx.StaticText(panel, label=_("&Sesiones:"))
		raiz.Add(self.etiqueta_sesiones, 0, wx.LEFT | wx.TOP, 6)
		self.lista_sesiones = self.crear_lista_sesiones(panel)
		raiz.Add(self.lista_sesiones, 3, wx.EXPAND | wx.ALL, 6)
		self._sizer_raiz = raiz

		self.etiqueta_mensajes = wx.StaticText(panel, label=_("&Mensajes:"))
		raiz.Add(self.etiqueta_mensajes, 0, wx.LEFT, 6)
		self.lista_mensajes = self.crear_lista_mensajes(panel)
		raiz.Add(self.lista_mensajes, 4, wx.EXPAND | wx.ALL, 6)

		# Panel de lectura (oculto de fábrica): entre los mensajes y la respuesta.
		self.crear_panel_lectura(panel, raiz)

		self.etiqueta_respuesta = wx.StaticText(panel, label=_("&Respuesta:"))
		raiz.Add(self.etiqueta_respuesta, 0, wx.LEFT, 6)
		self.respuesta = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_RICH2, name=_("Respuesta"))
		self.respuesta.SetHelpText(_(
			"Escribe aquí tu mensaje para el agente. Control+Intro lo envía; Control+Mayúsculas+Intro lo envía ahora "
			"interrumpiendo al agente; Control+barra inclinada inserta un comando; Control+V pega también imágenes."
		))
		raiz.Add(self.respuesta, 2, wx.EXPAND | wx.ALL, 6)
		panel.SetSizer(raiz)

	def _instalar_teclas(self) -> None:
		self.Bind(wx.EVT_CHAR_HOOK, self._al_tecla_global)

	def _al_tecla_global(self, evento: wx.KeyEvent) -> None:
		"""F6 / Mayús+F6 recorren las zonas; Escape vuelve a las sesiones; Ctrl+H ayuda."""
		# atajo: F6 zona siguiente
		# atajo: Mayús+F6 zona anterior
		tecla, mods = evento.GetKeyCode(), evento.GetModifiers()
		foco = wx.Window.FindFocus()
		if tecla == wx.WXK_CONTROL:
			# Como con un lector de pantalla: Control calla la voz de Windows de Ctrl+IA.
			voz.callar()
			evento.Skip()
			return
		if tecla == wx.WXK_F6 and mods in (wx.MOD_NONE, wx.MOD_SHIFT):
			# Solo las zonas visibles: la lista de sesiones oculta y el panel de lectura apagado se saltan.
			zonas = self.zonas()
			actual = zonas.index(foco) if foco in zonas else -1
			paso = -1 if mods == wx.MOD_SHIFT else 1
			destino = zonas[(actual + paso) % len(zonas)]
			{self.lista_sesiones: self.ir_a_sesiones, self.lista_mensajes: self.ir_a_mensajes,
				self.panel_lectura: self.ir_a_lectura, self.respuesta: self.ir_a_respuesta}[destino]()
			return
		if tecla == wx.WXK_ESCAPE and mods == wx.MOD_NONE:
			if foco is self.lista_sesiones and self.filtro_activo():
				self.quitar_filtro()
				return
			if foco in (self.lista_mensajes, self.panel_lectura, self.respuesta):
				self.ir_a_sesiones()
				return
		if mods == wx.MOD_CONTROL and tecla == ord("V") and foco is self.respuesta and self.pegar_imagen():
			return
		evento.Skip()

	# ------------------------------------------------------------------
	# Utilidades comunes
	# ------------------------------------------------------------------

	def opcion(self, clave: str, defecto: Any = None) -> Any:
		return self.config.obtener(clave, defecto)

	def poner_opcion(self, clave: str, valor: Any) -> None:
		try:
			self.config.establecer(clave, valor)
		except (ValueError, KeyError):
			log.warning("No se pudo guardar la opción %s", clave, exc_info=True)

	def _preparar_skills_ejemplo(self) -> None:
		"""La primera vez, carga en el catálogo las skills de ejemplo; siempre, corrige su carpeta si el programa se movió.

		Antes apunta a las carpetas nuevas las skills que el catálogo aún tenga en las de la 1.5.0
		(``proteccion_skills.reparar_rutas_catalogo``; las carpetas las mueve ``main.py`` al arrancar).

		Sin la carpeta de ejemplos no se marca nada: una actualización la trae después. Hasta la 1.5.1 se
		marcaban como cargados aunque no estuviera (no llegaba al actualizar desde la 1.4.3 o la 1.5.0), así
		que, una vez (``skills.ejemplos_revisados``), si el catálogo no tiene ninguno, se cargan.
		"""
		try:
			from app.core.paths import ruta_skills_ejemplo
			from app.services.catalogo_skills import CatalogoSkills
			from app.services.proteccion_skills import reparar_rutas_catalogo

			reparar_rutas_catalogo(self.almacen)
			if not ruta_skills_ejemplo().is_dir():
				log.info("No hay skills de ejemplo en %s; se cargarán cuando lleguen", ruta_skills_ejemplo())
				return
			catalogo = CatalogoSkills(self.almacen)
			cargados = self.opcion("skills.ejemplos_cargados", False)
			if cargados and not self.opcion("skills.ejemplos_revisados", False):
				cargados = catalogo.tiene_ejemplos()
			if not cargados:
				catalogo.cargar_ejemplos()
				self.poner_opcion("skills.ejemplos_cargados", True)
			else:
				catalogo.reparar_ejemplos()
			self.poner_opcion("skills.ejemplos_revisados", True)
		except Exception:  # noqa: BLE001 - los ejemplos nunca deben impedir arrancar
			log.warning("No se pudieron preparar las skills de ejemplo", exc_info=True)

	def en_segundo_plano(self, funcion: Callable[..., Any], *argumentos: Any,
			al_terminar: Callable[[Any], None] | None = None, al_fallar: Callable[[BaseException], None] | None = None,
			clave: str | None = None) -> None:
		"""Ejecuta ``funcion(*argumentos)`` en un hilo y entrega el resultado en la interfaz."""

		def trabajo(_tarea: Any, *args: Any) -> Any:
			return funcion(*args)

		def fallo(error: BaseException) -> None:
			log.error("Falló una tarea en segundo plano: %s", error, exc_info=error)
			if al_fallar is not None:
				al_fallar(error)
			else:
				avisos.notificar(_("Error: {error}").format(error=error), padre=self)

		def terminado(resultado: Any) -> None:
			if self and not self._saliendo and al_terminar is not None:
				al_terminar(resultado)

		self.tareas.enviar(trabajo, *argumentos, al_terminar=terminado, al_fallar=fallo, clave_unica=clave)

	def mas_tarde(self, ms: int, funcion: Callable[..., Any], *argumentos: Any) -> wx.CallLater:
		"""``wx.CallLater`` que no hace nada si la ventana ya se ha cerrado o se está cerrando.

		Se guarda para detenerlo al cerrar (``_al_cerrar``): una llamada diferida a un método de una ventana
		destruida falla, o trabaja sobre datos ya cerrados.
		"""
		def llamar() -> None:
			if not self:
				return  # la ventana ya no existe
			if llamada in self._mas_tarde:
				self._mas_tarde.remove(llamada)
			if self._saliendo:
				return
			funcion(*argumentos)

		self._mas_tarde = [pendiente for pendiente in self._mas_tarde if pendiente.IsRunning()]
		llamada = wx.CallLater(ms, llamar)
		self._mas_tarde.append(llamada)
		return llamada

	def poner_estado(self, texto: str, campo: int = 0) -> None:
		if self and not self._saliendo:
			self.SetStatusText(texto, campo)

	def leer_barra_estado(self) -> None:
		# La cuarta parte (último aviso) se repite con Ctrl+Mayús+R: aquí solo el estado.
		partes = [self.GetStatusBar().GetStatusText(i) for i in range(3)]
		# Las palabras curiosas (#314) solo se ven: Alt+4 dice «está escribiendo».
		partes[0] = self.estado_para_leer(partes[0])
		voz.hablar(". ".join(p for p in partes if p) or _("Barra de estado vacía."), interrumpir=True)

	def ir_a_sesiones(self) -> None:
		self.mostrar_lista_sesiones_si_oculta()
		self.lista_sesiones.SetFocus()
		if self.lista_sesiones.GetItemCount() and self.lista_sesiones.GetFocusedItem() < 0:
			self.lista_sesiones.enfocar_fila(0, anunciar=False)

	def ir_a_sesion_abierta(self) -> None:
		"""Alt+Mayús+1: a la lista de sesiones, en la fila de la sesión abierta."""
		if not self.sesion_actual:
			avisos.anunciar(_("No hay ninguna sesión abierta."), interrumpir=True)
			self.ir_a_sesiones()
			return
		indice = next((i for i, f in enumerate(self._visibles) if f.clave == self.sesion_actual), -1)
		self.ir_a_sesiones()
		if indice < 0:
			avisos.anunciar(_("La sesión abierta no se ve en la lista con la vista o el filtro de ahora."), interrumpir=True)
			return
		self.lista_sesiones.enfocar_fila(indice)

	def ir_a_mensajes(self) -> None:
		self.lista_mensajes.SetFocus()
		if self.lista_mensajes.GetItemCount() and self.lista_mensajes.GetFocusedItem() < 0:
			self.lista_mensajes.enfocar_fila(self.lista_mensajes.GetItemCount() - 1, anunciar=False)
		elif not self.lista_mensajes.GetItemCount():
			avisos.anunciar(_("No hay mensajes. Abre una sesión con Intro en la lista de sesiones."))

	def ir_a_respuesta(self) -> None:
		self.respuesta.SetFocus()
		# Un mensaje sugerido por el agente se queda seleccionado entero: escribir lo sustituye.
		if not self.seleccionar_sugerencia():
			self.respuesta.SetInsertionPointEnd()

	def preferencias_lectura(self):
		"""Qué se dice al recorrer columnas (se lee de Preferencias en cada anuncio)."""
		from app.ui.lectura_listas import preferencias_lectura

		return preferencias_lectura(self.opcion)

	# ------------------------------------------------------------------
	# Mostrar, bandeja, geometría y cierre
	# ------------------------------------------------------------------

	def mostrar(self) -> None:
		self.Show()
		self.Raise()
		wx.CallAfter(self.ir_a_sesiones)
		self._temporizador_lista.Start(INTERVALO_LISTA_MS)
		self._temporizador_buzon.Start(INTERVALO_BUZON_MS)
		self._temporizador_copias.Start(INTERVALO_COPIAS_MS)
		self._temporizador_trabajando.Start(1000)
		self.iniciar_vigilancia_pr()
		self.mas_tarde(800, self.al_mostrar_por_primera_vez)

	def al_mostrar_por_primera_vez(self) -> None:
		"""Comprobaciones que no deben retrasar la aparición de la ventana."""
		if not self:
			return
		try:
			from app.ui.visor_ayuda import mostrar_novedades_si_procede

			mostrar_novedades_si_procede(self, APP_VERSION)
		except Exception:  # noqa: BLE001 - las novedades son un extra
			log.debug("No se pudieron mostrar las novedades", exc_info=True)
		self.avisar_si_esta_en_la_nube()
		self.detectar_agentes_al_arrancar()
		self.comprobar_copia_programada()
		try:
			self.arrancar_lanzador_al_abrir()
		except Exception:  # noqa: BLE001 - el lanzador es un extra: nunca impide abrir Ctrl+IA
			log.exception("No se pudo arrancar el lanzador de proyectos")

	def avisar_si_esta_en_la_nube(self) -> None:
		"""Avisa (una vez por carpeta) si Ctrl+IA está dentro de OneDrive u otra nube.

		El programa de sincronización bloquea y marca de solo lectura los archivos
		mientras los sube: así se estropean las actualizaciones (la copia de la
		versión nueva y la vuelta atrás fallan) y puede fallar la base de datos.
		"""
		from app.core.paths import ruta_base
		from app.core.ubicacion import servicio_de_nube

		carpeta = str(ruta_base())
		servicio = servicio_de_nube(carpeta)
		if servicio is None:
			return
		log.warning("Ctrl+IA está en una carpeta de %s (%s): las actualizaciones y la base de datos pueden fallar.",
			servicio, carpeta)
		if str(self.opcion("general.aviso_nube_ruta", "")).casefold() == carpeta.casefold():
			return
		self.poner_opcion("general.aviso_nube_ruta", carpeta)
		from app.ui.accesibilidad.dialogos import mostrar_mensaje

		mostrar_mensaje(self, _(
			"Ctrl+IA está dentro de una carpeta de {servicio}:\n{carpeta}\n\n"
			"{servicio} bloquea los archivos mientras los sincroniza y puede dejarlos de solo lectura. "
			"Con eso las actualizaciones pueden quedarse a medias y el programa puede dejar de funcionar.\n\n"
			"Para evitarlo, cierra Ctrl+IA y mueve la carpeta entera del programa (con su carpeta data, "
			"donde están tus conversaciones y tu configuración) a un sitio que no se sincronice, por ejemplo "
			"C:\\CtrlIA. Después ábrelo desde allí. Este aviso no se repite para esta carpeta."
		).format(servicio=servicio, carpeta=carpeta), _("Carpeta sincronizada con la nube"), icono=wx.ICON_WARNING)

	def ocultar_en_bandeja(self) -> bool:
		if self._bandeja is None:
			self._bandeja = IconoBandeja(NOMBRE_APLICACION, self.restaurar, self.salir)
		if not self._bandeja.mostrar():
			self._quitar_bandeja()
			return False
		self.Hide()
		avisos.anunciar(_("Ctrl+IA sigue en la bandeja del sistema."))
		return True

	def _quitar_bandeja(self) -> None:
		if self._bandeja is not None:
			self._bandeja.quitar()
			self._bandeja = None

	def restaurar(self) -> None:
		if not self:
			return
		self.Show()
		if self.IsIconized():
			self.Iconize(False)
		self.Raise()
		wx.CallAfter(self._quitar_bandeja)
		dialogo = next((v for v in wx.GetTopLevelWindows() if isinstance(v, wx.Dialog) and v.IsShown()), None)
		if dialogo is not None:
			dialogo.Raise()
		if not traer_al_frente(self.GetHandle()):
			self.RequestUserAttention()

	def salir(self) -> None:
		self._forzar_salida = True
		self.Close()

	def salir_para_actualizar(self) -> None:
		"""Cierre pedido por el actualizador tras «Reiniciar ahora».

		La persona ya ha respondido a la pregunta de reinicio (que avisa de los
		agentes trabajando): aquí no se vuelve a preguntar «¿Quieres salir?».
		"""
		self._salir_sin_preguntar = True
		self._forzar_salida = True
		self.Close()

	def _restaurar_geometria(self) -> None:
		ancho = int(self.opcion("ventana.ancho", 1000))
		alto = int(self.opcion("ventana.alto", 700))
		if ancho < TAMANO_MINIMO[0] or alto < TAMANO_MINIMO[1]:
			ancho, alto = 1000, 700
		self.SetSize(wx.Size(ancho, alto))
		x, y = int(self.opcion("ventana.x", -1)), int(self.opcion("ventana.y", -1))
		if x >= -50 and y >= -50 and wx.Display.GetFromPoint(wx.Point(x + 60, y + 15)) != wx.NOT_FOUND:
			self.SetPosition(wx.Point(x, y))
		else:
			self.Centre()
		if self.opcion("ventana.maximizada", False):
			self.Maximize(True)

	def _al_cambiar_geometria(self, evento: wx.Event) -> None:
		if self.IsShown() and not self.IsMaximized() and not self.IsIconized():
			self._rect_normal = self.GetRect()
		evento.Skip()

	def _guardar_geometria(self) -> None:
		rect = self._rect_normal or self.GetRect()
		try:
			self.config.establecer_varias({
				"ventana.x": rect.x, "ventana.y": rect.y, "ventana.ancho": rect.width,
				"ventana.alto": rect.height, "ventana.maximizada": bool(self.IsMaximized()),
			})
		except (ValueError, KeyError):
			log.debug("No se pudo guardar la geometría", exc_info=True)

	def _al_minimizar(self, evento: wx.IconizeEvent) -> None:
		if evento.IsIconized() and self.opcion("general.minimizar_a_bandeja", False):
			wx.CallAfter(self.ocultar_en_bandeja)
		evento.Skip()

	def _al_cerrar(self, evento: wx.CloseEvent) -> None:
		ocupadas = self.gestor.sesiones_ocupadas()
		if evento.CanVeto() and not self._salir_sin_preguntar:
			from app.ui.accesibilidad.dialogos import confirmar

			if self.respuesta.GetValue().strip() and self.opcion("general.avisar_texto_sin_enviar", True):
				# Lo escrito y no enviado se perdería al cerrar.
				if confirmar(self, _("Tienes un mensaje escrito sin enviar en el cuadro de respuesta. Si sales, se perderá. "
						"¿Salir de todas formas?"), _("Salir de Ctrl+IA"), peligroso=True) != wx.ID_YES:
					evento.Veto()
					self.ir_a_respuesta()
					return
				self._forzar_salida = True  # ya se ha preguntado: no se pregunta dos veces
			if ocupadas:
				texto = _("Hay {n} sesiones con el agente trabajando. Si sales, se detendrán. ¿Salir de todas formas?").format(n=len(ocupadas))
				if confirmar(self, texto, _("Salir de Ctrl+IA"), peligroso=True) != wx.ID_YES:
					evento.Veto()
					return
			elif self.opcion("general.confirmar_salida", True) and not self._forzar_salida:
				if confirmar(self, _("¿Quieres salir de Ctrl+IA?"), _("Salir")) != wx.ID_YES:
					evento.Veto()
					return
		self._saliendo = True
		for temporizador in (self._temporizador_lista, self._temporizador_seguimiento, self._temporizador_buzon,
				self._temporizador_copias, self._temporizador_lectura, self._temporizador_palabras,
				self._temporizador_trabajando, self._temporizador_dictado):
			temporizador.Stop()
		for llamada in self._mas_tarde:
			llamada.Stop()
		self._mas_tarde.clear()
		self.poner_opcion("general.ultima_sesion", self.sesion_actual or "")
		self._guardar_geometria()
		try:
			self.parar_lanzador()
			self.gestor.cerrar_todo()
		except Exception:  # noqa: BLE001 - al salir se cierra lo que se pueda
			log.exception("Error al cerrar las conversaciones")
		self.tareas.apagar(espera=3.0)
		self.config.guardar()
		try:
			self.almacen.cerrar()
		except Exception:  # noqa: BLE001
			log.exception("Error al cerrar la base de datos")
		self._quitar_bandeja()
		log.info("Ventana principal cerrada.")
		self.Destroy()

	# ------------------------------------------------------------------
	# Segunda instancia y configuración
	# ------------------------------------------------------------------

	def _al_revisar_buzon(self, _evento: wx.TimerEvent) -> None:
		try:
			for orden in (self._instancia.recoger_ordenes() if self._instancia else []):
				if orden.orden in (ORDEN_MOSTRAR, ORDEN_ABRIR):
					self.restaurar()
				if orden.argumentos:
					self.abrir_archivos([Path(a) for a in orden.argumentos])
		except Exception:  # noqa: BLE001 - el temporizador late toda la sesión; no debe romperla
			log.exception("Error al atender las órdenes de otra instancia")

	def abrir_archivos(self, rutas: list[Path]) -> None:
		"""Una carpeta pasada al arrancar abre «Nueva sesión» con esa carpeta."""
		carpetas = [r for r in rutas if r.is_dir()]
		if carpetas:
			wx.CallAfter(self.accion_nueva_sesion, carpetas[0])

	def _al_cambiar_configuracion(self, clave: str, _antes: Any, despues: Any) -> None:
		if clave in ("anuncios.retardo_voz_ms", "anuncios.braille", "anuncios.braille_sin_voz"):
			avisos.aplicar_preferencias_voz()
		elif clave == "anuncios.sonidos":
			wx.CallAfter(lambda: self and self._elementos_menu["sonidos_activos"].Check(bool(despues)))
		elif clave.startswith("ventana."):
			self.preferencias_disposicion_cambiadas(clave, despues)
		elif clave == "lista.columnas":
			wx.CallAfter(self._recrear_lista_sesiones, False)
		elif clave.startswith("lista.") or clave.startswith("historial."):
			wx.CallAfter(self.refrescar_sesiones, True)
		elif clave == "mensajes.columnas":
			wx.CallAfter(self.recrear_lista_mensajes)
		elif clave.startswith("mensajes."):
			wx.CallAfter(self.recargar_mensajes)
		elif clave.startswith("lectura."):
			# Cambia cómo se escriben las filas: se repintan sin mover el foco.
			wx.CallAfter(self.mostrar_sesiones, False)
			wx.CallAfter(self._repintar_mensajes)

	# ------------------------------------------------------------------
	# Acciones generales (menús Herramientas y Ayuda)
	# ------------------------------------------------------------------

	def accion_preferencias(self) -> None:
		from app.ui.dialogo_preferencias import DialogoPreferencias

		dialogo = DialogoPreferencias(self, self.config, anunciar=avisos.anunciar)
		try:
			dialogo.ShowModal()
		finally:
			dialogo.Destroy()

	def accion_agentes(self) -> None:
		from app.ui.dialogos.agentes import DialogoAgentes

		dialogo = DialogoAgentes(self, self.gestor)
		try:
			dialogo.ShowModal()
		finally:
			# Si la ventana principal se cerró con el diálogo abierto, wx ya lo destruyó.
			if dialogo:
				dialogo.Destroy()
		if self and not self._saliendo:
			self.refrescar_sesiones(True)

	def accion_config_agentes(self) -> None:
		"""Editor de los archivos de configuración de los agentes (Ctrl+Mayús+W)."""
		from app.core.paths import ruta_datos
		from app.ui.dialogos.config_agentes import abrir

		fila = self.fila_de(self.sesion_actual) if self.sesion_actual else self.fila_seleccionada()
		carpeta = Path(fila.carpeta) if fila is not None and fila.carpeta and Path(fila.carpeta).is_dir() else None
		agente = fila.proveedor if fila is not None else ""
		abrir(self, carpeta, self.almacen.carpetas_recientes(), ruta_datos() / "backups" / "agentes", agente)

	def accion_reglas_antigravity(self) -> None:
		from app.ui.dialogos.reglas_antigravity import DialogoReglasAntigravity

		dialogo = DialogoReglasAntigravity(self, self.gestor.proveedor("antigravity"))
		try:
			dialogo.ShowModal()
		finally:
			dialogo.Destroy()

	def accion_acp_personalizados(self) -> None:
		from app.ui.dialogos.acp_personalizados import DialogoAcpPersonalizados

		dialogo = DialogoAcpPersonalizados(self, self.opcion("agentes.personalizados", []) or [])
		try:
			if dialogo.ShowModal() != wx.ID_OK:
				return
			agentes = dialogo.agentes
		finally:
			dialogo.Destroy()
		self.poner_opcion("agentes.personalizados", agentes)
		mostrar_mensaje(self, _("Lista guardada. Los cambios se aplican al reiniciar Ctrl+IA."), _("Agentes ACP personalizados"))

	def accion_gestor_skills(self) -> None:
		"""Herramientas, «Gestor de skills...» (Ctrl+Alt+G): el catálogo de skills con su SKILL.md."""
		from app.ui.dialogos.gestor_skills import abrir_gestor

		abrir_gestor(self, self.almacen, editor=str(self.opcion("agentes.editor_externo", "") or ""))

	def accion_equipos_ssh(self) -> None:
		"""Equipos por SSH: otros equipos donde pueden trabajar los agentes."""
		from app.ui.dialogos.equipos_ssh import DialogoEquiposSSH

		dialogo = DialogoEquiposSSH(self, self.opcion("agentes.equipos_ssh", []) or [])
		try:
			if dialogo.ShowModal() != wx.ID_OK:
				return
			equipos = dialogo.resultado_final()
		finally:
			dialogo.Destroy()
		self.poner_opcion("agentes.equipos_ssh", equipos)
		voz.hablar(_("Equipos guardados."))
		# Las sesiones de un equipo nuevo (o vuelto a marcar) aparecen sin esperar al siguiente repaso.
		self.gestor.leer_equipos_ya()
		self.refrescar_sesiones(True)

	def accion_carpeta_datos(self) -> None:
		from app.core.paths import ruta_datos

		os.startfile(ruta_datos())  # noqa: S606 - carpeta propia de la aplicación

	def accion_carpeta_registros(self) -> None:
		from app.core.paths import ruta_registros

		os.startfile(ruta_registros())  # noqa: S606 - carpeta propia de la aplicación

	def accion_diagnostico(self) -> None:
		filas, abierta = list(self._todas), self.sesion_actual or ""

		def crear() -> Path:
			from app.core import diagnostico
			from app.services import informe_fallo

			return diagnostico.generar_paquete(NOMBRE_APLICACION, APP_VERSION,
				datos=informe_fallo.recoger_entorno(self.gestor, filas, abierta))

		def hecho(ruta: Path) -> None:
			mostrar_mensaje(self, _(
				"Se ha creado el paquete de diagnóstico:\n{ruta}\n\nNo contiene tus mensajes ni tus claves. "
				"Se abrirá la carpeta para que puedas adjuntarlo."
			).format(ruta=ruta), _("Diagnóstico"))
			subprocess.Popen(["explorer", "/select,", str(ruta)])  # noqa: S603, S607 - Explorador de Windows con ruta propia

		avisos.anunciar(_("Preparando el paquete de diagnóstico..."))
		self.en_segundo_plano(crear, al_terminar=hecho)

	def accion_informar_fallo(self) -> None:
		"""Ayuda, «Informar de un fallo...»: los datos del equipo se recogen en un hilo, con el diálogo ya abierto."""
		from app.ui.dialogos.informar_fallo import DialogoInformarFallo

		filas, abierta = list(self._todas), self.sesion_actual or ""

		def recoger() -> str:
			from app.services import informe_fallo

			return informe_fallo.texto_entorno(NOMBRE_APLICACION, APP_VERSION,
				informe_fallo.recoger_entorno(self.gestor, filas, abierta))

		dialogo = DialogoInformarFallo(self, recoger, self.en_segundo_plano)
		try:
			dialogo.ShowModal()
		finally:
			dialogo.Destroy()

	def accion_manual(self) -> None:
		from app.ui.visor_ayuda import abrir_manual

		abrir_manual(self)

	def accion_teclas(self) -> None:
		from app.ui.visor_ayuda import abrir_teclas

		abrir_teclas(self, cambiadas=self.mapa_teclas.lineas_cambiadas())

	def accion_novedades(self) -> None:
		from app.ui.visor_ayuda import abrir_novedades

		abrir_novedades(self)

	def accion_ayuda_control(self) -> None:
		describir_control_enfocado(self)

	def accion_acerca_de(self) -> None:
		from app.ui.acerca_de import mostrar_acerca_de

		mostrar_acerca_de(self)

	def accion_invitar_cafe(self) -> None:
		"""Abre la página de donaciones del autor en el navegador."""
		import webbrowser

		from app.core.version import URL_DONACIONES

		if webbrowser.open(URL_DONACIONES):
			avisos.anunciar(_("Gracias. Se ha abierto la página de donaciones en el navegador."), interrumpir=True)
		else:
			mostrar_mensaje(self, _("No se pudo abrir el navegador. La dirección es: {url}").format(url=URL_DONACIONES),
				_("Invítame a un café"))

	def accion_buscar_actualizaciones(self) -> None:
		from app.services import actualizador

		if not actualizador.URLS_MANIFIESTO:
			mostrar_mensaje(self, _(
				"Esta copia de Ctrl+IA no tiene configurado un servidor de actualizaciones. "
				"Cuando haya una versión nueva, descárgala de la página donde obtuviste el programa."
			), _("Buscar actualizaciones"))
			return
		from app.ui import dialogo_actualizacion

		dialogo_actualizacion.comprobar_manualmente(self, actualizador.configuracion_por_defecto(APP_VERSION), avisos.anunciar)

	def accion_repetir_aviso(self) -> None:
		avisos.repetir_ultimo()

	def accion_historial_avisos(self) -> None:
		from app.ui.comun import hora_corta
		from app.ui.visor_ayuda import mostrar_documento

		lineas = [f"- {hora_corta(momento)}: {texto}" for momento, texto in reversed(avisos.historial())]
		texto = "# " + _("Historial de avisos") + "\n\n" + ("\n".join(lineas) or _("Todavía no hay avisos."))
		mostrar_documento(self, _("Historial de avisos"), texto, forzar_texto=True)

	def accion_silenciar(self) -> None:
		silencio = not voz.esta_silenciado()
		self._elementos_menu["silenciar"].Check(silencio)
		if silencio:
			# Se avisa ANTES de callar; después ya no se oiría. Se espera a que lo diga.
			voz.hablar(_("Voz de Ctrl+IA desactivada."), interrumpir=True, sincrono=True)
			voz.silenciar(True)
		else:
			voz.silenciar(False)
			voz.hablar(_("Voz de Ctrl+IA activada."), interrumpir=True)

	def accion_tareas(self) -> None:
		"""Abre las listas de la sesión en la página de tareas del agente."""
		self._abrir_listas("tareas")

	# ------------------------------------------------------------------
	# Sonidos
	# ------------------------------------------------------------------

	def accion_alternar_sonidos(self) -> None:
		activos = avisos.alternar_sonidos()
		self._elementos_menu["sonidos_activos"].Check(activos)
		avisos.anunciar(_("Sonidos activados.") if activos else _("Sonidos desactivados."), interrumpir=True)
		if activos:
			avisos.sonar("enviado")

	def accion_sonidos(self) -> None:
		from app.ui.dialogos.sonidos import DialogoSonidos

		dialogo = DialogoSonidos(self, self.config)
		try:
			dialogo.ShowModal()
		finally:
			dialogo.Destroy()

	def _al_evento(self, clave: str, evento: Any) -> None:
		"""Añade los sonidos de herramientas, archivos, turnos detenidos y sesiones en segundo plano."""
		tipo = str(getattr(evento.tipo, "value", evento.tipo))
		sonido = avisos.sonido_de_evento(tipo, evento.datos)
		if sonido:
			avisos.sonar(sonido)
		if tipo == "fin_turno" and clave != self.sesion_actual:
			# La respuesta de una sesión que no tienes abierta suena distinta (más suave).
			with avisos.sustituir_sonido("respuesta", "segundo_plano"):
				super()._al_evento(clave, evento)
			return
		super()._al_evento(clave, evento)
