"""Download six known synthetic GitHub fixtures with SHA-256 verification.

One explicitly scoped GitHub Actions test. It uses read-only authentication,
does not modify the repository, and prepares an ordinary workflow artifact.
The final ChatGPT-side materialization must be verified separately.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from download_binary import transfer
from upload_binary import GhApi

REPO = "pitinga/ai-plugins-skills"
REF = "72f6918553ed1b27e469d3d6a3eb36b251a38b78"
PREFIX = "tests/validation/library-multiformat/"
NAMES = ("sample.bin", "sample.png", "sample.jpg", "sample.wav", "sample.pdf", "sample.zip")


def main():
    if os.environ.get("GITHUB_REPOSITORY") != REPO:
        raise RuntimeError("Qualification restricted to owner's test repository")
    manifest = json.loads(Path(PREFIX, "manifest.json").read_text(encoding="utf-8"))
    files = manifest["files"]
    if len(files) != len(NAMES) or {f["name"] for f in files} != set(NAMES):
        raise RuntimeError("Unexpected fixture manifest")
    output = Path("inverse-qualification-output")
    output.mkdir(exist_ok=False)
    expected = {PREFIX + f["name"]: f["sha256"] for f in files}
    receipt = transfer(GhApi(), REPO, REF, [(PREFIX + n, n) for n in NAMES],
                       output.resolve(), expected=expected, operation="download", apply=True)
    if receipt["status"] != "VERIFIED_LOCAL":
        raise RuntimeError("Download helper verification failed")
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("INVERSE_RUNNER_VERIFIED " + json.dumps({"files": len(NAMES), "bytes": sum(f["bytes"] for f in files), "ref": REF}), flush=True)


if __name__ == "__main__":
    main()
