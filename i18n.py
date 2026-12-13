"""Interface translations.

Spanish is the source language; English is a plain mapping. The language
is chosen at startup from the saved setting or the system locale, and
``tr`` returns the source text unchanged for Spanish.
"""

_language = "es"

TRANSLATIONS = {
    # Fields (Apariencia / Comportamiento)
    "Título del menú": "Menu title",
    "Color del título": "Title colour",
    "Fondos (uno por línea)": "Wallpapers (one per line)",
    "boot():/fondo.png": "boot():/wallpaper.png",
    "Ajuste del fondo": "Wallpaper style",
    "stretched, centered o tiled": "stretched, centered or tiled",
    "Color del texto": "Text colour",
    "Color del texto brillante": "Bright text colour",
    "Fondo del texto": "Text background",
    "Fondo del texto brillante": "Bright text background",
    "Margen del terminal (px)": "Terminal margin (px)",
    "Degradado del margen (px)": "Margin gradient (px)",
    "Fuente del terminal": "Terminal font",
    "boot():/fuente.psf": "boot():/font.psf",
    "Escala de la fuente": "Font scale",
    "Resolución del menú": "Menu resolution",
    "Espera (segundos)": "Timeout (seconds)",
    "5 o no": "5 or no",
    "Entrada predeterminada": "Default entry",
    "1 o una ruta de entrada": "1 or an entry path",
    "Recordar última entrada (UEFI)": "Remember last entry (UEFI)",
    "yes o no": "yes or no",
    "Permitir edición al arrancar": "Allow editing at boot",
    # Tabs and main window
    "Apariencia": "Appearance",
    "Comportamiento": "Behaviour",
    "Entradas": "Entries",
    "Configuración": "Configuration",
    "Abrir…": "Open…",
    "Buscar en el sistema…": "Find on this system…",
    "Revisar y guardar…": "Review and save…",
    "Validar": "Validate",
    "Copias de seguridad…": "Backups…",
    "Guardar como…": "Save as…",
    "Abrir ejemplo": "Open example",
    "Vista previa…": "Preview…",
    "Las rutas de los fondos deben ser accesibles para Limine al arrancar.":
        "Wallpaper paths must be reachable by Limine at boot time.",
    "Ejemplo · configuración de prueba": "Example · test configuration",
    "Sin cambios": "No changes",
    "Cambios sin guardar": "Unsaved changes",
    "entrada": "entry",
    "entradas": "entries",
    "¿Descartar los cambios del borrador?": "Discard the draft changes?",
    "Edita las directivas repetidas en Configuración.":
        "Edit repeated directives in the Configuration tab.",
    "Elegir…": "Choose…",
    "Elegir color": "Choose colour",
    # Entries tab and guided editor
    "Entrada del menú": "Menu entry",
    "Protocolo": "Protocol",
    "Añadir…": "Add…",
    "Editar…": "Edit…",
    "Subir": "Move up",
    "Bajar": "Move down",
    "Eliminar…": "Delete…",
    "Eliminar entrada": "Delete entry",
    "¿Eliminar «{title}» y sus subentradas del borrador?":
        "Delete “{title}” and its sub-entries from the draft?",
    "La entrada ya está en el extremo de su grupo.":
        "The entry is already at the end of its group.",
    "Añadir entrada": "Add entry",
    "Editar entrada": "Edit entry",
    "Nueva entrada": "New entry",
    "Detectados en la partición": "Detected on the boot partition",
    "— Elegir un kernel detectado —": "— Choose a detected kernel —",
    "Título": "Title",
    "Ruta": "Path",
    "Examinar…": "Browse…",
    "Módulos (uno por línea)": "Modules (one per line)",
    "Parámetros (cmdline)": "Parameters (cmdline)",
    "Otras opciones y comentarios": "Other options and comments",
    "Las líneas de «Otras opciones» se conservan tal cual.":
        "Lines under “Other options” are kept exactly as they are.",
    "Aplicar": "Apply",
    "Cancelar": "Cancel",
    "La entrada necesita un título.": "The entry needs a title.",
    "Seleccionar archivo de arranque": "Select boot file",
    "Todos los archivos (*)": "All files (*)",
    # Preview
    "Vista previa del menú de arranque": "Boot menu preview",
    "Vista previa: muestra cómo quedaría el menú con los valores actuales.":
        "Preview: how the menu would look with the current values.",
    "Cerrar": "Close",
    "Fondo no disponible: «{missing}» (no se encontró en la partición de arranque).":
        "Wallpaper unavailable: “{missing}” (not found on the boot partition).",
    # Backups
    "Copias de seguridad": "Backups",
    "Se crea una copia automáticamente cada vez que guardas. "
    "Al cargar una, pasa al borrador: revisa el cambio y guarda "
    "para aplicarla (se creará otra copia del estado actual).":
        "A backup is created automatically every time you save. "
        "Loading one puts it in the draft: review the change and save "
        "to apply it (another backup of the current state will be created).",
    "Cargar en el editor": "Load into the editor",
    "En disco": "On disk",
    "Copia": "Backup",
    "Sin diferencias con el archivo en disco.":
        "No differences from the file on disk.",
    "No se pudo leer la copia: {error}": "Could not read the backup: {error}",
    "Abre primero una configuración para ver sus copias de seguridad.":
        "Open a configuration first to see its backups.",
    "Todavía no hay copias de seguridad junto a esta configuración. "
    "Se crea una automáticamente cada vez que guardas.":
        "There are no backups next to this configuration yet. "
        "One is created automatically every time you save.",
    "Copia cargada en el borrador: {name}. Guarda para aplicarla.":
        "Backup loaded into the draft: {name}. Save to apply it.",
    # Opening, finding, saving
    "Abrir configuración de Limine": "Open Limine configuration",
    "Buscar configuración": "Find configuration",
    "No se encontraron archivos en las rutas habituales. Selecciona el archivo manualmente.":
        "No files were found in the usual locations. Select the file manually.",
    "Configuraciones encontradas": "Configurations found",
    "Elige la configuración que usa tu instalación":
        "Choose the configuration your installation uses",
    "No se pudo leer {path}: {error}": "Could not read {path}: {error}",
    "Guardar configuración": "Save configuration",
    "El archivo ya contiene esta configuración.":
        "The file already contains this configuration.",
    "Copia de seguridad: {backup}": "Backup: {backup}",
    "Se creó el archivo de configuración.": "The configuration file was created.",
    "Configuración guardada": "Configuration saved",
    "Revisar cambios": "Review changes",
    "Si reordenaste entradas, revisa el valor de default_entry. "
    "Si Limine verifica la configuración con Secure Boot, actualiza el hash "
    "mediante el procedimiento de tu distribución.":
        "If you reordered entries, check the default_entry value. "
        "If Limine verifies the configuration with Secure Boot, update the hash "
        "using your distribution's procedure.",
    "Avisos:": "Warnings:",
    "Propuesta": "Proposed",
    "Cambios de fin de línea.": "Line-ending changes only.",
    "Guardar": "Save",
    # Validation
    "Validación básica": "Basic validation",
    "La configuración pasó la revisión básica. Comprueba las rutas "
    "y los parámetros de tu equipo.":
        "The configuration passed the basic check. Verify the paths "
        "and parameters for your machine.",
    "{label}: valor inválido.": "{label}: invalid value.",
    "Añade al menos una entrada de arranque (/Nombre).":
        "Add at least one boot entry (/Name).",
    "Línea {number}: título vacío o nivel de entrada inválido.":
        "Line {number}: empty title or invalid entry level.",
    "Línea {number}: falta el protocolo de arranque.":
        "Line {number}: missing boot protocol.",
    "La configuración contiene caracteres nulos.":
        "The configuration contains null characters.",
    "default_entry: «{value}» no corresponde a ninguna entrada.":
        "default_entry: “{value}” does not match any entry.",
    "default_entry: no existe la entrada «{value}».":
        "default_entry: entry “{value}” does not exist.",
    "default_entry: «{value}» es un directorio y desactiva "
    "el arranque automático.":
        "default_entry: “{value}” is a directory and disables autoboot.",
    "{key}: «{value}» no se encontró en la partición de arranque.":
        "{key}: “{value}” was not found on the boot partition.",
    # Privileged helper and storage errors (shown through the GUI)
    "Instala el paquete de Limine Editor para editar archivos protegidos.":
        "Install the Limine Editor package to edit protected files.",
    "La autorización administrativa no se completó.":
        "Administrative authorisation was not completed.",
    "Selecciona un archivo de configuración regular.":
        "Select a regular configuration file.",
    "El archivo supera el límite de 16 MiB.":
        "The file exceeds the 16 MiB limit.",
    "El archivo cambió en disco. Vuelve a abrirlo antes de guardar.":
        "The file changed on disk. Reopen it before saving.",
    "El archivo cambió durante el guardado.":
        "The file changed while saving.",
    "Ya existe un archivo en esa ubicación.":
        "A file already exists at that location.",
    "El acceso administrativo requiere un archivo limine.conf existente.":
        "Administrative access requires an existing limine.conf file.",
    "La ruta real debe corresponder a limine.conf.":
        "The real path must be limine.conf.",
    "Abre el archivo existente antes de guardarlo.":
        "Open the existing file before saving it.",
    "Operación desconocida.": "Unknown operation.",
    "Añadir subentrada…": "Add sub-entry…",
    "Duplicar": "Duplicate",
    "Predeterminada": "Set as default",
    "Entrada predeterminada: {path}": "Default entry: {path}",
    "Selecciona primero una entrada.": "Select an entry first.",
    "Título duplicado: «{title}» aparece {count} veces en el mismo nivel.":
        "Duplicate title: “{title}” appears {count} times at the same level.",
    "cmdline: root=UUID={uuid} no existe en este equipo.":
        "cmdline: root=UUID={uuid} does not exist on this machine.",
    "Deshacer": "Undo",
    "Rehacer": "Redo",
    "Vista previa": "Preview",
    "Tema": "Theme",
    "Aplicar tema": "Apply theme",
    "Oscuro": "Dark",
    "Claro": "Light",
    "Retro": "Retro",
    "Paleta del terminal": "Terminal palette",
    "Paleta brillante": "Bright palette",
    "Color {n} de la paleta": "Palette colour {n}",
    "Secure Boot está activado en este equipo: si inscribiste el hash de limine.conf (limine enroll-config), reinscríbelo tras guardar o el arranque se detendrá.":
        "Secure Boot is enabled on this machine: if you enrolled the limine.conf hash (limine enroll-config), re-enroll it after saving or booting will stop.",
    # Language selector
    "Idioma": "Language",
    "El idioma se aplicará al reiniciar Limine Editor.":
        "The language will apply when Limine Editor restarts.",
}


def set_language(code):
    global _language
    _language = "en" if code == "en" else "es"


def language():
    return _language


def tr(text):
    if _language == "en":
        return TRANSLATIONS.get(text, text)
    return text
