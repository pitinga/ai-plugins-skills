"""Prepare private, lossless Base64 staging files and a transfer manifest.

This script only touches an explicitly chosen local staging directory.
It does not upload, authenticate, create Library entries or modify Git.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

CHUNK_CHARS = 800_000
LINE_CHARS = 256
MAX_FILE = 25 * 1024 * 1024


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def prepare(source, staging, *, expected=None, chunk_chars=CHUNK_CHARS):
    source, staging = Path(source), Path(staging)
    if type(chunk_chars) is not int or not 4 <= chunk_chars <= CHUNK_CHARS or chunk_chars % 4:
        raise ValueError("Chunk size must be a multiple of four, at most 800000")
    if source.is_symlink() or not source.is_file():
        raise ValueError("Source must be an explicitly authorized regular file")
    with source.open("rb") as file:
        data = file.read(MAX_FILE + 1)
    if len(data) > MAX_FILE:
        raise ValueError("File exceeds the local preparation limit of 25 MiB")
    digest = sha256(data)
    if expected is not None and (not re.fullmatch(r"[0-9a-fA-F]{64}", expected)
                                 or expected.lower() != digest):
        raise ValueError("Historical SHA-256 mismatch")
    encoded = base64.b64encode(data)
    manifest = {
        "schema": 1,
        "source_name": source.name,
        "bytes": len(data),
        "sha256": digest,
        "git_blob_sha": hashlib.sha1(
            f"blob {len(data)}\0".encode("ascii") + data
        ).hexdigest(),
        "base64_chars": len(encoded),
        "line_chars": LINE_CHARS,
        "chunk_chars": chunk_chars,
        "chunks": [],
    }
    # A new directory avoids silently replacing unrelated staging data.
    staging.mkdir(parents=False, exist_ok=False)
    for index, start in enumerate(range(0, len(encoded), chunk_chars), 1):
        segment = encoded[start:start+chunk_chars]
        name = f"part-{index:04d}.b64.txt"
        text = b"".join(segment[i:i+LINE_CHARS] + b"\n"
                        for i in range(0, len(segment), LINE_CHARS))
        path = staging / name
        with path.open("xb") as f:
            f.write(text)
        manifest["chunks"].append({
            "index": index,
            "name": name,
            "base64_chars": len(segment),
            "base64_sha256": sha256(segment),
            "text_bytes": len(text),
            "text_sha256": sha256(text),
            "lines": (len(segment) + LINE_CHARS - 1) // LINE_CHARS,
        })
    with (staging / "manifest.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=True)
        f.write("\n")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("staging", help="New private local directory")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--chunk-chars", type=int, default=CHUNK_CHARS)
    args = parser.parse_args(argv)
    try:
        m = prepare(args.source, args.staging, expected=args.expected_sha256,
                    chunk_chars=args.chunk_chars)
        print(json.dumps(m, ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED_SOURCE", "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
