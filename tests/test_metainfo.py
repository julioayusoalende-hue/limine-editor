"""Tests for the AppStream metainfo file."""

from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

ASSETS = Path(__file__).resolve().parent.parent / "assets"


class MetainfoTests(unittest.TestCase):
    def test_metainfo_is_valid(self):
        tree = ET.parse(ASSETS / "io.github.julioayusoalende_hue.limine-editor.metainfo.xml")
        root = tree.getroot()
        self.assertEqual(root.tag, "component")
        self.assertEqual(root.get("type"), "desktop-application")
        self.assertEqual(root.findtext("id"), "io.github.julioayusoalende_hue.limine-editor")
        self.assertEqual(root.findtext("name"), "Limine Editor")
        summaries = {el.get("{http://www.w3.org/XML/1998/namespace}lang", "en"): el.text
                     for el in root.findall("summary")}
        self.assertIn("Edit the Limine boot menu", summaries.get("en", ""))
        self.assertIn("es", summaries)
        self.assertTrue(root.find("description/p") is not None)
        launchable = root.find("launchable")
        self.assertEqual(launchable.get("type"), "desktop-id")
        desktop = launchable.text
        self.assertEqual(desktop, "io.github.julioayusoalende_hue.limine-editor.desktop")
        self.assertTrue((ASSETS / desktop).is_file())
        self.assertTrue(root.findtext("url[@type='homepage']").startswith("https://"))


if __name__ == "__main__":
    unittest.main()
