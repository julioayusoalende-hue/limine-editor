"""Tests for limine_editor.py helpers that do not need a display."""

from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    import limine_editor
except ImportError:  # PyQt5 not installed: the editor module cannot load.
    limine_editor = None


@unittest.skipUnless(limine_editor, "PyQt5 no está instalado")
class PreferredFilesTest(unittest.TestCase):
    def test_unreadable_candidate_counts_as_not_found(self):
        # The boot partition is often mounted without user read access, and
        # Path.is_file() raises PermissionError there instead of returning
        # False. Startup must survive it and still find readable configs.
        def fake_is_file(path):
            if str(path).startswith("/boot/efi"):
                raise PermissionError(13, "Permission denied", str(path))
            return str(path) == "/boot/limine.conf"

        with mock.patch.object(Path, "is_file", fake_is_file):
            self.assertEqual(limine_editor.preferred_files(),
                             ["/boot/limine.conf"])


if __name__ == "__main__":
    unittest.main()
