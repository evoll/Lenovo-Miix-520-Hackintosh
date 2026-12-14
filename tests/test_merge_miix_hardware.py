import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from merge_miix_hardware import (
    AUDIO_PATH,
    CPU_NVRAM_GUID,
    IGPU_PATH,
    NVRAM_GUID,
    merge_boot_args,
    merge_configs,
)


def core_fixture():
    return {
        "PlatformInfo": {
            "Generic": {
                "SystemProductName": "MacBookPro15,2",
                "SystemSerialNumber": "",
                "MLB": "",
                "ROM": b"",
                "SystemUUID": "",
                "SpoofVendor": False,
            }
        },
        "DeviceProperties": {
            "Add": {
                IGPU_PATH: {
                    "AAPL,ig-platform-id": bytes.fromhex("00001659"),
                    "device-id": bytes.fromhex("16590000"),
                    "framebuffer-fbmem": bytes.fromhex("00009000"),
                },
                AUDIO_PATH: {"layout-id": bytes.fromhex("03000000")},
            }
        },
        "NVRAM": {
            "Add": {
                NVRAM_GUID: {"boot-args": "debug=0x100 keepsyms=1 alcverbs=1 darkwake=0"},
                CPU_NVRAM_GUID: {"revcpu": 1, "revcpuname": "Intel(R) Core(TM) i5-8250U CPU @ 1.60GHz"},
            }
        },
        "ACPI": {"Add": [{"Path": "SSDT-EC-USBX-LAPTOP.aml", "Enabled": True}]},
        "Kernel": {
            "Add": [
                {"BundlePath": "Lilu.kext", "Enabled": True},
                {"BundlePath": "AirportItlwm-Sequoia.kext", "Enabled": True},
                {"BundlePath": "IntelBluetoothFirmware.kext", "Enabled": True},
                {"BundlePath": "BlueToolFixup.kext", "Enabled": True},
                {"BundlePath": "AppleALC.kext", "Enabled": True},
            ]
        },
    }


def hardware_fixture():
    return {
        "PlatformInfo": {
            "Generic": {
                "SystemProductName": "MacBookPro15,2",
                "SystemSerialNumber": "PRIVATE-SERIAL",
                "MLB": "PRIVATE-MLB",
                "ROM": bytes.fromhex("010203040506"),
                "SystemUUID": "PRIVATE-UUID",
                "SpoofVendor": True,
            }
        },
        "DeviceProperties": {
            "Add": {
                IGPU_PATH: {
                    "AAPL,ig-platform-id": bytes.fromhex("0000C087"),
                    "device-id": bytes.fromhex("16590000"),
                    "framebuffer-fbmem": bytes.fromhex("00009000"),
                    "framebuffer-stolenmem": bytes.fromhex("00003001"),
                    "framebuffer-con1-alldata": bytes.fromhex("010509000008000087010000"),
                    "framebuffer-con2-alldata": "<02040a00 00080000 87010000>",
                },
                AUDIO_PATH: {"layout-id": bytes.fromhex("03000000")},
            }
        },
        "NVRAM": {
            "Add": {
                NVRAM_GUID: {
                    "boot-args": "debug=0x100 keepsyms=1 alcid=3 -vi2c-force-polling igfxonln=1 igfxagdc=0 -wegnoegpu"
                }
            }
        },
        "ACPI": {"Add": [{"Path": "SSDT-OLARILA-MOBILE.aml", "Enabled": True}]},
        "Kernel": {"Add": [{"BundlePath": "OwnerOnly.kext", "Enabled": True}]},
    }


