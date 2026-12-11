"""Lossless line-based editing of modern Limine configuration files."""

from dataclasses import dataclass
from pathlib import Path
import re

# Application version, shown in the window title. Bump it together with
# packaging/build.sh, packaging/PKGBUILD, packaging/limine-editor.spec
# and README.md when cutting a release.
__version__ = "0.1.4"

HEADER = re.compile(r"^[ \t]*(/+)(\+?)(.*)$")
OPTION = re.compile(r"^([ \t]*)([\w]+)([ \t]*:[ \t]*)(.*)$")


def apply_swatch(value, swatch):
    """Apply a palette colour to a colour field, keeping its transparency.

    ``value`` is the field's current text (RRGGBB, or TTRRGGBB for the
    terminal background); ``swatch`` is a 6-digit hex colour. An 8-digit
    value keeps its leading transparency byte and only swaps the colour.
    Returns the value unchanged when the swatch is not a valid colour.
    """
    colour = (swatch or "").strip().lstrip("#").upper()
    hexdigits = "0123456789ABCDEF"
    if len(colour) != 6 or any(char not in hexdigits for char in colour):
        return value
    current = (value or "").strip().lstrip("#")
    if len(current) == 8 and all(char in hexdigits for char in current.upper()):
        return current[:2].upper() + colour
    return colour


def parse_color(value):
    """Parse a Limine RRGGBB (or TTRRGGBB) colour into (red, green, blue, alpha).

    Returns None when the value is not a valid hex colour. In the 8-digit
    form the leading byte is transparency (00 opaque, FF fully transparent),
    so alpha is 255 minus that byte.
    """
    text = (value or "").strip().lstrip("#")
    hexdigits = "0123456789abcdefABCDEF"
    if len(text) in (6, 8) and all(char in hexdigits for char in text):
        if len(text) == 6:
            return (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16), 255)
        transparency = int(text[0:2], 16)
        return (int(text[2:4], 16), int(text[4:6], 16), int(text[6:8], 16),
                255 - transparency)
    return None


def helper_path(reference=__file__):
    """Path of the privileged helper (storage.py).

    The helper sits next to the GUI script in every layout (installed
    package, repository checkout and AppImage bundle), so prefer the copy
    next to ``reference`` and fall back to the installed location.
    """
    bundled = Path(reference).resolve().parent / "storage.py"
    return bundled if bundled.is_file() else Path("/usr/share/limine-editor/storage.py")


@dataclass(frozen=True)
class Entry:
    start: int
    end: int
    depth: int
    title: str


