# Novedades de Ctrl+IA

Cada versión tiene su apartado, de la más reciente a la más antigua. Los cambios se cuentan con palabras de quien usa el programa: qué puedes hacer y dónde.

## Versión 1.8.5 - 2026-12-20

### Novedades

- Herramientas, «Recuperar sesiones de Claude Code...»: busca las conversaciones de Claude Code que están en tu disco pero no salen en la lista y te deja recuperarlas. Son las que creaste en Ctrl+IA si perdiste su carpeta de datos (al borrar Ctrl+IA y volver a descargarlo, por ejemplo), las de otros programas y las de la app de Claude que la app ya no muestra (borradas en ella o perdidas al reinstalarla). Las marcas y eliges «Recuperarlas en Ctrl+IA», que las convierte en sesiones de Ctrl+IA con la misma conversación y todos sus mensajes, o «Abrirlas en la app de Claude», que hace que la app las vuelva a importar. También mira tus equipos por SSH.
- Organizar, «Ocultar varias sesiones...» y «Borrar varias sesiones de Ctrl+IA...»: marcas varias sesiones en una lista de casillas, con su origen y su carpeta, y las ocultas o las borras de una vez. En el menú contextual, «Marcar las que no tienen carpeta o cuya carpeta ya no existe» las marca de golpe. Ideal para limpiar la lista y empezar de cero.
- F5 dice cuántas sesiones se ven, cuántas te necesitan y cuántas trabajan; con una vista, categorías o un filtro, cuáles y cuántas de todas.
- Ver, «Ir a la sesión abierta en la lista» (Alt+Mayús+1): te lleva a la lista de sesiones, justo a la que tienes abierta.
- En Preferencias, Ctrl+1 a Ctrl+9 van directamente a cada pestaña.
- En las preguntas del agente con casillas puedes responder sin marcar ninguna: el agente recibe «Ninguna de estas».
- El manual explica cómo retomar lo que hiciste en la terminal de Claude Code, como con `/resume`.

### Arreglos

- Un turno que detienes con Control+punto ya no sube la sesión en la lista ni la marca con respuesta nueva.
- Si Codex tarda más de 20 segundos en detenerse, Ctrl+IA te lo dice para que vuelvas a pedírselo.
- Si eliges «Otra respuesta» en una pregunta del agente y dejas vacío su cuadro, Ctrl+IA te lo dice y te lleva a él, en vez de enviar la respuesta sin ella.
- Los avisos de mensajes en cola y de sesiones que coinciden con el filtro dicen bien el singular («1 sesión coincide»).

## Versión 1.8.4 - 2026-12-18

### Novedades

- «Nueva sesión», con Claude Code, tiene la casilla «Usarla también desde el móvil o claude.ai (control remoto)»: Ctrl+IA arranca Claude Code nada más crear la sesión, aunque no escribas nada, activa el control remoto y te dice su dirección, así que puedes usarla enseguida desde la app de Claude del móvil o desde claude.ai, con la carpeta, el modelo, el esfuerzo y los permisos que elegiste. Sigue en línea el tiempo de Preferencias, Agentes.
- «Nueva sesión en la app de Claude» tiene la misma casilla para «Cómo empezarla: Con Ctrl+IA»: la app de Claude recibe la sesión con el control remoto ya activado.

## Versión 1.8.3 - 2026-12-18

### Novedades

- Ver, «Filtrar las sesiones por categorías» (Ctrl+Alt+Mayús+V): una lista de casillas por agente, estado, origen, equipo y grupo, que se combinan; dice cuántas sesiones se verían, se suma a «Mostrar» y al filtro de texto, y se recuerda.
- En la lista de mensajes, 1, 2, 3 y 4 saltan a tu mensaje siguiente, a la respuesta siguiente del agente, a la acción siguiente y al aviso o error siguiente; con Mayús, al anterior.
- Ayuda, «Acerca de los modelos de los agentes»: los modelos de cada agente instalado, la versión que hay detrás de cada nombre, para qué sirve cada uno y qué esfuerzos admite, en una página con encabezados. En «Nueva sesión» y en «Opciones de la sesión», Ctrl+H sobre «Modelo» explica el elegido.
- Con control remoto, Claude Code sigue en línea tras cada respuesta (3 horas de fábrica, en Preferencias, Agentes) para que le escribas desde claude.ai o el móvil, con un máximo de sesiones en línea a la vez. Control+punto en una sesión parada que sigue en línea la desconecta.
- «Ejecutar como agente de Claude Code» en «Nueva sesión»: la sesión entera es uno de tus agentes de Claude Code, de tus complementos o de los suyos.
- Desde la lista de sesiones, «Abrir en la app de Claude con opciones» (Ctrl+Alt+Mayús+O, en Archivo y en el menú contextual) abre la sesión de Claude elegida con el diálogo de «Nueva sesión en la app de Claude», con su carpeta y su conversación ya puestas, para elegir el escritorio virtual.
- Herramientas, «Lanzador de proyectos para el móvil»: carpetas en las que puedes empezar sesiones de Claude Code desde la app del móvil o claude.ai/code, que trabajan en este equipo mientras Ctrl+IA esté abierto.
- «Límites de uso de tus cuentas» dice el nombre comercial de tu plan de Claude con su nivel, por ejemplo «Ultra (Max 20x)», y traduce los consejos de «Qué está gastando tu límite».

### Arreglos

- Con Claude, «Límites de uso de tus cuentas» ya no pierde el apartado «Qué está gastando tu límite», y si no hay una ventana de 5 horas en marcha lo explica en vez de decir que tu cuenta no la tiene.

## Versión 1.8.2 - 2026-12-18

### Novedades

- Archivo, «Nueva sesión en la app de Claude» (Ctrl+Alt+D): eliges la carpeta y, si ya tiene conversaciones de Claude (de la app, de la terminal o de Ctrl+IA), se propone seguir la más reciente con todo lo que Claude recuerda; si no, empiezas una nueva. La nueva se abre en la app con la carpeta y tu primer mensaje ya puestos, o la empieza Ctrl+IA con el modelo, el esfuerzo y los permisos que elijas y la pasa a la app cuando Claude contesta. Eliges la ventana principal de Claude o una nueva (la app solo la abre en blanco) y, si tienes varios escritorios virtuales de Windows, en cuál quieres la ventana y si vas a él.
- Con Claude Code, la lista de modelos llega en vivo al abrir «Nueva sesión» y «Opciones de la sesión», sin enviar nada, y cada nombre dice la versión que hay detrás, por ejemplo «Opus (el más capaz), ahora Opus 5.5».
- «Esfuerzo» ofrece solo los niveles que admite el modelo elegido, con Claude Code y con Codex, y conserva el que tenías al cambiar de modelo si el nuevo lo admite.
- Claude Code sigue abierto mientras dura una vigilancia que Claude empezó con su herramienta Monitor (unos minutos, una hora o toda la sesión), y Ctrl+IA te dice qué vigila.
- En claude.ai y en la app del móvil, las sesiones con control remoto llevan « (Ctrl+IA)» detrás del título, para distinguirlas de las de otros programas.
- «Límites de uso de tus cuentas» (Ctrl+Mayús+Y) dice tu plan de Claude, también si es Max 5x o Max 20x, y al final el contexto de la sesión abierta: porcentaje usado, lo que va, lo que queda y el modelo.
- Con Codex en los modos que escriben, el agente puede pedirte más permisos cuando los necesita (su herramienta para pedir permisos queda activada).

### Arreglos

- Con Claude Code, el aviso del fin de una orden que llega justo después de la respuesta ya no abre un turno vacío.

## Versión 1.8.1 - 2026-12-06

### Novedades

- Agentes en un Windows por SSH: en Herramientas, «Equipos por SSH», el «Sistema del otro equipo» puede ser Windows, además de macOS y Linux. El otro Windows necesita el «Servidor OpenSSH» de Características opcionales. Las carpetas se escriben como C:\Users\ana\proyectos\web o ~\web. Funcionan como en un Mac: las sesiones nuevas, «Comprobar», las sesiones que ya tiene ese equipo en la lista y la consola. Como en este equipo, Ctrl+IA nunca arranca allí un lanzador .cmd de npm: usa el programa .exe al que llama, o node con su script.
- Control remoto automático de Claude Code: si en Claude Code tienes activada «Enable Remote Control for all sessions» (en su /config), o lo decide tu organización, cada sesión de Claude Code de Ctrl+IA lo activa sola y te lo dice; la sigues desde claude.ai o la app del móvil. En Preferencias, Agentes, «Control remoto de Claude Code al empezar cada sesión» eliges «Como diga Claude Code», «Siempre» o «Nunca». Si lo quitas en una sesión, esa sesión no lo vuelve a activar sola.
- Más avisos de Claude Code: sus advertencias (un hook que bloquea tu mensaje, una configuración que no se aplica...), que vienen en inglés; cuándo el modelo se niega a responder y Claude sigue con otro, o no hay con cuál; «El modo automático está comprobando si la acción es segura…» y por qué se paró si no pudo; si el modo rápido está activo, que se cobra siempre en créditos de uso; y cuándo Claude consulta a su asesor, avisando si es Fable.
- Las skills y los comandos que llegan con la sesión ya empezada, por ejemplo de un servidor MCP, aparecen en Ctrl+/ sin reiniciar.
- Mensajes de otras sesiones de Claude y de canales: Ctrl+IA dice quién te escribe y qué. Si Claude Code lo retiene, te pregunta si entregarlo a Claude, entregar también los siguientes de tus sesiones (o de cualquiera) o descartarlo, con el mensaje a la vista. Lo que pasa la conversación entre sesiones le llega a Claude marcado como no escrito por ti.
- Sesión, «Pasar a segundo plano lo que está en marcha» (Ctrl+Alt+Mayús+A), con Claude Code: las órdenes y los subagentes que hacen esperar al turno siguen en segundo plano y Claude continúa sin ellos, como Ctrl+B en su terminal.
- La lista de modelos de Claude Code ofrece también los demás que Claude Code da a tu cuenta: versiones concretas, «opusplan» y los de tu organización.
- Ver, «Cuántas sesiones te necesitan o trabajan» (Ctrl+Alt+Mayús+T): dice, sin moverte de donde estás, qué sesiones te necesitan, cuáles trabajan y cuántas tienen mensajes sin leer.
- En la lista de sesiones, Ctrl+Alt+U lee la última respuesta de la sesión elegida aunque no la tengas abierta.
- «Límites de uso de tus cuentas» (Ctrl+Mayús+Y) dice, con Claude, cuántos créditos de uso te quedan, cuánto llevas gastado este mes y tu tope, o que se te han acabado.
- La columna «Último mensaje» de la lista de sesiones ya no lee asteriscos, almohadillas ni código: un bloque de código se dice «Bloque de código».

### Arreglos

- «Enviar ahora» con Claude Code ya no mata las órdenes ni los subagentes en marcha: siguen en segundo plano.
- En una petición de permiso, Intro con el foco en el «Detalle» pulsa la opción inofensiva, como en el resto del diálogo; antes no hacía nada.
- Al contestar escribiendo a una pregunta del agente, Intro envía tu respuesta; antes pulsaba «No responder» y se perdía lo escrito.
- Ctrl+Mayús+A sin nada pendiente te recuerda que, si el agente te preguntó algo en su respuesta, le contestas en el cuadro de respuesta.
- «Servidores MCP de la sesión» sin ninguno explica cómo añadirlos.
- Con Codex, una herramienta de un servidor MCP que falla sin dar un error se marca como fallida.
- Si un agente se cierra porque Windows se apaga o se reinicia, o por un fallo grave, el aviso lo dice con palabras además del código.

## Versión 1.8.0 - 2026-11-29

### Novedades

