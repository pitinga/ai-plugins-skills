import base64
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from prepare_library_transfer import prepare


class LibraryPreparationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / "source.bin"
        self.stage = self.root / "stage"

    def test_multichunk_exact_roundtrip(self):
        raw = bytes(range(256)) * 2500
        self.source.write_bytes(raw)
        m = prepare(self.source, self.stage)
        self.assertEqual(len(m["chunks"]), 2)
        self.assertEqual(m["chunks"][0]["base64_chars"], 800000)
        self.assertEqual(m, json.loads((self.stage / "manifest.json").read_text()))
        encoded = []
        for i, c in enumerate(m["chunks"], 1):
            self.assertEqual(c["index"], i)
            text = (self.stage / c["name"]).read_bytes()
            self.assertEqual(len(text), c["text_bytes"])
            self.assertEqual(hashlib.sha256(text).hexdigest(), c["text_sha256"])
            lines = text.splitlines()
            self.assertEqual(len(lines), c["lines"])
            self.assertTrue(all(len(line) == 256 for line in lines[:-1]))
            part = b"".join(lines)
            self.assertEqual(len(part), c["base64_chars"])
            self.assertEqual(hashlib.sha256(part).hexdigest(), c["base64_sha256"])
            encoded.append(part)
        self.assertEqual(base64.b64decode(b"".join(encoded), validate=True), raw)
        self.assertEqual(m["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(m["git_blob_sha"], hashlib.sha1(b"blob 640000\0" + raw).hexdigest())

    def test_empty_file(self):
        self.source.write_bytes(b"")
        m = prepare(self.source, self.stage)
        self.assertEqual(m["chunks"], [])
        self.assertEqual(m["base64_chars"], 0)
        self.assertEqual(m["git_blob_sha"], "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")

    def test_digest_mismatch_before_staging(self):
        self.source.write_bytes(b"x")
        with self.assertRaises(ValueError):
            prepare(self.source, self.stage, expected="0" * 64)
        self.assertFalse(self.stage.exists())

    def test_existing_directory_refused(self):
        self.source.write_bytes(b"x")
        self.stage.mkdir()
        (self.stage / "preserve").write_bytes(b"original")
        with self.assertRaises(FileExistsError):
            prepare(self.source, self.stage)
        self.assertEqual((self.stage / "preserve").read_bytes(), b"original")

    def test_invalid_chunk_sizes(self):
        self.source.write_bytes(b"x")
        for n in (0, 3, 5, 800004, True):
            with self.subTest(n=n), self.assertRaises(ValueError):
                prepare(self.source, self.stage, chunk_chars=n)

    def test_source_not_changed(self):
        raw = b"\x00\r\n\xff" * 100
        self.source.write_bytes(raw)
        prepare(self.source, self.stage, chunk_chars=128)
        self.assertEqual(self.source.read_bytes(), raw)
