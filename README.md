**Español** | [English](README.en.md)

# Ctrl+IA

Ctrl+IA es una interfaz de chat para Windows, accesible con lector de pantalla y teclado, para los agentes de IA de programación que usas en tu equipo: Claude Code, Codex, Antigravity CLI, agentes ACP como Gemini CLI o GitHub Copilot CLI, y Ollama, además de agentes que trabajan en otro equipo por SSH. Reúne todas tus conversaciones en una sola ventana, pensada desde el principio para NVDA, JAWS y Narrador. No es un modelo de IA: abre el programa oficial de cada agente con la cuenta en la que ya iniciaste sesión.

- Autor: Héctor J. Benítez Corredera.
- Versión actual: 1.8.0.
- Descarga: <https://github.com/hxebolax/CtrlIA/releases/latest>.
- Licencia: GNU GPL versión 3.

Este documento tiene dos partes: la primera es para quien usa Ctrl+IA y la segunda para quien quiere compilarlo, traducirlo o contribuir.

## Para quien usa Ctrl+IA

### Qué es Ctrl+IA

Un agente de IA de programación, además de conversar, lee los archivos de tu proyecto, los modifica y ejecuta órdenes. Cada empresa ofrece el suyo con su propio programa, y no todos se manejan bien con un lector de pantalla. Ctrl+IA los reúne en una interfaz única: una lista de sesiones, una lista de mensajes y un cuadro de respuesta, sin botoneras, con todo en menús y atajos de teclado.

Lo que hagas se cobra como si usaras el agente directamente, normalmente dentro de tu suscripción. Ctrl+IA es gratuito y nunca usa por su cuenta claves de API de pago.

| Agente | Empresa | Qué necesitas |
| --- | --- | --- |
| Claude Code | Anthropic | Tu suscripción de Claude |
| Codex | OpenAI | Tu cuenta de ChatGPT |
| Antigravity CLI (también abre Antigravity IDE y su app) | Google | Tu suscripción de Google |
| Gemini CLI | Google | Licencia de empresa o clave de API de pago |
| Otros agentes ACP: GitHub Copilot CLI, OpenCode, Goose, Qwen Code, Kilo Code, Cline y los que añadas | Varias | La cuenta de cada agente |
| Ollama (modelos en tu equipo, solo chat) | Ollama | Ninguna; gratis |

Los otros agentes ACP vienen ocultos y se muestran en Preferencias, Agentes. Claude Code, Codex y otros agentes pueden trabajar también en un Mac, un Linux u otro Windows al que entras por SSH.

### Qué puedes hacer

#### Conversar con los agentes

- Crear una sesión con Ctrl+N: eliges el agente, la carpeta del proyecto, el modelo, el esfuerzo y el modo de permisos (qué puede hacer sin preguntarte).
- Trabajar, si quieres, en una copia aislada del repositorio con una rama de git nueva, sin tocar tu copia habitual.
- Escribir en el cuadro de respuesta, donde Intro empieza una línea nueva y Ctrl+Intro envía. Lo que envías mientras el agente trabaja espera en cola; Ctrl+Mayús+Intro lo interrumpe y le pasa tu mensaje al momento, y Ctrl+Alt+Intro añade un matiz al turno en marcha sin detenerlo (Claude Code y Codex).
- Adjuntar archivos e imágenes con Ctrl+Mayús+F, arrastrándolos desde el Explorador o pegándolos con Ctrl+V.
- Seguir aquí, con «Continuar aquí» (Ctrl+Mayús+N), una conversación empezada en la terminal o en la app del agente, y bifurcar o reintentar desde cualquier mensaje sin tocar la original.
- Hacer una pregunta rápida que no se añade a la sesión («Preguntar aparte», Ctrl+Alt+S), compactar la conversación, elegir comandos de barra (Ctrl+/) y guardar plantillas de mensajes.

#### Leer y escuchar las respuestas

