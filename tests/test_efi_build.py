import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_efi import active, version, audit
from build_core import dependency_order, normalize_hex_device_properties, disable_duplicate_olarila_tables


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



    def test_olarila_dedup_disables_only_hash_verified_duplicate_tables(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)
            acpi = source / "OC" / "ACPI"
            acpi.mkdir(parents=True)
            payloads = {
                "SSDT-OLARILA-MOBILE.aml": b"verified-olarila",
                "SSDT-ALS0.aml": b"verified-als0",
                "SSDT-USBX.aml": b"verified-usbx",
            }
            expected = {}
            for name, payload in payloads.items():
                (acpi / name).write_bytes(payload)
                expected[name] = hashlib.sha256(payload).hexdigest()
            config = {"ACPI": {"Add": [
                {"Path": name, "Enabled": True} for name in payloads
            ]}}
            changes = disable_duplicate_olarila_tables(source, config, expected)
            states = {e["Path"]: e["Enabled"] for e in config["ACPI"]["Add"]}
            self.assertTrue(states["SSDT-OLARILA-MOBILE.aml"])
            self.assertFalse(states["SSDT-ALS0.aml"])
            self.assertFalse(states["SSDT-USBX.aml"])
            self.assertEqual(len(changes), 2)

    def test_olarila_dedup_fails_closed_on_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)
            acpi = source / "OC" / "ACPI"
            acpi.mkdir(parents=True)
            names = ("SSDT-OLARILA-MOBILE.aml", "SSDT-ALS0.aml", "SSDT-USBX.aml")
            for name in names:
                (acpi / name).write_bytes(b"not-the-reviewed-table")
            config = {"ACPI": {"Add": [
                {"Path": name, "Enabled": True} for name in names
            ]}}
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                disable_duplicate_olarila_tables(
                    source, config, {name: "0" * 64 for name in names}
                )
            self.assertTrue(all(e["Enabled"] for e in config["ACPI"]["Add"]))

    def test_dependency_order_moves_nested_plugins_before_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            oc = Path(tmp)
            entries = []
            specs = [
                ("VoodooI2C.kext", "com.alexandred.VoodooI2C",
                 ["com.alexandred.VoodooI2CServices", "org.coolstar.VoodooGPIO"]),
                ("VoodooI2C.kext/Contents/PlugIns/VoodooGPIO.kext",
                 "org.coolstar.VoodooGPIO", []),
                ("VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext",
                 "com.alexandred.VoodooI2CServices", []),
            ]
            for name, ident, deps in specs:
                bundle = oc / "Kexts" / name
                contents = bundle / "Contents"
                contents.mkdir(parents=True)
                info = {
                    "CFBundleIdentifier": ident,
                    "OSBundleLibraries": {dep: "1.0" for dep in deps},
                }
                (contents / "Info.plist").write_bytes(plistlib.dumps(info))
                entries.append({
                    "Enabled": True,
                    "BundlePath": name,
                    "PlistPath": "Contents/Info.plist",
                })
            ordered = dependency_order(oc, entries)
            self.assertEqual(
                [item["BundlePath"] for item in ordered],
                [
                    "VoodooI2C.kext/Contents/PlugIns/VoodooGPIO.kext",
                    "VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext",
                    "VoodooI2C.kext",
                ],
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


    def test_dependency_order_rejects_cycles(self):
        with tempfile.TemporaryDirectory() as tmp:
            oc = Path(tmp)
            entries = []
            for name, ident, dep in [
                ("A.kext", "example.A", "example.B"),
                ("B.kext", "example.B", "example.A"),
            ]:
                contents = oc / "Kexts" / name / "Contents"
                contents.mkdir(parents=True)
                (contents / "Info.plist").write_bytes(plistlib.dumps({
                    "CFBundleIdentifier": ident,
                    "OSBundleLibraries": {dep: "1.0"},
                }))
                entries.append({
                    "Enabled": True,
                    "BundlePath": name,
                    "PlistPath": "Contents/Info.plist",
                })
            with self.assertRaisesRegex(ValueError, "dependency cycle"):
                dependency_order(oc, entries)

    def test_hex_framebuffer_string_is_normalized_to_plist_data(self):
        config = {
            "DeviceProperties": {
                "Add": {
                    "PciRoot(0x0)/Pci(0x2,0x0)": {
                        "framebuffer-con2-alldata": "<02040a00 00080000 87010000>"
                    }
                }
            }
        }
        changes = normalize_hex_device_properties(config)
        self.assertEqual(
            config["DeviceProperties"]["Add"]["PciRoot(0x0)/Pci(0x2,0x0)"]
            ["framebuffer-con2-alldata"],
            bytes.fromhex("02040a000008000087010000"),
        )
        self.assertEqual(len(changes), 1)

    def test_malformed_framebuffer_string_is_rejected(self):
        config = {
            "DeviceProperties": {
                "Add": {
                    "GPU": {"framebuffer-con2-alldata": "<not-hex>"}
                }
            }
        }
        with self.assertRaisesRegex(ValueError, "cannot safely convert"):
            normalize_hex_device_properties(config)


    def test_audit_flags_framebuffer_data_stored_as_string(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            oc = root / "OC"
            oc.mkdir()
            config = {
                "ACPI": {"Add": []},
                "UEFI": {"Drivers": []},
                "Kernel": {"Add": []},
                "DeviceProperties": {
                    "Add": {"GPU": {"framebuffer-con2-alldata": "<01020304>"}}
                },
            }
            (oc / "config.plist").write_bytes(plistlib.dumps(config))
            errors = audit(root, version("24.0.0"))
            self.assertTrue(any("framebuffer-con2-alldata" in e and "expected plist Data" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
