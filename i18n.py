"""Interface translations.

Spanish is the source language; the other languages are plain mappings.
The language is chosen at startup from the saved setting or the system
locale, and ``tr`` returns the source text unchanged for Spanish.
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
    "Archivo": "File",
    "Editar": "Edit",
    "Más…": "More…",
    "Opciones avanzadas": "Advanced options",
    "Fondo no disponible: «{missing}»": "Wallpaper unavailable: «{missing}»",
    "Simulación del menú. El firmware puede elegir otra resolución y la fuente puede variar.":
        "Menu simulation. The firmware may choose another resolution and the font may differ.",
    "Detectar otros sistemas…": "Detect other systems…",
    "No se encontraron cargadores UEFI nuevos registrados.": "No new registered UEFI bootloaders were found.",
    "Sistemas detectados": "Detected systems",
    "Selecciona los sistemas que quieres añadir al menú.": "Select the systems to add to the boot menu.",
    "Sistema": "System",
    "Ruta del cargador": "Bootloader path",
    "Añadir seleccionados": "Add selected",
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
    "cmdline: {token} no existe en este equipo.":
        "cmdline: {token} does not exist on this machine.",
    "Buscar entrada…": "Search entries…",
    "Exportar tema…": "Export theme…",
    "Importar tema…": "Import theme…",
    "Tema exportado a {path}.": "Theme exported to {path}.",
    "Tema importado desde {path}.": "Theme imported from {path}.",
    "El archivo no contiene un tema válido.": "The file does not contain a valid theme.",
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
    _language = code if code in ("en", "fr", "de") else "es"


def language():
    return _language


def tr(text):
    table = {"en": TRANSLATIONS, "fr": TRANSLATIONS_FR,
             "de": TRANSLATIONS_DE}.get(_language)
    return table.get(text, text) if table else text


TRANSLATIONS_FR = {
    "Título del menú": "Titre du menu",
    "Color del título": "Couleur du titre",
    "Fondos (uno por línea)": "Fonds d'écran (un par ligne)",
    "boot():/fondo.png": "boot():/fond.png",
    "Ajuste del fondo": "Ajustement du fond",
    "stretched, centered o tiled": "stretched, centered ou tiled",
    "Color del texto": "Couleur du texte",
    "Color del texto brillante": "Couleur du texte lumineux",
    "Fondo del texto": "Fond du texte",
    "Fondo del texto brillante": "Fond du texte lumineux",
    "Margen del terminal (px)": "Marge du terminal (px)",
    "Degradado del margen (px)": "Dégradé de la marge (px)",
    "Fuente del terminal": "Police du terminal",
    "boot():/fuente.psf": "boot():/police.psf",
    "Escala de la fuente": "Échelle de la police",
    "Resolución del menú": "Résolution du menu",
    "Espera (segundos)": "Délai (secondes)",
    "5 o no": "5 ou no",
    "Entrada predeterminada": "Entrée par défaut",
    "1 o una ruta de entrada": "1 ou un chemin d'entrée",
    "Recordar última entrada (UEFI)": "Mémoriser la dernière entrée (UEFI)",
    "yes o no": "yes ou no",
    "Permitir edición al arrancar": "Autoriser l'édition au démarrage",
    "Apariencia": "Apparence",
    "Comportamiento": "Comportement",
    "Entradas": "Entrées",
    "Configuración": "Configuration",
    "Abrir…": "Ouvrir…",
    "Buscar en el sistema…": "Rechercher sur le système…",
    "Revisar y guardar…": "Vérifier et enregistrer…",
    "Validar": "Valider",
    "Copias de seguridad…": "Sauvegardes…",
    "Guardar como…": "Enregistrer sous…",
    "Abrir ejemplo": "Ouvrir l'exemple",
    "Vista previa…": "Aperçu…",
    "Las rutas de los fondos deben ser accesibles para Limine al arrancar.":
        "Les chemins des fonds doivent être accessibles à Limine au démarrage.",
    "Ejemplo · configuración de prueba": "Exemple · configuration de test",
    "Sin cambios": "Aucune modification",
    "Cambios sin guardar": "Modifications non enregistrées",
    "entrada": "entrée",
    "entradas": "entrées",
    "¿Descartar los cambios del borrador?": "Abandonner les modifications du brouillon ?",
    "Edita las directivas repetidas en Configuración.":
        "Modifiez les directives répétées dans l'onglet Configuration.",
    "Elegir…": "Choisir…",
    "Elegir color": "Choisir la couleur",
    "Entrada del menú": "Entrée du menu",
    "Protocolo": "Protocole",
    "Añadir…": "Ajouter…",
    "Editar…": "Modifier…",
    "Subir": "Monter",
    "Bajar": "Descendre",
    "Eliminar…": "Supprimer…",
    "Eliminar entrada": "Supprimer l'entrée",
    "¿Eliminar «{title}» y sus subentradas del borrador?":
        "Supprimer « {title} » et ses sous-entrées du brouillon ?",
    "La entrada ya está en el extremo de su grupo.":
        "L'entrée est déjà à l'extrémité de son groupe.",
    "Añadir entrada": "Ajouter une entrée",
    "Editar entrada": "Modifier l'entrée",
    "Nueva entrada": "Nouvelle entrée",
    "Detectados en la partición": "Détectés sur la partition de démarrage",
    "— Elegir un kernel detectado —": "— Choisir un noyau détecté —",
    "Título": "Titre",
    "Ruta": "Chemin",
    "Examinar…": "Parcourir…",
    "Módulos (uno por línea)": "Modules (un par ligne)",
    "Parámetros (cmdline)": "Paramètres (cmdline)",
    "Otras opciones y comentarios": "Autres options et commentaires",
    "Las líneas de «Otras opciones» se conservan tal cual.":
        "Les lignes « Autres options » sont conservées telles quelles.",
    "Aplicar": "Appliquer",
    "Cancelar": "Annuler",
    "La entrada necesita un título.": "L'entrée a besoin d'un titre.",
    "Seleccionar archivo de arranque": "Sélectionner un fichier de démarrage",
    "Todos los archivos (*)": "Tous les fichiers (*)",
    "Vista previa del menú de arranque": "Aperçu du menu de démarrage",
    "Vista previa: muestra cómo quedaría el menú con los valores actuales.":
        "Aperçu : aspect du menu avec les valeurs actuelles.",
    "Cerrar": "Fermer",
    "Fondo no disponible: «{missing}» (no se encontró en la partición de arranque).":
        "Fond indisponible : « {missing} » (introuvable sur la partition de démarrage).",
    "Copias de seguridad": "Sauvegardes",
    "Se crea una copia automáticamente cada vez que guardas. "
    "Al cargar una, pasa al borrador: revisa el cambio y guarda "
    "para aplicarla (se creará otra copia del estado actual).":
        "Une sauvegarde est créée automatiquement à chaque enregistrement. "
        "Son chargement la place dans le brouillon : vérifiez le changement "
        "et enregistrez pour l'appliquer (une autre sauvegarde de l'état "
        "actuel sera créée).",
    "Cargar en el editor": "Charger dans l'éditeur",
    "En disco": "Sur le disque",
    "Copia": "Sauvegarde",
    "Sin diferencias con el archivo en disco.":
        "Aucune différence avec le fichier sur le disque.",
    "No se pudo leer la copia: {error}": "Impossible de lire la sauvegarde : {error}",
    "Abre primero una configuración para ver sus copias de seguridad.":
        "Ouvrez d'abord une configuration pour voir ses sauvegardes.",
    "Todavía no hay copias de seguridad junto a esta configuración. "
    "Se crea una automáticamente cada vez que guardas.":
        "Il n'y a pas encore de sauvegarde à côté de cette configuration. "
        "Une est créée automatiquement à chaque enregistrement.",
    "Copia cargada en el borrador: {name}. Guarda para aplicarla.":
        "Sauvegarde chargée dans le brouillon : {name}. Enregistrez pour l'appliquer.",
    "Abrir configuración de Limine": "Ouvrir la configuration de Limine",
    "Buscar configuración": "Rechercher la configuration",
    "No se encontraron archivos en las rutas habituales. Selecciona el archivo manualmente.":
        "Aucun fichier trouvé aux emplacements habituels. Sélectionnez le fichier manuellement.",
    "Configuraciones encontradas": "Configurations trouvées",
    "Elige la configuración que usa tu instalación":
        "Choisissez la configuration utilisée par votre installation",
    "No se pudo leer {path}: {error}": "Impossible de lire {path} : {error}",
    "Guardar configuración": "Enregistrer la configuration",
    "El archivo ya contiene esta configuración.":
        "Le fichier contient déjà cette configuration.",
    "Copia de seguridad: {backup}": "Sauvegarde : {backup}",
    "Se creó el archivo de configuración.": "Le fichier de configuration a été créé.",
    "Configuración guardada": "Configuration enregistrée",
    "Revisar cambios": "Vérifier les modifications",
    "Si reordenaste entradas, revisa el valor de default_entry. "
    "Si Limine verifica la configuración con Secure Boot, actualiza el hash "
    "mediante el procedimiento de tu distribución.":
        "Si vous avez réordonné les entrées, vérifiez la valeur de default_entry. "
        "Si Limine vérifie la configuration avec Secure Boot, mettez à jour le "
        "hachage selon la procédure de votre distribution.",
    "Avisos:": "Avertissements :",
    "Propuesta": "Proposition",
    "Cambios de fin de línea.": "Modifications de fin de ligne uniquement.",
    "Guardar": "Enregistrer",
    "Validación básica": "Validation de base",
    "La configuración pasó la revisión básica. Comprueba las rutas "
    "y los parámetros de tu equipo.":
        "La configuration a passé la vérification de base. Vérifiez les chemins "
        "et les paramètres de votre machine.",
    "{label}: valor inválido.": "{label} : valeur invalide.",
    "Añade al menos una entrada de arranque (/Nombre).":
        "Ajoutez au moins une entrée de démarrage (/Nom).",
    "Línea {number}: título vacío o nivel de entrada inválido.":
        "Ligne {number} : titre vide ou niveau d'entrée invalide.",
    "Línea {number}: falta el protocolo de arranque.":
        "Ligne {number} : protocole de démarrage manquant.",
    "La configuración contiene caracteres nulos.":
        "La configuration contient des caractères nuls.",
    "default_entry: «{value}» no corresponde a ninguna entrada.":
        "default_entry : « {value} » ne correspond à aucune entrée.",
    "default_entry: no existe la entrada «{value}».":
        "default_entry : l'entrée « {value} » n'existe pas.",
    "default_entry: «{value}» es un directorio y desactiva "
    "el arranque automático.":
        "default_entry : « {value} » est un répertoire et désactive le démarrage automatique.",
    "{key}: «{value}» no se encontró en la partición de arranque.":
        "{key} : « {value} » introuvable sur la partition de démarrage.",
    "Instala el paquete de Limine Editor para editar archivos protegidos.":
        "Installez le paquet Limine Editor pour modifier les fichiers protégés.",
    "La autorización administrativa no se completó.":
        "L'autorisation administrative n'a pas été achevée.",
    "Selecciona un archivo de configuración regular.":
        "Sélectionnez un fichier de configuration ordinaire.",
    "El archivo supera el límite de 16 MiB.": "Le fichier dépasse la limite de 16 Mio.",
    "El archivo cambió en disco. Vuelve a abrirlo antes de guardar.":
        "Le fichier a changé sur le disque. Rouvrez-le avant d'enregistrer.",
    "El archivo cambió durante el guardado.":
        "Le fichier a changé pendant l'enregistrement.",
    "Ya existe un archivo en esa ubicación.": "Un fichier existe déjà à cet emplacement.",
    "El acceso administrativo requiere un archivo limine.conf existente.":
        "L'accès administratif nécessite un fichier limine.conf existant.",
    "La ruta real debe corresponder a limine.conf.":
        "Le chemin réel doit correspondre à limine.conf.",
    "Abre el archivo existente antes de guardarlo.":
        "Ouvrez le fichier existant avant de l'enregistrer.",
    "Operación desconocida.": "Opération inconnue.",
    "Añadir subentrada…": "Ajouter une sous-entrée…",
    "Duplicar": "Dupliquer",
    "Predeterminada": "Définir par défaut",
    "Entrada predeterminada: {path}": "Entrée par défaut : {path}",
    "Selecciona primero una entrada.": "Sélectionnez d'abord une entrée.",
    "Título duplicado: «{title}» aparece {count} veces en el mismo nivel.":
        "Titre en double : « {title} » apparaît {count} fois au même niveau.",
    "cmdline: {token} no existe en este equipo.":
        "cmdline : {token} n'existe pas sur cette machine.",
    "Deshacer": "Annuler",
    "Rehacer": "Rétablir",
    "Vista previa": "Aperçu",
    "Tema": "Thème",
    "Aplicar tema": "Appliquer le thème",
    "Oscuro": "Sombre",
    "Claro": "Clair",
    "Retro": "Rétro",
    "Paleta del terminal": "Palette du terminal",
    "Paleta brillante": "Palette lumineuse",
    "Color {n} de la paleta": "Couleur {n} de la palette",
    "Secure Boot está activado en este equipo: si inscribiste el hash de limine.conf (limine enroll-config), reinscríbelo tras guardar o el arranque se detendrá.":
        "Secure Boot est activé sur cette machine : si vous avez inscrit le hachage de limine.conf (limine enroll-config), réinscrivez-le après l'enregistrement, sinon le démarrage s'arrêtera.",
    "Buscar entrada…": "Rechercher une entrée…",
    "Exportar tema…": "Exporter le thème…",
    "Importar tema…": "Importer un thème…",
    "Tema exportado a {path}.": "Thème exporté vers {path}.",
    "Tema importado desde {path}.": "Thème importé depuis {path}.",
    "El archivo no contiene un tema válido.": "Le fichier ne contient pas de thème valide.",
    "Idioma": "Langue",
    "El idioma se aplicará al reiniciar Limine Editor.":
        "La langue s'appliquera au redémarrage de Limine Editor.",
}

TRANSLATIONS_DE = {
    "Título del menú": "Menütitel",
    "Color del título": "Titelfarbe",
    "Fondos (uno por línea)": "Hintergründe (einer pro Zeile)",
    "boot():/fondo.png": "boot():/hintergrund.png",
    "Ajuste del fondo": "Hintergrundanpassung",
    "stretched, centered o tiled": "stretched, centered oder tiled",
    "Color del texto": "Textfarbe",
    "Color del texto brillante": "Helle Textfarbe",
    "Fondo del texto": "Texthintergrund",
    "Fondo del texto brillante": "Heller Texthintergrund",
    "Margen del terminal (px)": "Terminalrand (px)",
    "Degradado del margen (px)": "Randverlauf (px)",
    "Fuente del terminal": "Terminalschrift",
    "boot():/fuente.psf": "boot():/schrift.psf",
    "Escala de la fuente": "Schriftskalierung",
    "Resolución del menú": "Menüauflösung",
    "Espera (segundos)": "Wartezeit (Sekunden)",
    "5 o no": "5 oder no",
    "Entrada predeterminada": "Standardeintrag",
    "1 o una ruta de entrada": "1 oder ein Eintragspfad",
    "Recordar última entrada (UEFI)": "Letzten Eintrag merken (UEFI)",
    "yes o no": "yes oder no",
    "Permitir edición al arrancar": "Bearbeiten beim Start erlauben",
    "Apariencia": "Erscheinungsbild",
    "Comportamiento": "Verhalten",
    "Entradas": "Einträge",
    "Configuración": "Konfiguration",
    "Abrir…": "Öffnen…",
    "Buscar en el sistema…": "Auf diesem System suchen…",
    "Revisar y guardar…": "Prüfen und speichern…",
    "Validar": "Prüfen",
    "Copias de seguridad…": "Sicherungen…",
    "Guardar como…": "Speichern unter…",
    "Abrir ejemplo": "Beispiel öffnen",
    "Vista previa…": "Vorschau…",
    "Las rutas de los fondos deben ser accesibles para Limine al arrancar.":
        "Hintergrundpfade müssen für Limine beim Start erreichbar sein.",
    "Ejemplo · configuración de prueba": "Beispiel · Testkonfiguration",
    "Sin cambios": "Keine Änderungen",
    "Cambios sin guardar": "Ungespeicherte Änderungen",
    "entrada": "Eintrag",
    "entradas": "Einträge",
    "¿Descartar los cambios del borrador?": "Änderungen am Entwurf verwerfen?",
    "Edita las directivas repetidas en Configuración.":
        "Bearbeiten Sie wiederholte Direktiven im Tab Konfiguration.",
    "Elegir…": "Wählen…",
    "Elegir color": "Farbe wählen",
    "Entrada del menú": "Menüeintrag",
    "Protocolo": "Protokoll",
    "Añadir…": "Hinzufügen…",
    "Editar…": "Bearbeiten…",
    "Subir": "Nach oben",
    "Bajar": "Nach unten",
    "Eliminar…": "Löschen…",
    "Eliminar entrada": "Eintrag löschen",
    "¿Eliminar «{title}» y sus subentradas del borrador?":
        "„{title}“ und seine Untereinträge aus dem Entwurf löschen?",
    "La entrada ya está en el extremo de su grupo.":
        "Der Eintrag ist bereits am Ende seiner Gruppe.",
    "Añadir entrada": "Eintrag hinzufügen",
    "Editar entrada": "Eintrag bearbeiten",
    "Nueva entrada": "Neuer Eintrag",
    "Detectados en la partición": "Auf der Startpartition gefunden",
    "— Elegir un kernel detectado —": "— Gefundenen Kernel wählen —",
    "Título": "Titel",
    "Ruta": "Pfad",
    "Examinar…": "Durchsuchen…",
    "Módulos (uno por línea)": "Module (eines pro Zeile)",
    "Parámetros (cmdline)": "Parameter (cmdline)",
    "Otras opciones y comentarios": "Weitere Optionen und Kommentare",
    "Las líneas de «Otras opciones» se conservan tal cual.":
        "Zeilen unter „Weitere Optionen“ bleiben unverändert.",
    "Aplicar": "Anwenden",
    "Cancelar": "Abbrechen",
    "La entrada necesita un título.": "Der Eintrag braucht einen Titel.",
    "Seleccionar archivo de arranque": "Startdatei auswählen",
    "Todos los archivos (*)": "Alle Dateien (*)",
    "Vista previa del menú de arranque": "Vorschau des Startmenüs",
    "Vista previa: muestra cómo quedaría el menú con los valores actuales.":
        "Vorschau: So sieht das Menü mit den aktuellen Werten aus.",
    "Cerrar": "Schließen",
    "Fondo no disponible: «{missing}» (no se encontró en la partición de arranque).":
        "Hintergrund nicht verfügbar: „{missing}“ (auf der Startpartition nicht gefunden).",
    "Copias de seguridad": "Sicherungen",
    "Se crea una copia automáticamente cada vez que guardas. "
    "Al cargar una, pasa al borrador: revisa el cambio y guarda "
    "para aplicarla (se creará otra copia del estado actual).":
        "Bei jedem Speichern wird automatisch eine Sicherung erstellt. "
        "Beim Laden landet sie im Entwurf: Änderung prüfen und speichern, "
        "um sie anzuwenden (vom aktuellen Stand wird eine weitere Sicherung erstellt).",
    "Cargar en el editor": "In den Editor laden",
    "En disco": "Auf der Platte",
    "Copia": "Sicherung",
    "Sin diferencias con el archivo en disco.":
        "Keine Unterschiede zur Datei auf der Platte.",
    "No se pudo leer la copia: {error}": "Sicherung konnte nicht gelesen werden: {error}",
    "Abre primero una configuración para ver sus copias de seguridad.":
        "Öffnen Sie zuerst eine Konfiguration, um ihre Sicherungen zu sehen.",
    "Todavía no hay copias de seguridad junto a esta configuración. "
    "Se crea una automáticamente cada vez que guardas.":
        "Neben dieser Konfiguration gibt es noch keine Sicherungen. "
        "Bei jedem Speichern wird automatisch eine erstellt.",
    "Copia cargada en el borrador: {name}. Guarda para aplicarla.":
        "Sicherung in den Entwurf geladen: {name}. Zum Anwenden speichern.",
    "Abrir configuración de Limine": "Limine-Konfiguration öffnen",
    "Buscar configuración": "Konfiguration suchen",
    "No se encontraron archivos en las rutas habituales. Selecciona el archivo manualmente.":
        "An den üblichen Orten wurden keine Dateien gefunden. Wählen Sie die Datei manuell.",
    "Configuraciones encontradas": "Gefundene Konfigurationen",
    "Elige la configuración que usa tu instalación":
        "Wählen Sie die Konfiguration Ihrer Installation",
    "No se pudo leer {path}: {error}": "{path} konnte nicht gelesen werden: {error}",
    "Guardar configuración": "Konfiguration speichern",
    "El archivo ya contiene esta configuración.":
        "Die Datei enthält diese Konfiguration bereits.",
    "Copia de seguridad: {backup}": "Sicherung: {backup}",
    "Se creó el archivo de configuración.": "Die Konfigurationsdatei wurde erstellt.",
    "Configuración guardada": "Konfiguration gespeichert",
    "Revisar cambios": "Änderungen prüfen",
    "Si reordenaste entradas, revisa el valor de default_entry. "
    "Si Limine verifica la configuración con Secure Boot, actualiza el hash "
    "mediante el procedimiento de tu distribución.":
        "Wenn Sie Einträge umsortiert haben, prüfen Sie den Wert von default_entry. "
        "Wenn Limine die Konfiguration mit Secure Boot prüft, aktualisieren Sie den "
        "Hash nach dem Verfahren Ihrer Distribution.",
    "Avisos:": "Hinweise:",
    "Propuesta": "Vorschlag",
    "Cambios de fin de línea.": "Nur Zeilenenden geändert.",
    "Guardar": "Speichern",
    "Validación básica": "Grundprüfung",
    "La configuración pasó la revisión básica. Comprueba las rutas "
    "y los parámetros de tu equipo.":
        "Die Konfiguration hat die Grundprüfung bestanden. Prüfen Sie Pfade "
        "und Parameter Ihres Geräts.",
    "{label}: valor inválido.": "{label}: ungültiger Wert.",
    "Añade al menos una entrada de arranque (/Nombre).":
        "Fügen Sie mindestens einen Starteintrag hinzu (/Name).",
    "Línea {number}: título vacío o nivel de entrada inválido.":
        "Zeile {number}: leerer Titel oder ungültige Eintragsebene.",
    "Línea {number}: falta el protocolo de arranque.":
        "Zeile {number}: Startprotokoll fehlt.",
    "La configuración contiene caracteres nulos.":
        "Die Konfiguration enthält Nullzeichen.",
    "default_entry: «{value}» no corresponde a ninguna entrada.":
        "default_entry: „{value}“ entspricht keinem Eintrag.",
    "default_entry: no existe la entrada «{value}».":
        "default_entry: Eintrag „{value}“ existiert nicht.",
    "default_entry: «{value}» es un directorio y desactiva "
    "el arranque automático.":
        "default_entry: „{value}“ ist ein Verzeichnis und deaktiviert den Autostart.",
    "{key}: «{value}» no se encontró en la partición de arranque.":
        "{key}: „{value}“ auf der Startpartition nicht gefunden.",
    "Instala el paquete de Limine Editor para editar archivos protegidos.":
        "Installieren Sie das Limine-Editor-Paket, um geschützte Dateien zu bearbeiten.",
    "La autorización administrativa no se completó.":
        "Die administrative Autorisierung wurde nicht abgeschlossen.",
    "Selecciona un archivo de configuración regular.":
        "Wählen Sie eine reguläre Konfigurationsdatei.",
    "El archivo supera el límite de 16 MiB.": "Die Datei überschreitet die Grenze von 16 MiB.",
    "El archivo cambió en disco. Vuelve a abrirlo antes de guardar.":
        "Die Datei hat sich auf der Platte geändert. Öffnen Sie sie vor dem Speichern erneut.",
    "El archivo cambió durante el guardado.":
        "Die Datei hat sich während des Speicherns geändert.",
    "Ya existe un archivo en esa ubicación.": "An diesem Ort existiert bereits eine Datei.",
    "El acceso administrativo requiere un archivo limine.conf existente.":
        "Administrativer Zugriff erfordert eine vorhandene limine.conf.",
    "La ruta real debe corresponder a limine.conf.":
        "Der reale Pfad muss limine.conf entsprechen.",
    "Abre el archivo existente antes de guardarlo.":
        "Öffnen Sie die vorhandene Datei, bevor Sie sie speichern.",
    "Operación desconocida.": "Unbekannte Operation.",
    "Añadir subentrada…": "Untereintrag hinzufügen…",
    "Duplicar": "Duplizieren",
    "Predeterminada": "Als Standard setzen",
    "Entrada predeterminada: {path}": "Standardeintrag: {path}",
    "Selecciona primero una entrada.": "Wählen Sie zuerst einen Eintrag.",
    "Título duplicado: «{title}» aparece {count} veces en el mismo nivel.":
        "Doppelter Titel: „{title}“ erscheint {count}-mal auf derselben Ebene.",
    "cmdline: {token} no existe en este equipo.":
        "cmdline: {token} existiert auf diesem Gerät nicht.",
    "Deshacer": "Rückgängig",
    "Rehacer": "Wiederholen",
    "Vista previa": "Vorschau",
    "Tema": "Design",
    "Aplicar tema": "Design anwenden",
    "Oscuro": "Dunkel",
    "Claro": "Hell",
    "Retro": "Retro",
    "Paleta del terminal": "Terminalpalette",
    "Paleta brillante": "Helle Palette",
    "Color {n} de la paleta": "Palettenfarbe {n}",
    "Secure Boot está activado en este equipo: si inscribiste el hash de limine.conf (limine enroll-config), reinscríbelo tras guardar o el arranque se detendrá.":
        "Secure Boot ist auf diesem Gerät aktiviert: Wenn Sie den Hash der limine.conf eingetragen haben (limine enroll-config), tragen Sie ihn nach dem Speichern erneut ein, sonst stoppt der Start.",
    "Buscar entrada…": "Einträge suchen…",
    "Exportar tema…": "Design exportieren…",
    "Importar tema…": "Design importieren…",
    "Tema exportado a {path}.": "Design nach {path} exportiert.",
    "Tema importado desde {path}.": "Design aus {path} importiert.",
    "El archivo no contiene un tema válido.": "Die Datei enthält kein gültiges Design.",
    "Idioma": "Sprache",
    "El idioma se aplicará al reiniciar Limine Editor.":
        "Die Sprache wird beim Neustart von Limine Editor angewendet.",
}
