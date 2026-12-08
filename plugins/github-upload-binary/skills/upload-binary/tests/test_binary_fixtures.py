import hashlib
import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent / "fixtures"

class BinaryFixtures(unittest.TestCase):
    def test_verified_fixture_bytes(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        for item in manifest["files"]:
            with self.subTest(name=item["name"]):
                data = (ROOT / item["name"]).read_bytes()
                self.assertEqual(len(data), item["bytes"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), item["sha256"])
                self.assertEqual(hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest(), item["git_blob_sha"])
        self.assertTrue((ROOT / "sample.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        jpeg = (ROOT / "sample.jpg").read_bytes()
        self.assertTrue(jpeg.startswith(b"\xff\xd8") and jpeg.endswith(b"\xff\xd9"))
        self.assertTrue((ROOT / "sample.pdf").read_bytes().startswith(b"%PDF-"))
        with zipfile.ZipFile(ROOT / "sample.zip") as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read("sample.bin"), bytes(range(32)) + b"\x00\xff")
        self.assertEqual((ROOT / "sample.bin").read_bytes(), bytes(range(256)))
