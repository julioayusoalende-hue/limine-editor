#!/usr/bin/python3
"""Desktop editor for limine.conf."""

import difflib
import errno
import json
from pathlib import Path
import re
import subprocess
import sys

from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W

from limine_config import (Config, __version__, apply_swatch as apply_swatch_value,
                           detect_kernels, helper_path, parse_color, parse_entry,
                           render_entry, secure_boot_enabled)
from i18n import set_language, tr
from storage import backups_for, digest, discover_configs, discover_efi_systems, read, store

BASE = Path(__file__).resolve().parent
HELPER = helper_path(__file__)
DEMO = """# Ejemplo de configuración de Limine
timeout: 5
interface_branding: Limine
interface_branding_color: 68DFCC

/Linux
    protocol: linux
    path: boot():/vmlinuz-linux
    module_path: boot():/initramfs-linux.img
    cmdline: root=UUID=REEMPLAZAR rw
"""
APPEARANCE_FIELDS = (
    (("interface_branding",), "Título del menú", "Limine"),
    (("interface_branding_color", "interface_branding_colour"), "Color del título", "RRGGBB"),
    (("wallpaper",), "Fondos (uno por línea)", "boot():/fondo.png"),
    (("wallpaper_style",), "Ajuste del fondo", "stretched, centered o tiled"),
    (("term_foreground",), "Color del texto", "RRGGBB"),
    (("term_foreground_bright",), "Color del texto brillante", "RRGGBB"),
    (("term_background",), "Fondo del texto", "TTRRGGBB"),
    (("term_background_bright",), "Fondo del texto brillante", "TTRRGGBB"),
    (("term_margin",), "Margen del terminal (px)", "0"),
    (("term_margin_gradient",), "Degradado del margen (px)", "0"),
    (("term_font",), "Fuente del terminal", "boot():/fuente.psf"),
    (("term_font_scale",), "Escala de la fuente", "1x1"),
    (("term_palette",), "Paleta del terminal", "palette"),
    (("term_palette_bright",), "Paleta brillante", "palette"),
    (("interface_resolution",), "Resolución del menú", "1920x1080"),
)
# Appearance presets: colours and margin only, never the entries.
THEMES = {
    "AyusOS": {"interface_branding_color": "68DFCC", "term_foreground": "FFFFFF",
               "term_foreground_bright": "68DFCC", "term_background": "CC0B2E35",
               "term_background_bright": "CC123B44", "term_margin": "24",
               "term_margin_gradient": "12"},
    "Oscuro": {"interface_branding_color": "FFFFFF", "term_foreground": "E6E6E6",
               "term_foreground_bright": "FFFFFF", "term_background": "FF101418",
               "term_background_bright": "FF1C232B", "term_margin": "0",
               "term_margin_gradient": "0"},
    "Claro": {"interface_branding_color": "1A1A1A", "term_foreground": "1A1A1A",
              "term_foreground_bright": "000000", "term_background": "FFF2F2F2",
              "term_background_bright": "FFFFFFFF", "term_margin": "0",
              "term_margin_gradient": "0"},
    "Retro": {"interface_branding_color": "33FF66", "term_foreground": "33FF66",
              "term_foreground_bright": "99FFBB", "term_background": "FF000000",
              "term_background_bright": "FF001A08", "term_margin": "16",
              "term_margin_gradient": "0"},
}
BEHAVIOUR_FIELDS = (
    (("timeout",), "Espera (segundos)", "5 o no"),
    (("default_entry",), "Entrada predeterminada", "1 o una ruta de entrada"),
    (("remember_last_entry",), "Recordar última entrada (UEFI)", "yes o no"),
    (("editor_enabled",), "Permitir edición al arrancar", "yes o no"),
)
FIELDS = APPEARANCE_FIELDS + BEHAVIOUR_FIELDS
# Palette shown next to the colour fields: black, white, grey, then the
# usual hues, including the AyusOS accent (68DFCC).
SWATCHES = ("000000", "FFFFFF", "808080", "FF0000", "FF8000", "FFFF00",
            "2ECC71", "68DFCC", "00BFFF", "3366FF", "8000FF", "FF4D8D")
STYLE = """
QWidget { background: #101c20; color: #e8fff7; font-size: 13px; }
QLabel#title { font-size: 26px; font-weight: 700; }
QLabel#muted { color: #9ab6b5; }
QPushButton, QToolButton { background: #203439; border: 1px solid #335259;
    border-radius: 6px; padding: 7px 12px; }
QPushButton:hover, QToolButton:hover { background: #315158; }
QPushButton:disabled { color: #799491; background: #19292d; }
QPushButton#primary { color: #102925; background: #68dfcc; font-weight: 700; }
QPushButton#primary:hover { background: #a1e9e9; }
QLineEdit, QPlainTextEdit, QTreeWidget { background: #14262b; border: 1px solid #335259;
    border-radius: 5px; padding: 5px; selection-background-color: #235d59; }
QTabWidget::pane { border: 1px solid #335259; border-radius: 5px; }
QTabBar::tab { background: #192e33; padding: 10px 18px; margin-right: 3px; }
QTabBar::tab:selected { background: #23504e; color: #c1fff4; }
QWidget:focus { border-color: #68dfcc; }
"""


def elevated(operation, path=None, request=None):
    if not HELPER.is_file():
        raise ValueError(tr("Instala el paquete de Limine Editor para editar archivos protegidos."))
    # storage.py carries a #!/usr/bin/python3 -I shebang, so pkexec runs it
    # directly and matches the es.limine.editor.manage Polkit action.
    command = ["/usr/bin/pkexec", str(HELPER), operation]
    if path is not None:
        command.append(str(path))
    result = subprocess.run(
        command,
        input=json.dumps(request), encoding="utf-8", capture_output=True, check=False,
    )
    if not result.stdout:
        raise ValueError(tr("La autorización administrativa no se completó."))
    payload = json.loads(result.stdout)
    if "error" in payload:
        raise ValueError(payload["error"])
    return payload["result"]


def current_cmdline():
    """Kernel parameters of the running system, minus bootloader plumbing.

    Suggested when a detected kernel is chosen for a new entry; the user can
    edit it before applying.
    """
    try:
        text = Path("/proc/cmdline").read_text().strip()
    except OSError:
        return ""
    return " ".join(part for part in text.split()
                    if not part.startswith(("BOOT_IMAGE=", "initrd=")))


def pick_boot_file(window, parent):
    """Choose a file on the boot drive; returns a boot(): path or None."""
    root = window.boot_root()
    start = str(root) if root else "/boot"
    filename, _ = W.QFileDialog.getOpenFileName(
        parent, tr("Seleccionar archivo de arranque"), start,
        tr("Todos los archivos (*)"))
    if not filename:
        return None
    path = Path(filename)
    if root is not None:
        try:
            relative = path.resolve().relative_to(Path(root).resolve())
        except ValueError:
            return str(path)
        return "boot():/" + relative.as_posix()
    return str(path)


def text_editor(read_only=False):
    editor = W.QPlainTextEdit()
    editor.setReadOnly(read_only)
    editor.setLineWrapMode(W.QPlainTextEdit.NoWrap)
    editor.setFont(G.QFontDatabase.systemFont(G.QFontDatabase.FixedFont))
    return editor