- Oír cada respuesta al llegar, por tu lector de pantalla o, sin él, con la voz de Windows, sin las marcas de formato. Opcionalmente, por frases mientras el agente la escribe.
- Abrir un mensaje con Intro en un visor con formato (encabezados, listas y tablas reales para tu lector) o como texto para leerlo línea a línea, y leer la conversación entera como una página con un encabezado por mensaje (Ctrl+Alt+L).
- Cambiar la vista de los mensajes con F11 (solo las respuestas, solo lo tuyo, las acciones o los errores), saltar entre respuestas con F12, marcar mensajes favoritos y citar un fragmento en tu respuesta con Ctrl+R.
- Reunir en las listas de la sesión (Ctrl+Mayús+I) los bloques de código, los enlaces, los archivos cambiados, las órdenes ejecutadas, las tareas del agente, los subagentes, los errores, los commits y los cambios sin confirmar en git.
- Buscar dentro de una sesión (Ctrl+F) o en todas a la vez (Ctrl+Mayús+S).

#### Responder a permisos, preguntas y planes

- Cuando el agente necesita un permiso, te hace una pregunta o te propone un plan, suena un aviso, la sesión pasa a «Te necesita» y, si estás en otro programa, recibes una notificación de Windows. Ctrl+Mayús+A abre la petición con todo su detalle.
- Intro elige siempre la opción inofensiva (denegar, no responder o seguir planificando): un Intro de más nunca autoriza nada. Ctrl+IA nunca responde por ti.
- Las preguntas que el agente escribe al final de su respuesta se contestan en el mismo diálogo, con sus opciones para elegir con las flechas.
- Permisos de la sesión (Ctrl+Mayús+M) muestra lo que el agente puede hacer sin preguntarte y te deja quitarlo.

#### Organizar tus sesiones

- Elegir las columnas de la lista y su orden, y oír cada columna por separado con Ctrl+1 a Ctrl+0.
- Filtrar con vistas («Te necesitan», «Trabajando», «Con respuestas sin leer», por agente, por equipo...), ordenar y buscar por texto.
- Marcar favoritas, ocultar, dar por terminadas y reunir sesiones en grupos (Ctrl+G), y ver lo que ocupa cada una en el informe de sesiones (Ctrl+I).
- Ver, solo para leer, las conversaciones que ya tienes en la terminal y las apps de Claude Code, Codex, Antigravity y Ollama. Ctrl+IA guarda además una copia de las de Claude Code, para que no las pierdas cuando este las borra.

#### Archivos, git y GitHub

- Devolver los archivos de la carpeta a como estaban antes de cualquiera de tus mensajes (Ctrl+Alt+Z) y rehacerlo después. Ctrl+IA guarda esas fotos en un repositorio aparte que nunca toca el tuyo.
- Clonar un repositorio de GitHub y empezar una sesión en él.
- Seguir la PR que abre el agente: Ctrl+IA te avisa cuando sus comprobaciones automáticas fallan o pasan, te lee el fallo y prepara el mensaje para que el agente lo arregle.

#### Varios agentes a la vez

- Enviar una respuesta a otra sesión, de cualquier agente, con Ctrl+Alt+R: por ejemplo, para que Codex revise lo que ha hecho Claude.
- Dejar que dos sesiones conversen solas unos turnos (Ctrl+Alt+Mayús+R), con plantillas como constructor y revisor, segunda opinión, debate o plan y ejecución, y aprobar cada relevo a mano si quieres. Las peticiones de permiso siguen llegando a ti.

#### Skills, herramientas y configuración de los agentes

- Mantener un catálogo de skills (carpetas con un SKILL.md con instrucciones para un trabajo concreto) en el gestor de skills (Ctrl+Alt+G) y elegir en cada sesión cuáles usa, con cualquier agente. Trae 14 de ejemplo para programar aplicaciones wxPython accesibles.
- Instalar, iniciar sesión y actualizar cada agente desde Herramientas, «Agentes instalados...».
- Cambiar la configuración de cada agente (Ctrl+Mayús+W) en una lista accesible, con la explicación de cada opción y sin riesgo de estropear su archivo.
- Ver y editar los archivos de instrucciones, generales y de cada proyecto, y la memoria que lee cada agente (Ctrl+Mayús+K), y crear memorias y subagentes.
- Consultar las herramientas que tiene cargadas el agente (Ctrl+Alt+H), reconectar o desactivar sus servidores MCP (Ctrl+Alt+M) y seguir en vivo sus subagentes y órdenes en segundo plano (Ctrl+Alt+A).

