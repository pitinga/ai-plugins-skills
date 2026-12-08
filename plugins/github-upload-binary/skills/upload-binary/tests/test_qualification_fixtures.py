"""Offline structural checks for synthetic fixtures; never writes remote."""
import io
import re
import struct
import unittest
import zipfile
import zlib
from qualification_fixtures import FORMATS, MIB, SIZES, fixture


class QualificationFixtures(unittest.TestCase):
    def test_size_matrix_and_signatures(self):
        for fmt in FORMATS:
            for mib in SIZES:
                with self.subTest(format=fmt, mib=mib):
                    data = fixture(fmt, mib * MIB)
                    self.assertEqual(len(data), mib * MIB)
                    if fmt == "png":
                        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                        p = 8
                        while p < len(data):
                            n = struct.unpack_from(">I", data, p)[0]
                            chunk = data[p+4:p+8+n]
                            self.assertEqual(zlib.crc32(chunk) & 0xffffffff,
                                             struct.unpack_from(">I", data, p+8+n)[0])
                            p += n + 12
                        self.assertEqual(p, len(data))
                    elif fmt == "jpg":
                        self.assertEqual(data[:2], b"\xff\xd8")
                        self.assertEqual(data[-2:], b"\xff\xd9")
                        p = 2
                        while data[p:p+2] == b"\xff\xef":
                            n = struct.unpack_from(">H", data, p+2)[0]
                            self.assertGreaterEqual(n, 2)
                            p += 2 + n
                        self.assertEqual(data[p:p+2], b"\xff\xe0")
                    elif fmt == "pdf":
                        xref = int(re.search(rb"startxref\n(\d+)\n%%EOF\n$", data).group(1))
                        self.assertEqual(data[xref:xref+4], b"xref")
                        for n, offset in enumerate(re.findall(rb"(\d{10}) 00000 n ", data[xref:]), 1):
                            start = int(offset)
                            self.assertTrue(data[start:].startswith(f"{n} 0 obj\n".encode()))
                    else:
                        with zipfile.ZipFile(io.BytesIO(data)) as archive:
                            self.assertIsNone(archive.testzip())
                            self.assertEqual(archive.namelist(), ["payload.bin"])

    def test_fixture_determinism(self):
        for fmt in FORMATS:
            self.assertEqual(fixture(fmt, MIB), fixture(fmt, MIB))
