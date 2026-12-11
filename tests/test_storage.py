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


if __name__ == "__main__":
    unittest.main()
