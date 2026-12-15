"""Lossless line-based editing of modern Limine configuration files."""

from dataclasses import dataclass
from pathlib import Path
import re

from i18n import tr

# Application version, shown in the window title. Bump it together with
# packaging/build.sh, packaging/PKGBUILD, packaging/limine-editor.spec
# and README.md when cutting a release.
__version__ = "0.1.10"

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

    def move_branch(self, entry, insert_at, new_depth):
        """Move ``entry`` and its subtree to line ``insert_at`` at ``new_depth``.

        Header slash counts and option indentation shift with the depth.
        Returns the line index where the branch landed.
        """
        start, end = entry.start, self.branch_end(entry)
        delta = new_depth - entry.depth
        headers = {item.start - start: item.depth
                   for item in self.entries() if start <= item.start < end}
        block = []
        for offset, line in enumerate(self.lines[start:end]):
            if offset in headers:
                match = re.match(r"(\s*)/+(.*)", line, re.DOTALL)
                line = match.group(1) + "/" * (headers[offset] + delta) + match.group(2)
            elif delta and line.strip():
                stripped = line.lstrip(" ")
                indent = max(0, len(line) - len(stripped) + 4 * delta)
                line = " " * indent + stripped
            block.append(line)
        if block and not block[-1].endswith(("\n", "\r")):
            block[-1] += self.eol
        del self.lines[start:end]
        if insert_at > start:
            insert_at -= end - start
        insert_at = max(0, min(insert_at, len(self.lines)))
        self.lines[insert_at:insert_at] = block
        return insert_at

    def entry_path(self, entry):
        """default_entry path for ``entry``: titles joined by slashes.

        Literal slashes and hashes in titles are escaped, and a trailing
        #N marks the (N+1)th sibling sharing the same title, matching the
        syntax _resolve_entry_path parses.
        """
        entries = self.entries()
        chain = []
        depth = entry.depth
        for item in reversed(entries[:entries.index(entry) + 1]):
            if item.depth == depth:
                chain.append(item)
                depth -= 1
                if depth == 0:
                    break
        parts = []
        for item in reversed(chain):
            siblings = self._siblings(item, entries)
            same = [sib for sib in siblings if sib.title == item.title]
            title = item.title.replace("\\", "\\\\").replace("/", "\\/").replace("#", "\\#")
            if len(same) > 1 and same.index(item) > 0:
                title += f"#{same.index(item)}"
            parts.append(title)
        return "/".join(parts)

    def _siblings(self, entry, entries):
        siblings = []
        for item in entries:
            if item.depth < entry.depth:
                if item.start > entry.start:
                    break
                siblings.clear()
            elif item.depth == entry.depth:
                siblings.append(item)
        return siblings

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
            return [tr("Añade al menos una entrada de arranque (/Nombre).")]
        previous_depth = 0
        for index, entry in enumerate(entries):
            number = entry.start + 1
            if not entry.title or entry.depth > previous_depth + 1:
                errors.append(tr("Línea {number}: título vacío o nivel de entrada inválido.").format(number=number))
            directory = index + 1 < len(entries) and entries[index + 1].depth > entry.depth
            if not directory and not any(
                match[4].strip() for _, match in
                self.options(("protocol",), entry.start + 1, entry.end)
            ):
                errors.append(tr("Línea {number}: falta el protocolo de arranque.").format(number=number))
            previous_depth = entry.depth
        if "\x00" in str(self):
            errors.append(tr("La configuración contiene caracteres nulos."))
        return errors

    def warnings(self, boot_root=None, uuid_dir="/dev/disk/by-uuid",
                 partuuid_dir="/dev/disk/by-partuuid"):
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
        found.extend(self._duplicate_title_warnings(entries))
        if boot_root is not None:
            found.extend(self._root_uuid_warnings(uuid_dir, partuuid_dir))
        if boot_root is not None:
            root = Path(boot_root)
            for _, match in self.options(
                ("path", "initrd_path", "module_path", "wallpaper",
                 "term_font", "global_dtb", "dtb_path")
            ):
                value = match[4].strip()
                target = self._boot_path(value, root)
                if target is not None and not target.exists():
                    found.append(tr("{key}: «{value}» no se encontró en la partición de arranque.").format(key=match[2], value=value))
        return found

    def _duplicate_title_warnings(self, entries):
        """Same title twice among siblings makes default_entry ambiguous."""
        found = []
        parents = {}
        seen = {}
        for entry in entries:
            parent = parents.get(entry.depth - 1)
            key = (parent.start if parent else None, entry.title)
            seen[key] = seen.get(key, 0) + 1
            parents = {depth: item for depth, item in parents.items()
                       if depth < entry.depth}
            parents[entry.depth] = entry
        for (_, title), count in seen.items():
            if count > 1 and title:
                found.append(tr("Título duplicado: «{title}» aparece {count} "
                                "veces en el mismo nivel.").format(
                                    title=title, count=count))
        return found

    def _root_uuid_warnings(self, uuid_dir, partuuid_dir="/dev/disk/by-partuuid"):
        """root=/resume= identifiers in a cmdline should exist on this machine.

        Checks root=UUID= and resume=UUID= against by-uuid and
        root=PARTUUID= against by-partuuid. Skipped per directory when it
        is unavailable, so a config for another machine only warns where
        the check can actually run.
        """
        found = []
        known = {}
        for kind, directory in (("uuid", uuid_dir), ("partuuid", partuuid_dir)):
            path = Path(directory)
            known[kind] = ({child.name.lower() for child in path.iterdir()}
                           if path.is_dir() else None)
        for _, match in self.options(("cmdline",)):
            for token in match[4].split():
                lowered = token.lower()
                for prefix, kind in (("root=uuid=", "uuid"),
                                     ("resume=uuid=", "uuid"),
                                     ("root=partuuid=", "partuuid")):
                    if lowered.startswith(prefix) and known[kind] is not None:
                        value = token[len(prefix):].strip("\"'")
                        if value and value.lower() not in known[kind]:
                            found.append(tr(
                                "cmdline: {token} no existe en este equipo."
                            ).format(token=token))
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
                found.append(tr("default_entry: «{value}» no corresponde a ninguna entrada.").format(value=value))
            return found
        matched = self._resolve_entry_path(text, entries)
        if matched is None:
            found.append(tr("default_entry: no existe la entrada «{value}».").format(value=value))
        else:
            position = entries.index(matched)
            directory = (position + 1 < len(entries)
                         and entries[position + 1].depth > matched.depth)
            if directory:
                found.append(tr("default_entry: «{value}» es un directorio y desactiva "
                             "el arranque automático.").format(value=value))
        return found