#### Agentes en otro equipo por SSH

- Manejar desde Windows, con tu lector, los agentes y los proyectos de un Mac, un Linux u otro Windows (con su servidor OpenSSH). Claude Code y Codex funcionan de forma estable; Gemini CLI, Antigravity CLI, los agentes ACP personalizados y Ollama por túnel, de forma experimental.
- Ctrl+IA entra solo con tu clave SSH, nunca con contraseñas, y comprueba el equipo línea a línea con la solución de cada problema.

#### Uso, límites y avisos

- Ver en la barra de estado el contexto usado, y en «Uso y límites» (Ctrl+Mayús+U) los tokens y el coste equivalente.
- Consultar a la vez los límites de uso de tus cuentas y cuándo se reinician (Ctrl+Mayús+Y), sin gastar cuota, con un aviso cuando pasas del 90 %.
- Recibir cada aviso por voz, en la línea braille, en la barra de estado y en el historial de avisos (Ctrl+Mayús+H), con sonidos que puedes cambiar por los tuyos.

#### Exportar, importar y copias de seguridad

- Exportar una sesión como Markdown, página web o texto (Ctrl+E), o muchas a la vez, cada una en su archivo o en un .zip para llevarlas a otro equipo e importarlas allí.
- Importar conversaciones de BasiliskLLM (.bskc) y de VoLlama (.json) para leerlas y continuarlas con el agente que quieras.
- Hacer copias de seguridad, cifradas si quieres y programadas cada día o cada semana, del historial, la memoria y los ajustes de tus agentes y de tus datos de Ctrl+IA, y restaurarlas en otro equipo.

#### Personalizar Ctrl+IA

- Ajustar en Preferencias (Ctrl+,) qué se lee, los avisos, los sonidos, la distribución de la ventana, el tema de colores y mucho más.
- Cambiar la tecla de cualquier acción de los menús en Herramientas, «Atajos de teclado...», y encontrar cualquier acción por su nombre con Ctrl+Mayús+F10.
- Pulsar Ctrl+H sobre cualquier control para saber qué hace.

### Novedades recientes

La versión 1.8.0 añade:

- **Ctrl+IA en inglés:** la interfaz y toda la documentación. El idioma se elige en Preferencias, General, «Idioma de la interfaz».
- **Protección contra los créditos de uso de Fable en Claude Code:** Fable solo se ofrece con los planes que lo incluyen. Si un turno con Fable empieza a cobrarse en créditos de uso, Ctrl+IA lo detiene y te avisa, y antes del siguiente mensaje te pregunta si quieres usar créditos de uso, cambiar de modelo o cancelar.
- **«Aprobar sin empezar todavía»** en los planes de Claude Code: das el plan por bueno sin que el agente empiece a cambiar nada.
- **Seguir cuando se reinicia el límite de uso:** si un límite de uso corta el turno, Ctrl+IA vuelve a enviar tu mensaje cuando se reinicia. Ctrl+. lo cancela, y se desactiva en Preferencias, Agentes.
- **Mensajes sugeridos por Claude:** si lo activas en Preferencias, Agentes, el siguiente mensaje que sugiere Claude aparece en el cuadro de respuesta vacío, listo para enviarlo o cambiarlo.
- **El agente sabe qué no tiene disponible aquí,** como el uso del ordenador o el navegador de su app de escritorio, y no te pide que actives algo que no existe en Ctrl+IA.
- **Mayús+Intro** escribe un salto de línea normal, sin caracteres extraños en el mensaje.
- **El visor con formato vuelve a texto** si deja de responder, en vez de quedarse en blanco.
- **Sonido al llegar al principio o al final de una lista.**
- **Importar conversaciones de VoLlama.**
- **Adjuntos de texto en cualquier codificación con Ollama,** como UTF-16 o Windows-1252.
- **Reinicios guardados de Codex** en los límites de uso de tus cuentas.
- **«Acerca de Ctrl+IA»** dice qué compilación es: commit, rama y fecha.

Y desde la 1.7.1, Ctrl+IA te avisa si está dentro de OneDrive u otra carpeta que se sincroniza con la nube, y se cierra en orden cuando apagas o reinicias Windows.

