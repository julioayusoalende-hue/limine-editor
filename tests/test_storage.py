"""Tests for storage.py: atomic writes, conflict detection, FAT tolerance."""

import errno
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from storage import digest, read, store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "limine.conf"
        self.path.write_text("timeout: 5\n", encoding="utf-8")

    def tearDown(self):
        self.dir.cleanup()

    def test_round_trip_creates_backup(self):
        original, _ = read(self.path)
        backup = store(self.path, "timeout: 10\n", digest(original))
        self.assertEqual(self.path.read_text(encoding="utf-8"), "timeout: 10\n")
        self.assertTrue(backup and Path(backup).is_file())
        self.assertEqual(Path(backup).read_text(encoding="utf-8"), "timeout: 5\n")

    def test_conflict_is_detected(self):
        with self.assertRaises(ValueError):
            store(self.path, "timeout: 99\n", "0" * 64)

    def test_xattr_errors_are_tolerated(self):
        """Saving must work on filesystems without xattr support (FAT/ESP)."""
        real_listxattr = os.listxattr

        def boom(*args, **kwargs):
            raise OSError(errno.ENOTSUP, "Operation not supported")

        os.listxattr = boom
        try:
            original, _ = read(self.path)
            store(self.path, "timeout: 10\n", digest(original))
        finally:
            os.listxattr = real_listxattr
        self.assertEqual(self.path.read_text(encoding="utf-8"), "timeout: 10\n")

    def test_backups_are_rotated(self):
        """Only the newest MAX_BACKUPS backups are kept."""
        from storage import MAX_BACKUPS

        for stamp in range(MAX_BACKUPS + 2):
            (Path(self.dir.name) / f"limine.conf.2020010{stamp}T000000000000Z.bak"
             ).write_text("old\n", encoding="utf-8")
        original, _ = read(self.path)
        store(self.path, "timeout: 10\n", digest(original))
        backups = sorted(Path(self.dir.name).glob("limine.conf.*.bak"))
        self.assertEqual(len(backups), MAX_BACKUPS)
        # The newest backup, created by this save, is kept.
        self.assertEqual(backups[-1].read_text(encoding="utf-8"), "timeout: 5\n")

    def test_pruning_failure_does_not_break_save(self):
        """A backup that cannot be removed must not break the save."""
        from storage import MAX_BACKUPS

        for stamp in range(MAX_BACKUPS + 1):
            (Path(self.dir.name) / f"limine.conf.2020010{stamp}T000000000000Z.bak"
             ).mkdir()
        original, _ = read(self.path)
        store(self.path, "timeout: 10\n", digest(original))
        self.assertEqual(self.path.read_text(encoding="utf-8"), "timeout: 10\n")


if __name__ == "__main__":
    unittest.main()
