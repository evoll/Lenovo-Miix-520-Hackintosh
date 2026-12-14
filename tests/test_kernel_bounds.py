import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_efi import active, version


class KernelBoundsTests(unittest.TestCase):
    def test_short_version_normalized(self):
        self.assertEqual(version("24.4"), (24, 4, 0))

    def test_sequoia_bounds(self):
        entry = {"Enabled": True, "MinKernel": "24.4", "MaxKernel": "24.99.99"}
        self.assertFalse(active(entry, version("24.3.99")))
        self.assertTrue(active(entry, version("24.4.0")))
        self.assertTrue(active(entry, version("24.99.99")))
        self.assertFalse(active(entry, version("25.0.0")))

    def test_invalid_version(self):
        for value in ("24.1.2.3", "-1.0", "abc"):
            with self.assertRaises(ValueError):
                version(value)