La lista completa de cambios está en [docs/changelog.md](docs/changelog.md).

### Requisitos

- Windows 10 u 11 de 64 bits.
- Un lector de pantalla si lo usas (NVDA, JAWS o Narrador). Sin él, Ctrl+IA habla con la voz de Windows, y puedes silenciarla si ves la pantalla.
- Al menos un agente instalado y con sesión iniciada. Ctrl+IA te ayuda a instalarlos desde Herramientas, «Agentes instalados...».
- Conexión a Internet, salvo con Ollama.
- Para algunas funciones:
  - Git para Windows: deshacer los cambios de archivos y la copia aislada.
  - `gh`, la herramienta de GitHub, con `gh auth login` hecho una vez: clonar repositorios y seguir las PR.
  - Node.js: instalar Codex, Gemini CLI y otros agentes ACP.
  - El cliente OpenSSH que ya trae Windows: agentes en otro equipo.

### Descargar e instalar

1. Entra en la página de la última versión: <https://github.com/hxebolax/CtrlIA/releases/latest>.
2. Descarga el archivo `CtrlIA_v<versión>.zip`, por ejemplo `CtrlIA_v1.8.0.zip`.
3. Extrae el ZIP completo en una carpeta que no se sincronice con la nube, por ejemplo `C:\CtrlIA`. Se crea una carpeta `CtrlIA`.
4. Abre `CtrlIA.exe`. Si Windows SmartScreen avisa, elige «Más información» y «Ejecutar de todas formas».

Ctrl+IA es portable: no se instala ni toca el registro de Windows. Todo lo que guarda (configuración, sesiones y registros) está en la carpeta `data`, junto al programa.

- Para llevártelo a otro equipo, copia la carpeta entera, con `data`.
- Para desinstalarlo, borra la carpeta. Copia antes `data` si quieres conservar tus sesiones.
- No lo pongas en OneDrive, Dropbox, Google Drive ni otra carpeta sincronizada: esos programas bloquean los archivos mientras los suben y pueden dejar las actualizaciones a medias. En muchos equipos, Documentos y el Escritorio están dentro de OneDrive.

### Primeros pasos

1. **Comprueba los agentes:** Herramientas, «Agentes instalados...». Si falta uno, «Instalar» (Alt+I); si no tiene sesión iniciada, «Iniciar sesión» (Alt+S).
2. **Crea una sesión:** pulsa Ctrl+N, elige el agente y la carpeta de tu proyecto y pulsa «Crear la sesión».
3. **Escribe y envía:** en el cuadro de respuesta (Alt+3), Intro empieza una línea nueva y Ctrl+Intro envía.
4. **Lee la respuesta:** Ctrl+IA la lee al llegar. Alt+2 va a la lista de mensajes, e Intro abre el mensaje en el visor.
5. **Responde a un permiso:** cuando suena el aviso, pulsa Ctrl+Mayús+A, lee el detalle y elige.

Alt+1, Alt+2 y Alt+3 llevan a la lista de sesiones, a la de mensajes y al cuadro de respuesta. Si no sabes qué hace un control, pulsa Ctrl+H sobre él.

### Actualizaciones automáticas firmadas

Ctrl+IA busca versiones nuevas una vez al día en su servidor y en GitHub, y también cuando quieras con Ayuda, «Buscar actualizaciones...». Si hay una, te muestra sus novedades y la instala con «Actualizar ahora»:

- Antes de instalar, comprueba que el paquete está firmado digitalmente y que el archivo llegó intacto. Si no, no lo instala.
- Sustituye los archivos del programa, nunca tus datos.
- Al terminar la descarga, te pregunta una sola vez si quieres reiniciar para aplicarla. Con «Más tarde», lo descargado se guarda para cuando quieras.
- Si la versión nueva no arranca, vuelve sola a la anterior.

La búsqueda automática se desactiva en Preferencias, General. Para actualizar a mano, descarga el ZIP nuevo y extráelo encima de la carpeta del programa.

### Idiomas

Ctrl+IA está en español y en inglés. El idioma se elige en Preferencias, General, «Idioma de la interfaz»:

