import base64
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from download_binary import read_remote, transfer, portable_path, check_paths
from upload_binary import Artifact, Blocked, blob_sha, sha256, upload
from test_upload_binary import MockGitHub

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAAFElEQVR4nGNUWNDwn4GBgYGJAQoAIcgCQ6kQQPsAAAAASUVORK5CYII=")


class ReadAPI:
    def __init__(self, files):
        self.commit = "a" * 40
        self.tree = "b" * 40
        self.entries = [{"path": p, "mode": "100644", "type": "blob",
                         "size": len(b), "sha": blob_sha(b)} for p, b in files.items()]
        self.blobs = {blob_sha(b): b for b in files.values()}
        self.calls = []
        self.truncated = False
        self.corrupt = False

    def __call__(self, method, endpoint, body=None):
        self.calls.append((method, endpoint))
        assert method == "GET"
        p = endpoint.removeprefix("repos/example/repo")
        if not p:
            return {"full_name": "example/repo"}
        if p.startswith("/commits/"):
            return {"sha": self.commit, "commit": {"tree": {"sha": self.tree}}}
        if p == "/git/trees/" + self.tree + "?recursive=1":
            return {"tree": self.entries, "truncated": self.truncated}
        if p.startswith("/git/blobs/"):
            s = p.split("/")[-1]
            data = self.blobs[s]
            if self.corrupt:
                data = b"x" + data[1:]
            return {"sha": s, "encoding": "base64", "size": len(data),
                    "content": base64.b64encode(data).decode()}
        raise AssertionError(p)


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.files = {"p.png": PNG, "empty.bin": b"", "raw.bin": bytes(range(256))}
        self.api = ReadAPI(self.files)
        self.req = [(p, "out/" + p) for p in self.files]

    def run_transfer(self, **kw):
        return transfer(self.api, "example/repo", "main", self.req, self.root, **kw)

    def test_plan_is_read_only(self):
        self.assertEqual(self.run_transfer()["status"], "PLAN_READY")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_download_and_verify(self):
        r = self.run_transfer(apply=True)
        self.assertEqual(r["status"], "VERIFIED_LOCAL")
        self.assertEqual(len(r["written"]), 3)
        for p, b in self.files.items():
            self.assertEqual((self.root / "out" / p).read_bytes(), b)
        self.assertEqual(self.run_transfer(operation="verify")["status"], "VERIFIED")
        self.assertEqual(self.run_transfer(apply=True)["written"], [])

    def test_restore_immutable_ref(self):
        r = transfer(self.api, "example/repo", "a" * 40, self.req, self.root,
                     operation="restore", apply=True)
        self.assertEqual(r["commit"], "a" * 40)

    def test_ref_mismatch(self):
        with self.assertRaises(Blocked):
            read_remote(self.api, "example/repo", "c" * 40, self.req)

    def test_tag_with_slash_quoted(self):
        read_remote(self.api, "example/repo", "refs/tags/v1", self.req)
        self.assertIn(("GET", "repos/example/repo/commits/refs%2Ftags%2Fv1"), self.api.calls)

    def test_sync_pull_conflict_no_writes(self):
        (self.root / "out").mkdir()
        (self.root / "out/p.png").write_bytes(b"do not replace")
        r = self.run_transfer(operation="sync-pull", apply=True)
        self.assertEqual(r["status"], "BLOCKED_CONFLICT")
        self.assertEqual((self.root / "out/p.png").read_bytes(), b"do not replace")
        self.assertFalse((self.root / "out/empty.bin").exists())

    def test_verify_missing(self):
        self.assertEqual(self.run_transfer(operation="verify")["status"], "VERIFY_MISMATCH")
        self.assertFalse(list(self.root.iterdir()))

    def test_verify_apply_rejected(self):
        with self.assertRaises(Blocked):
            self.run_transfer(operation="verify", apply=True)

    def test_corrupt_bytes(self):
        self.api.corrupt = True
        with self.assertRaises(Blocked):
            self.run_transfer(apply=True)
        self.assertFalse(list(self.root.iterdir()))

    def test_wrong_historical_hash(self):
        with self.assertRaises(Blocked):
            self.run_transfer(expected={"p.png": "0" * 64}, apply=True)
        self.assertFalse(list(self.root.iterdir()))

    def test_expected_hash(self):
        self.assertEqual(self.run_transfer(expected={"p.png": sha256(PNG)})["status"], "PLAN_READY")

    def test_truncated(self):
        self.api.truncated = True
        with self.assertRaises(Blocked):
            self.run_transfer()

    def test_nonregular_remote(self):
        self.api.entries[0]["mode"] = "120000"
        with self.assertRaises(Blocked):
            self.run_transfer()

    def test_lfs(self):
        self.api = ReadAPI({"p.png": b"version https://git-lfs.github.com/spec/v1\n"})
        self.req = [("p.png", "p.png")]
        with self.assertRaises(Blocked):
            self.run_transfer()

    def test_paths(self):
        for p in ("../x", "/x", "a//b", "a\\b", "a:stream", "CON.txt", "a. ", ".git/a"):
            with self.subTest(p=p), self.assertRaises(Blocked):
                portable_path(p)

    def test_case_collision(self):
        self.req = [("p.png", "A.png"), ("raw.bin", "a.PNG")]
        with self.assertRaises(Blocked):
            self.run_transfer()

    def test_ancestor_collision(self):
        self.req = [("p.png", "a"), ("raw.bin", "a/b")]
        with self.assertRaises(Blocked):
            self.run_transfer()

    def test_nonadjacent_ancestor_collision(self):
        # A lexicographic neighbor check can miss a/child when a- is between.
        with self.assertRaises(Blocked):
            check_paths(["a", "a-", "a/child"])

    def test_directory_case_alias(self):
        with self.assertRaises(Blocked):
            check_paths(["Dir/one", "dir/two"])

    def test_symlink_refusal(self):
        try:
            (self.root / "out").symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with self.assertRaises(Blocked):
            self.run_transfer(apply=True)

    def test_publish_failure(self):
        with patch("download_binary.os.link", side_effect=OSError("unsupported filesystem")):
            r = self.run_transfer(apply=True)
        self.assertEqual(r["status"], "BLOCKED_PARTIAL")
        self.assertEqual(r["written"], [])
        self.assertFalse(list((self.root / "out").iterdir()))

    def test_published_then_readback_failed(self):
        from download_binary import local_state as real_state
        def fail_readback(root, name, data):
            if (root / name).exists():
                return "DIFFERENT"
            return real_state(root, name, data)
        with patch("download_binary.local_state", side_effect=fail_readback):
            r = self.run_transfer(apply=True)
        self.assertEqual(r["status"], "BLOCKED_PARTIAL")
        self.assertEqual(r["written"], ["out/p.png"])
        self.assertEqual(r["verified_written"], [])
        self.assertEqual(r["uncertain"], ["out/p.png"])
        self.assertEqual((self.root / "out/p.png").read_bytes(), PNG)

    def test_real_fixture_digest(self):
        p = Path(__file__).parent / "fixtures" / "smoke.png"
        self.assertEqual(p.read_bytes(), PNG)
        self.assertEqual(sha256(PNG), "5082a2c2bdc6dfb8b10bc9e18b7b8fae8ff391fbeab662ed08d334baee4f7bb6")

    def test_offline_upload_download_roundtrip(self):
        z = io.BytesIO()
        with zipfile.ZipFile(z, "w") as a:
            a.writestr("hello.txt", "hello")
        data = dict(self.files, **{"test.zip": z.getvalue(), "large.bin": bytes(range(256)) * 8192})
        write = MockGitHub()
        artifacts = [Artifact(p, b) for p, b in data.items()]
        out = upload(write, "example/repo", "main", artifacts, apply=True)
        self.assertEqual(out["status"], "PR_OPEN_VERIFIED")
        read = ReadAPI({p: write.blobs[write.after[p]["sha"]] for p in data})
        r = transfer(read, "example/repo", "main", [(p, p) for p in data],
                     self.root, apply=True)
        self.assertEqual(r["status"], "VERIFIED_LOCAL")
        for p, b in data.items():
            self.assertEqual((self.root / p).read_bytes(), b)


if __name__ == "__main__":
    unittest.main()
