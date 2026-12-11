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


if __name__ == "__main__":
    unittest.main()
