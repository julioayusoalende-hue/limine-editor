"""Tests for limine_config.py: entries, validation and value editing."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from limine_config import Config

SAMPLE = """# Ejemplo
timeout: 5
interface_branding: Limine

/Linux
    protocol: linux
    path: boot():/vmlinuz-linux
    cmdline: root=UUID=XXX rw
//Submenu
    ///Arch
        protocol: linux
        path: boot():/vmlinuz-linux
"""


class ConfigTests(unittest.TestCase):
    def test_entries_include_submenus(self):
        entries = Config(SAMPLE).entries()
        self.assertEqual(
            [(e.title, e.depth) for e in entries],
            [("Linux", 1), ("Submenu", 2), ("Arch", 3)],
        )

    def test_validate_passes_on_sample(self):
        self.assertEqual(Config(SAMPLE).validate(), [])

    def test_validate_flags_missing_protocol(self):
        config = Config("/Sin protocolo\n    path: boot():/vmlinuz-linux\n")
        self.assertTrue(any("protocolo" in e for e in config.validate()))

    def test_set_values_round_trip(self):
        config = Config(SAMPLE)
        config.set_values(("timeout",), ["10"])
        self.assertEqual(config.values(("timeout",)), ["10"])
        self.assertIn("interface_branding: Limine", str(config))

    def test_default_entry_warnings(self):
        config = Config("default_entry: 9\n/Linux\n    protocol: linux\n")
        self.assertTrue(any("default_entry" in w for w in config.warnings()))
        config = Config("default_entry: /Linux\n/Linux\n    protocol: linux\n")
        self.assertEqual(config.warnings(), [])
        config = Config("default_entry: /No existe\n/Linux\n    protocol: linux\n")
        self.assertTrue(any("no existe" in w for w in config.warnings()))
        config = Config("default_entry: /Sub\n/Sub\n    //Hijo\n        protocol: linux\n")
        self.assertTrue(any("directorio" in w for w in config.warnings()))

    def test_boot_path_warnings(self):
        import tempfile

        with tempfile.TemporaryDirectory() as root:
            boot = Path(root)
            (boot / "vmlinuz-linux").write_text("kernel", encoding="utf-8")
            config = Config("/Linux\n    protocol: linux\n"
                            "    path: /vmlinuz-linux\n"
                            "    module_path: boot():/no-existe.img\n")
            warnings = config.warnings(boot)
            self.assertEqual(len(warnings), 1)
            self.assertIn("module_path", warnings[0])
            # Drive specifiers that cannot be resolved locally are skipped.
            config = Config("/Linux\n    protocol: linux\n    path: guid(1234):/vmlinuz\n")
            self.assertEqual(config.warnings(boot), [])

    def test_helper_path(self):
        from limine_config import helper_path
        import tempfile

        with tempfile.TemporaryDirectory() as root:
            # No bundled helper next to the reference: installed location.
            reference = Path(root) / "limine_editor.py"
            reference.write_text("", encoding="utf-8")
            self.assertEqual(helper_path(reference),
                             Path("/usr/share/limine-editor/storage.py"))
            # Bundled helper next to the reference: that copy wins.
            bundled = Path(root) / "storage.py"
            bundled.write_text("", encoding="utf-8")
            self.assertEqual(helper_path(reference), bundled)


    def test_version_matches_pkgbuild(self):
        # The version shown in the window title must match the packaged
        # version, so a release bump cannot forget one of the two.
        from limine_config import __version__
        import re

        pkgbuild = Path(__file__).resolve().parent.parent / "packaging" / "PKGBUILD"
        match = re.search(r"^pkgver=([0-9.]+)$", pkgbuild.read_text(encoding="utf-8"),
                          re.MULTILINE)
        self.assertIsNotNone(match, "PKGBUILD has no pkgver line")
        self.assertEqual(__version__, match.group(1))


if __name__ == "__main__":
    unittest.main()
