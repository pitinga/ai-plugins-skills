import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from upload_binary import Blocked
from download_route import select_route


class RouteTests(unittest.TestCase):
    def test_target_is_not_qualification(self):
        with self.assertRaises(Blocked):
            select_route(5000000, direct_available=True)
        self.assertEqual(select_route(5000000, direct_available=True,
                         fallback_authorized=True), "ACTIONS_FALLBACK")

    def test_direct_boundary(self):
        for n in (0, 100000, 500000, 1000000, 2000000, 5000000):
            self.assertEqual(select_route(n, direct_available=True,
                             qualified_bytes=5000000, fallback_authorized=True), "DIRECT")
        self.assertEqual(select_route(5000001, direct_available=True,
                         qualified_bytes=5000000, fallback_authorized=True), "ACTIONS_FALLBACK")
        self.assertEqual(select_route(10000000, direct_available=True,
                         qualified_bytes=10000000, fallback_authorized=True), "ACTIONS_FALLBACK")
        self.assertEqual(select_route(10000000, direct_available=True,
                         qualified_bytes=10000000, direct_target=10000000), "DIRECT")

    def test_lower_target_or_qualification_wins(self):
        for target, qualified in ((8192, 5000000), (5000000, 8192)):
            self.assertEqual(select_route(8192, direct_available=True, direct_target=target,
                             qualified_bytes=qualified), "DIRECT")
            self.assertEqual(select_route(8193, direct_available=True, direct_target=target,
                             qualified_bytes=qualified, fallback_authorized=True), "ACTIONS_FALLBACK")

    def test_fallback_requires_authorization(self):
        with self.assertRaises(Blocked):
            select_route(100, direct_available=False, qualified_bytes=5000000)
        self.assertEqual(select_route(100, direct_available=False,
                         fallback_authorized=True), "ACTIONS_FALLBACK")

    def test_integrity_auth_policy_partial_never_fallback(self):
        for status in ("BLOCKED_VERIFY", "BLOCKED_AUTH", "BLOCKED_POLICY", "BLOCKED_PARTIAL"):
            with self.subTest(status=status), self.assertRaises(Blocked) as e:
                select_route(100, direct_available=True, qualified_bytes=5000000,
                             fallback_authorized=True, prior_status=status)
            self.assertEqual(e.exception.status, status)

    def test_capability_failure_allows_fallback(self):
        for status in ("BLOCKED_SIZE", "BLOCKED_TRANSPORT"):
            self.assertEqual(select_route(100, direct_available=True, qualified_bytes=5000000,
                             fallback_authorized=True, prior_status=status), "ACTIONS_FALLBACK")
