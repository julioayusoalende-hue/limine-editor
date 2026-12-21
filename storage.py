#!/usr/bin/python3 -I
"""Atomic writes with a backup and optimistic conflict detection."""

from contextlib import contextmanager, suppress
from datetime import datetime, timezone
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import tempfile
from uuid import UUID

LIMIT = 16 * 1024 * 1024
MAX_BACKUPS = 5
# Timestamped backup of limine.conf, as created by store_locked.
BACKUP_NAME = re.compile(r"limine\.conf\.\d{8}T\d{6}\d{6}Z\.bak", re.IGNORECASE)


def discover_configs(roots=("/", "/boot", "/boot/efi", "/efi")):
    """Find regular Limine configs and report permission barriers."""
    found = {}
    restricted = False
    for root in map(Path, roots):
        candidates = [root / "limine.conf", root / "limine/limine.conf",
                      root / "boot/limine.conf", root / "boot/limine/limine.conf"]
        try:
            candidates.extend(
                vendor / "limine.conf" for vendor in sorted((root / "EFI").iterdir())
            )
        except PermissionError:
            restricted = True
        except OSError:
            pass
        for path in candidates:
            try:
                metadata = path.stat()
            except PermissionError:
                restricted = True
            except OSError:
                continue
            else:
                if stat.S_ISREG(metadata.st_mode):
                    found.setdefault((metadata.st_dev, metadata.st_ino), str(path))
    return list(found.values()), restricted


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), "rb") as stream:
        metadata = os.fstat(stream.fileno())
        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError("Selecciona un archivo de configuración regular.")
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("El archivo supera el límite de 16 MiB.")
    return data, metadata


