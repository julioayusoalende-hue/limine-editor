# Limine Editor

Editor de escritorio para los archivos `limine.conf` de Limine, en español e
inglés, francés y alemán (se elige según el idioma del sistema o desde el menú **Idioma**).
La interfaz usa Qt y el icono sigue la paleta y la geometría de las herramientas
de AyusOS Rolling.

![Pestaña Apariencia de Limine Editor, con la paleta de colores junto a los códigos hexadecimales](docs/screenshots/apariencia.png)

- **Apariencia** permite editar el título, sus colores, los fondos (con
  selector de archivos y miniatura), el margen y su degradado, la paleta del
  terminal, la fuente y la resolución, y aplicar temas predefinidos
  (AyusOS, Oscuro, Claro, Retro) o exportar e importar tu propio tema en un
  archivo JSON. Los ajustes de terminal menos frecuentes se agrupan en
  **Opciones avanzadas**. Cada campo de color conserva su código hexadecimal,
  su paleta de muestras y el selector completo.
- **Vista previa** abre una simulación del menú con el fondo, la proporción de
  la resolución, la selección y los submenús. Se actualiza en vivo.
- **Comportamiento** reúne la espera, la entrada predeterminada y el editor de Limine.
- **Entradas** muestra las entradas y sus submenús como árbol (con buscador y
  menú contextual con clic derecho), con la entrada
  predeterminada en negrita. Permite añadir entradas y subentradas, duplicar,
  mover o eliminar ramas completas, marcar la predeterminada desde el árbol y
  editar cada entrada con un formulario guiado (título, protocolo, ruta y
  módulos con selector de archivos, parámetros), conservando tal cual
  cualquier otra opción o comentario. Al añadir una entrada se proponen los
  kernels, imágenes UKI y snapshots detectados en la partición de arranque,
  con su initramfs y microcódigo. **Detectar otros sistemas** ofrece los
  cargadores registrados en UEFI que tienen una ruta en una partición GPT.
  También incluye otras instalaciones que usan Limine (por ejemplo, CachyOS),
  excluyendo el cargador del arranque actual y sus registros duplicados.
  Elige cuáles añadir y revisa los cambios antes de guardarlos.
- **Configuración** permite editar el texto, incluidas las macros, directivas
  adicionales y cabeceras de submenús.

![Pestaña Entradas, con las entradas y submenús como árbol](docs/screenshots/entradas.png)

*Entradas y submenús como árbol, con su protocolo.*

![Vista previa del menú de arranque con los valores actuales](docs/screenshots/vista-previa.png)

*Vista previa en vivo de cómo quedaría el menú de arranque.*

Al abrirse, el editor carga automáticamente la última configuración usada o,
en su defecto, busca `limine.conf` en las ubicaciones habituales; la ruta
cargada se muestra bajo el título. Usa **Buscar en el sistema** para elegir otra configuración de
las encontradas o **Abrir** para seleccionarla manualmente. Si no se encuentra
ninguna, se muestra una configuración de ejemplo. Al guardar se muestra un diff y, si
se reemplaza un archivo, se crea una copia `limine.conf.<fecha UTC>.bak` en la
misma carpeta; se conservan las 5 copias más recientes y se pueden listar,
comparar y restaurar desde **Archivo → Copias de seguridad**. El guardado rechaza
archivos que hayan cambiado desde su apertura. Con el paquete instalado, la
aplicación puede solicitar autorización mediante Polkit para leer o guardar un
`limine.conf` protegido, con la acción propia `es.limine.editor.manage`.

La validación cubre la estructura del menú y los formatos de los campos
guiados. Antes de guardar, la aplicación avisa si `default_entry` no apunta a
una entrada real (o apunta a un directorio, lo que desactiva el arranque
automático), si hay títulos duplicados en el mismo nivel, si un
`root=UUID=`, `root=PARTUUID=` o `resume=UUID=` no existe en el equipo y si
un archivo referenciado —kernel,
initramfs o fondo— no está en la partición de arranque. Las rutas de Limine deben referirse a archivos
accesibles durante el arranque. Si la distribución genera `limine.conf`, sus
herramientas pueden sobrescribir los cambios. Si hay un hash de configuración
inscrito, sigue el procedimiento de la distribución para actualizarlo antes de
reiniciar.
El formato antiguo `limine.cfg` queda fuera del alcance de esta versión.

## Arch Linux y distribuciones derivadas

Descarga el archivo `limine-editor-…-any.pkg.tar.zst`, `SHA256SUMS` y
`SHA256SUMS.sig` de [Releases](../../releases). En el directorio de descarga,
comprueba la firma y el archivo e instálalo con pacman:

```sh
gpg --keyserver keyserver.ubuntu.com --recv-keys F29216818C33A351
gpg --verify SHA256SUMS.sig SHA256SUMS
sha256sum -c SHA256SUMS
sudo pacman -U ./limine-editor-0.1.12-1-any.pkg.tar.zst
```

