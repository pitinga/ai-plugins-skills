"""Verified Git file download, restore, comparison and pull synchronization."""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

from upload_binary import Blocked, GhApi, MAX_FILE, MAX_BATCH, blob_sha, sha256


def checked_sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
        raise Blocked("BLOCKED_VERIFY", "Invalid Git object ID")
    return value


def portable_path(value):
    # A deliberately portable subset, including protection against NTFS streams,
    # device names, ambiguous paths, and repository metadata.
    if not isinstance(value, str):
        raise Blocked("BLOCKED_POLICY", "Path must be a string")
    for part in value.split("/"):
        if (not part or part in (".", "..") or part.endswith((".", " "))
                or any(ord(c) < 32 or ord(c) == 127 or c in '\\:*?"<>|' for c in part)
                or part.casefold() == ".git"
                or re.fullmatch(r"(?i:con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])", part.split(".")[0])):
            raise Blocked("BLOCKED_POLICY", f"Unsafe or nonportable path: {value!r}")
    return value


def check_paths(paths):
    folded = [portable_path(p).casefold() for p in paths]
    if len(set(folded)) != len(folded):
        raise Blocked("BLOCKED_POLICY", "Duplicate or case-colliding paths")
    paths_set = set(folded)
    for name in folded:
        parts = name.split("/")
        if any("/".join(parts[:i]) in paths_set for i in range(1, len(parts))):
            raise Blocked("BLOCKED_POLICY", "File and directory path collision")
    # Reject differently cased directory aliases as well as final names.
    parents = {}
    for name in paths:
        parts = name.split("/")
        for i in range(1, len(parts)):
            parent = "/".join(parts[:i])
            previous = parents.setdefault(parent.casefold(), parent)
            if previous != parent:
                raise Blocked("BLOCKED_POLICY", "Case-colliding directory paths")


