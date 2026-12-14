import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AcpiInventoryTests(unittest.TestCase):
    def make_fake_iasl(self, folder):
        executable = folder / "iasl"
        executable.write_text(
            "#!/usr/bin/env python3\n"
            "import os, pathlib, sys\n"
            "if '-v' in sys.argv:\n"
            " print('iasl fake 1.0'); raise SystemExit(0)\n"
            "prefix = pathlib.Path(sys.argv[3])\n"
            "source = pathlib.Path(sys.argv[4])\n"
            "prefix.with_suffix('.dsl').write_text("
            "'DefinitionBlock (\\\"\\\", \\\"SSDT\\\", 2, \\\"TEST\\\", \\\"UNIT\\\", 1) {}\\n')\n"
            "raise SystemExit(int(os.environ.get('FAKE_IASL_RC', '0')))\n",
            encoding="utf-8",
        )
        executable.chmod(0o755)
        return executable

    def run_inventory(self, root, iasl, output, env=None):
        return subprocess.run(
            [
                sys.executable, str(ROOT / "scripts" / "acpi_inventory.py"),
                str(root), "--iasl", str(iasl), "--output", str(output),
            ],
            capture_output=True, text=True, env=env,
        )

    def test_inventory_records_hash_and_decompilation_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            source = base / "ACPI"
            source.mkdir()
            aml = source / "SSDT-TEST.aml"
            dat = source / "DSDT-TEST.dat"
            payload = b"SSDT-private-aml-fixture"
            aml.write_bytes(payload)
            dat.write_bytes(b"DSDT-private-dsdt-fixture")
            (source / "FACP.dat").write_bytes(b"FACP-private-fadt-fixture")
            (source / "FACS.dat").write_bytes(b"FACS-private-facs-fixture")
            iasl = self.make_fake_iasl(base)
            output = base / "report.json"
            result = self.run_inventory(source, iasl, output)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], 1)
            self.assertEqual(report["files_found"], 2)
            self.assertEqual(report["files_decompiled"], 2)
            self.assertEqual(report["files_decompile_exit_zero"], 2)
            aml_record = next(item for item in report["records"] if item["file"] == "SSDT-TEST.aml")
            self.assertEqual(aml_record["sha256"], hashlib.sha256(payload).hexdigest())
            self.assertEqual(aml.read_bytes(), payload)
            self.assertEqual(dat.read_bytes(), b"DSDT-private-dsdt-fixture")

    def test_nonzero_iasl_exit_is_not_reported_as_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            source = base / "ACPI"
            source.mkdir()
            (source / "SSDT-TEST.dat").write_bytes(b"SSDT-fixture")
            iasl = self.make_fake_iasl(base)
            output = base / "report.json"
            env = os.environ.copy()
            env["FAKE_IASL_RC"] = "1"
            result = self.run_inventory(source, iasl, output, env)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["files_decompiled"], 1)
            self.assertEqual(report["files_decompile_exit_zero"], 0)

    def test_existing_report_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            source = base / "ACPI"
            source.mkdir()
            (source / "SSDT-TEST.dat").write_bytes(b"SSDT-fixture")
            iasl = self.make_fake_iasl(base)
            output = base / "report.json"
            output.write_text("keep", encoding="utf-8")
            result = self.run_inventory(source, iasl, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
