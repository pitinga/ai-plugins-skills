"""Offline tests of the documented pure Python core; no guest or libvirt."""
import base64
import re
import time
import unittest
from pathlib import Path

REF = Path(__file__).resolve().parents[1] / "skills/qemu-guest-agent/references/automation.md"
code = re.search(r"\x60\x60\x60python\n(.*?)\n\x60\x60\x60", REF.read_text(encoding="utf-8"), re.S).group(1)
ns = {}
exec(compile(code, str(REF), "exec"), ns)


class Tests(unittest.TestCase):
    def test_partial_write(self):
        written = bytearray()

        def rpc(n, a, t):
            self.assertEqual(n, "guest-file-write")
            b = base64.b64decode(a["buf-b64"])
            k = min(2, len(b))
            written.extend(b[:k])
            return {"count": k}

        self.assertEqual(ns["write_chunk"](rpc, 1, b"abcdefg", time.monotonic()+10), 7)
        self.assertEqual(written, b"abcdefg")

    def test_zero_write(self):
        with self.assertRaises(IOError):
            ns["write_chunk"](lambda *x: {"count": 0}, 1, b"a", time.monotonic()+10)

    def test_bad_write_count(self):
        with self.assertRaises(IOError):
            ns["write_chunk"](lambda *x: {"count": 3}, 1, b"a", time.monotonic()+10)

    def test_empty_eof(self):
        self.assertEqual(ns["read_chunk"](lambda *x: {"count": 0, "eof": True, "buf-b64": ""}, 1, 10, time.monotonic()+10), (b"", True))

    def test_zero_progress(self):
        with self.assertRaises(IOError):
            ns["read_chunk"](lambda *x: {"count": 0, "eof": False}, 1, 10, time.monotonic()+10)

    def test_read_count(self):
        with self.assertRaises(IOError):
            ns["read_chunk"](lambda *x: {"count": 2, "eof": True, "buf-b64": "YQ=="}, 1, 10, time.monotonic()+10)

    def test_base64(self):
        with self.assertRaises(ValueError):
            ns["b64"]("!!!!")

    def test_terminal_missing_code(self):
        with self.assertRaises(ValueError):
            ns["decode_terminal"]({"exited": True})

    def test_signal_truncated(self):
        self.assertEqual(ns["decode_terminal"]({"exited": True, "signal": 9, "out-data": "YQ==", "out-truncated": True}), (None, 9, b"a", b"", True))

    def test_exec_terminal(self):
        calls = []

        def rpc(n, a, t):
            calls.append(n)
            return {"pid": 42} if n == "guest-exec" else {"exited": True, "exitcode": 0}

        self.assertEqual(ns["run_exec"](rpc, "/bin/true"), (42, {"exited": True, "exitcode": 0}))
        self.assertEqual(calls, ["guest-exec", "guest-exec-status"])

    def test_exec_timeout_no_retry(self):
        calls = []

        def rpc(n, a, t):
            calls.append(n)
            if n == "guest-exec":
                return {"pid": 42}
            raise TimeoutError()

        with self.assertRaises(RuntimeError):
            ns["run_exec"](rpc, "/bin/true")
        self.assertEqual(calls, ["guest-exec", "guest-exec-status"])

    def test_deadline(self):
        with self.assertRaises(TimeoutError):
            ns["remaining"](time.monotonic()-1)


if __name__ == "__main__":
    unittest.main()