class Config:
    def __init__(self, source):
        self.lines = source.splitlines(keepends=True)
        self.eol = "\r\n" if "\r\n" in source else "\n"

    def __str__(self):
        return "".join(self.lines)

    def entries(self):
        headers = []
        for index, line in enumerate(self.lines):
            match = HEADER.fullmatch(line.rstrip("\r\n"))
            if match:
                headers.append((index, len(match[1]), match[3].strip()))
        return [
            Entry(start, headers[i + 1][0] if i + 1 < len(headers) else len(self.lines),
                  depth, title)
            for i, (start, depth, title) in enumerate(headers)
        ]

    def default_entry_index(self, entries=None):
        """Index (0-based) of the default entry in the flat entry list, or None.

        ``default_entry`` accepts a 1-based index into that list, or a path
        resolved through the entry tree. A directory resolves too (it
        disables autoboot) but is still the highlighted entry.
        """
        entries = self.entries() if entries is None else entries
        values = self.values(("default_entry",))
        if not values:
            return None
        text = values[0].strip()
        if not text:
            return None
        if text.isdigit():
            index = int(text) - 1
            return index if 0 <= index < len(entries) else None
        matched = self._resolve_entry_path(text, entries)
        return entries.index(matched) if matched is not None else None

    def options(self, keys, start=0, end=None):
        for index in range(start, len(self.lines) if end is None else end):
            match = OPTION.fullmatch(self.lines[index].rstrip("\r\n"))
            if match and match[2].lower() in keys:
                yield index, match

    def global_end(self):
        entries = self.entries()
        return entries[0].start if entries else len(self.lines)

    def values(self, keys):
        return [match[4].strip() for _, match in self.options(keys, end=self.global_end())]

    def set_values(self, keys, values):
        matches = list(self.options(keys, end=self.global_end()))
        for i in reversed(range(len(matches))):
            index, match = matches[i]
            if i < len(values):
                suffix = self.lines[index][len(match[0]):]
                self.lines[index] = "".join(match.groups()[:3]) + values[i] + suffix
            else:
                del self.lines[index]
        if len(values) > len(matches):
            index = self.global_end()
            self.replace(index, index, "".join(
                f"{keys[0]}: {value}{self.eol}" for value in values[len(matches):]
            ))

    def replace(self, start, end, source):
        if source and start and not self.lines[start - 1].endswith(("\r", "\n")):
            self.lines[start - 1] += self.eol
        if source and end < len(self.lines) and not source.endswith(("\r", "\n")):
            source += self.eol
        self.lines[start:end] = source.splitlines(keepends=True)

    def branch_end(self, entry):
        return next((item.start for item in self.entries()
                     if item.start > entry.start and item.depth <= entry.depth),
                    len(self.lines))

    def move(self, entry, direction):
        siblings = []
        for item in self.entries():
            if item.depth < entry.depth:
                if item.start > entry.start:
                    break
                siblings.clear()
            elif item.depth == entry.depth:
                siblings.append(item)
        index = siblings.index(entry)
        neighbor = index + direction
        if not 0 <= neighbor < len(siblings):
            return None
        first, second = sorted((entry, siblings[neighbor]), key=lambda item: item.start)
        end = self.branch_end(second)
        upper = "".join(self.lines[first.start:second.start])
        lower = "".join(self.lines[second.start:end])
        if not lower.endswith(("\n", "\r")):
            lower += self.eol
        self.replace(first.start, end, lower + upper)
        return first.start if direction < 0 else first.start + len(lower.splitlines())

    def validate(self):
        errors = []
        entries = self.entries()
        if not entries:
            return ["Añade al menos una entrada de arranque (/Nombre)."]
        previous_depth = 0
        for index, entry in enumerate(entries):
            number = entry.start + 1
            if not entry.title or entry.depth > previous_depth + 1:
                errors.append(f"Línea {number}: título vacío o nivel de entrada inválido.")
            directory = index + 1 < len(entries) and entries[index + 1].depth > entry.depth
            if not directory and not any(
                match[4].strip() for _, match in
                self.options(("protocol",), entry.start + 1, entry.end)
            ):
                errors.append(f"Línea {number}: falta el protocolo de arranque.")
            previous_depth = entry.depth
        if "\x00" in str(self):
            errors.append("La configuración contiene caracteres nulos.")
        return errors

    def warnings(self, boot_root=None):
        """Non-blocking warnings: default_entry and boot files.

        These never block a save: the file may belong to another machine or
        the boot partition may not be mounted. ``boot_root`` is the local
        directory that stands for the boot drive (the mount point of the
        EFI system partition, or the directory holding the configuration).
        """
        found = []
        entries = self.entries()
        for value in self.values(("default_entry",)):
            found.extend(self._default_entry_warnings(value, entries))
        if boot_root is not None:
            root = Path(boot_root)
            for _, match in self.options(
                ("path", "initrd_path", "module_path", "wallpaper",
                 "term_font", "global_dtb", "dtb_path")
            ):
                value = match[4].strip()
                target = self._boot_path(value, root)
                if target is not None and not target.exists():
                    found.append(f"{match[2]}: «{value}» no se encontró en la partición de arranque.")
        return found

    @staticmethod
    def _boot_path(value, root):
        """Resolve a Limine path against the local boot drive root.

        Only ``boot():`` and bare paths can be resolved locally; other drive
        specifiers (guid(...):, hd...:) refer to drives this machine may not
        have mounted, so they are skipped.
        """
        text = value.strip()
        if text.lower().startswith("boot():"):
            text = text[len("boot():"):]
        elif not text.startswith("/"):
            return None
        relative = text.lstrip("/")
        if not relative:
            return None
        return Path(root) / relative

    @staticmethod
    def _split_entry_path(text):
        parts, current, escaped = [], [], False
        for char in text:
            if escaped:
                current.append(char)
                escaped = False
            elif char == "\\":
                current.append(char)
                escaped = True
            elif char == "/":
                parts.append("".join(current))
                current = []
            else:
                current.append(char)
        parts.append("".join(current))
        return [part for part in parts if part]

    @staticmethod
    def _split_duplicate(component):
        """Split a trailing #N duplicate marker (N selects the (N+1)th match)."""
        for index in range(len(component) - 1, -1, -1):
            if component[index] == "#" and (index == 0 or component[index - 1] != "\\"):
                suffix = component[index + 1:]
                if suffix.isdigit():
                    return component[:index], int(suffix)
        return component, 0

    def _resolve_entry_path(self, text, entries):
        parts = self._split_entry_path(text)
        if not parts:
            return None
        candidates = [entry for entry in entries if entry.depth == 1]
        matched = None
        for part in parts:
            base, number = self._split_duplicate(part)
            matches = [entry for entry in candidates if entry.title == base]
            if number >= len(matches):
                return None
            matched = matches[number]
            position = entries.index(matched)
            candidates = []
            for item in entries[position + 1:]:
                if item.depth <= matched.depth:
                    break
                if item.depth == matched.depth + 1:
                    candidates.append(item)
        return matched

    def _default_entry_warnings(self, value, entries):
        found = []
        text = value.strip()
        if not text:
            return found
        if text.isdigit():
            if int(text) < 1 or int(text) > len(entries):
                found.append(f"default_entry: «{value}» no corresponde a ninguna entrada.")
            return found
        matched = self._resolve_entry_path(text, entries)
        if matched is None:
            found.append(f"default_entry: no existe la entrada «{value}».")
        else:
            position = entries.index(matched)
            directory = (position + 1 < len(entries)
                         and entries[position + 1].depth > matched.depth)
            if directory:
                found.append(f"default_entry: «{value}» es un directorio y desactiva "
                             "el arranque automático.")
        return found
