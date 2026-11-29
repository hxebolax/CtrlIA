"""Paquete principal de la aplicación.

- ``core``: rutas, versión, configuración, registro, instancia única, voz.
- ``services``: lógica sin wx (se puede probar sin interfaz).
- ``ui``: ventanas y diálogos.

Importar el paquete instala ya ``_``, ``N_``, ``ngettext`` y compañía (en español, sin catálogo): muchos módulos
marcan sus constantes con ``N_`` al importarse, antes de que ``main.py`` elija el idioma.
"""

from app.core import i18n as _i18n  # noqa: F401 - instala las funciones de traducción en builtins