GUIDED_KEYS = ("protocol", "path", "module_path", "cmdline")


def parse_entry(lines):
    """Split an entry block into guided fields and the remaining lines.

    ``lines`` is the entry's own block (header first, children excluded).
    Returns the title, the ``+`` expansion marker, the header and option
    indents, a {key: [values]} mapping for GUIDED_KEYS and ``other``: every
    other line (comments and further options) verbatim, without endings.
    """
    header = HEADER.fullmatch(lines[0].rstrip("\r\n")) if lines else None
    header_indent = ""
    if lines:
        stripped = lines[0].lstrip(" \t")
        header_indent = lines[0][:len(lines[0]) - len(stripped)]
    fields = {key: [] for key in GUIDED_KEYS}
    other = []
    indent = "    "
    for line in lines[1:]:
        match = OPTION.fullmatch(line.rstrip("\r\n"))
        if match and match[2].lower() in GUIDED_KEYS:
            fields[match[2].lower()].append(match[4].strip())
            indent = match[1] or indent
        else:
            other.append(line.rstrip("\r\n"))
    while other and not other[-1].strip():
        other.pop()
    return {
        "title": header[3].strip() if header else "",
        "plus": header[2] if header else "",
        "header_indent": header_indent,
        "indent": indent,
        "fields": fields,
        "other": other,
    }