La clave de firma de las releases es `Limine Editor <epdc@msn.com>`, huella
`D4D8ED3DE63E1B611D283270F29216818C33A351`. Su clave pública también está en
el repositorio (`packaging/limine-editor-release-key.asc`).

### Repositorio pacman (actualizaciones automáticas)

Para que las actualizaciones lleguen con `pacman -Syu`, importa la clave de
firma y añade el repositorio a `/etc/pacman.conf`:

```sh
curl -O https://julioayusoalende-hue.github.io/limine-editor/limine-editor.gpg
sudo pacman-key --add limine-editor.gpg
sudo pacman-key --lsign-key D4D8ED3DE63E1B611D283270F29216818C33A351
```

```ini
[limine-editor]
SigLevel = Required
Server = https://julioayusoalende-hue.github.io/limine-editor/$arch
```

Después instala o actualiza con `sudo pacman -Syu limine-editor`. La base de
datos del repositorio y el paquete van firmados con la misma clave de las
releases.

Para compilar el paquete desde este repositorio, instala las herramientas
de Arch y ejecuta el script como usuario normal:

```sh
sudo pacman -S --needed base-devel
./packaging/build.sh arch
sudo pacman -U ./dist/limine-editor-0.1.12-1-any.pkg.tar.zst
```

Abre Limine Editor desde el menú de aplicaciones o con `limine-editor`.
La configuración protegida requiere un agente gráfico de Polkit en sesión.
Los paquetes DEB y RPM también se pueden construir localmente.

Para probar desde el código fuente con Python 3 y PyQt5 instalados:

```sh
python3 limine_editor.py
python3 limine_editor.py /ruta/a/limine.conf
```

## AppImage (portátil)

Descarga el archivo `limine-editor-…-x86_64.AppImage`, `SHA256SUMS` y
`SHA256SUMS.sig` de [Releases](../../releases). En el directorio de descarga,
comprueba la firma y el archivo y ejecútalo:

```sh
gpg --keyserver keyserver.ubuntu.com --recv-keys F29216818C33A351
gpg --verify SHA256SUMS.sig SHA256SUMS
sha256sum -c SHA256SUMS
chmod +x ./limine-editor-0.1.12-x86_64.AppImage
./limine-editor-0.1.12-x86_64.AppImage
```

La AppImage lleva Python, PyQt5 y Qt dentro, así que funciona en la mayoría
de distribuciones de escritorio x86_64 sin instalar nada. Necesita FUSE para
montarse; sin FUSE, extráela con
`./limine-editor-…-x86_64.AppImage --appimage-extract` y ejecuta
`squashfs-root/AppRun`. Para editar una configuración protegida usa el
diálogo genérico de Polkit: la acción propia (`es.limine.editor.manage`)
solo se aplica al paquete instalado. El paquete nativo sigue siendo la forma
recomendada de instalar la aplicación, especialmente en AyusOS Rolling.
Las actualizaciones de la AppImage se pueden aplicar con AppImageUpdate,
que descarga solo los bloques que cambian.

## Empaquetado

Ejecuta `./packaging/build.sh deb`, `./packaging/build.sh rpm` o
`./packaging/build.sh arch`. El script genera los paquetes en `dist/`.
La construcción DEB usa `ar`, GNU tar y xz. La receta RPM usa `rpmbuild`
y dependencias de Fedora. La receta Arch usa `makepkg` como usuario normal. La AppImage se construye
con `./packaging/build-appimage.sh`, que necesita Python 3 con PyQt5,
`qmake` (Qt 5), `linuxdeploy`, `linuxdeploy-plugin-qt` y `appimagetool`. Para la máxima
compatibilidad se construye sobre una base antigua (Ubuntu 22.04): la
AppImage usa la glibc del sistema donde se ejecuta.

Para incluir la aplicación por defecto en AyusOS Rolling, incorpora
`limine-editor` al repositorio de AyusOS mediante su canal habitual de firma y
añade el nombre del paquete a la lista de paquetes del perfil de la ISO.

Una etiqueta como `v0.1.12` que coincida con la versión de `packaging/PKGBUILD`
activa la publicación del paquete Arch y de la AppImage, con su suma SHA-256
firmada, en GitHub Releases. La versión vive en cinco sitios que hay que subir
juntos: `packaging/build.sh`, `packaging/PKGBUILD`, `packaging/limine-editor.spec`,
`README.md` y `__version__` en `limine_config.py` (la que muestra la ventana).

Distribución bajo GPL-3.0-or-later. La sintaxis de referencia se describe en
[Limine CONFIG.md](https://github.com/Limine-Bootloader/Limine/blob/v12.x/CONFIG.md).