- Ctrl+IA en inglés: todo el programa está ya traducido, con sus menús, diálogos, avisos, la voz y los mensajes de los agentes. Se elige en Preferencias, General, «Idioma de la interfaz» («Automático» sigue el idioma de Windows) y se aplica al reiniciar. El manual (F1), la lista de teclas (Ctrl+F1) y las novedades salen también en ese idioma, y lo que Ctrl+IA le dice al agente va en el idioma elegido, para que te conteste en él. Las acciones y los cambios de archivos de la lista de mensajes («Ejecutar orden», «Archivo modificado», «Resultado») se ven traducidos, también en tus conversaciones de antes.
- Si un límite de uso de tu cuenta corta la respuesta de Claude Code o de Codex, Ctrl+IA guarda tu mensaje y lo vuelve a enviar solo cuando el límite se reinicia, y te dice a qué hora. Lo cancelas con Control+punto o enviando otra cosa en esa sesión. Se desactiva en Preferencias, Agentes.
- Con Claude Code, Fable solo aparece en la lista de modelos si tu plan de Claude lo incluye (Max o Ultra). Si tu plan no lo incluye, Ctrl+IA no envía nada con Fable y te lo explica, en vez de dejar que cada mensaje se cobre en créditos de uso.
- Si un turno con Fable empieza a cobrarse en créditos de uso, Ctrl+IA lo detiene y te avisa. Desde entonces te pregunta antes de cada mensaje con Fable si lo envías con créditos de uso, cambias de modelo o cancelas (lo que hace Intro). Los mensajes en cola, las preguntas aparte y las conversaciones entre sesiones nunca se mandan con créditos.
- Nueva opción en Preferencias, Agentes: «Detener Claude cuando empiece a gastar créditos de uso», para hacer lo mismo con cualquier modelo.
- En el plan de Claude hay una opción nueva, «Aprobar sin empezar todavía»: el plan queda aprobado pero Claude no cambia nada hasta que se lo pidas. En una conversación entre sesiones, la conversación espera a que decidas.
- Mensajes sugeridos: con la opción nueva «Poner en el cuadro de respuesta el siguiente mensaje que sugiera Claude» (Preferencias, Agentes), lo que Claude Code sugiere decirle a continuación aparece seleccionado en el cuadro de respuesta vacío: escribe encima para cambiarlo o envíalo con Control+Intro.
- Ctrl+IA les dice a Claude Code y a Codex lo que no tienen en Ctrl+IA (el uso del ordenador, el panel del navegador de sus aplicaciones, Codex Cloud) para que no te manden a activarlo, y a Claude, si Chrome está activado o cómo activarlo aquí.
- Importar conversaciones de VoLlama: Archivo, «Importar sesiones...» abre también sus archivos .json. Cada una entra como sesión de solo lectura con el nombre del archivo como título, sus instrucciones, tus mensajes y las respuestas, y la sigues con «Continuar aquí» con el agente que quieras. El razonamiento y las herramientas no se traen, y se avisa.
- Suena un golpecito suave al llegar al principio o al final de una lista con las flechas, Inicio o Fin, en la lista de sesiones, la de mensajes y las demás listas. Suena una vez por pulsación y se desactiva en Herramientas, «Sonidos...».
- «Acerca de Ctrl+IA» dice de qué compilación es tu copia (por ejemplo, «Compilación: commit 1a2b3c4 de main, 2026-11-29»), y el informe de «Informar de un fallo» también lo lleva.
- Con Ollama, los archivos de texto adjuntos se leen en cualquier codificación habitual: los guardados como «Unicode» (UTF-16) en el Bloc de notas ya no se rechazan por no ser texto, y los acentos y las eñes de los guardados con la codificación de Windows ya no salen estropeados.
- «Límites de uso de tus cuentas» (Ctrl+Mayús+Y) dice, con Codex, cuántos reinicios guardados del límite tiene tu cuenta de ChatGPT y cuándo caduca el primero.

### Arreglos

- Ctrl+IA ya no se cierra de golpe en algunos equipos al arrancar tras una actualización. Pasaba al anotar en el registro de fallos un aviso de Windows que el propio sistema resuelve solo (el que se produce cuando el lector de pantalla consulta la ventana en mal momento).
- Si la vista con formato del visor deja de funcionar (páginas en blanco y Escape que no cierra), Ctrl+IA lo nota en unos segundos, muestra lo mismo como texto y lo avisa. Hasta reiniciar Ctrl+IA, todo se abre como texto.
- Al entrar en el visor con formato, el lector de pantalla ya no dice «wxWebView»: dice el título del documento.
- Más seguridad al abrir los archivos que nombra una respuesta: ya no se abren con su programa los que acaban en un punto o un espacio («programa.exe.»), que Windows abriría igualmente como programas, ni otros tipos que se ejecutan al abrirlos (accesos a sitios web, temas de escritorio, conexiones a Escritorio remoto, aplicaciones de Java y scripts de Ruby, Perl, PHP o Bash, entre otros).
- Mayús+Intro en el cuadro de respuesta ya no mete un carácter raro que le llegaba al agente: ahora empieza una línea nueva, igual que Intro.
- Con «Dejar que Claude use Chrome» desactivada, Claude Code arranca de verdad sin Chrome, aunque su propia configuración lo tenga activado.
- Los límites de Claude se llaman por su nombre: «el límite semanal de Fable» y «el límite de los créditos de uso», en vez de «la semana con el uso adicional» y «el uso adicional».
- Al cerrar Ctrl+IA ya no se ejecutan tareas pendientes de la ventana que ya se estaba cerrando.

## Versión 1.7.2 - 2026-11-28

### Arreglos

- Con Claude Code, una sesión en la que has dado muchos permisos «durante esta sesión» (sobre todo a órdenes largas de PowerShell o Bash) ya no deja de funcionar con el error «No se pudo iniciar Claude Code: [WinError 206] El nombre del archivo o la extensión es demasiado largo». Cuando no caben en la orden con la que se abre Claude Code, esos permisos y las instrucciones de la sesión se le pasan en un archivo, y la sesión sigue igual, sin perder ninguno.

## Versión 1.7.1 - 2026-11-28

### Novedades

- Si Ctrl+IA está dentro de OneDrive (o de Dropbox, Google Drive u otra carpeta que se sincroniza con la nube), te avisa una vez y te explica cómo moverlo a otro sitio sin perder nada. Esas carpetas bloquean los archivos mientras los suben y estropean las actualizaciones.

### Arreglos

- Apagar o reiniciar Windows con Ctrl+IA abierto ya no se queda esperando por la pregunta «¿Quieres salir?» ni hace que Windows cierre el programa de golpe. Ahora Ctrl+IA se cierra solo y en orden: detiene los agentes, guarda la configuración y la sesión siguiente ya no dice que la anterior no terminó bien.
- Si una actualización cierra Ctrl+IA mientras tienes abierto un diálogo, como «Agentes instalados», ya no sale un error al cerrarse.
- Al instalar una actualización, la copia de los archivos espera más a los que un antivirus o la sincronización tienen bloqueados un momento, para que no se quede a medias.
- Buscar actualizaciones ya no se para con «Acceso denegado» cuando un intento anterior de actualizar dejó a medias su carpeta en data\temp\actualizacion y Windows no deja borrarla (por ejemplo, después de tener Ctrl+IA en OneDrive). Ahora se borra aunque tenga archivos o carpetas de solo lectura y, si aun así no se puede, se aparta y se borra en el siguiente arranque. Si ni eso es posible, el mensaje dice qué carpeta borrar a mano.

## Versión 1.7.0 - 2026-11-19

### Novedades

- Importar conversaciones de BasiliskLLM: Archivo, «Importar sesiones...» abre también sus archivos .bskc, y puedes elegir varios a la vez. Cada una entra como sesión de solo lectura, con sus instrucciones, tus mensajes y las respuestas, y la sigues con «Continuar aquí» con el agente que quieras.
- Importar un paquete de sonidos: en Herramientas, «Sonidos...», «Importar un paquete de sonidos...» (Alt+I) instala en tu carpeta propia los WAV de un ZIP que se llamen como un sonido de Ctrl+IA, te dice cuáles no ha usado y te ofrece pasar al esquema «Propio».
- Nueva opción en Preferencias, Agentes: «Dejar que las órdenes de Codex usen Internet sin salir de la carpeta». Así funcionan npm install, pip install o git push en los modos que escriben en la carpeta, y Codex sigue sin poder tocar archivos fuera de ella.
- «Uso y límites» (Ctrl+Mayús+U) separa, con Claude Code, el coste equivalente de la última respuesta y el acumulado de toda la sesión, con coma decimal.

### Arreglos

- Las preguntas que el agente escribe en su respuesta ya se pueden contestar bien con Ctrl+Mayús+A. Antes, si ponía las opciones en una lista («1. SQLite 2. PostgreSQL») o hacía varias preguntas seguidas, el diálogo solo mostraba «Otra respuesta» y el campo para escribir, sin poder elegir con las flechas, y solo salía la última pregunta. Ahora cada opción se elige con las flechas (también las que pone justo antes de preguntar «¿Cuál prefieres?») y salen todas las preguntas, cada una con sus opciones.
- Una pregunta sin opciones ya no muestra una lista con un único elemento: se contesta escribiendo en su campo. Y al escribir en «Tu otra respuesta» queda elegida «Otra respuesta» sin tener que bajar a ella.
- Claude Code admite siempre una respuesta escrita en sus preguntas, también cuando trae opciones.
- El coste que se mostraba como «del turno» con Claude Code era en realidad el acumulado de la sesión.
- Codex ya no deja sin Internet a sus órdenes cuando su configuración se lo permite y la sesión tiene más carpetas de trabajo o cambias de modo.
- Las conversaciones hechas en Codex con otro proveedor de modelos (por ejemplo, uno local) ya no se mandan a ChatGPT al continuarlas, bifurcarlas, reintentarlas o preguntar aparte.
- Las listas de los diálogos («Más carpetas de trabajo», los elementos de la configuración de los agentes, los destinos de «Reenviar»...) leen cada fila una sola vez y, si están vacías, lo dicen («No hay más carpetas») en vez de «desconocido».
- Si la última sesión de la vista desaparece (archivada u ocultada desde fuera) con el foco en la lista, se dice «No hay sesiones en esta vista».
- El título de la ventana sigue los cambios de nombre de la sesión abierta que llegan de fuera (el título automático del agente, otra aplicación), y ya no se repite cuando no cambia.
- Un «&» en el nombre de un grupo se ve tal cual en Ver, Mostrar.
- Abrir una consola de PowerShell (instalar o actualizar un agente, actualizar Ctrl+IA) ya no falla si arrancaste Ctrl+IA desde PowerShell 7.

## Versión 1.6.0 - 2026-11-14

### Novedades