class PreviewWidget(W.QWidget):
    """Draws the Limine boot menu as the current settings would render it.

    It reads the live values from the window's config on every repaint, so
    it follows the user's edits without any explicit refresh step.
    """

    def __init__(self, window):
        super().__init__()
        self.window = window
        self.setMinimumSize(560, 360)

    def sizeHint(self):
        return C.QSize(800, 450)

    def resolution(self):
        match = re.fullmatch(r"([0-9]{1,5})x([0-9]{1,5})", self.value("interface_resolution"))
        if match:
            width, height = map(int, match.groups())
            if width >= 320 and height >= 200:
                return width, height
        return 1024, 768

    def value(self, *keys, default=""):
        values = self.window.config.values(keys)
        return values[0] if values else default

    def colour(self, *keys, default):
        return G.QColor(*(parse_color(self.value(*keys)) or parse_color(default)))

    def pixels(self, key, default=0):
        value = self.value(key)
        return int(value) if re.fullmatch(r"[0-9]{1,5}", value) else default

    def _wallpaper_pixmap(self, wallpaper):
        """The wallpaper image, or (None, value) when it cannot be loaded.

        Returns (None, None) when no wallpaper is configured, so the caller
        can tell a missing file from an empty field.
        """
        if not wallpaper:
            return None, None
        root = self.window.boot_root()
        target = Config._boot_path(wallpaper, root) if root is not None else None
        if target is None or not target.is_file():
            return None, wallpaper
        pixmap = G.QPixmap(str(target))
        return (pixmap, None) if not pixmap.isNull() else (None, wallpaper)

    def paintEvent(self, event):
        painter = G.QPainter(self)
        painter.fillRect(self.rect(), G.QColor("#14191b"))
        width, height = self.resolution()
        scale = min(self.width() / width, self.height() / height)
        painter.translate((self.width() - width * scale) / 2,
                          (self.height() - height * scale) / 2)
        painter.scale(scale, scale)
        screen = C.QRect(0, 0, width, height)
        painter.setClipRect(screen)
        painter.fillRect(screen, self.colour("backdrop", default="000000"))

        pixmap, missing = self._wallpaper_pixmap(self.value("wallpaper"))
        if pixmap is not None:
            style = self.value("wallpaper_style", default="stretched").lower()
            if style == "tiled":
                painter.drawTiledPixmap(screen, pixmap)
            elif style == "centered":
                painter.drawPixmap((width - pixmap.width()) // 2,
                                   (height - pixmap.height()) // 2, pixmap)
            else:
                painter.drawPixmap(screen, pixmap)

        margin = min(self.pixels("term_margin", 64 if pixmap else 0), min(width, height) // 4)
        terminal = screen.adjusted(margin, margin, -margin, -margin)
        foreground = self.colour("term_foreground", default="AAAAAA")
        background = self.colour("term_background", default="00000000" if not pixmap else "80000000")
        painter.fillRect(terminal, background)
        fade = min(margin, self.pixels("term_margin_gradient", 4))
        for index in range(fade):
            colour = G.QColor(background)
            colour.setAlpha(background.alpha() * (fade - index) // (fade + 1))
            ring = terminal.adjusted(-index - 1, -index - 1, index, index)
            painter.setPen(colour)
            painter.drawRect(ring)

        font_scale = re.fullmatch(r"([1-9])x([1-9])", self.value("term_font_scale"))
        x_scale, y_scale = map(int, font_scale.groups()) if font_scale else (1, 1)
        font = G.QFont("monospace")
        font.setStyleHint(G.QFont.TypeWriter)
        font.setFixedPitch(True)
        font.setPixelSize(16 * y_scale)
        natural_width = G.QFontMetrics(font).horizontalAdvance("M")
        font.setStretch(max(1, round(900 * x_scale / max(1, natural_width))))
        painter.setFont(font)
        metrics = G.QFontMetrics(font)
        line = 16 * y_scale
        rows = terminal.height() // line
        painter.setClipRect(terminal)
        help_colour = self.colour("interface_help_color", "interface_help_colour", default="00AA00")

        def draw(row, text, colour=foreground, x=None, selected=False):
            text = metrics.elidedText(text, C.Qt.ElideRight,
                                      max(0, terminal.right() - (x if x is not None else terminal.left())))
            advance = metrics.horizontalAdvance(text)
            if x is None:
                x = terminal.left() + (terminal.width() - advance) // 2
            y = terminal.top() + row * line
            if selected:
                painter.fillRect(C.QRect(x, y, advance, line), foreground)
                colour = G.QColor(background)
                colour.setAlpha(255)
            painter.setPen(colour)
            painter.drawText(x, y + (line - metrics.height()) // 2 + metrics.ascent(), text)

        branding = self.value("interface_branding", default="Limine")
        if branding:
            draw(1, branding, self.colour("interface_branding_color", "interface_branding_colour",
                                         default="00AAAA"))
        config = self.window.config
        entries = config.entries()
        if not entries:
            draw(rows // 2, "[config file contains no valid entries]")
            return

        default = config.default_entry_index(entries)
        selected = entries[default if default is not None else 0]
        has_next_sibling = []
        siblings = {}
        for index, entry in enumerate(entries):
            while siblings and max(siblings) >= entry.depth:
                previous = siblings.pop(max(siblings))
                if entries[previous].depth == entry.depth:
                    has_next_sibling[previous] = True
            siblings[entry.depth] = index
            has_next_sibling.append(False)

        visible = []
        collapsed_depth = None
        ancestry = {}
        for index, entry in enumerate(entries):
            if collapsed_depth is not None and entry.depth > collapsed_depth:
                continue
            directory = index + 1 < len(entries) and entries[index + 1].depth > entry.depth
            header = parse_entry(config.lines[entry.start:entry.start + 1])
            expanded = directory and (header["plus"] or
                                      entry.start < selected.start < config.branch_end(entry))
            collapsed_depth = entry.depth if directory and not expanded else None
            indent = "".join(" │" if ancestry.get(depth) else "  "
                             for depth in range(2, entry.depth))
            branch = (" ├" if has_next_sibling[index] else " └") if entry.depth > 1 else ""
            ancestry[entry.depth] = has_next_sibling[index]
            marker = ("[-]" if expanded else "[+]") if directory else ("──►" if branch else "   ")
            visible.append((entry, indent + branch + marker, directory))
        selected_index = next((i for i, row in enumerate(visible) if row[0] == selected), 0)
        directory = visible[selected_index][2]
        editor = self.value("editor_enabled", default="yes").lower() != "no"
        firmware_setup = Path("/sys/firmware/efi").is_dir()

        def draw_help(row, shortcuts):
            label = "    ".join(f"{key} {action}" for key, action in shortcuts)
            x = terminal.left() + max(0, (terminal.width() - metrics.horizontalAdvance(label)) // 2)
            for key, action in shortcuts:
                draw(row, key, help_colour, x=x)
                x += metrics.horizontalAdvance(key + " ")
                draw(row, action, x=x)
                x += metrics.horizontalAdvance(action + "    ")

        if self.value("interface_help_hidden").lower() != "yes":
            action = "Boot"
            if directory:
                action = "Collapse" if visible[selected_index][1].endswith("[-]") else "Expand"
            primary = [("ARROWS", "Select"), ("ENTER", action)]
            if editor and not directory:
                primary.append(("E", "Edit"))
            help_row = 3 if branding else 1
            draw_help(help_row, primary)
            secondary = []
            if firmware_setup:
                secondary.append(("S", "Firmware Setup"))
            if editor:
                secondary.append(("B", "Blank Entry"))
            if secondary:
                draw_help(help_row + 2, secondary)

        capacity = max(1, rows - (12 if branding else 10))
        offset = max(0, selected_index - capacity + 1)
        shown = visible[offset:offset + capacity]
        block = max(metrics.horizontalAdvance(prefix + " " + entry.title + " ")
                    for entry, prefix, _ in shown)
        left = terminal.left() + max(0, (terminal.width() - block) // 2)
        first = max(5 if branding else 3, (rows - len(shown)) // 2)
        for row, (entry, prefix, _) in enumerate(shown, first):
            draw(row, prefix, x=left)
            draw(row, " " + entry.title + " ", x=left + metrics.horizontalAdvance(prefix),
                 selected=entry == selected)

        comment = next((match[4] for _, match in config.options(
            ("comment",), selected.start + 1, selected.end)), "")
        timeout = self.value("timeout", default="5")
        counting = not directory and re.fullmatch(r"[0-9]{1,5}", timeout) and int(timeout)
        if comment:
            palette = self.value("term_palette").split(";")
            cyan = parse_color(palette[6]) if len(palette) == 8 else None
            draw(rows - (3 if counting else 2), comment, G.QColor(*(cyan or (0, 170, 170))))
        if counting:
            draw(rows - 2, f"Booting automatically in {timeout}...", help_colour)
        if missing:
            painter.setClipRect(screen)
            draw(rows - 1, tr("Fondo no disponible: «{missing}»").format(missing=missing))


class PreviewDialog(W.QDialog):
    """Non-modal preview of the boot menu; follows the user's edits live."""

    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle(tr("Vista previa del menú de arranque"))
        self.setAttribute(C.Qt.WA_DeleteOnClose)
        layout = W.QVBoxLayout(self)
        self.preview = PreviewWidget(window)
        layout.addWidget(self.preview, 1)
        note = W.QLabel(tr("Simulación del menú. El firmware puede elegir otra resolución y la fuente puede variar."))
        note.setObjectName("muted")
        note.setWordWrap(True)
        layout.addWidget(note)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Close)
        buttons.button(W.QDialogButtonBox.Close).setText(tr("Cerrar"))
        buttons.rejected.connect(self.close)
        layout.addWidget(buttons)
        self.resize(800, 540)

    def refresh(self):
        self.preview.update()


PROTOCOLS = ("linux", "efi", "chainload", "memtest86")


class EntryDialog(W.QDialog):
    """Guided editor for one boot entry.

    Title, protocol, path, modules and cmdline are form fields; every other
    line of the entry (comments, further options) is kept verbatim in the
    text area below. File pickers start at the boot drive and produce
    boot(): paths when the chosen file lives there.
    """

    def __init__(self, window, parsed, new=False, detected=()):
        super().__init__(window)
        self.window = window
        self.parsed = parsed
        self.detected = list(detected)
        self.setWindowTitle(tr("Añadir entrada") if new else tr("Editar entrada"))
        self.resize(640, 540)
        fields = parsed["fields"]
        form = W.QFormLayout(self)
        form.setContentsMargins(20, 16, 20, 16)
        form.setVerticalSpacing(10)

        if self.detected:
            self.detected_box = W.QComboBox()
            self.detected_box.addItem(tr("— Elegir un kernel detectado —"))
            for kernel in self.detected:
                self.detected_box.addItem(f"{kernel['title']}  ({kernel['path']})")
            self.detected_box.currentIndexChanged.connect(self._apply_detected)
            form.addRow(tr("Detectados en la partición"), self.detected_box)

        self.title = W.QLineEdit(parsed["title"])
        form.addRow(tr("Título"), self.title)

        self.protocol = W.QComboBox()
        self.protocol.setEditable(True)
        self.protocol.addItems(PROTOCOLS)
        self.protocol.setCurrentText(fields["protocol"][0] if fields["protocol"] else "")
        form.addRow(tr("Protocolo"), self.protocol)

        self.path = W.QLineEdit(fields["path"][0] if fields["path"] else "")
        self.path.setPlaceholderText("boot():/vmlinuz-linux")
        form.addRow(tr("Ruta"), self._with_picker(self.path, tr("Examinar…"), self._pick_path))

        self.modules = W.QPlainTextEdit("\n".join(fields["module_path"]))
        self.modules.setPlaceholderText("boot():/initramfs-linux.img")
        self.modules.setMaximumHeight(72)
        form.addRow(tr("Módulos (uno por línea)"),
                    self._with_picker(self.modules, tr("Añadir…"), self._add_module))

        self.cmdline = W.QLineEdit(fields["cmdline"][0] if fields["cmdline"] else "")
        self.cmdline.setPlaceholderText("root=UUID=… rw quiet")
        form.addRow(tr("Parámetros (cmdline)"), self.cmdline)

        self.other = text_editor()
        self.other.setPlainText("\n".join(parsed["other"]))
        self.other.setMaximumHeight(120)
        form.addRow(tr("Otras opciones y comentarios"), self.other)

        note = W.QLabel(tr("Las líneas de «Otras opciones» se conservan tal cual."))
        note.setObjectName("muted")
        form.addRow(note)

        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Ok | W.QDialogButtonBox.Cancel)
        buttons.button(W.QDialogButtonBox.Ok).setText(tr("Aplicar"))
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr("Cancelar"))
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def _apply_detected(self, index):
        if index < 1:
            return
        kernel = self.detected[index - 1]
        self.title.setText(kernel["title"])
        self.protocol.setCurrentText(kernel.get("protocol", "linux"))
        self.path.setText(kernel["path"])
        self.modules.setPlainText("\n".join(kernel["module_path"]))
        if kernel.get("protocol", "linux") == "linux" and not self.cmdline.text().strip():
            self.cmdline.setText(current_cmdline())

    def _with_picker(self, widget, label, handler):
        row = W.QHBoxLayout()
        row.addWidget(widget, 1)
        button = W.QPushButton(label)
        button.clicked.connect(handler)
        row.addWidget(button)
        return row

    def _pick(self):
        return pick_boot_file(self.window, self)

    def _pick_path(self):
        value = self._pick()
        if value:
            self.path.setText(value)

    def _add_module(self):
        value = self._pick()
        if value:
            lines = [line for line in self.modules.toPlainText().splitlines() if line.strip()]
            lines.append(value)
            self.modules.setPlainText("\n".join(lines))

    def _validate(self):
        if not self.title.text().strip():
            self.window.error(tr("La entrada necesita un título."))
            return
        self.accept()

    def source(self, depth, eol):
        fields = {
            "protocol": [self.protocol.currentText()],
            "path": [self.path.text()],
            "module_path": self.modules.toPlainText().splitlines(),
            "cmdline": [self.cmdline.text()],
        }
        other = self.other.toPlainText().splitlines()
        while other and not other[-1].strip():
            other.pop()
        return render_entry(depth, self.title.text().strip(), fields, other,
                            eol=eol, indent=self.parsed["indent"],
                            header_indent=self.parsed["header_indent"],
                            plus=self.parsed["plus"])


class BackupsDialog(W.QDialog):
    """List the timestamped backups next to the configuration and preview
    what restoring one would change."""

    def __init__(self, window, backups):
        super().__init__(window)
        self.window = window
        self.selected = None
        self._contents = {}
        self.setWindowTitle(tr("Copias de seguridad"))
        self.resize(760, 520)
        layout = W.QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        note = W.QLabel(tr("Se crea una copia automáticamente cada vez que guardas. "
                        "Al cargar una, pasa al borrador: revisa el cambio y guarda "
                        "para aplicarla (se creará otra copia del estado actual)."))
        note.setWordWrap(True)
        note.setObjectName("muted")
        layout.addWidget(note)
        self.list = W.QListWidget()
        for stamp, path in backups:
            try:
                size = path.stat().st_size
            except OSError:
                size = 0
            item = W.QListWidgetItem(
                f"{stamp.astimezone():%d/%m/%Y %H:%M:%S} · {size} bytes · {path.name}")
            item.setData(C.Qt.UserRole, path)
            self.list.addItem(item)
        self.list.currentRowChanged.connect(self._preview)
        layout.addWidget(self.list)
        self.diff = text_editor(read_only=True)
        layout.addWidget(self.diff, 1)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Ok | W.QDialogButtonBox.Cancel)
        buttons.button(W.QDialogButtonBox.Ok).setText(tr("Cargar en el editor"))
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr("Cancelar"))
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        if backups:
            self.list.setCurrentRow(0)

    def _preview(self, row):
        if row < 0:
            return
        path = self.list.item(row).data(C.Qt.UserRole)
        if path not in self._contents:
            try:
                self._contents[path] = self.window._read(path)[0]
            except (OSError, ValueError) as error:
                self.diff.setPlainText(tr("No se pudo leer la copia: {error}").format(error=error))
                return
        changes = difflib.unified_diff(
            (self.window.original or "").splitlines(),
            self._contents[path].splitlines(),
            tr("En disco"), tr("Copia"), lineterm="")
        self.diff.setPlainText(
            "\n".join(changes) or tr("Sin diferencias con el archivo en disco."))

    def _accept(self):
        item = self.list.currentItem()
        if item is not None:
            self.selected = item.data(C.Qt.UserRole)
            self.accept()


class EntryTree(W.QTreeWidget):
    """Entry tree that reports drops to the window instead of moving items.

    Qt's own internal move would desync the tree from the config text, so
    the drop is translated into a branch move on the document and the tree
    is rebuilt from it.
    """

    def __init__(self, on_drop):
        super().__init__()
        self.on_drop = on_drop
        self.setDragDropMode(W.QAbstractItemView.InternalMove)
        self.setSelectionMode(W.QAbstractItemView.SingleSelection)

    def dropEvent(self, event):
        source = self.currentItem()
        target = self.itemAt(event.pos())
        if source is not None and target is not None and source is not target:
            self.on_drop(source.data(0, C.Qt.UserRole),
                         target.data(0, C.Qt.UserRole),
                         self.dropIndicatorPosition())
        event.ignore()


class Window(W.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Limine Editor {__version__}")
        self.resize(960, 720)
        self.setMinimumSize(740, 560)
        self.setStyleSheet(STYLE)
        self.path = None
        self.original = None
        self.config = Config("")
        self.refreshing = False
        self.preview_dialog = None
        self.settings = C.QSettings("AyusOS", "Limine Editor")

        body = W.QWidget()
        layout = W.QVBoxLayout(body)
        layout.setContentsMargins(24, 20, 24, 14)
        layout.setSpacing(14)
        self.setCentralWidget(body)
        header = W.QHBoxLayout()
        icon = W.QLabel()
        icon.setPixmap(self.windowIcon().pixmap(46, 46))
        header.addWidget(icon)
        titles = W.QVBoxLayout()
        title = W.QLabel("Limine Editor")
        title.setObjectName("title")
        self.location = W.QLabel()
        self.location.setTextFormat(C.Qt.PlainText)
        self.location.setObjectName("muted")
        self.location.setWordWrap(True)
        self.location.setMaximumWidth(460)
        titles.addWidget(title)
        titles.addWidget(self.location)
        header.addLayout(titles, 1)
        self.button(header, tr("Abrir…"), self.open_file)
        self.button(header, tr("Vista previa"), self.show_preview)
        save_button = self.button(header, tr("Revisar y guardar…"), self.save)
        save_button.setObjectName("primary")
        layout.addLayout(header)

        self.tabs = W.QTabWidget()
        layout.addWidget(self.tabs, 1)
        self.fields = {}
        self.chips = {}
        self.swatches = {}
        self.add_settings("Apariencia", APPEARANCE_FIELDS)
        self.add_settings("Comportamiento", BEHAVIOUR_FIELDS)
        self.add_entries()
        self.raw = text_editor()
        self.raw.textChanged.connect(self.raw_changed)
        self.tabs.addTab(self.raw, tr("Configuración"))
        self.tabs.currentChanged.connect(self.refresh_tab)
        footer = W.QHBoxLayout()
        self.status = W.QLabel()
        self.status.setObjectName("muted")
        footer.addWidget(self.status, 1)
        layout.addLayout(footer)
        file_menu = self.menuBar().addMenu(tr("Archivo"))
        file_menu.addAction(tr("Buscar en el sistema…"), self.discover)
        file_menu.addAction(tr("Guardar como…"), lambda: self.save(as_copy=True))
        file_menu.addAction(tr("Copias de seguridad…"), self.show_backups)
        file_menu.addAction(tr("Abrir ejemplo"), self.load_demo)
        edit_menu = self.menuBar().addMenu(tr("Editar"))
        self.undo_button = edit_menu.addAction(tr("Deshacer"), self.undo)
        self.redo_button = edit_menu.addAction(tr("Rehacer"), self.redo)
        edit_menu.addAction(tr("Validar"), self.check)
        language = self.menuBar().addMenu(tr("Idioma"))
        group = W.QActionGroup(language)
        codes = ("auto", "es", "en", "fr", "de")
        current = self.settings.value("language", "auto", type=str)
        for index, name in enumerate(("Automático / Auto", "Español", "English", "Français", "Deutsch")):
            action = language.addAction(name)
            action.setCheckable(True)
            action.setChecked(codes[index] == current)
            group.addAction(action)
            action.triggered.connect(lambda checked, i=index: self._language_changed(i))
        W.QShortcut(G.QKeySequence.Open, self, activated=self.open_file)
        W.QShortcut(G.QKeySequence.Save, self, activated=self.save)
        W.QShortcut(G.QKeySequence.Undo, self, activated=self.undo)
        W.QShortcut(G.QKeySequence.Redo, self, activated=self.redo)
        self._undo_stack = []
        self._redo_stack = []
        self._recorded = ""
        self._snapshot_timer = C.QTimer(self)
        self._snapshot_timer.setSingleShot(True)
        self._snapshot_timer.setInterval(700)
        self._snapshot_timer.timeout.connect(self._commit_snapshot)
        self.set_document(DEMO)

    def _language_changed(self, index):
        self.settings.setValue("language", ("auto", "es", "en", "fr", "de")[index])
        W.QMessageBox.information(self, tr("Idioma"),
            tr("El idioma se aplicará al reiniciar Limine Editor."))

    def button(self, layout, label, action):
        button = W.QPushButton(label)
        button.clicked.connect(lambda: action())
        layout.addWidget(button)
        return button

    def add_settings(self, label, fields):
        page = W.QWidget()
        form = W.QFormLayout(page)
        form.setContentsMargins(24, 20, 24, 20)
        form.setVerticalSpacing(12)
        if label == "Apariencia":
            theme_row = W.QHBoxLayout()
            self.theme_box = W.QComboBox()
            self.theme_box.addItems([tr(name) for name in THEMES])
            theme_row.addWidget(self.theme_box, 1)
            self.button(theme_row, tr("Aplicar tema"), self.apply_theme)
            theme_menu = W.QMenu(self)
            theme_menu.addAction(tr("Importar tema…"), self.import_theme)
            theme_menu.addAction(tr("Exportar tema…"), self.export_theme)
            theme_options = W.QPushButton(tr("Más…"))
            theme_options.setMenu(theme_menu)
            theme_row.addWidget(theme_options)
            form.addRow(W.QLabel(tr("Tema")), theme_row)
        advanced = W.QGroupBox(tr("Opciones avanzadas"))
        advanced.setCheckable(True)
        advanced.setChecked(False)
        advanced_layout = W.QVBoxLayout(advanced)
        advanced_page = W.QWidget()
        advanced_form = W.QFormLayout(advanced_page)
        advanced_layout.addWidget(advanced_page)
        advanced_page.setVisible(False)
        advanced.toggled.connect(advanced_page.setVisible)
        essential = {"interface_branding", "interface_branding_color", "wallpaper",
                     "wallpaper_style", "term_foreground", "term_background", "timeout",
                     "default_entry"}
        for keys, label_text, placeholder in fields:
            target_form = form if keys[0] in essential else advanced_form
            if keys[0] == "wallpaper":
                field = W.QPlainTextEdit()
                field.setMaximumHeight(80)
                field.textChanged.connect(lambda k=keys: self.field_changed(k))
            else:
                field = W.QLineEdit()
                field.textEdited.connect(lambda _, k=keys: self.field_changed(k))
            field.setPlaceholderText(tr(placeholder))
            self.fields[keys] = field
            title = W.QLabel(tr(label_text))
            title.setBuddy(field)
            if placeholder in ("RRGGBB", "TTRRGGBB"):
                target_form.addRow(title, self.colour_cell(keys, field))
            elif placeholder == "palette":
                target_form.addRow(title, self.palette_cell(keys, field))
            elif keys[0] == "wallpaper":
                target_form.addRow(title, self.wallpaper_cell(field))
            else:
                row = W.QHBoxLayout()
                row.addWidget(field)
                target_form.addRow(title, row)
        form.addRow(advanced)
        scroll = W.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(W.QFrame.NoFrame)
        scroll.setWidget(page)
        self.tabs.addTab(scroll, tr(label))

    def wallpaper_cell(self, field):
        """Wallpaper field with a boot-partition picker and a thumbnail."""
        cell = W.QWidget()
        layout = W.QVBoxLayout(cell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        top = W.QHBoxLayout()
        top.addWidget(field, 1)
        self.button(top, tr("Examinar…"), self._pick_wallpaper)
        layout.addLayout(top)
        self.wallpaper_thumb = W.QLabel()
        self.wallpaper_thumb.setMaximumHeight(110)
        layout.addWidget(self.wallpaper_thumb)
        return cell

    def _pick_wallpaper(self):
        value = pick_boot_file(self, self)
        if not value:
            return
        field = self.fields[("wallpaper",)]
        lines = [line for line in field.toPlainText().splitlines() if line.strip()]
        if lines:
            lines[0] = value
        else:
            lines = [value]
        field.setPlainText("\n".join(lines))
        self.field_changed(("wallpaper",))

    def refresh_wallpaper_thumb(self):
        thumb = getattr(self, "wallpaper_thumb", None)
        if thumb is None:
            return
        values = self.config.values(("wallpaper",))
        pixmap = None
        if values:
            root = self.boot_root()
            target = Config._boot_path(values[0], root) if root else None
            if target is not None and target.is_file():
                loaded = G.QPixmap(str(target))
                if not loaded.isNull():
                    pixmap = loaded.scaledToWidth(
                        220, C.Qt.SmoothTransformation)
        if pixmap is None:
            thumb.clear()
            thumb.hide()
        else:
            thumb.setPixmap(pixmap)
            thumb.show()

    def colour_cell(self, keys, field):
        """Row for a colour field: preview chip, code field, full picker,
        and a palette of swatches below."""
        cell = W.QWidget()
        layout = W.QVBoxLayout(cell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        top = W.QHBoxLayout()
        chip = W.QLabel()
        chip.setFixedSize(28, 28)
        chip.setStyleSheet("border: 1px solid #335259; border-radius: 4px;")
        top.addWidget(chip)
        top.addWidget(field, 1)
        self.button(top, tr("Elegir…"), lambda k=keys: self.choose_colour(k))
        layout.addLayout(top)
        swatches = W.QHBoxLayout()
        self.swatches[keys] = []
        for colour in SWATCHES:
            swatch = W.QToolButton()
            swatch.setFixedSize(22, 22)
            swatch.setStyleSheet(f"background: #{colour}; border: 1px solid #335259; "
                                 "border-radius: 4px;")
            swatch.setToolTip(f"#{colour}")
            swatch.clicked.connect(lambda _checked=False, k=keys, c=colour: self.apply_swatch(k, c))
            swatches.addWidget(swatch)
            self.swatches[keys].append((colour, swatch))
        swatches.addStretch()
        layout.addLayout(swatches)
        self.chips[keys] = chip
        return cell

    def apply_swatch(self, keys, colour):
        field = self.fields[keys]
        if field.isReadOnly():
            self.error(tr("Edita las directivas repetidas en Configuración."))
            return
        field.setText(apply_swatch_value(field.text(), colour))
        self.field_changed(keys)

    def palette_cell(self, keys, field):
        """Row for term_palette: the code field plus eight colour buttons."""
        cell = W.QWidget()
        layout = W.QVBoxLayout(cell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        field.setPlaceholderText("000000;AA0000;00AA00;AA5500;0000AA;AA00AA;00AAAA;AAAAAA")
        layout.addWidget(field)
        row = W.QHBoxLayout()
        buttons = []
        for index in range(8):
            button = W.QToolButton()
            button.setFixedSize(26, 22)
            button.setToolTip(tr("Color {n} de la paleta").format(n=index + 1))
            button.clicked.connect(
                lambda _checked=False, k=keys, i=index: self.choose_palette_colour(k, i))
            row.addWidget(button)
            buttons.append(button)
        row.addStretch()
        layout.addLayout(row)
        self.palette_buttons = getattr(self, "palette_buttons", {})
        self.palette_buttons[keys] = buttons
        return cell

    def choose_palette_colour(self, keys, index):
        field = self.fields[keys]
        if field.isReadOnly():
            self.error(tr("Edita las directivas repetidas en Configuración."))
            return
        colours = [part.strip() for part in field.text().split(";") if part.strip()]
        while len(colours) < 8:
            colours.append("000000")
        current = G.QColor("#" + colours[index]) if re.fullmatch(
            r"[0-9A-Fa-f]{6}", colours[index]) else G.QColor("#000000")
        chosen = W.QColorDialog.getColor(current, self, tr("Elegir color"))
        if not chosen.isValid():
            return
        colours[index] = chosen.name().lstrip("#").upper()
        field.setText(";".join(colours))
        self.field_changed(keys)

    def refresh_palettes(self):
        for keys, buttons in getattr(self, "palette_buttons", {}).items():
            values = self.config.values(keys)
            colours = ([part.strip() for part in values[0].split(";")]
                       if values else [])
            for index, button in enumerate(buttons):
                colour = colours[index] if index < len(colours) else "000000"
                if not re.fullmatch(r"[0-9A-Fa-f]{6}", colour):
                    colour = "000000"
                button.setStyleSheet(
                    f"background: #{colour}; border: 1px solid #335259; "
                    "border-radius: 4px;")

    def apply_theme(self):
        name = list(THEMES)[self.theme_box.currentIndex()]
        for key, value in THEMES[name].items():
            self.config.set_values((key,), [value])
        self.refresh_tab(self.tabs.currentIndex())
        self.update_status()

    def export_theme(self):
        theme = {}
        for keys, _, _ in APPEARANCE_FIELDS:
            values = self.config.values(keys)
            if values:
                theme[keys[0]] = values[0]
        filename, _ = W.QFileDialog.getSaveFileName(
            self, tr("Exportar tema…"), "limine-tema.json", "JSON (*.json)")
        if not filename:
            return
        try:
            Path(filename).write_text(
                json.dumps(theme, indent=2, ensure_ascii=False) + "\n")
        except OSError as error:
            self.error(str(error))
            return
        self.status.setText(tr("Tema exportado a {path}.").format(path=filename))

    def import_theme(self):
        filename, _ = W.QFileDialog.getOpenFileName(
            self, tr("Importar tema…"), "", "JSON (*.json)")
        if not filename:
            return
        try:
            theme = json.loads(Path(filename).read_text())
        except (OSError, ValueError):
            theme = None
        allowed = {keys[0] for keys, _, _ in APPEARANCE_FIELDS}
        if not isinstance(theme, dict) or not theme or \
                not set(theme) <= allowed or \
                not all(isinstance(value, str) for value in theme.values()):
            self.error(tr("El archivo no contiene un tema válido."))
            return
        for key, value in theme.items():
            self.config.set_values((key,), [value])
        self.refresh_tab(self.tabs.currentIndex())
        self.update_status()
        self.status.setText(tr("Tema importado desde {path}.").format(path=filename))

    def entry_context_menu(self, position, anchor=None):
        item = self.tree.currentItem() if anchor else self.tree.itemAt(position)
        if item is not None:
            self.tree.setCurrentItem(item)
        menu = W.QMenu(self)
        actions = [
            (tr("Editar…"), self.edit_entry),
            (tr("Añadir subentrada…"), lambda: self.edit_entry(new=True, sub=True)),
            (tr("Duplicar"), self.duplicate_entry),
            (tr("Predeterminada"), self.mark_default),
            (tr("Subir"), lambda: self.move_entry(-1)),
            (tr("Bajar"), lambda: self.move_entry(1)),
            (tr("Eliminar…"), self.delete_entry),
        ]
        for label, handler in actions:
            action = menu.addAction(label)
            action.setEnabled(item is not None)
            action.triggered.connect(handler)
        origin = anchor.mapToGlobal(anchor.rect().bottomLeft()) if anchor else self.tree.viewport().mapToGlobal(position)
        menu.exec(origin)

    def filter_entries(self, text):
        needle = text.strip().lower()
        def visit(item):
            matches = needle in item.text(0).lower()
            child_matches = False
            for index in range(item.childCount()):
                child_matches = visit(item.child(index)) or child_matches
            item.setHidden(bool(needle) and not (matches or child_matches))
            if needle and child_matches:
                item.setExpanded(True)
            return matches or child_matches
        for index in range(self.tree.topLevelItemCount()):
            visit(self.tree.topLevelItem(index))

    def handle_drop(self, source, target, position):
        if source is None or target is None:
            return
        start, end = source.start, self.config.branch_end(source)
        if start <= target.start < end:
            return  # cannot drop a branch into itself
        if position == W.QAbstractItemView.OnItem:
            insert_at, depth = self.config.branch_end(target), target.depth + 1
        elif position == W.QAbstractItemView.AboveItem:
            insert_at, depth = target.start, target.depth
        else:
            insert_at, depth = self.config.branch_end(target), target.depth
        landed = self.config.move_branch(source, insert_at, depth)
        self.rebuild_tree(landed)
        self.update_status()

    # --- deshacer / rehacer (instantáneas del texto con debounce) ---
    def _note_change(self):
        if getattr(self, "_recorded", None) is None:
            return
        if str(self.config) != self._recorded:
            self._snapshot_timer.start()

    def _commit_snapshot(self):
        text = str(self.config)
        if text == self._recorded:
            return
        self._undo_stack.append(self._recorded)
        del self._undo_stack[:-100]
        self._redo_stack.clear()
        self._recorded = text
        self._refresh_history_buttons()

    def _refresh_history_buttons(self):
        if hasattr(self, "undo_button"):
            self.undo_button.setEnabled(bool(self._undo_stack))
            self.redo_button.setEnabled(bool(self._redo_stack))

    def _apply_text(self, text):
        self.config = Config(text)
        self._recorded = text
        self.refresh_tab(self.tabs.currentIndex())
        if self.tabs.currentIndex() == 2:
            self.rebuild_tree(None)
        self.update_status()
        self._refresh_history_buttons()

    def undo(self):
        if self._snapshot_timer.isActive():
            self._snapshot_timer.stop()
            self._commit_snapshot()
        if not self._undo_stack:
            return
        self._redo_stack.append(self._recorded)
        self._apply_text(self._undo_stack.pop())

    def redo(self):
        if not self._redo_stack:
            return
        self._undo_stack.append(self._recorded)
        self._apply_text(self._redo_stack.pop())

    def refresh_colours(self):
        """Show the current colour in each chip and highlight the swatch
        that matches it (the chip and the palette follow every edit)."""
        for keys, chip in getattr(self, "chips", {}).items():
            values = self.config.values(keys)
            colour = parse_color(values[0]) if values else None
            chip.setStyleSheet(
                f"background: #{values[0][-6:]}; border: 1px solid #335259; border-radius: 4px;"
                if colour else
                "background: transparent; border: 1px solid #335259; border-radius: 4px;")
            current = values[0][-6:].upper() if values and len(values[0].strip()) >= 6 else ""
            for swatch_colour, button in self.swatches.get(keys, []):
                active = swatch_colour == current
                button.setStyleSheet(
                    f"background: #{swatch_colour}; border: 2px solid #68dfcc; "
                    "border-radius: 4px;" if active else
                    f"background: #{swatch_colour}; border: 1px solid #335259; "
                    "border-radius: 4px;")

    def choose_colour(self, keys):
        field = self.fields[keys]
        if field.isReadOnly():
            self.error(tr("Edita las directivas repetidas en Configuración."))
            return
        value = field.text()
        initial = G.QColor("#" + value[-6:])
        colour = W.QColorDialog.getColor(initial, self, tr("Elegir color"))
        if colour.isValid():
            prefix = value[:2] if keys[0].startswith("term_background") and len(value) == 8 else ""
            if keys[0].startswith("term_background") and not prefix:
                prefix = "00"
            field.setText(prefix + colour.name()[1:].upper())
            self.field_changed(keys)

    def add_entries(self):
        page = W.QWidget()
        layout = W.QVBoxLayout(page)
        self.tree = EntryTree(self.handle_drop)
        self.tree.setHeaderLabels([tr("Entrada del menú"), tr("Protocolo")])
        self.tree.header().setSectionResizeMode(0, W.QHeaderView.Stretch)
        self.tree.itemDoubleClicked.connect(lambda *_: self.edit_entry())
        self.tree.setContextMenuPolicy(C.Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.entry_context_menu)
        self.entry_search = W.QLineEdit()
        self.entry_search.setPlaceholderText(tr("Buscar entrada…"))
        self.entry_search.setClearButtonEnabled(True)
        self.entry_search.textChanged.connect(self.filter_entries)
        layout.addWidget(self.entry_search)
        layout.addWidget(self.tree, 1)
        buttons = W.QHBoxLayout()
        self.button(buttons, tr("Añadir…"), lambda: self.edit_entry(new=True))
        self.button(buttons, tr("Detectar otros sistemas…"), self.add_detected_systems)
        self.button(buttons, tr("Editar…"), self.edit_entry)
        more = W.QPushButton(tr("Más…"))
        more.clicked.connect(lambda: self.entry_context_menu(None, anchor=more))
        buttons.addWidget(more)
        buttons.addStretch()
        layout.addLayout(buttons)
        self.tabs.addTab(page, tr("Entradas"))

    def add_detected_systems(self):
        try:
            try:
                detected = discover_efi_systems()
            except PermissionError:
                detected = elevated("discover-efi-systems")
        except (OSError, ValueError) as error:
            self.error(str(error))
            return

        def destination(path):
            path = path.split("#", 1)[0].strip().casefold()
            return re.sub(r"^uuid\(", "guid(", path)

        existing = {destination(match[4]) for entry in self.config.entries()
                    for _, match in self.config.options(("path", "image_path"),
                                                        entry.start + 1, entry.end)}
        candidates = [item for item in detected if destination(item["path"]) not in existing]
        if not candidates:
            W.QMessageBox.information(self, tr("Detectar otros sistemas…"),
                                     tr("No se encontraron cargadores UEFI nuevos registrados."))
            return

        dialog = W.QDialog(self)
        dialog.setWindowTitle(tr("Sistemas detectados"))
        layout = W.QVBoxLayout(dialog)
        layout.addWidget(W.QLabel(tr("Selecciona los sistemas que quieres añadir al menú.")))
        choices = W.QTreeWidget()
        choices.setRootIsDecorated(False)
        choices.setHeaderLabels([tr("Sistema"), tr("Ruta del cargador")])
        choices.header().setSectionResizeMode(0, W.QHeaderView.ResizeToContents)
        choices.header().setSectionResizeMode(1, W.QHeaderView.Stretch)
        for candidate in candidates:
            item = W.QTreeWidgetItem(choices, [candidate["title"], candidate["path"]])
            item.setCheckState(0, C.Qt.Unchecked)
            item.setToolTip(1, candidate["path"])
        layout.addWidget(choices)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Ok | W.QDialogButtonBox.Cancel)
        add = buttons.button(W.QDialogButtonBox.Ok)
        add.setText(tr("Añadir seleccionados"))
        add.setEnabled(False)

        def selected():
            return [candidate for index, candidate in enumerate(candidates)
                    if choices.topLevelItem(index).checkState(0) == C.Qt.Checked]

        choices.itemChanged.connect(lambda *_: add.setEnabled(bool(selected())))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.resize(780, 360)
        if not dialog.exec():
            return
        start = len(self.config.lines)
        eol = self.config.eol
        source = eol.join(render_entry(
            1, item["title"], {"protocol": ["efi"], "path": [item["path"]]}, [], eol)
                          for item in selected())
        self.config.replace(start, start, source)
        self.rebuild_tree(start)
        self.update_status()

    def selection(self):
        item = self.tree.currentItem()
        return item.data(0, C.Qt.UserRole) if item else None

    def rebuild_tree(self, selected):
        self.tree.clear()
        parents = {}
        entries = self.config.entries()
        default = self.config.default_entry_index(entries)
        for index, entry in enumerate(entries):
            protocol = next((match[4] for _, match in self.config.options(
                ("protocol",), entry.start + 1, entry.end
            )), "")
            parent = parents.get(entry.depth - 1, self.tree)
            item = W.QTreeWidgetItem(parent, [entry.title, protocol])
            item.setData(0, C.Qt.UserRole, entry)
            if index == default:
                font = item.font(0)
                font.setBold(True)
                item.setFont(0, font)
                item.setToolTip(0, tr("Entrada predeterminada"))
            parents = {depth: node for depth, node in parents.items() if depth < entry.depth}
            parents[entry.depth] = item
            if selected == entry.start:
                self.tree.setCurrentItem(item)
        self.tree.expandAll()

    def edit_entry(self, new=False, sub=False):
        entry = self.selection()
        if not new and entry is None:
            return
        if new and sub and entry is None:
            self.error(tr("Selecciona primero una entrada."))
            return
        if new:
            if sub:
                start = end = self.config.branch_end(entry)
                depth = entry.depth + 1
                parent = parse_entry(self.config.lines[entry.start:entry.end])
                header_indent = parent["header_indent"] + "    "
                indent = parent["indent"] + "    "
            else:
                start = end = len(self.config.lines)
                depth = 1
                header_indent = ""
                indent = "    "
            parsed = {
                "title": tr("Nueva entrada"), "plus": "",
                "header_indent": header_indent, "indent": indent,
                "fields": {"protocol": ["linux"], "path": ["boot():/vmlinuz-linux"],
                           "module_path": [], "cmdline": []},
                "other": [],
            }
        else:
            start, end, depth = entry.start, entry.end, entry.depth
            parsed = parse_entry(self.config.lines[start:end])
        root = self.boot_root()
        detected = detect_kernels(root) if new and root else ()
        dialog = EntryDialog(self, parsed, new, detected)
        if not dialog.exec():
            return
        source = dialog.source(depth, self.config.eol)
        if source == "".join(self.config.lines[start:end]):
            return
        self.config.replace(start, end, source)
        self.rebuild_tree(start)
        self.update_status()

    def delete_entry(self):
        entry = self.selection()
        if entry and W.QMessageBox.question(self, tr("Eliminar entrada"),
                tr("¿Eliminar «{title}» y sus subentradas del borrador?").format(title=entry.title)) == W.QMessageBox.Yes:
            self.config.replace(entry.start, self.config.branch_end(entry), "")
            self.rebuild_tree(None)
            self.update_status()

    def duplicate_entry(self):
        entry = self.selection()
        if entry is None:
            self.error(tr("Selecciona primero una entrada."))
            return
        end = self.config.branch_end(entry)
        block = "".join(self.config.lines[entry.start:end])
        if not block.endswith(("\n", "\r")):
            block += self.config.eol
        # The copy keeps the branch; only its own title gains a suffix.
        parsed = parse_entry(self.config.lines[entry.start:entry.end])
        title = parsed["title"] + " (copia)"
        head = render_entry(entry.depth, title, parsed["fields"],
                            parsed["other"], eol=self.config.eol,
                            indent=parsed["indent"],
                            header_indent=parsed["header_indent"],
                            plus=parsed["plus"])
        rest = "".join(self.config.lines[entry.end:end])
        self.config.replace(end, end, head + rest)
        self.rebuild_tree(end)
        self.update_status()

    def mark_default(self):
        entry = self.selection()
        if entry is None:
            self.error(tr("Selecciona primero una entrada."))
            return
        path = self.config.entry_path(entry)
        self.config.set_values(("default_entry",), [path])
        self.rebuild_tree(entry.start)
        self.update_status()
        self.status.setText(tr("Entrada predeterminada: {path}").format(path=path))

    def move_entry(self, direction):
        entry = self.selection()
        if entry:
            start = self.config.move(entry, direction)
            if start is not None:
                self.rebuild_tree(start)
                self.update_status()
            else:
                self.status.setText(tr("La entrada ya está en el extremo de su grupo."))

    def show_preview(self):
        if self.preview_dialog is None:
            self.preview_dialog = PreviewDialog(self)
            self.preview_dialog.destroyed.connect(self._preview_closed)
        self.preview_dialog.show()
        self.preview_dialog.raise_()
        self.preview_dialog.activateWindow()
        self.preview_dialog.refresh()

    def _preview_closed(self, _obj=None):
        self.preview_dialog = None

    def field_changed(self, keys):
        if self.refreshing:
            return
        field = self.fields[keys]
        value = field.text() if isinstance(field, W.QLineEdit) else field.toPlainText()
        values = [line.strip() for line in value.splitlines() if line.strip()]
        self.config.set_values(keys, values)
        # Reflect in the source view without rebuilding the field being edited.
        self.update_status()

    def raw_changed(self):
        if not self.refreshing:
            self.config = Config(self.with_eol(self.raw.toPlainText()))
            self.update_status()

    def with_eol(self, text):
        return text.replace("\n", self.config.eol)

    def refresh_tab(self, index):
        self.refreshing = True
        try:
            if index < 2:
                for keys, field in self.fields.items():
                    values = self.config.values(keys)
                    if isinstance(field, W.QLineEdit):
                        field.setText(values[0] if values else "")
                        field.setReadOnly(len(values) > 1)
                        field.setToolTip(tr("Edita las directivas repetidas en Configuración.")
                                         if len(values) > 1 else "")
                    else:
                        field.setPlainText("\n".join(values))
            elif index == 2:
                current = self.selection()
                self.rebuild_tree(current.start if current else None)
            elif self.raw.toPlainText() != str(self.config).replace("\r\n", "\n"):
                self.raw.setPlainText(str(self.config))
        finally:
            self.refreshing = False

    def error(self, message):
        W.QMessageBox.warning(self, "Limine Editor", tr(str(message)))

    def dirty(self):
        return str(self.config) != self.baseline

    def update_status(self):
        state = tr("Cambios sin guardar") if self.dirty() else tr("Sin cambios")
        count = len(self.config.entries())
        label = tr("entrada") if count == 1 else tr("entradas")
        self.status.setText(f"{count} {label} · {state}")
        self.setWindowTitle(f"Limine Editor {__version__}" + (" *" if self.dirty() else ""))
        if getattr(self, "preview_dialog", None) is not None:
            self.preview_dialog.refresh()
        self.refresh_colours()
        self.refresh_palettes()
        self.refresh_wallpaper_thumb()
        self._note_change()

    def discard(self):
        return not self.dirty() or W.QMessageBox.question(
            self, tr("Cambios sin guardar"), tr("¿Descartar los cambios del borrador?")
        ) == W.QMessageBox.Yes

    def set_document(self, source, path=None):
        self.config = Config(source)
        if hasattr(self, "_undo_stack"):
            self._undo_stack.clear()
            self._redo_stack.clear()
            self._snapshot_timer.stop()
            self._recorded = source
            self._refresh_history_buttons()
        self.path = path
        self.original = source if path else None
        self.baseline = source
        if path:
            self.settings.setValue("last_config", str(path))
        self.location.setText(str(path) if path else tr("Ejemplo · configuración de prueba"))
        self.refresh_tab(self.tabs.currentIndex())
        self.update_status()

    def load_demo(self):
        if self.discard():
            self.set_document(DEMO)

    def open_file(self):
        filename, _ = W.QFileDialog.getOpenFileName(self, tr("Abrir configuración de Limine"),
            str(self.path.parent if self.path else Path("/boot")), tr("Todos los archivos (*)"))
        if filename:
            self.load(filename)

    def discover(self, startup=False):
        choices, restricted = discover_configs()
        if restricted:
            try:
                result = elevated("discover")
                document = result.get("document")
                if document is not None:
                    if self.discard():
                        self.set_document(document["source"], Path(document["path"]))
                    return
                choices = result["paths"]
            except (OSError, ValueError) as error:
                self.status.setText(tr(str(error)))
                if not choices:
                    return
        if not choices:
            message = tr("No se encontraron archivos en las rutas habituales. Selecciona el archivo manualmente.")
            if startup:
                self.status.setText(message)
            else:
                W.QMessageBox.information(self, tr("Buscar configuración"), message)
                self.open_file()
            return
        if len(choices) == 1:
            self.load(choices[0])
            return
        filename, accepted = W.QInputDialog.getItem(self, tr("Configuraciones encontradas"),
            tr("Elige la configuración que usa tu instalación"), choices, editable=False)
        if accepted:
            self.load(filename)

    def load(self, filename):
        if not self.discard():
            return
        try:
            source, path = self._read(filename)
            self.set_document(source, path)
        except (OSError, ValueError) as error:
            self.error(error)

    def _read(self, filename):
        path = Path(filename).absolute()
        try:
            path = path.resolve(strict=True)
            return read(path)[0].decode("utf-8"), path
        except PermissionError:
            return elevated("read", path), path

    def load_system(self):
        """Load the system limine.conf, ready to edit.

        The configuration opened last time wins over the usual locations,
        so machines with several limine.conf files reopen the one in use.
        When nothing can be read, the example document stays and the reason
        shows in the status bar.
        """
        remembered = self.settings.value("last_config", "", type=str)
        if remembered:
            try:
                source, path = self._read(remembered)
            except (FileNotFoundError, NotADirectoryError):
                pass
            except (OSError, ValueError) as error:
                self.status.setText(tr("No se pudo leer {path}: {error}").format(
                    path=remembered, error=tr(str(error))))
                return
            else:
                self.set_document(source, path)
                return
        self.discover(startup=True)

    def show_backups(self):
        if self.path is None:
            self.error(tr("Abre primero una configuración para ver sus copias de seguridad."))
            return
        if not backups_for(self.path):
            W.QMessageBox.information(self, tr("Copias de seguridad"),
                tr("Todavía no hay copias de seguridad junto a esta configuración. "
                "Se crea una automáticamente cada vez que guardas."))
            return
        dialog = BackupsDialog(self, backups_for(self.path))
        if dialog.exec() and dialog.selected is not None:
            self.restore_backup(dialog.selected)

    def restore_backup(self, backup):
        """Load a backup as the draft; saving applies it through the usual
        review, which also backs up the current on-disk state."""
        if not self.discard():
            return
        try:
            source, _ = self._read(backup)
        except (OSError, ValueError) as error:
            self.error(error)
            return
        path, original = self.path, self.original
        self.set_document(source, path)
        self.original = original
        self.baseline = original if original is not None else source
        self.update_status()
        self.status.setText(
            tr("Copia cargada en el borrador: {name}. Guarda para aplicarla.").format(name=backup.name))

    def boot_root(self, path=None):
        """Local directory standing for the boot drive of ``path``.

        The EFI system partition holds the configuration under EFI/, so the
        boot drive root is the part before that directory; otherwise the
        configuration's own directory is the boot drive root.
        """
        target = Path(path) if path is not None else self.path
        if target is None:
            return None
        parts = target.parts
        # Only the vendor directory's EFI component identifies the partition
        # root. The mount itself can also be named efi (e.g. /efi/EFI/vendor).
        if len(parts) >= 4 and parts[-3].lower() == "efi":
            return Path(*parts[:-3])
        return target.parent

    def config_warnings(self, path=None):
        warnings = self.config.warnings(self.boot_root(path))
        if secure_boot_enabled():
            warnings.append(tr(
                "Secure Boot está activado en este equipo: si inscribiste el "
                "hash de limine.conf (limine enroll-config), reinscríbelo tras "
                "guardar o el arranque se detendrá."))
        return warnings

    def check(self, notify=True):
        errors = self.config.validate()
        validators = {
            "timeout": r"(?:no|[0-9]+(?:\.[0-9]+)?)",
            "wallpaper_style": r"(?:stretched|centered|tiled)",
            "interface_resolution": r"[1-9][0-9]*x[1-9][0-9]*",
            "interface_branding_color": r"[0-9a-fA-F]{6}",
            "term_foreground": r"[0-9a-fA-F]{6}",
            "term_foreground_bright": r"[0-9a-fA-F]{6}",
            "term_background": r"[0-9a-fA-F]{8}",
            "term_background_bright": r"[0-9a-fA-F]{8}",
            "term_margin": r"[0-9]+",
            "term_margin_gradient": r"[0-9]+",
            "term_font_scale": r"[1-9][0-9]*x[1-9][0-9]*",
            "term_palette": r"[0-9A-Fa-f]{6}(;[0-9A-Fa-f]{6}){7}",
            "term_palette_bright": r"[0-9A-Fa-f]{6}(;[0-9A-Fa-f]{6}){7}",
            "remember_last_entry": r"(?:yes|no)",
            "editor_enabled": r"(?:yes|no)",
        }
        original = Config(self.original or "")
        for keys, label, _ in FIELDS:
            values = self.config.values(keys)
            pattern = validators.get(keys[0])
            if pattern and values != original.values(keys):
                if any(not re.fullmatch(pattern, value) for value in values):
                    errors.append(tr("{label}: valor inválido.").format(label=tr(label)))
        if errors:
            self.error("\n".join(errors[:12]))
            return False
        warnings = self.config_warnings()
        if notify:
            message = tr("La configuración pasó la revisión básica. Comprueba las rutas "
                       "y los parámetros de tu equipo.")
            if warnings:
                message += "\n\n" + tr("Avisos:") + "\n" + "\n".join(f"• {item}" for item in warnings[:12])
            W.QMessageBox.information(self, tr("Validación básica"), message)
        return True

    def review(self, path, before, after, warnings=()):
        dialog = W.QDialog(self)
        dialog.setWindowTitle(tr("Revisar cambios"))
        dialog.resize(820, 500)
        layout = W.QVBoxLayout(dialog)
        label = W.QLabel(str(path))
        label.setTextFormat(C.Qt.PlainText)
        layout.addWidget(label)
        note = W.QLabel(tr("Si reordenaste entradas, revisa el valor de default_entry. "
                        "Si Limine verifica la configuración con Secure Boot, actualiza el hash "
                        "mediante el procedimiento de tu distribución."))
        note.setWordWrap(True)
        layout.addWidget(note)
        if warnings:
            warn = W.QLabel(tr("Avisos:") + "\n" + "\n".join(f"• {item}" for item in warnings))
            warn.setWordWrap(True)
            layout.addWidget(warn)
        editor = text_editor(read_only=True)
        changes = difflib.unified_diff((before or "").splitlines(), after.splitlines(),
                                      tr("En disco"), tr("Propuesta"), lineterm="")
        editor.setPlainText("\n".join(changes) or tr("Cambios de fin de línea."))
        layout.addWidget(editor)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Save | W.QDialogButtonBox.Cancel)
        buttons.button(W.QDialogButtonBox.Save).setText(tr("Guardar"))
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr("Cancelar"))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        return dialog.exec() == W.QDialog.Accepted

    def save(self, as_copy=False):
        if not self.check(notify=False):
            return
        path, before = self.path, self.original
        try:
            if as_copy or path is None:
                filename, _ = W.QFileDialog.getSaveFileName(
                    self, tr("Guardar configuración"), str(Path.home() / "limine.conf"),
                    options=W.QFileDialog.DontConfirmOverwrite)
                if not filename:
                    return
                path = Path(filename).resolve()
                if path == self.path:
                    before = self.original
                else:
                    try:
                        before = read(path)[0].decode("utf-8")
                    except FileNotFoundError:
                        before = None
            after = str(self.config)
            if before == after:
                self.status.setText(tr("El archivo ya contiene esta configuración."))
                return
            if not self.review(path, before, after, self.config_warnings(path)):
                return
            expected = digest(before.encode("utf-8")) if before is not None else None
            try:
                backup = store(path, after, expected)
            except OSError as error:
                if error.errno not in (errno.EACCES, errno.EPERM) or expected is None:
                    raise
                backup = elevated("write", path, {"source": after, "digest": expected})
            self.set_document(after, path)
            message = (tr("Copia de seguridad: {backup}").format(backup=backup)
                       if backup else tr("Se creó el archivo de configuración."))
            W.QMessageBox.information(self, tr("Configuración guardada"), message)
        except (OSError, ValueError) as error:
            self.error(error)

    def closeEvent(self, event):
        if self.discard():
            event.accept()
        else:
            event.ignore()


def main():
    app = W.QApplication([sys.argv[0]])
    settings = C.QSettings("AyusOS", "Limine Editor")
    choice = settings.value("language", "auto", type=str)
    if choice == "auto":
        choice = {C.QLocale.Spanish: "es", C.QLocale.French: "fr",
                  C.QLocale.German: "de"}.get(C.QLocale.system().language(), "en")
    set_language(choice)
    app.setApplicationName("Limine Editor")
    app.setDesktopFileName("limine-editor")
    local_icon = BASE / "assets/limine-editor.png"
    bundled_icon = BASE.parent / "icons/hicolor/128x128/apps/limine-editor.png"
    icon = G.QIcon(str(local_icon) if local_icon.is_file() else
                   str(bundled_icon) if bundled_icon.is_file() else
                   "/usr/share/icons/hicolor/128x128/apps/limine-editor.png")
    app.setWindowIcon(icon)
    window = Window()
    window.show()
    if len(sys.argv) > 1:
        C.QTimer.singleShot(0, lambda: window.load(sys.argv[1]))
    else:
        C.QTimer.singleShot(0, window.load_system)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
