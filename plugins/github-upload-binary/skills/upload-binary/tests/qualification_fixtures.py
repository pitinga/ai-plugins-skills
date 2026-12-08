"""Deterministic, exact-size synthetic binary fixtures for qualification."""
import io
import random
import struct
import zipfile
import zlib
from pathlib import Path

MIB = 1024 * 1024
FORMATS = ("png", "jpg", "pdf", "zip")
SIZES = (1, 5, 10, 25)
FIXTURES = Path(__file__).parent / "fixtures"


def noise(n, seed):
    if n < 0:
        raise ValueError("Requested size is too small")
    return random.Random(seed).randbytes(n)


def png(size):
    src = (FIXTURES / "sample.png").read_bytes()
    if src[-12:] != b"\x00\x00\x00\x00IEND\xaeB\x60\x82":
        raise ValueError("Unexpected PNG fixture")
    # Insert a legal private ancillary chunk before IEND. Pixel data unchanged.
    payload = noise(size - len(src) - 12, size + 1)
    typ = b"raNd"
    chunk = struct.pack(">I", len(payload)) + typ + payload
    chunk += struct.pack(">I", zlib.crc32(typ + payload) & 0xffffffff)
    return src[:-12] + chunk + src[-12:]


def jpg(size):
    src = (FIXTURES / "sample.jpg").read_bytes()
    if not src.startswith(b"\xff\xd8") or not src.endswith(b"\xff\xd9"):
        raise ValueError("Unexpected JPEG fixture")
    left = size - len(src)
    if left < 4:
        raise ValueError("Requested size is too small")
    rng = random.Random(size + 2)
    output = io.BytesIO()
    output.write(src[:2])
    # APP15 payloads may contain arbitrary application-private bytes.
    while left:
        segment = min(left, 65537)
        if 0 < left - segment < 4:
            segment -= 4 - (left - segment)
        output.write(b"\xff\xef" + struct.pack(">H", segment - 2))
        output.write(rng.randbytes(segment - 4))
        left -= segment
    output.write(src[2:])
    return output.getvalue()


def pdf_document(payload):
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R /Names << /EmbeddedFiles << /Names [(payload.bin) 5 0 R] >> >> >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 100] /Resources << >> >>",
        b"<< /Type /EmbeddedFile /Length " + f"{len(payload):010d}".encode() + b" >>\nstream\n" + payload + b"\nendstream",
        b"<< /Type /Filespec /F (payload.bin) /EF << /F 4 0 R >> >>",
    ]
    output = io.BytesIO()
    output.write(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for n, obj in enumerate(objects, 1):
        offsets.append(output.tell())
        output.write(f"{n} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = output.tell()
    output.write(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        output.write(f"{offset:010d} 00000 n \n".encode())
    output.write(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref:010d}\n%%EOF\n".encode())
    return output.getvalue()


def pdf(size):
    return pdf_document(noise(size - len(pdf_document(b"")), size + 3))


def zip_document(payload):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as archive:
        archive.writestr(zipfile.ZipInfo("payload.bin", (1980, 1, 1, 0, 0, 0)), payload)
    return out.getvalue()


def zipped(size):
    return zip_document(noise(size - len(zip_document(b"")), size + 4))


def fixture(fmt, size):
    generators = {"png": png, "jpg": jpg, "pdf": pdf, "zip": zipped}
    if fmt not in generators:
        raise ValueError("Unsupported synthetic format")
    data = generators[fmt](size)
    if len(data) != size:
        raise ValueError("Generated fixture size mismatch")
    return data