- «Automático» (de fábrica): el idioma de Windows, si Ctrl+IA lo tiene; si no, el español.
- «Español» o «Inglés».

El cambio se aplica al reiniciar Ctrl+IA. El manual (F1), la lista de teclas y las novedades se abren en el idioma elegido.

### Privacidad

- Ctrl+IA no tiene servidores para tus datos. Tus mensajes los envía cada agente a su empresa, igual que desde su propio programa. Con Ollama no salen de tu equipo, y por SSH viajan cifrados.
- No guarda contraseñas, claves ni credenciales: cada agente usa su propia cuenta y gestiona su inicio de sesión, y SSH usa tu clave.
- Nunca usa claves de API de pago por su cuenta: si Claude Code fuera a usar una, Ctrl+IA detiene el mensaje y te avisa.
- Solo se conecta por su cuenta para buscar actualizaciones, y eso se puede desactivar.
- Al escribir sus registros, quita las claves y los datos sensibles que reconoce.

### Documentación

- **Manual:** dentro del programa con F1, o en [docs/manual.md](docs/manual.md) (en inglés, [docs/en/manual.md](docs/en/manual.md)).
- **Lista de teclas, ventana por ventana:** con Ctrl+F1, o en [docs/teclas.md](docs/teclas.md) (en inglés, [docs/en/teclas.md](docs/en/teclas.md)).
- **Novedades de cada versión:** en Ayuda, «Novedades de la versión», o en [docs/changelog.md](docs/changelog.md) (en inglés, [docs/en/changelog.md](docs/en/changelog.md)).

Cada documento se navega por encabezados con el lector de pantalla.

### Ayuda e informes de fallos

- Mira antes el manual (F1): explica cada función y los problemas más habituales en «Solución de problemas».
- Para informar de un fallo, usa Ayuda, «Informar de un fallo...». Ctrl+IA prepara un informe con la versión del programa, de Windows y de tus agentes y tu lector de pantalla, sin tus cuentas, rutas ni mensajes. Léelo y pulsa «Abrir una incidencia en GitHub»: no se publica nada hasta que lo envías tú.
- También puedes abrir una incidencia directamente en <https://github.com/hxebolax/CtrlIA/issues>, para fallos y para sugerencias. Cuenta qué hiciste, qué esperabas y qué pasó.
- Si te piden más datos, Herramientas, «Crear un paquete de diagnóstico...» prepara un ZIP con los registros, sin tus mensajes, sesiones, configuración ni claves.

### Apoyar el proyecto

Ctrl+IA es gratuito. Si te resulta útil y quieres apoyar su desarrollo, puedes hacer una donación en PayPal: <https://www.paypal.com/paypalme/hjbcdonaciones>, o desde el programa, en Ayuda, «Invítame a un café si te gusta mi trabajo».

## Para desarrolladores

### Tecnologías

- **Python 3.15** de 64 bits (`pyproject.toml` pide `>=3.15`).
- **wxPython 4.3** para la interfaz.
- **cx_Freeze** para compilar el ejecutable, con los runtimes de Visual C++ incluidos.
- Dependencias del programa ([requirements.txt](requirements.txt)): wxPython, accessible_output2 (voz por el lector de pantalla), markdown, requests, cryptography (firma de las actualizaciones), tomlkit y pyzipper.
- Dependencias de desarrollo ([requirements-dev.txt](requirements-dev.txt)): cx_Freeze, pytest, pytest-cov, ruff y comtypes.
- Traducciones con gettext, con herramientas propias que solo usan la biblioteca estándar.

Necesitas Windows 10 u 11 de 64 bits y Git para Windows. Para probar a fondo, un lector de pantalla (NVDA o JAWS) y al menos un agente instalado; las pruebas automáticas no necesitan ninguno.

### Estructura del proyecto

