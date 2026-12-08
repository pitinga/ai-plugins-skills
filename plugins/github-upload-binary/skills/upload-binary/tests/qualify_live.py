"""Owner-scoped live REST qualification; synthetic fixtures only.

Creates unreferenced Git blobs/trees/commits. No ref, PR, release, or
repository settings mutation. Run only in the authorized repository.
"""
import base64
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from upload_binary import Artifact, GhApi, MAX_BATCH, MAX_FILE, blob_sha, sha256
from download_binary import transfer
from qualification_fixtures import FORMATS, SIZES, MIB, fixture

REPO = "pitinga/ai-plugins-skills"


def qualify():
    if os.environ.get("GITHUB_REPOSITORY") != REPO:
        raise RuntimeError("Qualification restricted to the owner's test repository")
    api = GhApi()
    root = "repos/" + REPO
    meta = api("GET", root)
    if meta.get("full_name") != REPO:
        raise RuntimeError("Repository identity mismatch")
    records = []
    groups = {}
    for mib in SIZES:
        groups[mib] = []
        for fmt in FORMATS:
            data = fixture(fmt, mib * MIB)
            path = f"qualification/{mib}MiB/sample.{fmt}"
            art = Artifact(path, data)
            record = art.receipt()
            record.update(format=fmt, mib=mib, status="FAILED")
            start = time.monotonic()
            try:
                created = api("POST", root + "/git/blobs",
                              {"encoding": "base64", "content": base64.b64encode(data).decode("ascii")})
                if created.get("sha") != art.sha:
                    raise RuntimeError("Unexpected uploaded Git blob ID")
                remote = api("GET", root + "/git/blobs/" + art.sha)
                actual = base64.b64decode("".join(remote["content"].split()), validate=True)
                if (remote.get("sha") != art.sha or remote.get("encoding") != "base64"
                        or remote.get("size") != len(data) or actual != data
                        or blob_sha(actual) != art.sha or sha256(actual) != record["sha256"]):
                    raise RuntimeError("Remote byte verification failed")
                record["status"] = "VERIFIED"
                groups[mib].append((path, art.sha, record["sha256"], len(data)))
            except Exception as exc:
                # Do not log raw response bodies or Base64.
                record["error_type"] = type(exc).__name__
                record["error"] = str(exc)[:300] if hasattr(exc, "status") else "Verification failed"
            record["seconds"] = round(time.monotonic() - start, 3)
            records.append(record)
            print(json.dumps(record), flush=True)
    # Exercise the actual downloader with a mixed-format 40 MiB batch and
    # the exact 50 MiB boundary (2 x 25 MiB) on an unreferenced commit.
    batches = [("mixed-40MiB", groups[10], 4, 40 * MIB),
               ("boundary-50MiB", groups[25][:2], 2, MAX_BATCH)]
    batch_results = []
    for name, group, count, total in batches:
        result = {"batch": name, "status": "FAILED", "files": len(group)}
        try:
            if len(group) != count or sum(x[3] for x in group) != total:
                raise RuntimeError("A prerequisite blob was not verified")
            tree = api("POST", root + "/git/trees", {"tree": [
                {"path": p, "mode": "100644", "type": "blob", "sha": s}
                for p, s, _, _ in group]})
            # Use the existing candidate commit as parent without modifying refs.
            parent = os.environ["QUALIFICATION_HEAD"]
            commit = api("POST", root + "/git/commits", {
                "message": "test: ephemeral binary qualification (unreferenced)",
                "tree": tree["sha"], "parents": [parent]})["sha"]
            with tempfile.TemporaryDirectory() as temp:
                receipt = transfer(api, REPO, commit,
                                   [(p, p) for p, _, _, _ in group], Path(temp).resolve(),
                                   expected={p: h for p, _, h, _ in group},
                                   operation="download", apply=True)
                if receipt["status"] != "VERIFIED_LOCAL":
                    raise RuntimeError("Downloader did not verify the batch")
                for p, s, h, n in group:
                    data = (Path(temp) / p).read_bytes()
                    if len(data) != n or sha256(data) != h or blob_sha(data) != s:
                        raise RuntimeError("Local output mismatch")
            result.update(status="VERIFIED", bytes=total, commit=commit)
        except Exception as exc:
            result["error_type"] = type(exc).__name__
            result["error"] = str(exc)[:300] if hasattr(exc, "status") else "Batch prerequisite or verification failed"
        batch_results.append(result)
        print(json.dumps(result), flush=True)
    passed = sum(r["status"] == "VERIFIED" for r in records)
    batch_passed = sum(r["status"] == "VERIFIED" for r in batch_results)
    summary = {"git_blob_roundtrips": passed, "git_blob_total": len(records),
               "download_batches": batch_passed, "download_batch_total": len(batch_results),
               "candidate": os.environ["QUALIFICATION_HEAD"], "host": "GitHub Actions REST/gh",
               "chatgpt_library_bridge": "NOT_TESTED"}
    print("QUALIFICATION_SUMMARY " + json.dumps(summary), flush=True)
    return 0 if passed == 16 and batch_passed == 2 else 1


if __name__ == "__main__":
    sys.exit(qualify())
