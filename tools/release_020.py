"""Build and publish the explicitly authorized 0.2.0 package, fail closed."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

REPO = "pitinga/ai-plugins-skills"
BASE = "518fcaf9ff6d0b2d2ce4636a73f4fa3cf8854f5f"
TAG = "v0.2.0"
ROOT = "plugins/github-upload-binary"
PREFIX = "github-upload-binary/"
ZIP = "GitHubBinaryTransfer-0.2.0.zip"
SUM = ZIP + ".sha256"
MANIFEST = "GitHubBinaryTransfer-0.2.0-manifest.json"
ASSETS = (ZIP, SUM, MANIFEST)
BASE_DIGEST = "sha256:bb409b7c7ebd11a7a78c23b63148f4d385f9ae6d386aa750983850d09b966bed"


def command(*args):
    return subprocess.check_output(args)


def api(path, *args, missing=False):
    p = subprocess.run(["gh", "api", "repos/" + REPO + "/" + path, *args],
                       capture_output=True, check=False)
    if p.returncode:
        if missing and b"HTTP 404" in p.stderr:
            return None
        raise RuntimeError("GitHub API failed: " + path)
    return json.loads(p.stdout)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source():
    commit = command("git", "rev-parse", "HEAD").decode("ascii").strip()
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise RuntimeError("Invalid checkout")
    entries = {}
    total = 0
    for row in command("git", "ls-tree", "-r", "-z", commit, "--", ROOT).split(b"\0"):
        if not row:
            continue
        metadata, raw_name = row.split(b"\t", 1)
        mode, kind, blob = metadata.decode("ascii").split()
        name = raw_name.decode("utf-8")
        if not name.startswith(ROOT + "/") or kind != "blob" or mode not in ("100644", "100755"):
            raise RuntimeError("Unexpected nonregular package member")
        relative = name[len(ROOT)+1:]
        parts = relative.split("/")
        if not re.fullmatch(r"[A-Za-z0-9._/-]+", relative) or any(
            x in ("", ".", "..", ".git", "__pycache__", ".env", "node_modules")
            or x.endswith((".pyc", ".pem", ".key")) for x in parts
        ):
            raise RuntimeError("Unsafe package member")
        if relative.casefold() in {k.casefold() for k in entries}:
            raise RuntimeError("Package path collision")
        data = command("git", "cat-file", "blob", blob)
        if hashlib.sha1(("blob "+str(len(data))+"\0").encode("ascii")+data).hexdigest() != blob:
            raise RuntimeError("Git blob mismatch")
        total += len(data)
        if len(data) > 10*1024*1024 or total > 25*1024*1024:
            raise RuntimeError("Unexpected package size")
        entries[relative] = data
    for name in ("plugin.json", ".codex-plugin/plugin.json"):
        manifest = json.loads(entries[name])
        if manifest["name"] != "github-upload-binary" or manifest["version"] != "0.2.0" or manifest.get("author", {}).get("email"):
            raise RuntimeError("Invalid public release manifest")
    if "skills/upload-binary/SKILL.md" not in entries or "skills/upload-binary/references/known-issues-0.2.0.md" not in entries:
        raise RuntimeError("Missing skill or required risk disclosure")
    return commit, entries


def manifest_for(commit, entries, archive):
    return {"schema": 1, "source_commit": commit, "version": "0.2.0", "archive": ZIP,
            "sha256": sha(archive), "bytes": len(archive),
            "files": [{"path": k, "bytes": len(v), "sha256": sha(v)}
                      for k, v in sorted(entries.items())]}


def verify(directory, commit, entries):
    if set(p.name for p in directory.iterdir()) != set(ASSETS):
        raise RuntimeError("Unexpected release assets")
    archive = (directory/ZIP).read_bytes()
    if len(archive) > 30*1024*1024:
        raise RuntimeError("Unexpected archive size")
    manifest = manifest_for(commit, entries, archive)
    if json.loads((directory/MANIFEST).read_text(encoding="utf-8")) != manifest:
        raise RuntimeError("Release manifest mismatch")
    if (directory/SUM).read_bytes() != (manifest["sha256"]+"  "+ZIP+"\n").encode("ascii"):
        raise RuntimeError("Release checksum mismatch")
    expected = {PREFIX+k: v for k,v in entries.items()}
    with zipfile.ZipFile(directory/ZIP) as z:
        infos = z.infolist()
        if len(infos) != len(expected) or set(z.namelist()) != set(expected):
            raise RuntimeError("Archive inventory mismatch")
        for item in infos:
            if item.file_size != len(expected[item.filename]) or item.external_attr >> 16 != 0o100644:
                raise RuntimeError("Archive entry mismatch")
            if z.read(item) != expected[item.filename]:
                raise RuntimeError("Archive file mismatch")
        if z.testzip() is not None:
            raise RuntimeError("Archive CRC mismatch")
    return manifest


def build(directory, commit, entries):
    directory.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(directory/ZIP, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(PREFIX+name, (2026,12,8,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    manifest = manifest_for(commit, entries, (directory/ZIP).read_bytes())
    (directory/SUM).write_bytes((manifest["sha256"]+"  "+ZIP+"\n").encode("ascii"))
    (directory/MANIFEST).write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    return verify(directory, commit, entries)


def publish(directory, commit, entries):
    if (os.environ.get("GITHUB_REPOSITORY") != REPO
        or os.environ.get("GITHUB_EVENT_NAME") != "push"
        or os.environ.get("GITHUB_REF") != "refs/heads/main"
        or os.environ.get("GITHUB_SHA") != commit):
        raise RuntimeError("Unauthorized release event")
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    if event.get("before") != BASE or event.get("after") != commit:
        raise RuntimeError("Unexpected main transition")
    pr = api("pulls/1")
    if (not pr.get("merged") or pr.get("merge_commit_sha") != commit
        or pr["base"]["ref"] != "main" or pr["head"]["ref"] != "work/github-binary-transfer-0.2.0"
        or pr["head"]["repo"]["full_name"] != REPO or pr["user"]["login"] != "pitinga"):
        raise RuntimeError("Approved PR provenance mismatch")
    if api("git/ref/heads/main")["object"]["sha"] != commit:
        raise RuntimeError("Main moved after validation")
    if api("git/ref/tags/v0.1.0")["object"]["sha"] != BASE:
        raise RuntimeError("Historical tag changed")
    historical = api("releases/tags/v0.1.0")
    if not any(a["name"] == "GitHubUploadBinary-0.1.0.zip" and a.get("digest") == BASE_DIGEST for a in historical["assets"]):
        raise RuntimeError("Historical release digest changed")
    manifest = verify(directory, commit, entries)
    ref = api("git/ref/tags/"+TAG, missing=True)
    if ref is None:
        api("git/refs", "--method", "POST", "-f", "ref=refs/tags/"+TAG, "-f", "sha="+commit)
        ref = api("git/ref/tags/"+TAG)
    if ref["object"]["type"] != "commit" or ref["object"]["sha"] != commit:
        raise RuntimeError("Existing release tag points elsewhere")
    release = api("releases/tags/"+TAG, missing=True)
    if release is None:
        notes = (
            "GitHubBinaryTransfer 0.2.0. Preserves the original package ID; verified binary upload and artifact-based inverse download.\n\n"
            "**Known issues:** Owner approved this release with two HIGH and one MEDIUM confirmed findings, not fixed in 0.2.0. "
            "Use only controlled transfers with the restrictions in the packaged known-issues document. "
            "The 0.2.1 remediation plan covers Windows destination aliases, raw Base64 response bounds and partial-write receipts.\n\n"
            f"[Known issues](https://github.com/{REPO}/blob/{commit}/{ROOT}/skills/upload-binary/references/known-issues-0.2.0.md) | "
            f"[0.2.1 plan](https://github.com/{REPO}/blob/{commit}/docs/roadmap-0.2.1.md) | "
            f"[CI](https://github.com/{REPO}/actions/runs/{os.environ['GITHUB_RUN_ID']})\n\n"
            "The v0.1.0 historical release remains unchanged. This is a GitHub release, not a public ChatGPT directory listing."
        )
        subprocess.run(["gh","release","create",TAG,*[str(directory/n) for n in ASSETS],
                        "--repo",REPO,"--verify-tag","--title","GitHubBinaryTransfer 0.2.0","--notes",notes,"--latest"], check=True)
    release = api("releases/tags/"+TAG)
    if release.get("draft") or release["tag_name"] != TAG or {a["name"] for a in release["assets"]} != set(ASSETS):
        raise RuntimeError("Release assets incomplete; no overwrite")
    for asset in release["assets"]:
        if asset.get("digest") != "sha256:"+sha((directory/asset["name"]).read_bytes()):
            raise RuntimeError("Remote asset digest mismatch")
    with tempfile.TemporaryDirectory() as tmp:
        restored = Path(tmp)
        subprocess.run(["gh","release","download",TAG,"--repo",REPO,"--dir",str(restored),
                        "--pattern",ZIP,"--pattern",SUM,"--pattern",MANIFEST],check=True)
        if verify(restored, commit, entries) != manifest:
            raise RuntimeError("Release restoration mismatch")
        for n in ASSETS:
            if (restored/n).read_bytes() != (directory/n).read_bytes():
                raise RuntimeError("Release restored bytes mismatch")
    print("RELEASE_020_VERIFIED "+json.dumps({"commit":commit,"files":len(entries),"bytes":manifest["bytes"],
          "sha256":manifest["sha256"],"url":release["html_url"]}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("build","publish"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    commit, entries = source()
    if args.operation == "build":
        result = build(args.directory, commit, entries)
        print("PACKAGE_020_VERIFIED "+json.dumps({"commit":commit,"files":len(entries),"sha256":result["sha256"],"bytes":result["bytes"]}))
    else:
        publish(args.directory, commit, entries)


if __name__ == "__main__":
    main()
