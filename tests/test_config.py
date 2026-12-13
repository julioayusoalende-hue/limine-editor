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

    def test_parse_color(self):
        from limine_config import parse_color

        self.assertEqual(parse_color("68DFCC"), (0x68, 0xDF, 0xCC, 255))
        self.assertEqual(parse_color("#68dfcc"), (0x68, 0xDF, 0xCC, 255))
        # 8-digit form: leading byte is transparency (00 opaque).
        self.assertEqual(parse_color("00FF0000"), (0xFF, 0x00, 0x00, 255))
        self.assertEqual(parse_color("80FF0000"), (0xFF, 0x00, 0x00, 127))
        self.assertEqual(parse_color("FFFFFFFF"), (0xFF, 0xFF, 0xFF, 0))
        for invalid in ("", "ZZZZZZ", "12345", "1234567", "123456789", "RRGGBB"):
            self.assertIsNone(parse_color(invalid), invalid)

    def test_default_entry_index(self):
        config = Config("default_entry: 1\n/Linux\n    protocol: linux\n"
                        "//Submenu\n    ///Arch\n        protocol: linux\n")
        entries = config.entries()
        self.assertEqual(config.default_entry_index(entries), 0)
        config = Config("default_entry: 3\n/Linux\n    protocol: linux\n"
                        "//Submenu\n    ///Arch\n        protocol: linux\n")
        self.assertEqual(config.default_entry_index(), 2)
        config = Config("default_entry: /Linux/Submenu/Arch\n/Linux\n    protocol: linux\n"
                        "//Submenu\n    ///Arch\n        protocol: linux\n")
        self.assertEqual(config.default_entry_index(), 2)
        config = Config("default_entry: 9\n/Linux\n    protocol: linux\n")
        self.assertIsNone(config.default_entry_index())
        config = Config("default_entry: /No existe\n/Linux\n    protocol: linux\n")
        self.assertIsNone(config.default_entry_index())
        self.assertIsNone(Config("/Linux\n    protocol: linux\n").default_entry_index())

    def test_boot_path_for_wallpaper(self):
        from limine_config import Config as Cfg

        root = Path("/tmp/boot")
        self.assertEqual(Cfg._boot_path("boot():/limine-wallpaper.bmp", root),
                         root / "limine-wallpaper.bmp")
        self.assertEqual(Cfg._boot_path("/fondo.png", root), root / "fondo.png")
        self.assertIsNone(Cfg._boot_path("guid(1234):/fondo.png", root))
        self.assertIsNone(Cfg._boot_path("boot():", root))

    def test_apply_swatch(self):
        from limine_config import apply_swatch

        self.assertEqual(apply_swatch("68DFCC", "FF0000"), "FF0000")
        self.assertEqual(apply_swatch("", "FF0000"), "FF0000")
        # An 8-digit value (terminal background) keeps its transparency byte.
        self.assertEqual(apply_swatch("80FF0000", "00FF00"), "8000FF00")
        self.assertEqual(apply_swatch("00FF0000", "68DFCC"), "0068DFCC")
        # An invalid swatch leaves the value untouched.
        self.assertEqual(apply_swatch("68DFCC", "ZZZZZZ"), "68DFCC")
        self.assertEqual(apply_swatch("68DFCC", "12345"), "68DFCC")


if __name__ == "__main__":
    unittest.main()


