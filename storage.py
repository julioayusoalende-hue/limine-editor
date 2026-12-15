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
import sys
import tempfile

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


def privileged_main():
    try:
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
