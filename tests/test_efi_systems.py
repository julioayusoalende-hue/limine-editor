"""Regression coverage for UEFI boot entries, using efivarfs fixtures."""
from pathlib import Path
import struct
import tempfile
import unittest
from uuid import UUID

from storage import EFI_GLOBAL_GUID, discover_efi_systems, parse_efi_boot_option

PARTITION = UUID("4b17047b-91b5-4587-8fd5-227dd4ac704e")


def boot_option(title, path, active=True):
    partition = struct.pack("<IQQ16sBB", 1, 2048, 65536, PARTITION.bytes_le, 2, 2)
    filename = (path + "\0").encode("utf-16-le")
    nodes = (struct.pack("<BBH", 4, 1, 42) + partition
             + struct.pack("<BBH", 4, 4, len(filename) + 4) + filename
             + struct.pack("<BBH", 127, 255, 4))
    return (struct.pack("<IIH", 7, int(active), len(nodes))
            + (title + "\0").encode("utf-16-le") + nodes)


class DetectedSystemsTest(unittest.TestCase):
    def test_registered_gpt_loader_uses_partition_guid(self):
        data = boot_option("Windows Boot Manager", r"\EFI\Microsoft\Boot\bootmgfw.efi")
        self.assertEqual(parse_efi_boot_option(data), {
            "title": "Windows Boot Manager",
            "path": f"guid({PARTITION}):/EFI/Microsoft/Boot/bootmgfw.efi",
        })
        self.assertIsNone(parse_efi_boot_option(data[:-1]))

    def test_detection_excludes_current_loader_duplicates_and_generic_fallback(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / f"BootCurrent-{EFI_GLOBAL_GUID}").write_bytes(struct.pack("<IH", 7, 1))
            records = [
                ("Current", r"\EFI\AyusOS\custom.efi", True),
                ("Ubuntu", r"\EFI\ubuntu\shimx64.efi", True),
                ("Ubuntu duplicate", r"\EFI\UBUNTU\SHIMX64.EFI", True),
                ("Disabled", r"\EFI\Disabled\grubx64.efi", False),
                ("Generic", r"\EFI\BOOT\BOOTX64.EFI", True),
                ("Limine", r"\EFI\AyusOS\limine_x64.efi", True),
            ]
            for index, record in enumerate(records, 1):
                (root / f"Boot{index:04X}-{EFI_GLOBAL_GUID}").write_bytes(boot_option(*record))
            self.assertEqual([item["title"] for item in discover_efi_systems(root)], ["Ubuntu"])