class GuidedEntryTests(unittest.TestCase):
    def test_parse_and_render_preserve_other_lines(self):
        from limine_config import parse_entry, render_entry
        block = [
            "/AyusOS Rolling\n",
            "    protocol: linux\n",
            "    path: boot():/vmlinuz-linux\n",
            "    module_path: boot():/initramfs-linux.img\n",
            "    # comentario\n",
            "    cmdline: root=UUID=X rw\n",
            "    kaslr: yes\n",
            "\n",
        ]
        parsed = parse_entry(block)
        self.assertEqual(parsed["title"], "AyusOS Rolling")
        self.assertEqual(parsed["fields"]["cmdline"], ["root=UUID=X rw"])
        self.assertEqual(parsed["other"], ["    # comentario", "    kaslr: yes"])
        parsed["fields"]["cmdline"] = ["root=UUID=X rw quiet"]
        rendered = render_entry(1, parsed["title"], parsed["fields"],
                                parsed["other"], indent=parsed["indent"],
                                header_indent=parsed["header_indent"],
                                plus=parsed["plus"])
        self.assertIn("    cmdline: root=UUID=X rw quiet\n", rendered)
        self.assertIn("    kaslr: yes\n", rendered)
        self.assertTrue(rendered.startswith("/AyusOS Rolling\n"))

    def test_submenu_marker_and_indent_survive(self):
        from limine_config import parse_entry, render_entry
        parsed = parse_entry(["    //+Hijo\n", "        protocol: efi\n"])
        rendered = render_entry(2, parsed["title"], parsed["fields"],
                                parsed["other"], indent=parsed["indent"],
                                header_indent=parsed["header_indent"],
                                plus=parsed["plus"])
        self.assertEqual(rendered, "    //+Hijo\n        protocol: efi\n")

    def test_empty_fields_are_omitted(self):
        from limine_config import render_entry
        rendered = render_entry(1, "Solo título",
                                {"protocol": [""], "path": [],
                                 "module_path": [""], "cmdline": []}, [])
        self.assertEqual(rendered, "/Solo título\n")


class DetectKernelsTests(unittest.TestCase):
    def test_pairs_kernels_with_initramfs_and_microcode(self):
        import tempfile
        from limine_config import detect_kernels
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("vmlinuz-linux", "vmlinuz-linux-lts",
                         "initramfs-linux.img", "initramfs-linux-lts.img",
                         "intel-ucode.img", "limine.conf"):
                (root / name).touch()
            found = detect_kernels(root)
        self.assertEqual([k["title"] for k in found], ["Linux", "Linux LTS"])
        self.assertEqual(found[0]["path"], "boot():/vmlinuz-linux")
        self.assertEqual(found[0]["module_path"],
                         ["boot():/intel-ucode.img",
                          "boot():/initramfs-linux.img"])
        self.assertEqual(found[1]["module_path"][1],
                         "boot():/initramfs-linux-lts.img")

    def test_missing_root_is_empty(self):
        from limine_config import detect_kernels
        self.assertEqual(detect_kernels("/no/existe"), [])


class TranslationTests(unittest.TestCase):
    def test_validation_messages_translate(self):
        import i18n
        try:
            i18n.set_language("en")
            errors = Config("timeout: 5\n").validate()
            self.assertEqual(errors,
                             ["Add at least one boot entry (/Name)."])
            i18n.set_language("es")
            errors = Config("timeout: 5\n").validate()
            self.assertEqual(
                errors, ["Añade al menos una entrada de arranque (/Nombre)."])
        finally:
            i18n.set_language("es")


class EntryPathTests(unittest.TestCase):
    def test_path_with_duplicates_round_trips(self):
        src = ("/AyusOS\n//Linux\n        protocol: linux\n"
               "//Linux\n        protocol: linux\n")
        config = Config(src)
        entries = config.entries()
        self.assertEqual(config.entry_path(entries[1]), "AyusOS/Linux")
        self.assertEqual(config.entry_path(entries[2]), "AyusOS/Linux#1")
        marked = Config("default_entry: AyusOS/Linux#1\n" + src)
        self.assertEqual(marked.default_entry_index(), 2)