def read_remote(api, repo, ref, requests, expected=None):
    """Read and validate all bytes at one immutable commit. No remote writes."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or any(
            x in (".", "..") for x in repo.split("/")):
        raise Blocked("BLOCKED_POLICY", "Repository must be OWNER/REPO")
    if not isinstance(ref, str) or not ref or len(ref) > 1024 or any(ord(c) < 32 for c in ref):
        raise Blocked("BLOCKED_POLICY", "Explicit valid commit, branch or tag required")
    if not requests:
        raise Blocked("BLOCKED_POLICY", "At least one file required")
    check_paths([remote for remote, _ in requests])
    check_paths([local for _, local in requests])
    expected = expected or {}
    if set(expected) - {remote for remote, _ in requests}:
        raise Blocked("BLOCKED_POLICY", "Unmatched expected digest")
    root = "repos/" + repo
    def get(path):
        return api("GET", root + path)
    meta = get("")
    if meta.get("full_name", "").casefold() != repo.casefold():
        raise Blocked("BLOCKED_VERIFY", "Repository identity mismatch")
    commit = get("/commits/" + quote(ref, safe=""))
    head = checked_sha(commit["sha"])
    if re.fullmatch(r"[0-9a-f]{40}", ref) and head != ref:
        raise Blocked("BLOCKED_VERIFY", "Immutable commit mismatch")
    tree_sha = checked_sha(commit["commit"]["tree"]["sha"])
    tree = get("/git/trees/" + tree_sha + "?recursive=1")
    if tree.get("truncated") is not False or not isinstance(tree.get("tree"), list):
        raise Blocked("BLOCKED_VERIFY", "Incomplete Git tree")
    entries = {e["path"]: e for e in tree["tree"]}
    if len(entries) != len(tree["tree"]):
        raise Blocked("BLOCKED_VERIFY", "Duplicate Git tree paths")
    specs = []
    total = 0
    for remote, local in requests:
        e = entries.get(remote, {})
        if e.get("type") != "blob" or e.get("mode") not in ("100644", "100755"):
            raise Blocked("BLOCKED_SOURCE", f"Missing or nonregular Git file: {remote}")
        size = e.get("size")
        if type(size) is not int or size < 0 or size > MAX_FILE:
            raise Blocked("BLOCKED_SIZE", f"Invalid size or file exceeds 25 MiB: {remote}")
        total += size
        if total > MAX_BATCH:
            raise Blocked("BLOCKED_SIZE", "Batch exceeds 50 MiB")
        specs.append((remote, local, size, checked_sha(e.get("sha"))))
    files = []
    for remote, local, size, git_sha in specs:
        raw = get("/git/blobs/" + git_sha)
        try:
            if raw.get("sha") != git_sha or raw.get("size") != size or raw.get("encoding") != "base64":
                raise ValueError("incorrect metadata")
            encoded = "".join(raw["content"].split())
            if len(encoded) != 4 * ((size + 2) // 3):
                raise ValueError("incorrect encoded length")
            data = base64.b64decode(encoded, validate=True)
            if len(data) != size or blob_sha(data) != git_sha:
                raise ValueError("incorrect decoded bytes")
            if base64.b64encode(data).decode("ascii") != encoded:
                raise ValueError("noncanonical Base64")
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            raise Blocked("BLOCKED_VERIFY", f"Invalid Git blob: {remote}") from exc
        if data.startswith(b"version https://git-lfs.github.com/spec/v1\n"):
            raise Blocked("BLOCKED_TRANSPORT", f"Git LFS object transport required: {remote}")
        digest = sha256(data)
        if remote in expected and (not re.fullmatch(r"[a-fA-F0-9]{64}", expected[remote])
                                   or digest != expected[remote].lower()):
            raise Blocked("BLOCKED_VERIFY", f"Historical SHA-256 mismatch: {remote}")
        files.append((local, data, {"path": remote, "destination": local, "bytes": size,
                                    "sha256": digest, "git_blob_sha": git_sha}))
    return head, files


def inspect_node(path):
    try:
        s = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 0x400:
        raise Blocked("BLOCKED_POLICY", f"Symbolic link or reparse point: {path}")
    return s


def local_target(root, name, create=False):
    parts = portable_path(name).split("/")
    current = root
    for part in parts[:-1]:
        current = current / part
        s = inspect_node(current)
        if s is None and create:
            current.mkdir(exist_ok=True)
            s = inspect_node(current)
        if s is not None and not stat.S_ISDIR(s.st_mode):
            raise Blocked("BLOCKED_POLICY", f"Non-directory ancestor: {current}")
    path = current / parts[-1]
    s = inspect_node(path)
    if s is not None and not stat.S_ISREG(s.st_mode):
        raise Blocked("BLOCKED_POLICY", f"Nonregular local destination: {path}")
    return path, s


def local_state(root, name, data):
    path, s = local_target(root, name)
    if s is None:
        return "MISSING"
    if s.st_size != len(data):
        return "DIFFERENT"
    with path.open("rb") as f:
        return "IDENTICAL" if f.read(len(data) + 1) == data else "DIFFERENT"


def write_new(root, name, data):
    target, s = local_target(root, name, create=True)
    if s is not None:
        raise Blocked("BLOCKED_POLICY", f"Destination appeared during write: {name}")
    fd, tmp = tempfile.mkstemp(prefix=".binary-transfer-", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        # Atomic publication without replacement. If the filesystem cannot
        # hard-link, fail closed. Never fall back to overwriting the destination.
        os.link(tmp, target)
    finally:
        os.unlink(tmp)
    if local_state(root, name, data) != "IDENTICAL":
        raise Blocked("BLOCKED_VERIFY", f"Local read-back mismatch: {name}")


def transfer(api, repo, ref, requests, root, *, expected=None, operation="download", apply=False):
    if operation not in ("download", "restore", "verify", "sync-pull"):
        raise Blocked("BLOCKED_POLICY", "Unsupported download operation")
    if operation == "verify" and apply:
        raise Blocked("BLOCKED_POLICY", "Verify is read-only")
    root = Path(root).absolute()
    for p in (*reversed(root.parents), root):
        s = inspect_node(p)
        if s is None or not stat.S_ISDIR(s.st_mode):
            raise Blocked("BLOCKED_POLICY", "Output root must be an existing trusted directory")
    head, files = read_remote(api, repo, ref, requests, expected)
    rows = []
    for name, data, receipt in files:
        rows.append(dict(receipt, local_state=local_state(root, name, data)))
    result = {"repository": repo, "ref": ref, "commit": head, "operation": operation,
              "files": rows, "written": []}
    if operation == "verify":
        return dict(result, status="VERIFIED" if all(r["local_state"] == "IDENTICAL" for r in rows)
                    else "VERIFY_MISMATCH")
    if any(r["local_state"] == "DIFFERENT" for r in rows):
        return dict(result, status="BLOCKED_CONFLICT")
    if not apply:
        return dict(result, status="PLAN_READY")
    # Preflight the entire batch before any write. Individual publications
    # are atomic; the batch is not a filesystem transaction.
    try:
        for (name, data, _), row in zip(files, rows):
            if local_state(root, name, data) != row["local_state"]:
                raise Blocked("BLOCKED_POLICY", f"Destination changed after preflight: {name}")
            if row["local_state"] == "MISSING":
                write_new(root, name, data)
                result["written"].append(name)
        if any(local_state(root, name, data) != "IDENTICAL" for name, data, _ in files):
            raise Blocked("BLOCKED_VERIFY", "Final local batch verification failed")
    except (OSError, Blocked) as exc:
        return dict(result, status="BLOCKED_PARTIAL", error=str(exc))
    return dict(result, status="VERIFIED_LOCAL")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("download", "restore", "verify", "sync-pull"))
    parser.add_argument("--repo", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--file", nargs=2, action="append", required=True, metavar=("REMOTE", "LOCAL"))
    parser.add_argument("--sha256", nargs=2, action="append", default=[], metavar=("REMOTE", "DIGEST"))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        expected = dict(args.sha256)
        if len(expected) != len(args.sha256):
            raise Blocked("BLOCKED_POLICY", "Duplicate expected digest")
        result = transfer(GhApi(), args.repo, args.ref, args.file, args.root,
                          expected=expected, operation=args.operation, apply=args.apply)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["status"] in ("PLAN_READY", "VERIFIED", "VERIFIED_LOCAL") else 1
    except (Blocked, OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        print(json.dumps({"status": getattr(exc, "status", "BLOCKED_VERIFY"),
                          "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