@contextmanager
def staged(path, data, metadata):
    fd, filename = tempfile.mkstemp(prefix=".limine-editor-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            if metadata:
                if os.geteuid() == 0:
                    os.fchown(stream.fileno(), metadata.st_uid, metadata.st_gid)
                os.fchmod(stream.fileno(), stat.S_IMODE(metadata.st_mode))
                try:
                    names = os.listxattr(path, follow_symlinks=False)
                except OSError:
                    # Filesystems such as FAT (the EFI system partition)
                    # do not support extended attributes.
                    names = []
                for name in names:
                    # SELinux assigns the label for the filesystem location.
                    if name != "security.selinux":
                        try:
                            value = os.getxattr(path, name, follow_symlinks=False)
                            os.setxattr(stream.fileno(), name, value)
                        except OSError:
                            continue
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        yield filename
    finally:
        with suppress(FileNotFoundError):
            os.unlink(filename)


def prune_backups(path):
    """Keep only the newest MAX_BACKUPS timestamped backups (best effort).

    Backup names carry a fixed-width UTC timestamp, so sorting by name is
    chronological. Pruning never breaks a save: on the EFI system partition
    a removal can fail (read-only media, odd permissions) and the save must
    still succeed.
    """
    try:
        backups = sorted(path.parent.glob(f"{path.name}.*.bak"))
        for stale in backups[:-MAX_BACKUPS]:
            stale.unlink()
    except OSError:
        pass


def backups_for(path):
    """Timestamped backups of ``path``, newest first: [(datetime, Path)].

    The timestamps in the names are UTC; sorting by them is chronological.
    """
    pattern = re.compile(
        rf"{re.escape(path.name)}\.(\d{{8}}T\d{{6}}\d{{6}}Z)\.bak")
    found = []
    for candidate in path.parent.glob(f"{path.name}.*.bak"):
        match = pattern.fullmatch(candidate.name)
        if match:
            stamp = datetime.strptime(
                match[1], "%Y%m%dT%H%M%S%fZ").replace(tzinfo=timezone.utc)
            found.append((stamp, candidate))
    return sorted(found, reverse=True)


def store(path, source, expected):
    data = source.encode("utf-8")
    if len(data) > LIMIT:
        raise ValueError("El archivo supera el límite de 16 MiB.")
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        return store_locked(path, data, expected, directory)
    finally:
        os.close(directory)


def store_locked(path, data, expected, directory):
    try:
        original, metadata = read(path)
    except FileNotFoundError:
        original, metadata = None, None
    if (digest(original) if original is not None else None) != expected:
        raise ValueError("El archivo cambió en disco. Vuelve a abrirlo antes de guardar.")
    backup = None
    with staged(path, data, metadata) as pending:
        if original is not None:
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            backup = path.with_name(f"{path.name}.{timestamp}.bak")
            with staged(path, original, metadata) as copy:
                # The unique destination also works on EFI partitions using FAT.
                os.replace(copy, backup)
            current, current_stat = read(path)
            if current != original or current_stat.st_ino != metadata.st_ino:
                raise ValueError("El archivo cambió durante el guardado.")
            os.replace(pending, path)
        else:
            if os.path.lexists(path):
                raise ValueError("Ya existe un archivo en esa ubicación.")
            os.replace(pending, path)
        prune_backups(path)
        try:
            os.fsync(directory)
        except OSError as error:
            if error.errno not in (errno.EINVAL, errno.ENOTSUP):
                raise
    return str(backup) if backup else None


def discover_for_editor():
    paths, _ = discover_configs()
    result = {"paths": paths}
    if len(paths) == 1:
        path = Path(paths[0]).resolve(strict=True)
        if path.name.lower() != "limine.conf":
            raise ValueError("La ruta real debe corresponder a limine.conf.")
        result["document"] = {"path": str(path), "source": read(path)[0].decode("utf-8")}
    return result


EFI_GLOBAL_GUID = "8be4df61-93ca-11d2-aa0d-00e098032b8c"


def parse_efi_boot_option(data):
    """Read an active EFI_LOAD_OPTION from an efivarfs Boot#### file."""
    if len(data) < 12:
        return None
    attributes, path_length = struct.unpack_from("<IH", data, 4)
    if not attributes & 1 or attributes & 0x1f00:
        return None
    for end in range(10, len(data) - 1, 2):
        if data[end:end + 2] == b"\0\0":
            break
    else:
        return None
    title = " ".join(data[10:end].decode("utf-16-le", errors="replace").split())
    if not title or title.startswith(("/", "+")) or "$" in title:
        return None
    path_start = end + 2
    path_end = path_start + path_length
    if path_end > len(data):
        return None

    guid = None
    components = []
    offset = path_start
    while offset + 4 <= path_end:
        kind, subtype, length = struct.unpack_from("<BBH", data, offset)
        if length < 4 or offset + length > path_end:
            return None
        payload = data[offset + 4:offset + length]
        offset += length
        if (kind, subtype) == (4, 1) and len(payload) == 38:
            if guid or components or payload[36:] != b"\x02\x02":
                return None
            guid = UUID(bytes_le=payload[20:36])
        elif (kind, subtype) == (4, 4):
            if len(payload) % 2 or not payload.endswith(b"\0\0"):
                return None
            try:
                components.append(payload[:-2].decode("utf-16-le"))
            except UnicodeDecodeError:
                return None
        elif (kind, subtype) == (0x7f, 0xff):
            if length != 4 or offset != path_end:
                return None
            break
        elif kind == 0x7f:
            return None
    else:
        return None
    path = "/".join(part.strip("\\") for part in components).replace("\\", "/")
    if not guid or not guid.int or not re.fullmatch(r"EFI/(?:[\w .-]+/)+[\w .-]+\.efi", path, re.I):
        return None
    if any(part in (".", "..") for part in path.split("/")):
        return None
    folders = path.casefold().split("/")
    if folders[1] == "boot" or re.search(r"shell|fwupd|memtest|mm(?:x64|aa64|ia32)\.efi",
                                         folders[-1], re.I):
        return None
    return {"title": title, "path": f"guid({guid}):/{path}"}


def discover_efi_systems(root=Path("/sys/firmware/efi/efivars")):
    """Enumerate registered bootloaders without mounting other partitions."""
    try:
        variables = sorted(root.iterdir())
    except FileNotFoundError:
        return []
    current_path = root / f"BootCurrent-{EFI_GLOBAL_GUID}"
    try:
        current = current_path.read_bytes()
    except FileNotFoundError:
        current = b""
    current_number = f"{int.from_bytes(current[4:6], 'little'):04X}" if len(current) == 6 else ""
    # BootCurrent identifies the loader in use, regardless of its filename.
    # Other installations may use Limine too, even at the same path on another ESP.
    current_destination = None
    if current_number:
        try:
            option = parse_efi_boot_option(
                (root / f"Boot{current_number}-{EFI_GLOBAL_GUID}").read_bytes())
        except FileNotFoundError:
            option = None
        if option:
            current_destination = option["path"].casefold()
    results = {}
    for variable in variables:
        match = re.fullmatch(rf"Boot([0-9A-Fa-f]{{4}})-{EFI_GLOBAL_GUID}", variable.name)
        if not match or match[1].upper() == current_number:
            continue
        try:
            option = parse_efi_boot_option(variable.read_bytes())
        except FileNotFoundError:
            continue
        if option and option["path"].casefold() != current_destination:
            results.setdefault(option["path"].casefold(), option)
    return list(results.values())


def privileged_main():
    try:
        if sys.argv[1:] == ["discover-efi-systems"]:
            print(json.dumps({"result": discover_efi_systems()}))
            return 0
        if sys.argv[1:] == ["discover"]:
            print(json.dumps({"result": discover_for_editor()}))
            return 0
        operation, filename = sys.argv[1:]
        path = Path(filename)
        name = path.name.lower()
        # Writing is limine.conf only; reading also allows its timestamped
        # backups, so they can be restored from a protected boot partition.
        if not path.is_absolute() or (
            name != "limine.conf"
            and not (operation == "read" and BACKUP_NAME.fullmatch(name))
        ):
            raise ValueError("El acceso administrativo requiere un archivo limine.conf existente.")
        path = path.resolve(strict=True)
        if path.name.lower() != name:
            raise ValueError("La ruta real debe corresponder a limine.conf.")
        if operation == "read":
            result = read(path)[0].decode("utf-8")
        elif operation == "write":
            request = json.loads(sys.stdin.buffer.read(LIMIT * 6 + 1024))
            if not isinstance(request["digest"], str):
                raise ValueError("Abre el archivo existente antes de guardarlo.")
            result = store(path, request["source"], request["digest"])
        else:
            raise ValueError("Operación desconocida.")
        print(json.dumps({"result": result}))
    except (OSError, ValueError, KeyError) as error:
        print(json.dumps({"error": str(error)}))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(privileged_main())