class MergeMiixHardwareTests(unittest.TestCase):
    def test_selective_merge_keeps_modern_core_and_applies_hardware_overrides(self):
        core = core_fixture()
        source = hardware_fixture()
        merged, report = merge_configs(core, source)
        gpu = merged["DeviceProperties"]["Add"][IGPU_PATH]
        self.assertEqual(gpu["AAPL,ig-platform-id"], bytes.fromhex("0000C087"))
        self.assertEqual(gpu["device-id"], bytes.fromhex("16590000"))
        self.assertEqual(gpu["framebuffer-con2-alldata"], bytes.fromhex("02040a000008000087010000"))
        self.assertEqual(merged["DeviceProperties"]["Add"][AUDIO_PATH]["layout-id"], bytes.fromhex("03000000"))
        args = merged["NVRAM"]["Add"][NVRAM_GUID]["boot-args"]
        self.assertIn("alcverbs=1", args)
        self.assertIn("alcid=3", args)
        self.assertIn("-vi2c-force-polling", args)
        self.assertIn("igfxonln=1", args)
        self.assertIn("-wegnoegpu", args)
        self.assertEqual(args.split().count("debug=0x100"), 1)
        self.assertEqual(
            merged["NVRAM"]["Add"][CPU_NVRAM_GUID]["revcpuname"],
            "Intel(R) Core(TM) i7-8550U CPU @ 1.80GHz",
        )
        self.assertEqual(merged["ACPI"], core["ACPI"])
        self.assertEqual(merged["Kernel"]["Add"][0]["BundlePath"], "Lilu.kext")
        self.assertTrue(merged["Kernel"]["Add"][0]["Enabled"])
        self.assertFalse(merged["Kernel"]["Add"][1]["Enabled"])
        self.assertFalse(merged["Kernel"]["Add"][2]["Enabled"])
        self.assertFalse(merged["Kernel"]["Add"][3]["Enabled"])
        self.assertTrue(merged["Kernel"]["Add"][4]["Enabled"])
        self.assertNotIn("OwnerOnly.kext", [e["BundlePath"] for e in merged["Kernel"]["Add"]])
        self.assertEqual(merged["PlatformInfo"]["Generic"]["SystemSerialNumber"], "")
        self.assertFalse(report["smbios_copied"])
        self.assertFalse(report["owner_acpi_copied"])
        self.assertFalse(report["owner_kernel_add_copied"])

    def test_smbios_is_copied_only_when_explicitly_requested(self):
        merged, report = merge_configs(core_fixture(), hardware_fixture(), copy_smbios=True)
        generic = merged["PlatformInfo"]["Generic"]
        self.assertEqual(generic["SystemSerialNumber"], "PRIVATE-SERIAL")
        self.assertEqual(generic["MLB"], "PRIVATE-MLB")
        self.assertEqual(generic["ROM"], bytes.fromhex("010203040506"))
        self.assertEqual(generic["SystemUUID"], "PRIVATE-UUID")
        self.assertEqual(report["smbios_copied"], [
            "SystemSerialNumber", "MLB", "ROM", "SystemUUID", "SpoofVendor"
        ])

    def test_boot_arg_source_value_overrides_core_value_by_key(self):
        merged = merge_boot_args("debug=0x100 darkwake=0 -v", "debug=0x200 alcid=3 -v")
        self.assertEqual(merged.split().count("debug=0x200"), 1)
        self.assertNotIn("debug=0x100", merged)
        self.assertIn("darkwake=0", merged)
        self.assertIn("alcid=3", merged)
        self.assertEqual(merged.split().count("-v"), 1)

    def test_mismatched_smbios_model_is_rejected(self):
        source = hardware_fixture()
        source["PlatformInfo"]["Generic"]["SystemProductName"] = "MacBookPro14,1"
        with self.assertRaisesRegex(ValueError, "SMBIOS model mismatch"):
            merge_configs(core_fixture(), source)

    def test_missing_igpu_ids_are_rejected(self):
        source = hardware_fixture()
        del source["DeviceProperties"]["Add"][IGPU_PATH]["device-id"]
        with self.assertRaisesRegex(ValueError, "missing: device-id"):
            merge_configs(core_fixture(), source)

    def test_malformed_framebuffer_data_is_rejected(self):
        source = hardware_fixture()
        source["DeviceProperties"]["Add"][IGPU_PATH]["framebuffer-con2-alldata"] = "<not-hex>"
        with self.assertRaisesRegex(ValueError, "cannot safely convert"):
            merge_configs(core_fixture(), source)


if __name__ == "__main__":
    unittest.main()
