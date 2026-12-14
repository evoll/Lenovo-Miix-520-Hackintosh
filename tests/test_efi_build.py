import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_efi import active, version


class KernelVersionTests(unittest.TestCase):
    def test_kernel_bounds_are_inclusive(self):
        item = {"Enabled": True, "MinKernel": "24.0.0", "MaxKernel": "24.99.99"}
        self.assertTrue(active(item, version("24.0.0")))
        self.assertTrue(active(item, version("24.99.99")))
        self.assertFalse(active(item, version("25.0.0")))

    def test_disabled_entry_is_never_active(self):
        self.assertFalse(active({"Enabled": False}, version("24.0.0")))


class BuildCoreTests(unittest.TestCase):
    def test_build_disables_experimental_radios_without_touching_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            src = base / "source"
            dst = base / "candidate"
            (src / "OC" / "Kexts" / "Lilu.kext" / "Contents" / "MacOS").mkdir(parents=True)
            (src / "OC" / "Kexts" / "AirportItlwm.kext" / "Contents" / "MacOS").mkdir(parents=True)
            config = {
                "ACPI": {"Add": []},
                "UEFI": {"Drivers": []},
                "Kernel": {"Add": [
                    {"Enabled": True, "BundlePath": "Lilu.kext", "PlistPath": "Contents/Info.plist", "ExecutablePath": "Contents/MacOS/Lilu"},
                    {"Enabled": True, "BundlePath": "AirportItlwm.kext", "PlistPath": "Contents/Info.plist", "ExecutablePath": "Contents/MacOS/AirportItlwm"}
                ]}
            }
            (src / "OC" / "config.plist").write_bytes(plistlib.dumps(config))
            for name, executable in [("Lilu.kext", "Lilu"), ("AirportItlwm.kext", "AirportItlwm")]:
                bundle = src / "OC" / "Kexts" / name
                info = {"CFBundleIdentifier": "test." + executable, "OSBundleLibraries": {}}
                (bundle / "Contents" / "Info.plist").write_bytes(plistlib.dumps(info))
                (bundle / "Contents" / "MacOS" / executable).write_bytes(b"test")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build_core.py"), str(src), str(dst)],
                capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            original = plistlib.loads((src / "OC" / "config.plist").read_bytes())
            candidate = plistlib.loads((dst / "OC" / "config.plist").read_bytes())
            self.assertTrue(original["Kernel"]["Add"][1]["Enabled"])
            self.assertFalse(candidate["Kernel"]["Add"][1]["Enabled"])
            self.assertTrue(candidate["Kernel"]["Add"][0]["Enabled"])


if __name__ == "__main__":
    unittest.main()