- Atajos de teclado a tu gusto: Herramientas, «Atajos de teclado...». Elige tu propia tecla para cualquier acción de los menús, quítale la suya o vuelve a la de fábrica, una a una o todas a la vez. En «Cambiar tecla» solo tienes que pulsar la combinación: te dice al momento si nadie la tiene, qué acción la perderá o por qué no se puede usar. Los cambios valen al momento, sin reiniciar.
- Ctrl+IA no te deja elegir teclas que estropearían algo: las que usa para enviar, moverte o copiar, las de tu lector de pantalla, las de edición ni un Ctrl+Alt que con tu teclado escriba un carácter (AltGr: €, @, #...). Siempre te dice el motivo.
- Buscar una acción: Ayuda, «Buscar una acción...» (Ctrl+Mayús+F10). Escribe parte del nombre de cualquier acción, en cualquier orden y sin preocuparte de las tildes, o su tecla, y pulsa Intro para hacerla. Flecha abajo baja a los resultados, que dicen la tecla y el menú de cada una; las que usas a menudo salen primero.
- La lista de teclas (Ctrl+F1) empieza por «Tus atajos cambiados» cuando has cambiado alguno.
- Actividad en segundo plano (Sesión, Ctrl+Alt+A): los subagentes y las órdenes que el agente deja trabajando aparte, en vivo, cada uno con su estado, sus cifras, lo que hace ahora, cada paso que da y su resumen. Se pone al día sola sin moverte y Suprimir detiene la tarea elegida. Suena y se dice cuándo empieza y termina cada una.
- Preguntar aparte (Sesión, Ctrl+Alt+S), con Claude Code y Codex: una pregunta rápida sobre la sesión que no se añade a ella, incluso mientras el agente trabaja. El agente no puede cambiar nada al contestarla, y puedes repreguntar.
- Compactar la conversación cuando quieras (Sesión, Ctrl+Alt+K), con Claude Code y Codex.
- Bifurcar o reintentar desde un mensaje (Archivo y menú contextual del mensaje), con Claude Code y Codex: una sesión nueva que recuerda la conversación solo hasta ese punto. Al reintentar, tu mensaje vuelve al cuadro de respuesta para cambiarlo. La original no cambia.
- Vistas de la lista de mensajes (Ver, «Vista de los mensajes», F11 y Mayús+F11): todo, la conversación, solo las respuestas, solo lo tuyo, las acciones o los errores y avisos, sin perder el sitio.
- F12 y Mayús+F12 saltan a la respuesta siguiente o anterior del agente; Ctrl+Alt+U lee la última respuesta sin moverte y Ctrl+Alt+C la copia.
- Ver, «Leer la conversación entera como una página» (Ctrl+Alt+L): cada mensaje es un encabezado, para saltar de uno a otro.
- Las respuestas se leen sin las marcas de formato (almohadillas, asteriscos, barras de las tablas, direcciones de los enlaces) y, si quieres, con «Bloque de código.» en lugar del código (Preferencias, Anuncios).
- Nueva opción para oír la respuesta por frases mientras el agente la escribe, sin esperar a que termine (Preferencias, Anuncios; desactivada de fábrica).
- Si el agente termina su respuesta preguntándote algo en vez de usar su herramienta de preguntas, la sesión pasa a «Te necesita» y Ctrl+Mayús+A abre la pregunta; lo que contestes le llega como tu siguiente mensaje. No cuentan los ofrecimientos de seguir («¿Quieres que ejecute las pruebas?»).
- Lo que dictas con Windows+H en el cuadro de respuesta se lee al dejar de dictar.
- Sonidos nuevos: un latido suave cada pocos segundos mientras el agente trabaja, problema del servicio del agente, y empieza o termina un subagente o una orden en segundo plano.
- Pulsar una notificación de Windows de Ctrl+IA te lleva a la sesión que avisó.
- Uso y límites (Ctrl+Mayús+U), con Claude Code: en qué se va el contexto, parte por parte.
- Aviso importante si Claude Code empieza a gastar uso adicional de pago.
- Los errores guardan lo que dijo el agente tal cual: el visor del mensaje lo muestra al final, en «Detalle técnico».
- Servidores MCP de la sesión (Ctrl+Alt+M): Ctrl+D desactiva o activa un servidor solo en esta sesión, sin tocar la configuración del agente; Ctrl+Mayús+D lo hace en la configuración, preguntando antes. Iniciar sesión abre la página en el navegador cuando el agente la da.
- Seguir una sesión de Claude Code desde claude.ai o el móvil: Sesión, «Seguir en claude.ai (control remoto)...».
- Retirar de la cola un mensaje que aún no ha salido: Suprimir sobre él en la lista de mensajes; vuelve al cuadro de respuesta.
- Adjuntar arrastrando archivos desde el Explorador a la ventana, y quitar un solo adjunto con Ctrl+Mayús+F, «Quitar uno...».
- Estado del turno (Ctrl+Mayús+T) dice cuánto duró el último turno, qué subagentes y órdenes siguen en marcha y cuántas peticiones ha decidido Codex con su revisión automática.
- Al salir, si el cuadro de respuesta tiene algo escrito sin enviar, Ctrl+IA te avisa.
- Sin lector de pantalla, la tecla Control calla la voz de Windows de Ctrl+IA.
- Instrucciones de la sesión y más carpetas de trabajo, en «Nueva sesión» y «Opciones de la sesión», con Claude Code y Codex: lo que el agente debe tener en cuenta en toda la sesión (hasta 8.000 caracteres) y otras carpetas donde puede trabajar (nunca una unidad entera).
- Preferencias, General, «Carpeta base de proyectos»: en «Nueva sesión» basta con escribir el nombre del proyecto. También admite «~» y una ruta pegada entre comillas, y si la carpeta no existe, Ctrl+IA ofrece crearla.
- La copia aislada de «Nueva sesión» puede empezar en lo que tiene la carpeta, en la última versión de la rama principal de origin, o usar una rama que ya existe, tuya o de origin.
- «Agentes instalados»: columna «Versión disponible» (los agentes instalados con npm) y acción «Actualizar…», que abre en una consola `claude update`, `agy update` o `npm install -g` según cómo esté instalado, y nunca con una sesión de ese agente trabajando.
- «Lo que el agente sabe de ti»: editar el archivo ahí mismo (F2, Ctrl+S guarda, con copia previa), añadir y borrar memorias de Claude Code y crear subagentes de Claude Code o de Codex, sin sustituir nunca nada.
- «Listas de la sesión» tiene dos páginas nuevas: «Aprobaciones» (lo que decidió la revisión automática de Codex, con su motivo) y «Cambios sin confirmar en git» (los archivos que git ve cambiados o nuevos, también lo cambiado con órdenes de la terminal, con sus líneas).
- Claude Code: avisos de cuándo empieza a compactar y cómo acaba (con las cifras), de cuándo cambia de modo por su cuenta (la sesión lo recuerda), de los problemas de su servicio con el motivo en palabras, de cuándo sigue con otro modelo y de lo que guarda en su memoria. Si llegas a un límite de uso, dice cuál y cuándo se reinicia, y ahora ve todas las ventanas de límite.
- Claude Code: si un subagente pide permiso, la petición dice qué subagente es. Al detener el turno con Ctrl+. se detienen también los subagentes.
- Claude Code: el razonamiento se guarda y se muestra (con la opción de Preferencias, Mensajes), también al abrir sesiones de la terminal o de la app.
- Claude Code: cambiar el modelo se aplica al momento, sin reiniciarlo. Si no acepta un modo de permisos, se dice y la sesión vuelve al anterior.
- Claude Code: los avisos de las acciones son más cortos: solo el nombre del archivo y, en las ediciones, cuántas líneas se añaden y se quitan.
- Codex: comandos `/compact`, `/plan`, `/memories on|off` y `/goal` (también en Ctrl+/), y sus skills de la carpeta como `$nombre`.
- Codex: mensajes de más de 32.000 caracteres: Ctrl+IA se los entrega en un archivo temporal que se borra al terminar la respuesta.
- Codex: «Servidores MCP de la sesión», los comandos de sesión, bifurcar, preguntar aparte y la actividad en segundo plano (con la salida de las órdenes según llega) funcionan también con Codex.
- Codex: «Permitir … con cualquier argumento» funciona también cuando Codex ejecuta la orden dentro de PowerShell; la regla queda atada a ese PowerShell.
- Codex: si una conversación ya no existe en Codex, Ctrl+IA lo dice claramente. La lista incluye también las de `codex exec` y otros proveedores.
- Preferencias, Agentes: «Pedir a Claude que pregunte con su herramienta de preguntas» y, experimental, «Dejar que Codex pregunte con su herramienta también fuera del modo Plan» (las dos, desactivadas).
- Command Code se suma a los agentes ACP conocidos (Preferencias, Agentes, «Mostrar otros agentes ACP conocidos»).

### Arreglos

- Claude Code: los subagentes y las órdenes en segundo plano ya no se cortan a los 10 o 20 minutos; el turno espera a que acaben y, si Claude Code se cierra con alguno a medias, lo dice.
- Claude Code: cambiar el estilo de las respuestas, las skills o las instrucciones a mitad de conversación no tenía efecto; ahora sí.
- Claude Code: el aviso de compactación no decía cuánto contexto se había liberado.
- Codex: las peticiones de permiso de sus subagentes se denegaban sin preguntarte; ahora te llegan.
- Codex: «Buscar en todas las sesiones», el informe de sesiones y restaurar desde una copia apenas veían conversaciones de Codex, porque las versiones nuevas las guardan en bases de datos; ahora las leen (sin cambiar nada).
- La letra de acceso de un campo desactivado de «Nueva sesión» u «Opciones de la sesión» ya no te lleva al campo siguiente.
- NVDA ya no lee de golpe, al abrir un diálogo, las etiquetas de los campos con un nombre más completo, y una lista sencilla ya no se lee dos veces al llegar a ella con Tab.

### Mejoras

- Lo que Codex permite solo con su revisión automática ya no llena la conversación ni se anuncia uno a uno: se ve con «Mostrar las herramientas» (Ctrl+T) y el Estado del turno da los recuentos. Lo que no permite se dice siempre, una vez y sin cortar lo que estés oyendo.
- Si tu lector de pantalla se reinicia, Ctrl+IA vuelve a hablar por él solo.
- Al arrancar se borran los restos de copias de seguridad abiertas que pudo dejar un cierre a medias.

## Versión 1.5.3 - 2026-11-01

### Novedades

- Sesión, «Servidores MCP de la sesión...» (Ctrl+Alt+M), con Claude Code: el estado de ahora de tus servidores MCP y conectores, cuántas herramientas tiene cada uno, de dónde viene y por qué falla. Desde ahí los reconectas, los activas o desactivas e inicias sesión en ellos, sin salir de Ctrl+IA.
- Preferencias, Agentes, «Tiempo máximo para conectar cada herramienta MCP de Claude» (Alt+X): 10 o 30 segundos (de fábrica), 1, 2 o 5 minutos.
- «Herramientas del agente» (Ctrl+Alt+H) con Claude Code da el estado de ahora de los servidores, con el motivo, y no el de cuando empezó la respuesta.
- Preferencias, Anuncios, «Hablar con la voz de Windows cuando no hay lector de pantalla» (Alt+W): si ves la pantalla y no usas lector, desmárcala para usar Ctrl+IA en silencio. Sin lector, Ctrl+IA leía en voz alta las respuestas y los avisos. Con ella apagada todo queda en pantalla, y los avisos importantes y la ayuda de Ctrl+H salen en un cuadro. No afecta a NVDA, JAWS ni a ningún otro lector.
- Informar de un fallo: Ayuda, «Informar de un fallo...» prepara un informe con lo que ha pasado, lo que esperabas y los pasos, y enseña exactamente lo que se incluirá antes de enviarlo. Lleva las versiones, cada agente (versión, si la sesión está iniciada y cómo está instalado), cuántas sesiones hay de cada tipo y el estado de los servidores MCP de la sesión abierta, sin tu cuenta, tus rutas, los títulos de tus sesiones, tus mensajes ni la orden o la dirección de los servidores. «Copiar» lo deja en el portapapeles y «Abrir una incidencia en GitHub» lo abre en el navegador para que lo envíes tú.
- Exportar muchas sesiones a archivos sueltos: Archivo, «Exportar varias sesiones...» tiene ahora «Formato» y «Carpeta de destino» para guardar cada sesión en su propio archivo Markdown, HTML o de texto. Se hace en segundo plano y te dice por dónde va. Nunca sustituye nada (si el nombre existe, el archivo nuevo lleva un número), una sesión que falla no detiene las demás y al acabar hay un resumen.
- Comandos de sesión en Claude Code: los comandos y habilidades pensados para la app de escritorio de Claude, como /wrap, tienen ahora las herramientas que necesitan. Claude puede ver la lista de tus sesiones y, pidiéndote permiso, buscar en ellas, leer sus mensajes y ocultar las de Ctrl+IA. Las sesiones de otros programas y las importadas siguen siendo de solo lectura. Van con la opción «Dar a los agentes las herramientas de Ctrl+IA».
- El paquete de diagnóstico lleva también los datos de tus agentes y cuántas sesiones tienes, sin nada personal.
- Enviar la respuesta a otra sesión (Ctrl+Alt+R): la lista termina en «Nueva sesión...», que abre ese cuadro con la respuesta como primer mensaje para elegir el agente, la carpeta y el modo. Propone el agente y la carpeta de la sesión de origen.
- Enviar la respuesta a otra sesión: una casilla nueva arranca con ella una conversación automática entre las dos sesiones, también con una sesión nueva. Contesta primero la que la recibe, y lo que añadas detrás de la respuesta le llega como palabras tuyas. Si no se puede, la casilla dice por qué.
- Conversación automática entre sesiones: cada respuesta pasa con la lista de archivos que cambió ese turno, para que quien revisa sepa qué mirar.
- Conversación automática entre sesiones: se para sola si las respuestas se repiten o si los agentes solo se dan las gracias, y dice por qué.
- Conversación automática entre sesiones: con la opción «Aprobar cada relevo a mano», cada respuesta espera a que la veas con Ctrl+Alt+Mayús+E: puedes seguir, cambiarla o parar.
- Conversación automática entre sesiones: plantillas de constructor y revisor, segunda opinión, debate y plan y ejecución, que rellenan las instrucciones de las dos sesiones. No cambian sus permisos.
- Conversación automática entre sesiones: antes de empezar, Ctrl+IA comprueba tus límites de uso, sin gastar cuota, y te pregunta si alguno está cerca.
- Conversación automática entre sesiones: mientras hablan puedes dirigirte a una con «@Codex ...», «@ambos ...» o «Codex, ...». Ese mensaje va aparte: su contestación no se pasa a la otra sesión y no cuenta como turno.
- Conversación automática entre sesiones: lo que se han dicho ya no se pierde al cerrar. Ctrl+Alt+Mayús+C muestra la última, y «Conversaciones entre sesiones guardadas» (menú Sesión) las reúne para leerlas o borrarlas. Si borras una de las dos sesiones, se borra también su conversación guardada.

- Copias de seguridad, en Herramientas, «Copias de seguridad». «Hacer una copia ahora...» (Ctrl+Alt+B) guarda en un solo .zip el historial, la memoria y los ajustes de Claude Code, Codex, Gemini CLI y Antigravity, y tus datos de Ctrl+IA, por si pierdes o cambias de equipo. Nunca lleva inicios de sesión ni claves de los agentes. Se hace en segundo plano, con el avance en la barra de estado, y se relee entera antes de darla por buena; «Detener la copia en curso» no deja nada a medias.
- Las copias se pueden cifrar con una frase (AES-256, también los nombres de los archivos). 7-Zip las abre si la frase no lleva ñ ni tildes. La frase no se guarda en la copia: si la olvidas, no se puede abrir.
- «Programar copias...»: cada día o cada semana, cuántas conservar y en qué carpeta, con la frase protegida por Windows para tu cuenta. Ctrl+IA lo mira al abrirse y cada diez minutos, y la hace sin molestar; si falla, te lo dice como mucho una vez al día. Solo borra las antiguas de este equipo, y tras una copia completa.
- «Comprobar una copia...» relee una copia y dice si está entera.
- «Restaurar desde una copia...»: eliges con casillas qué sesiones de Ctrl+IA, Claude Code, Codex y Gemini CLI vuelven, como importadas de solo lectura, con sus grupos y su marca de oculta. Restaurar otra vez las actualiza, no las duplica, y nunca se tocan los archivos de los agentes.
- Chats conservados: Claude Code borra sus conversaciones antiguas (30 días de fábrica), y ahora Ctrl+IA guarda una copia de las de la terminal, la app y Cowork, poco a poco y sin frenar nada. Si el original desaparece, la sesión sigue en la lista, con el origen «copia conservada», y se puede leer, buscar, exportar y continuar en una sesión nueva. Se desactiva en Preferencias, Historial, que también dice cuánto guarda cada agente.
- Añadir al turno en marcha (Ctrl+Alt+Intro) con Claude Code: ahora te avisa cuando Claude recoge tu mensaje y, si ya había terminado, te dice que está respondiendo a él.
- Codex: dos modos de permisos nuevos, «Solo lectura, con revisión automática» y «Carpeta del proyecto, con revisión automática». Lo que Codex te preguntaría lo decide él con un subagente que valora el riesgo. Se eligen por sesión y nunca son los de fábrica. Cada decisión se anuncia, lo que no permite te lo notifica y todas se leen en Permisos de la sesión (Ctrl+Mayús+M), en «Decisiones de la revisión automática» (Alt+D).
- Permisos de la sesión enseña las reglas guardadas de Codex, una por línea y con su archivo: «Permitido sin preguntar», «Pregunta siempre» o «Nunca se permite». Ctrl+IA solo las lee: nunca las ejecuta ni las cambia.
- «Lo que el agente sabe de ti» (Ctrl+Mayús+K) incluye la memoria de Codex, sin los resúmenes de conversaciones pasadas.
- Nuevo estilo para leer las líneas cambiadas (Preferencias, Mensajes): cada línea quitada va seguida de la que la sustituye, marcadas con !- y !+.
- Si Codex renombró un archivo, sus cambios empiezan por «Renombrado desde:» y la lista lo dice en su fila.
- El visor de un mensaje con formato dice siempre quién lo escribió: el autor es el primer encabezado y los del mensaje van debajo.
- Nuevos indicadores «Sin confirmar» y «No entregado» en la columna Indicadores, con su opción en Preferencias, Lectura de listas.

### Correcciones

- Claude Code: las herramientas MCP que tardan en arrancar ya están disponibles desde tu primer mensaje. Claude Code solo esperaba 5 segundos: lo que usa npx, uvx o Docker suele tardar más, así que empezaba sin esas herramientas, y decía que no las tenía o que se habían desconectado, aunque en una consola funcionasen. Con Codex no pasaba porque espera a cada servidor. Ahora se espera de verdad, hasta el tiempo de Preferencias, y se conectan hasta ocho servidores a la vez en lugar de tres.
- Claude Code: si un servidor MCP no puede conectarse o necesita que inicies sesión, Ctrl+IA te lo dice en la conversación, una vez y con el motivo en español. Antes no decía nada y solo veías que Claude no tenía la herramienta.
- Claude Code: un servidor MCP que falla al arrancar se reintenta solo una vez, al terminar la respuesta, y si conecta te lo dice. Antes se quedaba sin conectar hasta que se cerrase Claude Code. Así se cubre la primera vez de un npx o un uvx, que se pasa del tiempo descargando.
- Claude Code: si tarda más de unos segundos en empezar porque está conectando tus herramientas, te lo dice.
- Claude Code: abrir Ctrl+IA desde una terminal de la app de escritorio de Claude ya no desactiva la espera a los servidores MCP.
- Lista de mensajes: el foco se queda donde lo dejaste cuando llegan mensajes nuevos, también si lo dejaste en el último. Antes, al irte al cuadro de respuesta desde el último mensaje, cada mensaje nuevo te llevaba al final, y al volver con Alt+2 perdías por dónde ibas. Ahora sigues bajando desde ahí, y Fin te lleva al último. Tampoco lo pierdes si la lista se recarga.
- El nombre de tu cuenta de Windows podía quedar sin tapar en el paquete de diagnóstico si una ruta acababa la línea o iba seguida de más texto.
- Claude Code: si una sesión de Ctrl+IA lleva tanto tiempo sin usarse que Claude Code borró su conversación, ya no sale un error en inglés. Ctrl+IA lo explica y te ofrece seguir con el contexto: el agente empieza una conversación nueva, tu próximo mensaje le lleva lo guardado en la sesión y lo que no llegó vuelve al cuadro de respuesta, sin enviarse solo.
- Un mensaje añadido al turno que el agente rechazaba volvía al cuadro de respuesta y seguía en la lista como enviado: al repetirlo quedaba duplicado. Ahora sale de la lista.
- Un mensaje añadido al turno ya no se da por no enviado sin saberlo. Si el agente se cierra o no contesta, se queda en la lista marcado «Sin confirmar», no vuelve al cuadro y nunca se reenvía solo; con Codex solo cuenta como no enviado un rechazo explícito.
- Una línea quitada o añadida que empezaba por «-- » o «++ », como un comentario de SQL, no se contaba o se leía como la cabecera de un archivo.
- Al releer una sesión de Codex, los cambios de archivos denegados o fallidos ya no cuentan como archivos cambiados.
- «Quién revisa las aprobaciones» de la configuración de Codex no tenía ningún efecto: ahora hace que «Nueva sesión» proponga el modo con revisión automática.

## Versión 1.5.2 - 2026-10-22

### Correcciones

- Claude Code: lo que permitiste «siempre en esta carpeta» mientras usabas una skill vuelve a valer. Con el cambio de nombre de la 1.5.1, las skills de ejemplo pasaron de data\agentes_ejemplo a data\skills_ejemplo, las tuyas de data\agentes a data\skills, y en Claude Code de «ctrlia-agentes:nombre» a «ctrlia-skills:nombre». Los permisos guardados con los nombres de antes ya no coincidían, y Claude Code volvía a preguntar por cosas que ya habías permitido. Ahora Ctrl+IA se los pasa a Claude Code también con los nombres nuevos, sin cambiar tus archivos de configuración. Lo mismo con lo que tengas como «Nunca permitido» y con lo que permitiste solo durante una sesión.
- Claude Code: lo que permites «siempre en esta carpeta» con un script de una skill vale también en tus conversaciones siguientes. Antes solo valía en la conversación en la que lo permitiste, porque cada conversación ve sus skills en una carpeta distinta. Además, Claude puede leer los archivos de tus skills por esa carpeta sin pedirte permiso, solo leerlos, como ya podía en su carpeta original.
- Claude Code: el error «does not support this model» sale ahora en español y te dice qué hacer: tu Claude Code es demasiado antiguo para el modelo elegido, así que actualízalo escribiendo «claude update» en una consola, o elige otro modelo en «Opciones de la sesión» (Ctrl+Mayús+O).
- Las 14 skills de ejemplo llegan por fin a quien actualiza desde Ayuda, «Buscar actualizaciones...», venga de la versión que venga: hasta ahora el actualizador no las copiaba (solo las tenía quien descargó el programa entero), y Ctrl+IA las daba por cargadas aunque no estuvieran. Si tu catálogo no tiene ninguna, se añaden una vez, en la categoría «Ejemplos de Ctrl+IA». Las que ya tengas no cambian, y si después las quitas no vuelven solas.
- Antigravity: la lista de sesiones vuelve a mostrar sus conversaciones. Si una conversación tenía la fecha sin poner, no se veía ninguna de Antigravity, y el registro se llenaba con el mismo error cada pocos segundos.

## Versión 1.5.1 - 2026-10-22

### Novedades

- Los «agentes» del catálogo se llaman ahora por su nombre: **skills** (habilidades), carpetas con un SKILL.md que explican al agente de IA cómo hacer un trabajo. Herramientas, «Gestor de skills...» (Ctrl+Alt+G); en «Nueva sesión», «Skills del catálogo para la sesión»; en «Opciones de la sesión», «Skills de la sesión»; «Restaurar las skills de ejemplo»; y en Claude Code salen como «ctrlia-skills:nombre». Funcionan igual que antes, con cualquier agente de IA. Al abrir esta versión, Ctrl+IA pasa solo tu catálogo, tus skills (data\skills) y las de ejemplo (data\skills_ejemplo) a los nombres nuevos, sin perder nada.
- Esta versión incluye todas las novedades de la 1.5.0, la primera publicada también en GitHub (github.com/hxebolax/CtrlIA): están a continuación.
- Deshacer los cambios de archivos desde un mensaje (Ctrl+Alt+Z, en el menú Sesión y en el menú contextual de tus mensajes), con Claude Code, Codex, Antigravity, Gemini y los agentes ACP. Antes de cada mensaje, Ctrl+IA guarda cómo están los archivos de la carpeta en un repositorio aparte que nunca toca el tuyo, y puedes devolverlos a como estaban antes de cualquiera de tus mensajes, viendo antes qué pasará con cada archivo. «Rehacer los cambios de archivos deshechos» (Ctrl+Alt+Mayús+Z) vuelve atrás el último deshacer. Con tu siguiente mensaje, el agente sabe qué archivos han vuelto atrás. En las sesiones por SSH, solo con Claude Code. Se desactiva en Preferencias, Agentes; necesita Git para Windows.
- Herramientas de Ctrl+IA para los agentes: pueden avisarte de algo importante (con voz y braille y, si no estás en la ventana de Ctrl+IA, con sonido y notificación de Windows), dar su sesión por terminada como con Ctrl+D y cambiarle el título. Solo afectan a su sesión, y cada uso queda en la conversación como mensaje de Ctrl+IA. Valen para Claude Code (también por SSH), Codex, Antigravity, Gemini y los agentes ACP de este equipo, y salen como «ctrlia» en «Herramientas del agente» (Ctrl+Alt+H). Se desactivan en Preferencias, Agentes.
- Estado de la PR y de las comprobaciones automáticas (CI) de cada sesión, con cualquier agente: si la carpeta es un repositorio de GitHub y su rama tiene una PR, Ctrl+IA te avisa una vez cuando las comprobaciones fallan o pasan, cuando la PR se fusiona y cuando en la revisión piden cambios. En el menú Sesión, «PR y comprobaciones» (también en el menú contextual de la lista de sesiones): ver el estado (Ctrl+Alt+P), abrir la PR en el navegador, copiar su enlace, leer el fallo de las comprobaciones y pedir al agente que lo arregle (prepara el mensaje sin enviarlo). Propiedades y Estado del turno dicen cómo va. Necesita la herramienta gh con tu sesión de GitHub; se desactiva en Preferencias, Anuncios.
- Conversación automática entre sesiones (Sesión, Ctrl+Alt+Mayús+R): dos sesiones de Ctrl+IA, de cualquier agente, se hablan solas los turnos que elijas (4 de fábrica, hasta 20); por ejemplo, Claude escribe y Codex revisa. Para cuando una escribe [FIN], al llegar al máximo, si un turno falla o si la detienes (Sesión, «Detener la conversación entre sesiones», o Ctrl+. en cualquiera de las dos). Los permisos y las preguntas te siguen llegando a ti: la conversación se pausa hasta que respondes. «Ver la conversación entre sesiones» (Ctrl+Alt+Mayús+C) muestra lo que se han dicho, en orden.
- Listas de la sesión (Ctrl+Mayús+I): cinco páginas nuevas, «Errores» (Ctrl+9), «Commits» (Ctrl+0), «Incidencias y PR», «Archivos leídos» y «Tus mensajes»; un cuadro «Filtrar» (Ctrl+F) que reduce la lista sin distinguir mayúsculas ni tildes y dice cuántos quedan («3 de 12»); y «Mostrar» (Ctrl+T) para ver toda la sesión o solo el mensaje elegido o su turno. Las sesiones de Codex también llenan commits, errores y archivos leídos.
- Notas en los mensajes favoritos, como recordatorio: Ctrl+Alt+Mayús+N, el menú contextual del favorito o F2 en la lista de favoritos. La nota se oye al ir al favorito con Alt+Flecha, sale en la columna Indicadores («Favorito: nota») y tiene su columna en la lista de favoritos.
- Continuar en este equipo una sesión importada de otro: «Continuar aquí» crea una sesión nueva en la que eliges el agente y la carpeta, con los mensajes de la importada para leerlos. Tu primer mensaje le llega al agente con la conversación anterior delante (recortada si es muy larga, y se le dice). La importada no cambia.
- Divisor entre los mensajes y el cuadro de respuesta: se arrastra con el ratón (doble clic lo devuelve a su sitio) y, con el teclado, Ver, Distribución de la ventana, «Un poco más de espacio para los mensajes» (Ctrl+Alt+Mayús+Abajo) y «Un poco más de espacio para la respuesta» (Ctrl+Alt+Mayús+Arriba). Se recuerda. Nunca recibe el foco.
- Manual reescrito (F1): la mitad de largo y con todo lo que hace el programa, comprobado contra el propio programa, con una tabla de lo que puede hacer cada agente. La lista de teclas (Ctrl+F1) está completa: añade las del panel de lectura, las listas de casillas, enviar a otra sesión y la conversación entre sesiones, y corrige varias descripciones.
- Opción nueva en Preferencias, Anuncios, desactivada de fábrica: palabras curiosas en la barra de estado mientras el agente escribe («Cavilando…», «Hilvanando…»). Nunca se dicen por voz.

- Actualizaciones desde dos sitios: el servidor de Ctrl+IA y GitHub (github.com/hxebolax/CtrlIA, donde además está ya el código del programa). Si uno no responde se usa el otro, y si GitHub tiene una versión más nueva se ofrece esa; siempre se comprueban la firma y la huella del paquete antes de instalar. También traen las skills de ejemplo nuevas.
- Cuando la versión nueva está descargada, Ctrl+IA pregunta una sola vez si quieres reiniciar ahora para aplicar la actualización, y avisa de las sesiones con el agente trabajando. Ya no pregunta después si quieres salir. Con «Más tarde» no se instala nada y la descarga se guarda para cuando la pidas desde Ayuda, «Buscar actualizaciones...».

### Correcciones

- «Nueva sesión» ya no da «Error inesperado» (wxAssertionError en IsChecked) al abrirse con NVDA: el lector preguntaba por una casilla de la lista de skills que acababa de cambiar y Ctrl+IA no lo comprobaba. Afectaba a todas las listas de casillas.
- El cuadro de versión nueva muestra las novedades solo cuando vienen publicadas; ya no dice que el servidor no las ha publicado. El progreso de la actualización se dice por voz también cuando el aviso llega solo.
- Antigravity: la lista de modelos de «Nueva sesión» y «Opciones de la sesión» trae solo los que anuncia tu Antigravity CLI. Desde su versión 1.4.4 ya no acepta los nombres genéricos «flash», «pro» y «flash_lite», y elegirlos hacía fallar la sesión. Si una sesión ya guardada usa un modelo que Antigravity no reconoce, Ctrl+IA te lo dice, sigue con el modelo predeterminado y lo recuerda; solo tienes que volver a enviar el mensaje.

## Versión 1.5.0 - 2026-10-21

Primera versión publicada también en GitHub. Todas sus novedades y correcciones están en la 1.5.1.

## Versión 1.4.4 - 2026-10-21

### Novedades

- Gestor de agentes (Herramientas, Ctrl+Alt+G): un catálogo con tus agentes, las carpetas con un SKILL.md que explican al agente de IA cómo hacer un trabajo (revisar la accesibilidad, escribir pruebas, traducir...). Añade de una vez todos los de una carpeta eligiendo con casillas cuáles y con qué categoría, añade uno, crea uno nuevo con un SKILL.md de plantilla, cambia su nombre, descripción, categoría y notas, míralo o edítalo en tu editor, abre su carpeta o quítalo. F5 revisa si algún SKILL.md ha cambiado o ya no está. El catálogo se puede exportar e importar.
- 14 agentes de ejemplo listos para usar (accesibilidad de wxPython, pruebas, traducciones, base de datos, registro, actualizador y más): se añaden al catálogo la primera vez, en la categoría «Ejemplos de Ctrl+IA» y con «(ejemplo)» detrás del nombre, para que veas cómo se usan, se editan o se quitan. Si los quitas, «Restaurar los agentes de ejemplo», en el gestor, los vuelve a añadir.
- Agentes en las sesiones, con cualquier agente de IA: en «Nueva sesión» y en «Opciones de la sesión» eliges con casillas qué agentes del catálogo usa la sesión. Claude Code los carga como habilidades propias de la sesión (y puede leer sus carpetas, solo leer, sin pedirte permiso); a Codex, Antigravity, Gemini y los demás se les dice con tu primer mensaje qué agentes tienen y dónde está cada SKILL.md, y los leen cuando hace falta; Ollama y los equipos por SSH reciben su contenido. Ctrl+IA nunca copia, cambia ni borra tus carpetas de agentes.
- Mensajes favoritos en cualquier sesión, de cualquier agente (también las de otros programas y las importadas): Ctrl+Alt+F marca o quita el mensaje elegido, y Alt+Flecha arriba y Alt+Flecha abajo llevan al favorito anterior o al siguiente en la lista de mensajes y en el panel de lectura, aunque esté entre los mensajes antiguos aún sin cargar. Así vuelves enseguida a una respuesta importante aunque después hayan llegado muchos mensajes.
- Ver, «Mensajes favoritos...» (Ctrl+Alt+Mayús+F): los favoritos de todas las sesiones; Intro te lleva al mensaje, Suprimir lo quita de favoritos y Ctrl+C copia su texto. Nuevo indicador «Favorito» en la columna Indicadores.
- Ctrl+O abre en la app de escritorio de Claude también las sesiones de Claude Code creadas en Ctrl+IA (la app las importa la primera vez y desde entonces salen en su lista), y en la app de Codex las sesiones de Codex creadas aquí.
- Sesión, «Herramientas del agente...» (Ctrl+Alt+H): qué tiene cargado el agente en la sesión, con Claude Code y Codex: servidores MCP y conectores con su estado, complementos, habilidades y, en Claude, subagentes y herramientas.
- «Nueva sesión» tiene también el «Estilo de las respuestas» (Claude Code) y recuerda el último que elegiste.
- Dos sonidos nuevos, con su casilla en Preferencias, Sonidos: cuando el agente resume la conversación para liberar memoria (compactación) y cuando te acercas al límite de uso de tu cuenta.

### Correcciones

- Claude Code tiene ya las herramientas de Chrome: «Dejar que Claude use Chrome (Claude en Chrome)», en Preferencias, Agentes, viene activada (y se activa una vez al actualizar). Antes venía apagada y las sesiones de Ctrl+IA no podían usar el navegador. El panel de navegador propio de la app de escritorio y el uso del ordenador solo existen dentro de esa app.
- Al citar dos o más fragmentos en tu respuesta (Ctrl+R), Ctrl+IA añade al principio una frase que le explica al agente que respondes por partes, debajo de cada cita, para que relacione cada cita con tu respuesta.
- Codex: si una sesión usaba un modelo retirado y Codex lo cambió por otro, Ctrl+IA lo recuerda; antes, al volver a abrir Ctrl+IA, daba otra vez el error.
- Al abrir una sesión, el foco ya no cae en un aviso «Permitido…» que Ctrl+IA dejó al final al contestar por ti con una regla, sino en la última respuesta.
- Las listas de casillas (Sonidos, Columnas, Grupo y las nuevas de agentes) dicen siempre si cada elemento está marcado y lo anuncian al cambiarlo; Espacio funciona aunque no haya ninguno elegido.

## Versión 1.4.3 - 2026-10-21

### Novedades

- Claude Code: «Permitir siempre en esta carpeta» en sus peticiones de permiso, cuando Claude Code lo propone (siempre con las herramientas externas, los servidores MCP). Lo apunta el propio Claude Code en el archivo .claude\settings.local.json de la carpeta del proyecto, igual que su «Sí, y no volver a preguntar» de la terminal, y ya no te lo vuelve a preguntar en ninguna conversación de esa carpeta. Lo ves y lo quitas en Herramientas, «Configuración de los agentes» (Ctrl+Mayús+W), Claude Code, ámbito «Proyecto, solo tú», «Permitido sin preguntar».
- Claude Code: con una herramienta de un servidor MCP puedes permitir de una vez todas las de ese servidor, con «Permitir todo «servidor» durante esta sesión» o «… siempre en esta carpeta».
- Antigravity: cuando no puede usar una herramienta externa (servidor MCP) por falta de permiso, Ctrl+IA te dice qué herramienta y de qué servidor, y te ofrece «Permitir y reintentar» (solo esa herramienta) o «Permitir todo el servidor y reintentar».
- Reglas de permisos de Antigravity (Herramientas): nuevo tipo de regla «Usar las herramientas de un servidor MCP…».
- Sesión, «Adjuntar lo copiado (imagen o archivos)» (Ctrl+Alt+V): adjunta la imagen o los archivos que hayas copiado, aunque lo copiado traiga también texto.
- Enviar la respuesta a otra sesión (Ctrl+Alt+R, en el menú Sesión y en el menú contextual de cada respuesta): pasa la respuesta elegida, o la última del agente, a otra de tus sesiones de Ctrl+IA, de cualquier agente, para que la revise o la conteste. Lleva delante una línea que dice qué agente la escribió, la puedes cambiar antes de enviarla y Ctrl+IA te lleva a esa sesión para oír su respuesta; Ctrl+Alt+R e Intro se la devuelven a la primera.
- Añadir al turno en marcha (Ctrl+Alt+Intro) funciona también con Claude Code: tu mensaje llega a lo que está haciendo sin detenerlo.
- Claude Code: «Estilo de las respuestas» en «Opciones de la sesión» (Ctrl+Mayús+O): «Conciso» (respuestas breves, cómodas de escuchar), «Proactivo», «Explicativo», «Aprendizaje» o los tuyos, solo para esa sesión y sin cambiar la configuración de Claude Code.
- Claude Code: nueva opción en Preferencias, Agentes, «Dejar que Claude use Chrome (Claude en Chrome)» (Alt+U), desactivada de fábrica, para que Claude pueda ver tus pestañas, leer páginas y rellenar formularios con tu permiso.
- Claude Code: «Permitir durante esta sesión» guarda también la carpeta que Claude Code propone cuando la acción trabaja fuera de la carpeta de la sesión, así que en los mensajes siguientes no vuelve a preguntar por lo mismo. El detalle te la dice, y nunca se guarda un disco entero ni la raíz de una carpeta compartida de la red.
- Permisos de la sesión (Ctrl+Mayús+M): las carpetas guardadas salen con las reglas, y el campo nuevo «Reglas de la configuración de...» (Alt+R) muestra, solo para leer, lo que la propia configuración de Claude Code permite, pregunta siempre o no permite nunca en esa carpeta, con su archivo, y si alguna regla espera a que la carpeta sea de confianza. Con Codex dice cuántos archivos de reglas propios tiene.
- Claude Code: si en una pregunta Claude añade a una opción una vista previa (un borrador, código...), el diálogo la muestra junto a la opción.
- Claude Code: si Claude programa volver a algo más tarde (comprobar algo dentro de unos minutos o una tarea que se repite), Ctrl+IA te lo dice y mantiene Claude Code abierto hasta entonces, para que no se pierda.
- Clonar un repositorio de GitHub: salen también los repositorios de tus organizaciones, con una columna «Dueño», y siempre está la fila «Otro repositorio: escribir dueño/nombre a mano...».
- Propiedades (Alt+Intro) dice en qué rama está la carpeta de la sesión y si es un repositorio normal o una copia aislada.
- «Lo que el agente sabe de ti» (Ctrl+Mayús+K) muestra también las habilidades, los comandos guardados y los AGENTS.override.md de Codex, tiene una columna con la fecha de modificación y se puede ordenar (más recientes, más antiguos, por nombre o por agente) con la tecla Aplicaciones; el orden se recuerda.
- Codex: si trabaja con menos permisos de los que pediste (por ejemplo, solo lectura porque el aislamiento de Windows no está preparado), Ctrl+IA te avisa una vez y te dice cómo arreglarlo.
- Las listas de la sesión tienen una página nueva, «Decisiones» (Ctrl+8): las preguntas que te hizo el agente y los planes que te propuso, con lo que respondiste. Intro las muestra completas y Ctrl+C las copia. En las sesiones de Ctrl+IA, desde esta versión.
- Los cambios de un archivo se leen con palabras: «Línea 12, añadida: …», «Línea 13, quitada: …». En Preferencias, Mensajes, «Cómo se leen las líneas cambiadas de un archivo» eliges también palabras cortas («Más 12», «Menos 12») o los signos + y −, como en Git. Guardar los cambios como archivo guarda siempre el original.
- Claude Code responde antes: se queda abierto entre un mensaje y el siguiente, en lugar de arrancar de nuevo cada vez, así que no vuelve a cargar ni a conectar sus herramientas externas (servidores MCP y conectores) en cada mensaje. Se cierra solo tras un rato sin mensajes y se vuelve a abrir cuando escribes. Se elige en Preferencias, Agentes, «Mantener Claude Code abierto entre mensajes» (Alt+M): 5, 15 (de fábrica), 30 minutos o 1 hora, o «No» para arrancarlo en cada mensaje como antes. Si cambias el modelo, el esfuerzo o quitas permisos de la sesión, Claude Code se reinicia solo antes del siguiente mensaje; el modo de permisos cambia al momento. Codex, Antigravity y los agentes ACP (como Gemini CLI) ya funcionaban así.
- Codex avisa si una de sus herramientas externas (servidor MCP) no ha podido arrancar, con el motivo, o si necesita que vuelvas a iniciar sesión en ella («codex mcp login» y su nombre). Se avisa una vez, no a cada momento.
- Seguir la sesión original en lugar de una copia: activa en Preferencias, Historial, «Al continuar una sesión de otro programa, seguir la original sin copiarla» (Alt+S). Con ella, «Continuar aquí» y escribir en una sesión de Claude Code o de Codex de la terminal, de su app o de tu Mac por SSH siguen esa misma sesión: lo que hables en Ctrl+IA aparece después allí, por ejemplo si vuelves a la terminal del Mac. Por seguridad, solo se hace si la sesión no está abierta en el otro programa ni se ha usado en los dos últimos minutos; si lo está, Ctrl+IA te lo explica y te ofrece una copia. Viene desactivada: de fábrica se sigue haciendo una copia.
- «Continuar aquí» trae la conversación anterior: la sesión nueva empieza con todos los mensajes que ya tenía la original, para leerla entera en Ctrl+IA. Antes empezaba vacía, aunque el agente sí la recordaba.
- Nueva opción en Preferencias, Agentes, «Esperar a que se conecten las herramientas MCP de Claude antes de cada mensaje» (Alt+H), activada de fábrica (ver Correcciones).
- Leer y responder a la vez: en el visor de un mensaje (Intro en la lista de mensajes), Alt+3 te lleva al cuadro de respuesta sin cerrarlo, y Alt+6 te devuelve al visor desde la ventana principal. Así puedes leer un mensaje largo e ir contestando a cada punto.
- Citar en la respuesta (Ctrl+R, también en el menú Sesión): añade a tu respuesta, como cita, lo que tengas seleccionado en el visor o en el panel de lectura, para contestar punto por punto (en el visor con formato, selecciona, pulsa Ctrl+C y después Ctrl+R). Sin seleccionar nada, en el visor como texto y en el panel de lectura cita el párrafo donde estás, y en la lista de mensajes, el mensaje entero. El foco no se mueve: sigues leyendo y escribes cuando quieras con Alt+3.
- Nueva sesión a partir de un mensaje (Ctrl+Alt+N, en Archivo, en el menú contextual del mensaje y desde el visor): abre «Nueva sesión» con el mismo agente, la misma carpeta (o el mismo equipo por SSH) y el mensaje, o lo que hayas seleccionado de él, citado como primer mensaje. Escribe debajo lo que quieres explorar y créala. Funciona con todos los agentes.
- «Nueva sesión» recuerda el modelo y el esfuerzo que elegiste la última vez con cada agente y te los propone, también los de la lista real de modelos de Codex y Antigravity. Lo que cambies en «Opciones de la sesión» también cuenta.
- «Opciones de la sesión» (Ctrl+Mayús+O) muestra la lista real de modelos de Codex y Antigravity, como «Nueva sesión».
- Claude Code: cuando una herramienta externa (un servidor MCP) te pide datos, que abras un enlace o que confirmes algo, Ctrl+IA te lo pregunta. Antes se cancelaba sin decirte nada.
- Las sesiones que ya tiene tu Mac o tu Linux aparecen en la lista: las de Claude Code de su terminal y de su app de escritorio, y los hilos de Codex, junto a las de Windows. Basta con tener el equipo en Herramientas, «Equipos por SSH»; Ctrl+IA las lee por SSH sin instalar ni cambiar nada en él, al arrancar, cada medio minuto y con F5, y la lista nunca espera al otro equipo.
- Siempre sabes a qué equipo pertenece cada sesión: el Origen lo dice (por ejemplo «Terminal en Mac del estudio (SSH)»), hay una columna nueva, Equipo («Este equipo (Windows)» o «Mac del estudio (macOS)»), que añades en Ver, «Columnas de la lista...», y dos vistas nuevas en Ver, Mostrar: «Solo de este equipo (Windows)» y «De otros equipos por SSH». Propiedades también dice el equipo, y Ctrl+F encuentra las sesiones por su nombre.
- Al abrir una sesión del otro equipo se traen sus mensajes, y si alguien sigue trabajando en ella allí, lo nuevo aparece solo. «Continuar aquí» la sigue en el mismo equipo y en la misma carpeta.
- Si el equipo está apagado o no responde, Ctrl+IA te lo dice una vez, sigue enseñando lo último que leyó y te avisa cuando vuelve a responder.
- Nueva casilla en cada equipo, «Mostrar en la lista las sesiones que ya tiene este equipo» (Alt+M), marcada de fábrica: desmárcala si el equipo suele estar apagado.

### Correcciones

- Claude Code ya no te pide varias veces el mismo permiso. Cuando usaba a la vez varias veces la misma herramienta externa (servidor MCP), llegaba una petición por cada uso, y permitir la primera durante la sesión no quitaba las demás. Ahora solo te avisa de la primera, y al permitirla durante la sesión o siempre, las demás iguales se permiten con tu misma respuesta y Ctrl+IA te lo dice.
- Las peticiones de permiso de las herramientas externas dicen qué herramienta es y de qué servidor, por ejemplo «Claude quiere usar «Eco» del servidor MCP «prueba»». Las de Codex de tus propios servidores MCP ya no salen en inglés.
- Claude Code: si una herramienta tiene que confirmarse cada vez (por ejemplo, porque tu organización lo exige), ya no se ofrecen «durante esta sesión» ni «siempre», que no servirían. En el modo «Solo planificar», la petición avisa de que Claude Code pregunta siempre por las herramientas MCP que pueden cambiar algo.
- Leer tus límites de uso de Claude y la lista de sus comandos ya no pone en marcha tus herramientas externas (servidores MCP). Antes cada consulta las arrancaba, y las que abren el navegador o piden iniciar sesión lo hacían sin motivo.
- Antigravity: una acción que falla o que se deniega aparece como terminada y con su motivo; antes se quedaba como si siguiera en marcha.
- Pegar una imagen con Ctrl+V en el cuadro de respuesta funciona también con las imágenes copiadas en el navegador y en las aplicaciones que solo las dan como PNG, y con los archivos copiados en el Explorador de Windows, que se adjuntan tal cual. Las capturas que podían quedar transparentes (vacías) se ven bien.
- Si lo copiado trae texto e imagen, como una celda de Excel o un párrafo de Word, Ctrl+V pega el texto, como en cualquier programa, en lugar de adjuntar la imagen. Te avisa de que hay una imagen y Ctrl+Alt+V la adjunta.
- Lo que copias desde Ctrl+IA (un mensaje, el informe, los detalles de un error, el título de una sesión...) sigue en el portapapeles aunque cierres Ctrl+IA.
- Claude Code: «Enviar ahora» justo después de enviar, mientras Claude Code aún arrancaba, podía hacer que el mensaje nuevo llegase antes que el primero. Ahora queda en cola y sale en cuanto termina ese turno. Y si un turno falla de verdad, se ve el error, en lugar de confundirlo con una interrupción.
- Agentes instalados: si Claude Code está instalado a la antigua, con npm, ya no dice solo que no está instalado: explica cómo pasarse a la versión que Ctrl+IA puede usar.
- Las sesiones de otros programas cuya conversación ya no existe (Claude Code borra las antiguas pasado un tiempo) dicen «conversación no disponible» en la lista, y al abrirlas un aviso explica por qué.
- Ctrl+IA ya no se queda congelado cuando un agente envía un mensaje enorme.
- Codex, más seguro: «Permitir … con cualquier argumento durante esta sesión» solo vale en la carpeta principal de la sesión, y con git vuelve a preguntar siempre si la orden fuerza o borra, va a otra carpeta o dirección, o si hay otro repositorio dentro de la carpeta. Su ayuda avisa de que puede ejecutarse fuera del aislamiento de Codex. En las órdenes ya no se ofrece el «Permitir durante esta sesión» propio de Codex, que seguía valiendo aunque pasaras a un modo más restrictivo.
- Codex: si una conversación usaba un modelo que ya no existe, el error lo explica en español y te pide elegir otro en «Opciones de la sesión»; «Continuar aquí» ya no propone ese modelo, usa el predeterminado y te lo dice.
- La columna «Indicadores» ya no dice «Pregunta» solo porque el mensaje acabe en interrogación. Ahora dice «Pregunta por responder», «Permiso concedido», «Plan aprobado» y similares cuando el agente te preguntó o te pidió algo de verdad, y lo cambia cuando respondes. Hay indicadores nuevos para las acciones con error, los turnos detenidos y los archivos adjuntos; cada uno se puede apagar en Preferencias, Lectura de listas.
- Claude Code: ya no dice a cada momento que una herramienta externa o un conector (servidor MCP) se ha desconectado. Ctrl+IA arrancaba Claude Code de nuevo en cada mensaje, y Claude Code empezaba a responder mientras sus herramientas todavía se estaban conectando, así que las daba por desconectadas. Ahora Claude Code se queda abierto entre mensajes y, cuando arranca, espera a que sus herramientas estén listas; si alguna tarda mucho, desactiva en Preferencias, Agentes, «Esperar a que se conecten las herramientas MCP de Claude antes de cada mensaje».
- Citar en la respuesta (Ctrl+R) en el visor con formato citaba siempre el mensaje entero. Con NVDA, la selección del modo exploración no llega a la página, así que ahora se hace así: selecciona el trozo, pulsa Ctrl+C y después Ctrl+R. Si no hay nada seleccionado ni copiado, se cita el mensaje entero y Ctrl+IA lo dice. En el visor como texto y en el panel de lectura, Ctrl+R cita la selección o el párrafo del cursor, como antes.
- Codex: los permisos para usar una herramienta externa (un servidor MCP o un conector) ya se pueden responder. El diálogo dice qué herramienta es, qué hace y con qué datos, y ofrece «Permitir una vez», «Permitir durante esta sesión», «Permitir siempre» (si Codex lo admite), «Denegar» y «Cancelar». Antes salía «Codex ha pedido algo que Ctrl+IA aún no sabe mostrar; se ha rechazado».
- Codex: también se rellenan sus formularios nuevos. Si alguna vez pide algo que Ctrl+IA no sabe rellenar, te enseña lo que pide y te deja rechazarlo, en lugar de rechazarlo sin que lo veas.
- Visor de mensajes, del manual y de las novedades: Escape y Alt+C lo cierran siempre, también cuando se muestra con formato (antes Escape no hacía nada y Alt+C funcionaba solo a veces). Alt+B y Ctrl+F buscan, y Alt+I y F3 buscan el siguiente, estés donde estés del visor.

## Versión 1.3.1 - 2026-10-19

### Novedades

- Límites de uso de tus cuentas (Herramientas, Ctrl+Mayús+Y): cuánto llevas gastado del límite de 5 horas y del semanal de Codex, de Antigravity (por grupo de modelos: Gemini, y Claude y GPT, más el semanal de Gemini 4 Argon) y de Claude Code (la sesión, la semana y, si tu plan lo tiene, la semana de un modelo como Fable u Opus), con la hora a la que se reinicia cada uno. Se pregunta a todos a la vez, sin enviar mensajes ni gastar cuota, y se abre en el visor con un encabezado por agente. Si Codex no contesta, se usa el último dato que guardó, con su fecha. Todo en español, aunque el agente conteste en inglés: de Claude también se traduce qué está gastando tu límite (peticiones y sesiones de las últimas 24 horas y 7 días, subagentes, contexto largo, servidores MCP). Antigravity necesita su CLI 1.1.11 o posterior, y Claude Code, la sesión iniciada con tu suscripción.
- «Uso y límites» (Ctrl+Mayús+U) muestra también lo que preguntaste con Ctrl+Mayús+Y para el agente de la sesión.
- Al cerrar la consola de «Iniciar sesión» o de «Instalar» en Agentes instalados, Ctrl+IA vuelve a comprobar solo y te dice cómo ha quedado, por ejemplo «Codex: sesión iniciada con ana@ejemplo.com». Ya no hace falta pulsar F5.
- Lista de tareas de Claude con todos los modelos: Claude apunta los pasos de su trabajo y los marca al hacerlos, también con los modelos con los que Claude Code no lo hace por su cuenta. Se ven en Ver, «Tareas del agente» (Ctrl+Mayús+J), en el estado del turno y en Propiedades. Se quita en Preferencias, Agentes, «Dejar que Claude lleve una lista de tareas». Necesita Claude Code 2.1.233 o posterior.
- Propiedades (Alt+Intro) dice cómo va la lista de tareas del agente.

### Correcciones

- El «Modo de permisos inicial» de Configuración de los agentes no se aplicaba: con «Automático» en Claude Code, las sesiones nuevas empezaban en «Preguntar». Ahora «Nueva sesión» propone el modo de la configuración de cada agente para la carpeta elegida (Claude Code, Codex, Gemini CLI y Antigravity CLI) y la sesión empieza en él. Si cambias de carpeta, la propuesta se actualiza, salvo que hayas elegido el modo a mano.
- «Continuar aquí» con una sesión de la terminal, de la app o de Codex empieza en el modo de permisos inicial de la configuración del agente, en lugar de en el de siempre.
- Claude Code tiene también el modo «No preguntar: denegar lo dudoso», el de su configuración «No preguntar».
- Propiedades (Alt+Intro) dice el nombre del modo de permisos, por ejemplo «Automático», en lugar de su clave.
- «Lo que el agente sabe de ti» ya no repite tus ajustes, habilidades y agentes de Claude si la sesión trabaja en tu carpeta personal, aunque la ruta se escriba distinto o pase por un enlace.

## Versión 1.3.0 - 2026-10-18

### Novedades

- Agentes en otro equipo por SSH: maneja desde Windows, con tu lector de pantalla, los agentes y proyectos de un Mac o un Linux. Añade el equipo en Herramientas, «Equipos por SSH...» (nombre, usuario@dirección, puerto, sistema y, si hace falta, la ruta de cada agente y variables propias) y elígelo en el nuevo campo «Equipo» de «Nueva sesión», con la carpeta de ese equipo (por ejemplo ~/proyectos/web). Claude Code y Codex funcionan de forma estable; Gemini CLI, Antigravity CLI y los agentes ACP personalizados, de forma experimental, y Ctrl+IA lo advierte al crear la sesión.
- «Comprobar» (F5) en «Equipos por SSH» prueba la conexión sin contraseña, qué agentes hay con su versión y si Claude Code y Codex tienen la sesión iniciada, y explica cómo arreglar cada problema. «Abrir una consola en el equipo» abre una consola de Windows conectada a él para instalar los agentes e iniciar sesión.
- Ollama de otro equipo por un túnel SSH cifrado, sin abrirlo a la red (experimental): marca su casilla en el equipo y todas tus sesiones de Ollama irán a ese equipo.
- Las sesiones de otro equipo dicen en la columna Origen, por ejemplo, «Ctrl+IA en Mac del estudio (SSH)», y «Continuar aquí» las continúa en el mismo equipo.
- Antigravity en la lista de sesiones: las conversaciones de la app ahora tienen su título real, su carpeta de trabajo, su fecha y cuántos pasos dio el agente, y aparecen también las de Antigravity CLI usado en una consola (origen «Antigravity CLI»), que se pueden seguir en Ctrl+IA con «Continuar aquí» (Ctrl+Mayús+N): es la misma conversación, no una copia. Ctrl+O abre la carpeta correcta en la app.
- Los chats de la aplicación de escritorio de Ollama aparecen en la lista (origen «App de Ollama»): se leen, se buscan y se pueden continuar en Ctrl+IA con «Continuar aquí». Se ocultan en Preferencias, Historial.
- «Buscar en todas las sesiones» busca también en las conversaciones de Codex y en los chats de la app de Ollama.
- El informe de sesiones dice cuánto ocupa cada conversación de Codex.
- El manual se ha revisado entero: más corto y claro, con un capítulo nuevo sobre los agentes por SSH con ejemplos paso a paso para Claude Code, Codex, Gemini CLI, Antigravity CLI, agentes ACP y Ollama.

### Correcciones

- Al adjuntar archivos en una sesión de otro equipo, el mensaje dice cuáles no se han enviado porque están en Windows, en lugar de pasar rutas que el agente no puede abrir.
- El aviso de versión antigua de Claude Code explica cómo actualizarla: «claude update» en una consola y F5 en «Agentes instalados».
- Datos corregidos en el manual: Gemini CLI ya no admite cuentas gratuitas ni suscripciones personales desde el 18 de junio de 2026; Ctrl+IA sí contacta con su servidor de actualizaciones; menús, teclas y valores de fábrica revisados.

## Versión 1.2.1 - 2026-10-18

### Correcciones

- Buscar actualizaciones decía «Falta el componente que verifica las firmas» en la versión compilada y no dejaba actualizar. Faltaba un archivo del sistema que necesita ese componente; ya viaja con el programa y la compilación comprueba que está. Si tienes la 1.1.0 o la 1.2.0, instala esta versión a mano una vez (descarga el ZIP y extráelo encima): a partir de aquí, las actualizaciones vuelven a ser automáticas.

## Versión 1.2.0 - 2026-10-18

### Novedades

- Configuración de los agentes (Herramientas, Ctrl+Mayús+W): cambia en una lista accesible las opciones propias de Claude Code (settings.json de tu usuario, del proyecto o solo tuyo en el proyecto), Codex (config.toml), Gemini CLI y Antigravity CLI, más de 190 opciones documentadas con su explicación: modelo, permisos y reglas, modo lector de pantalla, animaciones, sandbox, variables de entorno, memoria, actualizaciones y privacidad. Espacio activa o desactiva, Intro cambia con el control adecuado y Suprimir vuelve al valor del agente. Al guardar se confirma lo arriesgado, se hace copia de seguridad y se conserva todo lo demás del archivo, incluidos los comentarios del config.toml de Codex.

## Versión 1.1.0 - 2026-10-17

### Novedades

- Los grupos ahora se abren. Organizar, «Grupos...» (Ctrl+Mayús+L) muestra la lista de grupos con cuántas sesiones tiene cada uno; Intro abre el grupo y enseña su descripción y sus sesiones. Ideal para reunir todas las consultas de una investigación.
- Dentro de un grupo abierto: Intro abre la sesión; Ctrl+N crea una sesión nueva ya dentro del grupo; Insertar añade varias sesiones a la vez con casillas y un filtro; Suprimir la saca del grupo sin borrarla; Ctrl+M la mueve a otro grupo; Ctrl+G la añade también a otro; Alt+Flecha arriba y abajo cambian su orden; F2 la renombra; Ctrl+F filtra; «Ordenar el grupo por» reordena todo de una vez.
- Cada grupo tiene descripción o notas, y un agente y una carpeta para sus sesiones nuevas (Alt+Intro para editarlos).
- Exportar un grupo entero (Ctrl+E) a un solo archivo Markdown, HTML o de texto, con índice y todas sus sesiones en orden.
- Los grupos se pueden reordenar (Alt+Flecha arriba y abajo en la lista de grupos).
- «Mover a otro grupo...» en el menú Organizar y en el menú contextual de la sesión.
- «Nueva sesión» tiene un campo «Grupo» para crear la sesión directamente dentro de un grupo.
- Nueva pestaña de Preferencias, «Lectura de listas»: elige qué se dice al ir a izquierda y derecha (número de fila, nombre de la columna, contenido) y qué columnas se leen, y en qué orden, al subir y bajar por las listas de sesiones, mensajes, grupos y sesiones de un grupo, con un ejemplo de cómo sonará una fila.
- Columna «Indicadores» en los mensajes: dice si el agente te pregunta algo, cuántos bloques de código, enlaces o archivos cambiados trae, y si el mensaje es largo. Va en el texto de la fila, así que también sale en braille. Cada indicador se activa por separado.
- Nueva columna opcional «Número» en los mensajes.
- Fechas relativas («hace 5 minutos») o completas («17/10/2026 21:39»), a elegir.
- Se puede quitar «Favorita:» del título y «respuesta nueva» del estado.
- Dar una sesión por terminada (Ctrl+D, menú Organizar): deja de salir en «Te necesitan», «Trabajando» y «Con respuestas sin leer», su estado dice «Terminada» y todas están juntas en Ver, Mostrar, «Terminadas». Otro Ctrl+D la vuelve a activar, y se activa sola si vuelve a tener actividad.
- «Respuesta nueva» también en las sesiones de la terminal, la app de Claude, Cowork, Codex y la app de Antigravity: se marcan cuando el agente responde después de la última vez que las abriste en Ctrl+IA.
- «Marcar como leída o no leída» (Ctrl+Q) y «Marcar todas como leídas» (Ctrl+Mayús+Q), en el menú Organizar y en el menú contextual de la sesión.
- Informe de sesiones (Herramientas, Ctrl+I): todas las sesiones con lo que ocupan, cuántos mensajes, respuestas y acciones de herramientas tienen, y los totales por agente y por origen. Se puede filtrar, ordenar por tamaño, abrir u ocultar una sesión desde él, verlo como documento con un encabezado por sesión y guardarlo en Markdown o CSV, siempre sin el texto de los mensajes.
- Llevar sesiones a otro equipo: Archivo, «Exportar varias sesiones a un archivo...» guarda la sesión elegida, las de la lista, las de un grupo o todas en un .zip, con o sin la salida de las herramientas; «Importar sesiones...» las trae como sesiones de solo lectura, marcadas con el equipo de origen, en las que se puede leer y buscar. Importar otra vez no duplica: actualiza y añade. «Borrar las sesiones importadas...» quita las copias.
- Vistas nuevas en Ver, Mostrar: «Terminadas» e «Importadas de otro equipo».
- Ollama: conversa con los modelos de IA que tienes descargados en tu equipo, gratis y sin que tus mensajes salgan de él. Es solo chat (el modelo no lee ni cambia archivos), y así lo dice el «Modo de permisos». Elige el modelo entre los instalados, con su tamaño; la respuesta se lee mientras se escribe, Detener corta al momento aunque el modelo se esté cargando, los archivos de texto adjuntos se copian en el mensaje y las imágenes llegan a los modelos con visión. Ctrl+IA guarda estas conversaciones para seguirlas otro día. Avisos claros si Ollama no está abierto, si no hay modelos o si el modelo se está cargando.
- Preferencias, Agentes: «Mostrar Ollama (modelos locales, solo chat)» y «Dirección del servidor de Ollama», por si lo tienes en otro equipo.
- Otros agentes ACP conocidos: OpenCode, Goose, GitHub Copilot CLI, Qwen Code, Kilo Code y Cline. Se activan en Preferencias, Agentes, «Mostrar otros agentes ACP conocidos». Como el resto, no reciben las claves de API de pago que tengas en Windows.
- El manual explica cómo añadir cualquier otro agente ACP como «Agente ACP personalizado».
- Nada existe solo como voz: cada aviso va también a la línea braille, aunque hayas silenciado la voz de Ctrl+IA o elegido «Silencio», y queda escrito en una cuarta parte de la barra de estado. Tres opciones nuevas en Preferencias, Anuncios, para decidirlo.
- Esquema de sonidos: sonidos nuevos para cuando el agente usa una herramienta, cuando cambia un archivo, cuando se detiene y cuando termina otra sesión que no tienes abierta. Nueva pestaña de Preferencias, «Sonidos», con el volumen, el esquema y una casilla por sonido. F9 activa o desactiva todos. Herramientas, «Sonidos...», permite oír cada uno y activarlo o desactivarlo.
- Tus propios sonidos: copia tus WAV a la carpeta de sonidos propios, con el nombre de cada evento, y elige el esquema «Propio». Los que falten suenan como siempre.
- Menús contextuales en todas las listas: también en los resultados de «Buscar en todas las sesiones», en el selector de comandos y repositorios, en el cuadro de columnas, en la lista de secciones del visor y en el nuevo cuadro de sonidos. Se abren con la tecla Aplicaciones, Mayús+F10 o el botón derecho.
- Panel de lectura (F8): el mensaje elegido aparece completo debajo de la lista de mensajes, sin abrirlo y sin que se diga nada más al moverte. Alt+5 lleva a él y F6 lo recorre.
- Ocultar la lista de sesiones (F7) para que la conversación ocupe toda la ventana. Alt+1 la vuelve a mostrar.
- Ver, «Distribución de la ventana»: reparte la altura de forma equilibrada, con más espacio para los mensajes o con más espacio para el cuadro de respuesta. En ventanas pequeñas, los mensajes ya no quedan más bajos que el cuadro de respuesta.
- La zona con el foco se ve resaltada: su título sale en negrita y con los colores de selección de Windows.
- Tema de colores claro, oscuro o como Windows (Preferencias, pestaña Ventana). Toda la aplicación cambia a la vez, también el manual y los mensajes con formato; con alto contraste mandan siempre los colores de Windows.

- «Volver a enviar...» en el menú contextual de tus mensajes: tras confirmarlo, manda otra vez ese mensaje al agente (si está trabajando, queda en cola). Útil cuando un turno falla por el límite de uso o un corte de conexión; Ctrl+IA te lo recuerda al fallar.
- Permisos de la sesión (Sesión, Ctrl+Mayús+M): el modo de permisos explicado y la lista de lo que has permitido «durante esta sesión», con palabras, la regla exacta y la fecha. Quita una regla (Suprimir) o todas, siempre tras confirmarlo.
- Codex: «Permitir «git commit» con cualquier argumento durante esta sesión». Ctrl+IA guarda la regla y contesta por ti a las órdenes que empiezan así, avisándote; nunca a órdenes compuestas, fuera de la carpeta, con más permisos o de intérpretes como cmd, PowerShell o python. Quitarla surte efecto en la siguiente petición.
- Sesiones largas: al abrirlas se cargan solo los últimos 100 mensajes (Preferencias, Mensajes, a elegir entre 50, 100, 250, 500 o todos). La primera fila, Alt+Inicio o el menú Ver cargan los anteriores sin perder tu posición. Buscar, las listas de la sesión y exportar usan siempre la conversación entera.
- Si el agente escribe algo justo antes de preguntarte, como un borrador para revisar, el diálogo de respuesta lo muestra entero en «Lo que el agente escribió antes», y el foco empieza ahí.
- En las preguntas con opciones descritas, un campo debajo de la lista muestra la opción elegida con toda su descripción, aunque sea larga.
- Añadir al turno en marcha (Ctrl+Alt+Intro, con Codex): tu mensaje llega a lo que el agente está haciendo sin detenerlo. Si no puede entregarse, nunca se envía por su cuenta: vuelve al cuadro de respuesta con la explicación. Estado del turno dice si falta la confirmación.
- Con Codex, «Enviar ahora» detiene el turno y después envía tu mensaje, igual que con los demás agentes.
- Estado del turno (Ctrl+Mayús+T) dice en qué tarea de su lista va el agente («Tarea 3 de 7: ejecutar las pruebas. 2 hechas»), y una opción nueva de Preferencias, Anuncios, avisa de cada tarea que termina («Hecha: ejecutar las pruebas. 4 de 7»).
- Al terminar un turno con una revisión de código, Ctrl+IA lo resume: «Revisión: 5 hallazgos, 2 confirmados».
- Las listas de la sesión (Ctrl+Mayús+I) tienen tres páginas nuevas, de Ctrl+1 a Ctrl+7: «Tareas del agente», «Subagentes» y «Hallazgos de la revisión».
- Tareas del agente (Ver, «Tareas del agente...», Ctrl+Mayús+J): la lista de pasos del agente con su estado, pendiente, en curso o hecha, y cuántos lleva hechos en la etiqueta. Sale de la lista de tareas de Claude Code y del plan de Codex y de Gemini, también en las sesiones de otros programas.
- Subagentes: qué encargó el agente a cada subagente, cuántos pasos dio y cuántos archivos editó; Intro muestra lo que hizo paso a paso, los archivos que cambió, las órdenes que ejecutó y su respuesta. Los archivos que cambian los subagentes ya cuentan en «Archivos cambiados».
- Hallazgos de una revisión de código, uno por fila con su archivo, línea, categoría, veredicto y, tras corregirlos, su resultado. Ctrl+R prepara en el cuadro de respuesta un mensaje para que el agente corrija el hallazgo, sin enviarlo nunca solo.
- Archivos cambiados: Ctrl+L lee el archivo entero tal como está ahora, Ctrl+O lo abre con su programa, Ctrl+E en el editor de código, Ctrl+Mayús+E lo muestra en el Explorador y Ctrl+Mayús+C copia su contenido. Si se reescribió sin cambios, la fila dice «sin líneas cambiadas».
- Enlaces: también salen las rutas de archivos de tu equipo que menciona el agente (C:\..., rutas de red, file:///..., rutas de la carpeta de la sesión con su número de línea), con si existen; Intro los abre, y también se pueden leer, abrir en el editor o mostrar en el Explorador. Por seguridad, nunca se abren programas, scripts ni accesos directos.
- Órdenes ejecutadas: nueva columna «Resultado» (correcta, con error o sin resultado); Intro muestra la orden con su salida y Ctrl+Mayús+C copia la salida.
- Codex: en sus conversaciones guardadas, las listas de la sesión ya muestran los archivos cambiados con sus diferencias, las órdenes con su salida y si fallaron, y los subagentes.

- Actualizaciones automáticas desde xebolax.synology.me/CtrlIA: Ctrl+IA comprueba al abrirse y una vez al día si hay una versión nueva, te muestra sus novedades y la instala con «Actualizar ahora», sin tocar tus datos y volviendo a la versión anterior si algo sale mal. Solo acepta versiones firmadas por el autor. Se puede desactivar en Preferencias, General, «Buscar actualizaciones automáticamente».
- Ayuda, «Invítame a un café si te gusta mi trabajo»: abre la página de donaciones de PayPal.
- «Acerca de» dice el autor: Héctor J. Benítez Corredera.

### Correcciones

- En las sesiones de la terminal y la app de Claude, «Archivos cambiados» no enseñaba los cambios de cada archivo; ahora sí, y también cuenta los cuadernos editados (NotebookEdit).
- En las conversaciones guardadas de Codex, las órdenes de la página «Órdenes ejecutadas» ya no llevan pegada su salida.

- Con Claude Code, el texto que Claude escribe justo antes de una pregunta podía no llegar a la lista de mensajes; ahora se rescata y se guarda como un mensaje más.
- Los campos de una línea con un texto largo, como el título de «Continuar aquí», se abrían mostrando solo el final; ahora se ve el principio, con todo el texto seleccionado para escribir encima.
- El manual y los mensajes con formato ya no se ven oscuros dentro de una ventana clara cuando Windows está en modo oscuro.
- Si la lista mostraba un grupo y lo renombras, la vista sigue al nombre nuevo; si lo borras, vuelve a «Todas» y te lo dice, en lugar de quedarse vacía.
- Al cambiar a una vista sin sesiones, Ctrl+IA dice «No hay sesiones en esta vista» en lugar de solo «0 sesiones».
- Si enviabas un mensaje justo al abrir una sesión y el equipo iba cargado, el mensaje podía desaparecer de la lista hasta volver a abrirla. Ya no ocurre.
- Los registros ya no hacen parecer un fallo lo que no lo es: si el programa cierra con normalidad, los avisos de Windows que se gestionaron solos quedan marcados como no mortales, y un agente que cierra Ctrl+IA aparece como «detenido por Ctrl+IA».

## Versión 1.0.0 - 2026-10-17

### Novedades

- Primera versión de Ctrl+IA: una sola ventana, accesible con NVDA y JAWS, para conversar con los agentes de IA de programación que tienes instalados en tu equipo.
- Agentes compatibles: Claude Code (Anthropic), Codex (OpenAI), Antigravity CLI (Google) y Gemini CLI. Opcionalmente, los adaptadores ACP de Claude Code, Codex y Antigravity, que se activan en Preferencias, Agentes.
- Agentes ACP personalizados: añade cualquier otro agente compatible con ACP desde Herramientas, «Agentes ACP personalizados...».
- Ctrl+IA usa la suscripción que ya tienes con cada servicio y se niega a usar claves de API de Claude, que se cobran por uso, salvo que lo permitas en Preferencias.
- Ventana principal en tres zonas: lista de sesiones, lista de mensajes y cuadro de respuesta. F6 y Mayús+F6 las recorren; Alt+1, Alt+2 y Alt+3 llevan a cada una; Alt+4 lee la barra de estado.
- Lista de sesiones única con las sesiones creadas en Ctrl+IA y las de otros programas: Claude Code en la terminal, la app de escritorio de Claude, Cowork, Codex y la app de Antigravity.
- Vistas del menú Ver, Mostrar (te necesitan, trabajando, sin leer, favoritas, por agente, por origen, ocultas, archivadas y por grupo), seis formas de ordenar, filtro por texto con Ctrl+F y columnas a tu gusto.
- Navegación por columnas en todas las listas: flechas izquierda y derecha, y Ctrl+1 a Ctrl+9 para leer una columna concreta.
- Diálogo «Nueva sesión» (Ctrl+N) con agente, carpeta, copia aislada en una rama nueva de git, título, modelo, esfuerzo, modo de permisos y primer mensaje. Con Codex y Antigravity, la lista de modelos se pide al propio agente.
- «Continuar aquí» (Ctrl+Mayús+N): sigue en Ctrl+IA una sesión de otro programa con toda su conversación.
- Clonar un repositorio de GitHub y empezar a trabajar en él desde el menú Archivo.
- Envío con Ctrl+Intro, cola de mensajes mientras el agente trabaja, «Enviar ahora» (Ctrl+Mayús+Intro) y «Detener» (Ctrl+.).
- Adjuntar archivos e imágenes, y pegar imágenes con Ctrl+V en el cuadro de respuesta.
- Comandos de barra y habilidades del agente (Ctrl+/) y plantillas de mensajes reutilizables (Ctrl+Mayús+P).
- Diálogo para responder al agente (Ctrl+Mayús+A): permisos, preguntas y planes, con el detalle completo y una opción inofensiva en Intro.
- Antigravity: aviso de cada acción denegada con la opción «Permitir y reintentar», y un editor de sus reglas de permisos.
- Opciones de cada sesión (Ctrl+Mayús+O): título, modelo, esfuerzo y modo de permisos.
- Estado del turno (Ctrl+Mayús+T), uso de contexto y límites de la cuenta (Ctrl+Mayús+U), y avisos cuando se acercan al máximo.
- Lectura de mensajes con formato o como texto plano, búsqueda dentro de la sesión (Ctrl+F, F3) y en todas las sesiones (Ctrl+Mayús+S).
- Listas de la sesión: bloques de código, enlaces, archivos cambiados con sus diferencias y órdenes ejecutadas, para ver, copiar o guardar.
- Seguimiento en vivo de las sesiones de Claude Code abiertas en otros programas.
- «Lo que el agente sabe de ti» (Ctrl+Mayús+K): los archivos de instrucciones y memoria de cada agente, para verlos, editarlos o crearlos.
- Organización: renombrar, favoritas, ocultar, borrar, grupos y exportar a Markdown, HTML o texto.
- Avisos por voz configurables, sonidos, notificaciones de Windows, historial de avisos (Ctrl+Mayús+H) y silencio rápido de la voz (Ctrl+Mayús+V).
- «Agentes instalados»: comprueba qué agentes tienes, los instala y abre su inicio de sesión.
- Preferencias en seis pestañas: General, Agentes, Historial, Mensajes, Anuncios y Avanzado.
- Ayuda en el programa: manual (F1), lista de teclas (Ctrl+F1), novedades y ayuda del control enfocado (Ctrl+H).
- Versión portable: todo se guarda en la carpeta data, junto al programa. Incluye un paquete de diagnóstico sin datos personales para informar de fallos.