class NewWarningsTests(unittest.TestCase):
    def test_duplicate_sibling_titles_warn(self):
        src = ("/AyusOS\n//Linux\n        protocol: linux\n"
               "//Linux\n        protocol: linux\n/Otro\n    protocol: efi\n")
        warnings = Config(src).warnings()
        self.assertEqual(len(warnings), 1)
        self.assertIn("Linux", warnings[0])

    def test_root_uuid_must_exist(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "12345678-1234-1234-1234-123456789abc").touch()
            src = ("/Linux\n    protocol: linux\n"
                   "    cmdline: root=UUID=AAAA-BBBB rw\n"
                   "/Otro\n    protocol: linux\n"
                   "    cmdline: root=UUID=12345678-1234-1234-1234-123456789abc rw\n")
            warnings = Config(src).warnings(boot_root="/tmp", uuid_dir=tmp)
        self.assertEqual(len(warnings), 1)
        self.assertIn("AAAA-BBBB", warnings[0])

    def test_uki_images_are_detected(self):
        import tempfile
        from limine_config import detect_kernels
        with tempfile.TemporaryDirectory() as tmp:
            uki = Path(tmp) / "EFI" / "Linux"
            uki.mkdir(parents=True)
            (uki / "ayusos-rolling.efi").touch()
            (Path(tmp) / "vmlinuz-linux").touch()
            found = detect_kernels(tmp)
        protocols = {item["title"]: item["protocol"] for item in found}
        self.assertEqual(protocols["Linux"], "linux")
        self.assertEqual(protocols["Ayusos Rolling"], "efi")
        uki_entry = next(item for item in found if item["protocol"] == "efi")
        self.assertEqual(uki_entry["path"], "boot():/EFI/Linux/ayusos-rolling.efi")
        self.assertEqual(uki_entry["module_path"], [])


class MoveBranchTests(unittest.TestCase):
    SRC = ("/AyusOS\n//Linux\n        protocol: linux\n"
           "//LTS\n        protocol: linux\n/Windows\n    protocol: efi\n")

    def test_move_into_submenu_adjusts_depth(self):
        config = Config(self.SRC)
        entries = config.entries()
        config.move_branch(entries[-1], config.branch_end(entries[0]), 2)
        self.assertEqual([(e.title, e.depth) for e in config.entries()],
                         [("AyusOS", 1), ("Linux", 2), ("LTS", 2),
                          ("Windows", 2)])
        self.assertIn("//Windows\n        protocol: efi", str(config))

    def test_move_out_to_top_level(self):
        config = Config(self.SRC)
        entries = config.entries()
        config.move_branch(entries[1], len(config.lines), 1)
        self.assertEqual([(e.title, e.depth) for e in config.entries()],
                         [("AyusOS", 1), ("LTS", 2), ("Windows", 1),
                          ("Linux", 1)])
        self.assertIn("/Linux\n    protocol: linux", str(config))


class SecureBootTests(unittest.TestCase):
    def test_reads_efivar(self):
        import tempfile
        from limine_config import secure_boot_enabled
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c").write_bytes(
                b"\x07\x00\x00\x00\x01")
            self.assertTrue(secure_boot_enabled(tmp))
            Path(tmp, "SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c").write_bytes(
                b"\x07\x00\x00\x00\x00")
            self.assertFalse(secure_boot_enabled(tmp))
        self.assertFalse(secure_boot_enabled("/nonexistent"))


class CmdlineIdentifierTests(unittest.TestCase):
    def test_partuuid_and_resume_warn(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            uuid_dir = Path(tmp) / "by-uuid"; uuid_dir.mkdir()
            part_dir = Path(tmp) / "by-partuuid"; part_dir.mkdir()
            (part_dir / "1111-2222").touch()
            src = ("/Linux\n    protocol: linux\n"
                   "    cmdline: root=PARTUUID=1111-2222 resume=UUID=AAAA-BBBB rw\n"
                   "/Otro\n    protocol: linux\n"
                   "    cmdline: root=PARTUUID=9999-8888 rw\n")
            warnings = Config(src).warnings(
                boot_root="/tmp", uuid_dir=str(uuid_dir),
                partuuid_dir=str(part_dir))
        self.assertEqual(len(warnings), 2)
        self.assertTrue(any("resume=UUID=AAAA-BBBB" in w for w in warnings))
        self.assertTrue(any("root=PARTUUID=9999-8888" in w for w in warnings))

    def test_snapshot_directories_are_detected(self):
        import tempfile
        from limine_config import detect_kernels
        with tempfile.TemporaryDirectory() as tmp:
            snap = Path(tmp) / "snapshots" / "42" / "snapshot" / "boot"
            snap.mkdir(parents=True)
            (snap / "vmlinuz-linux").touch()
            (snap / "initramfs-linux.img").touch()
            found = detect_kernels(tmp)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["title"], "Snapshot 42")
        self.assertEqual(found[0]["path"],
                         "boot():/snapshots/42/snapshot/boot/vmlinuz-linux")