| Ruta | Contenido |
| --- | --- |
| `main.py` | Punto de entrada y orden de arranque |
| `app/core/` | Núcleo sin interfaz: rutas portables, versión, registro, configuración, base de datos SQLite, tareas en segundo plano, red y traducciones |
| `app/services/agentes/` | Un adaptador por agente (Claude Code, Codex, Antigravity, ACP, Ollama y SSH) sobre un contrato común |
| `app/services/` | Gestor de sesiones, historial de otros programas, configuración de los agentes, skills, exportar e importar, copias de seguridad y actualizador |
| `app/ui/` | Ventana principal, diálogos, avisos y capa de accesibilidad |
| `app/puente_mcp.py` | Puente MCP que da a los agentes las herramientas de Ctrl+IA |
| `data/` | Recursos que viajan con el programa: sonidos, icono, traducciones y skills de ejemplo |
| `docs/` | Manual, teclas y novedades en español; `docs/en/`, en inglés; y la arquitectura |
| `tests/` | Pruebas con pytest e imitaciones de los agentes en `tests/fakes/` |
| `tools/` | Comprobaciones de calidad, traducciones, empaquetado y generadores de sonidos e icono |
| `setup_cx.py` | Compilación con cx_Freeze |
| `entorno.bat` | Administración del entorno: crear, instalar, ejecutar, probar y compilar |

La arquitectura completa, con lo que hace cada módulo, las decisiones de diseño y las invariantes que no se deben romper, está en [docs/arquitectura.md](docs/arquitectura.md). Léela antes de cambiar nada.

### Preparar el entorno

Instala Python 3.15 de 64 bits (por ejemplo, con `py install 3.15` o desde python.org) y Git para Windows. Después:

```bat
git clone https://github.com/hxebolax/CtrlIA.git
cd CtrlIA
entorno.bat crear
```

`entorno.bat crear` crea el entorno virtual `.venv` con `py -3.15` e instala `requirements.txt` y `requirements-dev.txt`. Si el entorno ya existe, `entorno.bat instalar` solo instala las dependencias.

`entorno.bat` sin argumentos abre un menú numerado y accesible. Con un argumento ejecuta esa orden y termina con código 0 si todo va bien. Todas las órdenes se ejecutan desde la raíz del proyecto:

| Orden | Qué hace |
| --- | --- |
| `entorno.bat crear` | Crea o repara `.venv` e instala las dependencias |
| `entorno.bat instalar` | Instala las dependencias en el entorno existente |
| `entorno.bat actualizar` | Actualiza las dependencias a la última versión permitida |
| `entorno.bat ejecutar` | Ejecuta Ctrl+IA desde el código, sin consola |
| `entorno.bat depurar` | Ejecuta con consola, `-X dev` y registro detallado |
| `entorno.bat pruebas` | Pasa las pruebas |
| `entorno.bat compilar` | Comprueba y compila las traducciones, compila con cx_Freeze y empaqueta |
| `entorno.bat compilar-debug` | Compila con consola para ver errores (no se distribuye) |
| `entorno.bat empaquetar` | Solo empaqueta una compilación ya hecha |
| `entorno.bat comprobar` | Comprueba que la versión compilada arranca |
| `entorno.bat limpiar` | Borra `build`, `dist` y las cachés (no toca `.venv` ni `data`) |
| `entorno.bat datos` | Abre la carpeta `data` |
| `entorno.bat registros` | Abre la carpeta `data\logs` |
| `entorno.bat diagnostico` | Versiones de Python, wxPython y cx_Freeze, y si NVDA o JAWS están en marcha |
| `entorno.bat congelar` | Guarda las versiones exactas instaladas en `requirements-lock.txt` (archivo local) |

### Ejecutar desde el código

```bat
entorno.bat ejecutar
entorno.bat depurar
```

También directamente con `.venv\Scripts\python.exe main.py`. Con `--comprobar-arranque`, el programa arranca sin ventana y sale con código 0.

Desde el código, los datos se guardan en la carpeta `data` del proyecto, que no se versiona salvo los recursos del programa. Dos variables de entorno ayudan a probar:

- `APP_DATA_DIR`: usa otra carpeta de datos.
- `APP_IDIOMA`: fuerza un idioma de la interfaz sin tocar la configuración, por ejemplo `set APP_IDIOMA=en`.

### Pruebas

```bat
entorno.bat pruebas
```

Equivale a `.venv\Scripts\python.exe -m pytest tests -q`.

