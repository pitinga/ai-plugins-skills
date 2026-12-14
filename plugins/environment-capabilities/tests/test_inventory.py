import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

P = Path(__file__).resolve().parents[1] / "skills/environment-discovery/scripts/inventory.py"
spec = importlib.util.spec_from_file_location("inventory", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class InventoryTests(unittest.TestCase):
    def test_run_missing(self):
        with patch.object(m.subprocess, "run", side_effect=OSError):
            self.assertEqual(m.run(["missing"]), (None, ""))

    def test_limits(self):
        for value, expected in [("123", 123), ("max", "max"), (None, None)]:
            with patch.object(m, "read", return_value=value):
                self.assertEqual(m.limit("memory.max"), expected)

    def test_memory(self):
        with patch.object(m, "read", return_value="MemTotal: 10 kB\nMemAvailable: 2 kB\nSwapTotal: 0 kB"):
            self.assertEqual(m.memory(), {"MemTotal_bytes": 10240, "MemAvailable_bytes": 2048, "SwapTotal_bytes": 0})

    def test_opt_in(self):
        with patch.object(m, "TOOLS", []), patch.object(m, "MODULES", []), patch.object(m.shutil, "which", return_value=None), patch.object(m, "smoke_tests") as smoke:
            report = m.collect()
            self.assertFalse(report["network"]["gh_auth_check_requested"])
            self.assertIsNone(report["network"]["gh_auth_status_exit"])
            self.assertEqual(report["network"]["dns_checks"], {})
            self.assertEqual(report["smoke_tests"], {})
            smoke.assert_not_called()

    def test_smoke_zip(self):
        with patch.object(m.shutil, "which", return_value=None):
            report = m.smoke_tests()
            self.assertTrue(report["zip_5MB_sha256_roundtrip"])
            self.assertIsNone(report["node"])

if __name__ == "__main__":
    unittest.main()
