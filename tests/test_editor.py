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


@unittest.skipUnless(limine_editor, "PyQt5 no está instalado")
class WindowBehaviourTests(unittest.TestCase):
    """Window-level behaviour, exercised offscreen."""

    @classmethod
    def setUpClass(cls):
        import os
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PyQt5 import QtWidgets
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def make_window(self, tmp):
        from PyQt5 import QtCore
        window = limine_editor.Window()
        window.settings = QtCore.QSettings(
            str(Path(tmp) / "settings.ini"), QtCore.QSettings.IniFormat)
        return window

    def test_load_system_prefers_remembered_config(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            boot = Path(tmp) / "boot"
            boot.mkdir()
            conf = boot / "limine.conf"
            conf.write_text("timeout: 5\n\n/Linux\n    protocol: linux\n")
            window = self.make_window(tmp)
            window.load(str(conf))
            self.assertEqual(window.settings.value("last_config", "", type=str),
                             str(conf.resolve()))
            reopened = self.make_window(tmp)
            reopened.settings = window.settings
            reopened.load_system()
            self.assertEqual(reopened.path, conf.resolve())
            self.assertFalse(reopened.dirty())

    def test_restore_backup_loads_draft_against_disk_baseline(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            boot = Path(tmp) / "boot"
            boot.mkdir()
            conf = boot / "limine.conf"
            conf.write_text("timeout: 5\n\n/Linux\n    protocol: linux\n")
            backup = boot / "limine.conf.20261213T080000000000Z.bak"
            backup.write_text("timeout: 3\n\n/Linux\n    protocol: linux\n")
            window = self.make_window(tmp)
            window.load(str(conf))
            window.restore_backup(backup)
            self.assertTrue(window.dirty())
            self.assertIn("timeout: 3", str(window.config))
            self.assertEqual(window.baseline, conf.read_text())
            self.assertEqual(window.original, conf.read_text())

    def test_detected_kernel_fills_guided_form(self):
        import tempfile
        from limine_config import parse_entry
        with tempfile.TemporaryDirectory() as tmp:
            window = self.make_window(tmp)
            parsed = parse_entry(["/Nueva entrada\n", "    protocol: linux\n"])
            detected = [{"title": "Linux LTS",
                         "path": "boot():/vmlinuz-linux-lts",
                         "module_path": ["boot():/initramfs-linux-lts.img"]}]
            dialog = limine_editor.EntryDialog(window, parsed, True, detected)
            dialog.detected_box.setCurrentIndex(1)
            self.assertEqual(dialog.title.text(), "Linux LTS")
            self.assertEqual(dialog.path.text(), "boot():/vmlinuz-linux-lts")
            self.assertEqual(dialog.modules.toPlainText(),
                             "boot():/initramfs-linux-lts.img")
            source = dialog.source(1, "\n")
            self.assertIn("/Linux LTS\n", source)
            self.assertIn("    protocol: linux\n", source)

    def test_english_interface(self):
        import tempfile
        import i18n
        try:
            i18n.set_language("en")
            with tempfile.TemporaryDirectory() as tmp:
                window = self.make_window(tmp)
                tabs = [window.tabs.tabText(i) for i in range(window.tabs.count())]
                self.assertEqual(tabs, ["Appearance", "Behaviour",
                                        "Entries", "Configuration"])
        finally:
            i18n.set_language("es")


@unittest.skipUnless(limine_editor, "PyQt5 no está instalado")
class TreeActionTests(WindowBehaviourTests):
    def open_sample(self, tmp):
        boot = Path(tmp) / "boot"
        boot.mkdir()
        conf = boot / "limine.conf"
        conf.write_text(
            "timeout: 5\n\n/AyusOS\n//Linux\n        protocol: linux\n"
            "        path: boot():/vmlinuz-linux\n")
        window = self.make_window(tmp)
        window.load(str(conf))
        window.tabs.setCurrentIndex(2)
        return window

    def test_duplicate_and_mark_default(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            window = self.open_sample(tmp)
            window.tree.setCurrentItem(window.tree.topLevelItem(0).child(0))
            window.duplicate_entry()
            titles = [e.title for e in window.config.entries()]
            self.assertEqual(titles, ["AyusOS", "Linux", "Linux (copia)"])
            window.tree.setCurrentItem(window.tree.topLevelItem(0).child(1))
            window.mark_default()
            self.assertEqual(window.config.values(("default_entry",)),
                             ["AyusOS/Linux (copia)"])
            self.assertEqual(window.config.default_entry_index(), 2)


@unittest.skipUnless(limine_editor, "PyQt5 no está instalado")
class HistoryAndThemeTests(WindowBehaviourTests):
    def test_undo_redo_round_trip(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            window = self.make_window(tmp)
            before = str(window.config)
            window.config.set_values(("timeout",), ["9"])
            window.update_status()
            window.undo()  # commits the pending snapshot first
            self.assertEqual(str(window.config), before)
            window.redo()
            self.assertEqual(window.config.values(("timeout",)), ["9"])

    def test_apply_theme_sets_colours(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            window = self.make_window(tmp)
            window.theme_box.setCurrentIndex(0)  # AyusOS
            window.apply_theme()
            self.assertEqual(window.config.values(("term_foreground_bright",)),
                             ["68DFCC"])
            self.assertEqual(window.config.values(("term_margin",)), ["24"])

    def test_drop_moves_branch(self):
        import tempfile
        from PyQt5 import QtWidgets as W
        with tempfile.TemporaryDirectory() as tmp:
            boot = Path(tmp) / "boot"; boot.mkdir()
            conf = boot / "limine.conf"
            conf.write_text("/AyusOS\n//Linux\n        protocol: linux\n"
                            "/Windows\n    protocol: efi\n")
            window = self.make_window(tmp)
            window.load(str(conf))
            entries = window.config.entries()
            window.handle_drop(entries[-1], entries[0],
                               W.QAbstractItemView.OnItem)
            self.assertEqual([(e.title, e.depth)
                              for e in window.config.entries()],
                             [("AyusOS", 1), ("Linux", 2), ("Windows", 2)])


@unittest.skipUnless(limine_editor, "PyQt5 no está instalado")
class FilterAndThemeFileTests(WindowBehaviourTests):
    def test_filter_hides_non_matching(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            boot = Path(tmp) / "boot"; boot.mkdir()
            conf = boot / "limine.conf"
            conf.write_text("/AyusOS\n//Linux\n        protocol: linux\n"
                            "/Windows\n    protocol: efi\n")
            window = self.make_window(tmp)
            window.load(str(conf))
            window.tabs.setCurrentIndex(2)
            window.filter_entries("windows")
            self.assertTrue(window.tree.topLevelItem(0).isHidden())
            self.assertFalse(window.tree.topLevelItem(1).isHidden())
            window.filter_entries("")
            self.assertFalse(window.tree.topLevelItem(0).isHidden())

    def test_theme_export_import_round_trip(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            window = self.make_window(tmp)
            window.theme_box.setCurrentIndex(0)
            window.apply_theme()
            theme = {}
            for keys, _, _ in limine_editor.APPEARANCE_FIELDS:
                values = window.config.values(keys)
                if values:
                    theme[keys[0]] = values[0]
            path = Path(tmp) / "tema.json"
            path.write_text(json.dumps(theme))
            other = self.make_window(tmp)
            loaded = json.loads(path.read_text())
            for key, value in loaded.items():
                other.config.set_values((key,), [value])
            self.assertEqual(other.config.values(("term_foreground_bright",)),
                             ["68DFCC"])