- Las pruebas nunca muestran ventanas, nunca hablan, nunca tocan la carpeta `data` real y no salen a Internet.
- Los agentes se sustituyen por imitaciones de `tests/fakes/`, así que no hace falta tener ninguno instalado.
- Por defecto no se ejecutan las marcadas `red` (necesitan Internet) ni `interfaz` (muestran ventanas o envían teclas). Se ejecutan con `-m red` o `-m interfaz`, y las lentas se excluyen con `-m "not lento"`.
- Cobertura: `.venv\Scripts\python.exe -m pytest --cov`.
- Las pocas pruebas que dependen de recursos que solo tiene quien publica las versiones se saltan solas.

### Comprobaciones de calidad

Antes de dar un cambio por terminado, todo esto debe pasar sin errores:

```bat
entorno.bat pruebas
.venv\Scripts\ruff.exe check app main.py tools tests
.venv\Scripts\python.exe tools\auditoria_rapida.py
.venv\Scripts\python.exe tools\comprobar_teclas.py
.venv\Scripts\python.exe tools\notas_version.py
```

- **`ruff check`:** errores reales, excepciones silenciadas y llamadas de registro mal formadas. La configuración está en [pyproject.toml](pyproject.toml).
- **`tools\auditoria_rapida.py`:** antipatrones en el código, como errores silenciados, peticiones sin tiempo límite, `shell=True`, rutas fuera de la carpeta portable, controles poco accesibles, hilos que tocan la interfaz o secretos. Las exclusiones justificadas van en `.auditoria-ignorar` o en un comentario `# auditoria: ignorar REGLA - motivo`.
- **`tools\comprobar_teclas.py`:** que los atajos del código y los de `docs/teclas.md` coinciden, sin duplicados en una misma ventana.
- **`tools\notas_version.py`:** que la versión actual tiene sus notas en `docs/changelog.md`.

### Compilar y empaquetar

```bat
entorno.bat compilar
entorno.bat comprobar
```

`entorno.bat compilar` hace tres pasos y se detiene en el primero que falle:

1. **Traducciones** (`tools\antes_de_compilar.py`): comprueba que todos los textos del código se pueden extraer y que cada catálogo `.po` los tiene traducidos, y compila los `.po` a `.mo`.
2. **Compilación** (`setup_cx.py build`): genera `build\CtrlIA\` con `CtrlIA.exe` (sin consola), `ctrlia-mcp.exe` (el puente MCP), las bibliotecas, los runtimes de Visual C++ y una carpeta `data` limpia con los sonidos, el icono, las traducciones, las skills de ejemplo y la documentación en cada idioma.
3. **Empaquetado** (`tools\empaquetar.py`): comprueba con `tools\verificar_build.py` que la compilación está completa y sin datos personales, la comprime en `build\CtrlIA_v<versión>.zip` y escribe el manifiesto firmado `build\version.json` que usa el actualizador.

Detalles:

- La versión sale de `APP_VERSION` en `app/core/version.py`; la de `pyproject.toml` debe coincidir, y lo comprueba una prueba.
- `setup_cx.py` copia de `data/` solo su lista blanca de carpetas y se detiene si alguien añade una carpeta personal.
- La firma del manifiesto solo la puede hacer quien publica las versiones oficiales. En cualquier otro equipo, el empaquetado se detiene en ese paso, pero `build\CtrlIA\` queda completa y se puede usar o comprimir tal cual. Esa compilación seguirá ofreciendo las actualizaciones oficiales; si no lo quieres, desactiva la búsqueda automática en Preferencias, General.
- `entorno.bat comprobar` arranca `build\CtrlIA\CtrlIA.exe --comprobar-arranque` con una carpeta de datos aparte, para no ensuciar la distribución.

### Traducir Ctrl+IA a otro idioma

El idioma del código es el español, y los demás idiomas se traducen con gettext (dominio `ctrlia`, catálogos en `data/locales/<idioma>/LC_MESSAGES/`). Las herramientas solo necesitan la biblioteca estándar:

1. Extrae los textos del código a `data\locales\ctrlia.pot`:

   ```bat
   .venv\Scripts\python.exe tools\extraer_cadenas.py
   ```

2. Crea el catálogo del idioma nuevo, por ejemplo el francés (`data\locales\fr\LC_MESSAGES\ctrlia.po`), o pon al día los que ya existen:

   ```bat
   .venv\Scripts\python.exe tools\actualizar_po.py --nuevo fr
   .venv\Scripts\python.exe tools\actualizar_po.py
   ```

3. Traduce el `.po` con Poedit o con cualquier editor de catálogos.
4. Compílalo a `.mo`:

   ```bat
   .venv\Scripts\python.exe tools\compilar_traducciones.py
   ```

5. Pruébalo sin tocar la configuración:

   ```bat
   set APP_IDIOMA=fr
   entorno.bat ejecutar
   ```

6. Traduce la documentación en `docs/<idioma>/`: `manual.md`, `teclas.md` y `changelog.md`, como en `docs/en/`.

Qué conviene saber:

- `extraer_cadenas.py` da error si a `_()` se le pasa algo que no es un texto literal, como una f-string o un `.format()` dentro. Un comentario `# Traductores: ...` justo encima de la llamada llega a quien traduce.
- Al actualizar, las traducciones existentes se conservan. Un texto que cambia poco se propone como aproximado («fuzzy») y no se usa hasta revisarlo.
- `compilar_traducciones.py` omite lo aproximado o sin traducir (se verá en español), no compila una traducción que pierda marcadores como `{nombre}` y avisa si cambia el número de letras de acceso `&`.
- `entorno.bat compilar` se detiene si un catálogo no tiene traducidos todos los textos del código.
- Para que el idioma se pueda elegir en Preferencias, añádelo a la opción «Idioma de la interfaz» (`general.idioma`, en `app/ui/dialogo_preferencias.py`). Para que su documentación viaje en la compilación, añade su código a `IDIOMAS_DOCUMENTACION` en `setup_cx.py`.

