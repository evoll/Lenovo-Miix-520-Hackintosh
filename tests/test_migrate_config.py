import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from migrate_config import merge


class ConfigMigrationTests(unittest.TestCase):
    def test_heterogeneous_array_is_preserved_and_flagged(self):
        sample = {"Kernel": {"Add": [{"Enabled": False, "MinKernel": ""}]}}
        original = {"Kernel": {"Add": [
            {"Enabled": True, "BundlePath": "A.kext"},
            {"Enabled": False, "BundlePath": "B.kext", "MaxKernel": "23.99.99"}
        ]}}
        changes = []
        result = merge(sample, original, changes=changes)
        self.assertEqual(result["Kernel"]["Add"], original["Kernel"]["Add"])
        self.assertTrue(any("REVIEW ARRAY SCHEMA: Kernel/Add" in x for x in changes))

    def test_dynamic_nvram_maps_are_preserved(self):
        sample = {"NVRAM": {"Add": {"GUID": {"new-key": "default"}}}}
        original = {"NVRAM": {"Add": {"GUID": {"custom-key": "value"}}}}
        result = merge(sample, original)
        self.assertEqual(result["NVRAM"]["Add"], original["NVRAM"]["Add"])

    def test_new_scalar_default_is_added(self):
        changes = []
        result = merge({"Misc": {"NewOption": True}}, {"Misc": {}}, changes=changes)
        self.assertIs(result["Misc"]["NewOption"], True)
        self.assertTrue(any("NEW DEFAULT: Misc/NewOption" in x for x in changes))


if __name__ == "__main__":
    unittest.main()
