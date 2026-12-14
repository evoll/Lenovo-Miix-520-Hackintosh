import struct
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "scripts"))
from acpi_headers import inventory, parse_table


def make_table(signature="SSDT", oem="EVOLL ", table="TEST    ", payload=b"AML"):
    header = bytearray(36)
    header[0:4] = signature.encode("ascii")
    struct.pack_into("<I", header, 4, 36 + len(payload))
    header[8] = 2
    header[10:16] = oem.encode("ascii").ljust(6, b"\\0")[:6]
    header[16:24] = table.encode("ascii").ljust(8, b"\\0")[:8]
    struct.pack_into("<I", header, 24, 1)
    header[28:32] = b"INTL"
    struct.pack_into("<I", header, 32, 0x20260101)
    data = header + payload
    data[9] = (-sum(data)) & 0xFF
    return bytes(data)


class AcpiHeaderTests(unittest.TestCase):
    def test_valid_table_header_and_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SSDT-TEST.aml"
            original = make_table(oem="EVOLL\0", table="TEST\0\0\0\0")
            path.write_bytes(original)
            result = parse_table(path)
            self.assertTrue(result["valid"], result["errors"])
            self.assertEqual(result["signature"], "SSDT")
            self.assertEqual(result["table_id"], "TEST")
            self.assertEqual(result["oem_id"], "EVOLL")
            self.assertEqual(result["checksum_mod256"], 0)

    def test_invalid_checksum_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SSDT-BAD.aml"
            data = bytearray(make_table())
            data[-1] ^= 0x01
            path.write_bytes(data)
            result = parse_table(path)
            self.assertFalse(result["valid"])
            self.assertIn("ACPI checksum is invalid", result["errors"])

    def test_declared_length_mismatch_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SSDT-LENGTH.aml"
            data = bytearray(make_table())
            struct.pack_into("<I", data, 4, len(data) + 1)
            path.write_bytes(data)
            result = parse_table(path)
            self.assertFalse(result["valid"])
            self.assertTrue(any("does not match file length" in e for e in result["errors"]))

    def test_duplicate_table_identity_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "one.aml").write_bytes(make_table())
            (root / "two.aml").write_bytes(make_table())
            result = inventory(root)
            self.assertEqual(result["files_found"], 2)
            self.assertEqual(result["files_valid"], 0)
            self.assertTrue(all(
                any("duplicate ACPI" in e for e in record["errors"])
                for record in result["records"]
            ))


    def test_inventory_accepts_acpidump_dat_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dsdt.dat").write_bytes(make_table(signature="DSDT", table="DSDT"))
            result = inventory(root)
            self.assertEqual(result["files_found"], 1)
            self.assertEqual(result["files_valid"], 1)


    def test_standard_non_aml_acpi_table_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "facp.dat"
            path.write_bytes(make_table(signature="FACP", table="FADT"))
            result = parse_table(path)
            self.assertTrue(result["valid"], result["errors"])
            self.assertEqual(result["signature"], "FACP")

    def test_facs_special_table_has_no_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "facs.dat"
            data = bytearray(64)
            data[:4] = b"FACS"
            struct.pack_into("<I", data, 4, 64)
            path.write_bytes(data)
            result = parse_table(path)
            self.assertTrue(result["valid"], result["errors"])
            self.assertIsNone(result["checksum_mod256"])
            self.assertEqual(result["checksum"], "not defined for FACS")

    def test_short_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "short.aml"
            path.write_bytes(b"SSDT" + b"\\0" * 12)
            result = parse_table(path)
            self.assertFalse(result["valid"])
            self.assertIn("shorter than standard ACPI header (36 bytes)", result["errors"])


if __name__ == "__main__":
    unittest.main()