### Reglas para contribuir

Las contribuciones son bienvenidas. Si el cambio es grande, abre antes una incidencia para comentarlo, y envíalo como *pull request* desde tu copia (*fork*) del repositorio.

- **Idioma:** el código, los comentarios, los registros y los mensajes de commit van en español de España. Los textos de la interfaz se escriben en español y se marcan con `_()` para traducirlos.
- **Accesibilidad, comprobada siempre con un lector de pantalla:**
  - La etiqueta de cada control se crea justo antes del control.
  - Una misma letra de acceso `&` no se repite en una ventana ni en un menú.
  - Cada control tiene su ayuda de Ctrl+H.
  - Nada de `wx.MessageBox` ni cuadros nativos: se usan los diálogos de `app.ui.accesibilidad.dialogos`.
  - Las acciones van en menús y atajos de teclado, no en botoneras.
  - Nada existe solo como voz: cada aviso pasa por `app/ui/avisos.py`, que lo lleva también al historial, la barra de estado y el braille.
  - Toda lista tiene menú contextual.
- **Pruebas sin ventanas:** nunca `Show()`, un `MainLoop()` real ni `SetFocus` visibles. Hay una sola `wx.App` para toda la sesión (la fixture `app_wx` del conftest) y la voz está silenciada. Cada fallo corregido lleva su prueba.
- **Documentación en el mismo cambio:** cualquier cambio de la interfaz se documenta en `docs/manual.md` (solo para quien usa el programa, sin programación), en `docs/teclas.md` y en `docs/changelog.md`, y en sus versiones de `docs/en/`.
- **Comprobaciones:** todas las de «Comprobaciones de calidad», sin errores.
- **Invariantes:** respeta las de [docs/arquitectura.md](docs/arquitectura.md); entre ellas, nunca responder permisos por la persona, nunca escribir en las sesiones de otros programas, nunca usar claves de API y nunca distribuir datos personales.
- **Formato del código:** tabuladores y líneas de hasta 140 caracteres.

## Licencia

Ctrl+IA es software libre: puedes redistribuirlo y modificarlo según los términos de la Licencia Pública General de GNU (GNU GPL), versión 3, publicada por la Free Software Foundation. Se distribuye con la esperanza de que sea útil, pero sin ninguna garantía. El texto completo de la licencia está en el archivo [LICENSE](LICENSE).

Los agentes de IA con los que trabaja Ctrl+IA son programas de sus respectivas empresas, con sus propias licencias y condiciones de uso. Ctrl+IA no los incluye ni está afiliado a ellas.
