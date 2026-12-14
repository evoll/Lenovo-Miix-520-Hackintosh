import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_efi import active, version
from build_core import dependency_order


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


    def test_dependency_order_moves_plugins_before_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            oc = Path(tmp)
            entries = []
            specs = [
                ("VoodooI2C.kext", "com.alexandred.VoodooI2C",
                 ["com.alexandred.VoodooI2CServices", "org.coolstar.VoodooGPIO"]),
                ("VoodooGPIO.kext", "org.coolstar.VoodooGPIO", []),
                ("VoodooI2CServices.kext", "com.alexandred.VoodooI2CServices", []),
            ]
            for name, ident, deps in specs:
                bundle = oc / "Kexts" / name / "Contents"
                bundle.mkdir(parents=True)
                info = {
                    "CFBundleIdentifier": ident,
                    "OSBundleLibraries": {dep: "1.0" for dep in deps},
                }
                (bundle / "Info.plist").write_bytes(plistlib.dumps(info))
                entries.append({
                    "Enabled": True,
                    "BundlePath": name,
                    "PlistPath": "Contents/Info.plist",
                })
            ordered = dependency_order(oc, entries)
            self.assertEqual(
                [item["BundlePath"] for item in ordered],
                ["VoodooGPIO.kext", "VoodooI2CServices.kext", "VoodooI2C.kext"],
            )

    def test_dependency_order_rejects_missing_enabled_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            oc = Path(tmp)
            bundle = oc / "Kexts" / "NeedsOther.kext" / "Contents"
            bundle.mkdir(parents=True)
            info = {
                "CFBundleIdentifier": "example.NeedsOther",
                "OSBundleLibraries": {"example.Missing": "1.0"},
            }
            (bundle / "Info.plist").write_bytes(plistlib.dumps(info))
            entries = [{
                "Enabled": True,
                "BundlePath": "NeedsOther.kext",
                "PlistPath": "Contents/Info.plist",
            }]
            with self.assertRaisesRegex(ValueError, "not enabled/present"):
                dependency_order(oc, entries)


if __name__ == "__main__":
    unittest.main()
