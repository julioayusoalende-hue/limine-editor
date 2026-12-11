"""Tests for the Polkit policy file and the privileged helper entry point."""

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent


class PolicyTests(unittest.TestCase):
    def test_policy_file(self):
        policy = ET.parse(ROOT / "assets" / "es.limine.editor.policy").getroot()
        actions = policy.findall("action")
        self.assertEqual([action.get("id") for action in actions],
                         ["es.limine.editor.manage"])
        action = actions[0]
        annotations = {item.get("key"): item.text for item in action.findall("annotate")}
        self.assertEqual(
            annotations.get("org.freedesktop.policykit.exec.path"),
            "/usr/share/limine-editor/storage.py",
        )
        # argv1 varies (read/write), so it must not be pinned.
        self.assertNotIn("org.freedesktop.policykit.exec.argv1", annotations)
        defaults = {child.tag: child.text for child in action.find("defaults")}
        self.assertEqual(defaults, {"allow_any": "auth_admin",
                                    "allow_inactive": "auth_admin",
                                    "allow_active": "auth_admin"})
        descriptions = {
            item.get("{http://www.w3.org/XML/1998/namespace}lang", "en"): item.text
            for item in action.findall("description")
        }
        self.assertIn("en", descriptions)
        self.assertIn("es", descriptions)

    def test_helper_has_shebang_and_is_installed_executable(self):
        storage = ROOT / "storage.py"
        self.assertTrue(storage.read_text(encoding="utf-8").startswith(
            "#!/usr/bin/python3 -I\n"))
        # The installed mode is what matters, and it comes from
        # install-files.sh: file uploads to GitHub do not preserve the
        # executable bit in the repository, so the repo mode is not asserted.
        installer = (ROOT / "packaging" / "install-files.sh").read_text(encoding="utf-8")
        self.assertIn("install -Dm755 storage.py", installer)


if __name__ == "__main__":
    unittest.main()
