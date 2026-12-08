# Download and verification

The 0.2.0 candidate supports ordinary regular Git blobs through an authorized local Python 3.10+ / gh CLI runtime. It retains the upload helper and package identifier. All operations require an explicit authorized repository, ref and output root. Use an immutable SHA for exact restore. The source ref is resolved once to a commit before fetching its tree.

```sh
python skills/upload-binary/scripts/download_binary.py download --repo OWNER/REPO --ref main --root ./output --file docs/a.png a.png
python skills/upload-binary/scripts/download_binary.py download --repo OWNER/REPO --ref main --root ./output --file docs/a.png a.png --apply
python skills/upload-binary/scripts/download_binary.py verify --repo OWNER/REPO --ref COMMIT --root ./output --file docs/a.png a.png
python skills/upload-binary/scripts/download_binary.py restore --repo OWNER/REPO --ref refs/tags/v1.0.0 --root ./output --file docs/a.png a.png --apply
python skills/upload-binary/scripts/download_binary.py sync-pull --repo OWNER/REPO --ref main --root ./output --file docs/a.png a.png --apply
```

Repeat --file REMOTE LOCAL and optionally --sha256 REMOTE EXPECTED. Push synchronization uses upload_binary.py with explicit destination mappings and --apply only when authorized. Neither direction deletes or overwrites existing different files. A mismatch requires an explicit separately reviewed replacement workflow. Verify never writes. Preflight all batch data and target paths before writing. Limits: 25 MiB per file, 50 MiB batch; not universal GitHub limits. Reject symbolic links, reparse points, case collisions, unsafe names, LFS pointers, malformed Base64 and truncated trees. Use an existing trusted output directory, with no hostile concurrent changes; individual new files use hard-link publication from a same-directory temporary file. Filesystems that do not support this fail closed. A failed batch may contain already written files; inspect the receipt before retrying. No automatic rollback/deletion.

Connector route: resolve immutable commit and use fetch_file with encoding=base64. Validate size, Git blob SHA and SHA-256 in a byte-capable runtime, then use an authorized file-write bridge. If absent, report blocked; no silent conversion into a text file. Generic fetch/fetch_blob have returned UTF-8 errors for a synthetic binary blob. For an actual ChatGPT local file, the [native download runbook](native-download-runbook.md) documents the qualified alternative: authorized runner downloads immutable Git blobs in Base64, verifies original hashes, packages a short-lived artifact, authenticated connector downloads the ZIP and the local runtime verifies and extracts it. The six-file end-to-end test passed; direct inverse Library text writing was not tested. General GitHub Releases, broader Actions artifact support, Git LFS data, deletion and overwrite synchronization remain separate pending contracts.