def render_entry(depth, title, fields, other, eol="\n", indent="    ",
                 header_indent="", plus=""):
    """Rebuild an entry block from guided fields and the remaining lines."""
    lines = [f"{header_indent}{'/' * depth}{plus}{title}"]
    for key in GUIDED_KEYS:
        for value in fields.get(key, []):
            value = value.strip()
            if value:
                lines.append(f"{indent}{key}: {value}")
    lines.extend(other)
    return "".join(line + eol for line in lines)


def detect_kernels(root):
    """Boot entries suggested by the kernels found on the boot drive.

    Scans the root of the boot drive for vmlinuz images and pairs each with
    its initramfs (and a microcode image, when present). Returns a list of
    {title, path, module_path} with boot(): paths.
    """
    root = Path(root)
    try:
        names = sorted(child.name for child in root.iterdir() if child.is_file())
    except OSError:
        return []
    microcode = [f"boot():/{name}" for name in
                 ("intel-ucode.img", "amd-ucode.img") if name in names]
    found = []
    for name in names:
        if not name.startswith("vmlinuz"):
            continue
        suffix = name[len("vmlinuz"):].lstrip("-")
        variant = suffix[len("linux-"):] if suffix.startswith("linux-") else ""
        if suffix in ("", "linux"):
            title = "Linux"
        elif variant:
            title = "Linux " + ("LTS" if variant == "lts"
                                else variant.replace("-", " ").title())
        else:
            title = "Linux " + suffix.replace("-", " ").title()
        modules = list(microcode)
        for candidate in (f"initramfs-{suffix}.img", f"initrd-{suffix}.img",
                          "initramfs.img", "initrd.img"):
            if candidate in names:
                modules.append(f"boot():/{candidate}")
                break
        found.append({"title": title, "protocol": "linux",
                      "path": f"boot():/{name}", "module_path": modules})
    # Unified kernel images live in EFI/Linux and boot through the efi
    # protocol; the kernel and initramfs travel inside the image.
    # Kernel directories (limine-entry-tool keeps one per machine-id) and
    # snapshot trees (limine-snapper) hold a kernel plus its initramfs in
    # a subdirectory of the boot partition.
    candidates = []
    try:
        children = sorted(child for child in root.iterdir() if child.is_dir())
    except OSError:
        children = []
    for child in children:
        if child.name.lower() in ("efi", "limine", "grub", "loader"):
            continue
        candidates.append(child)
        if child.name.lower() in ("snapshots", "@snapshots", ".snapshots"):
            try:
                candidates.extend(sorted(
                    sub / "snapshot" / "boot" for sub in child.iterdir()
                    if (sub / "snapshot" / "boot").is_dir()))
            except OSError:
                pass
    for directory in candidates:
        try:
            names = sorted(child.name for child in directory.iterdir()
                           if child.is_file())
        except OSError:
            continue
        kernels = [name for name in names
                   if name.startswith("vmlinuz") or name == "linux"]
        initrds = [name for name in names
                   if name.startswith(("initramfs", "initrd"))]
        if not kernels or not initrds:
            continue
        relative = directory.relative_to(root).as_posix()
        label = directory.name
        if len(label) == 32 and all(c in "0123456789abcdef" for c in label):
            label = "Snapshot " + label[:8]
        elif "snapshot" in relative.lower():
            label = "Snapshot " + directory.parent.parent.name
        found.append({
            "title": label, "protocol": "linux",
            "path": f"boot():/{relative}/{kernels[0]}",
            "module_path": [f"boot():/{relative}/{name}" for name in initrds],
        })
    uki_dir = root / "EFI" / "Linux"
    try:
        images = sorted(child.name for child in uki_dir.iterdir()
                        if child.is_file() and child.suffix.lower() == ".efi")
    except OSError:
        images = []
    for name in images:
        title = Path(name).stem.replace("-", " ").replace("_", " ").title()
        found.append({"title": title, "protocol": "efi",
                      "path": f"boot():/EFI/Linux/{name}", "module_path": []})
    return found


def secure_boot_enabled(efivars="/sys/firmware/efi/efivars"):
    """True when the firmware reports Secure Boot active on this machine."""
    try:
        for child in Path(efivars).glob("SecureBoot-*"):
            data = child.read_bytes()
            return bool(data) and data[-1] == 1
    except OSError:
        pass
    return False
