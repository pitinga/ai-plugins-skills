# Direct Base64 transfer in ordinary ChatGPT Chat

## Verified baseline — 2026-12-08

The owner requires ordinary ChatGPT Chat, not Work, Codex, local desktop executors, or an external MCP server. Prior icon creation/standardization commits exist in the Azure Pipelines repositories; the original tool traces for those uploads are not available. Do not infer their exact transport from commit history.

A direct download was reproduced for the 348-byte Trivy task PNG at immutable commit af8f79707248b872d5f3f1c43d1e5b76d5ebeb34, path images/task-icon.png, repository pitinga/azure-pipelines-tasks-trivy. The GitHub connector returned explicit Base64 (not a reusable file reference); the assistant copied that small text payload to a separate Python file-writing call. The actual saved PNG was re-read in the current Chat environment: 348 bytes, SHA-256 dab992e6e53ae18e485315ac0ade8bcc448b4f1e1a85fb367f0396bd825fd849, Git blob SHA-1 2ffb71370777499356db3b7c65413111d6c38cbe. The Git blob ID matches the connector metadata. [Immutable source](https://github.com/pitinga/azure-pipelines-tasks-trivy/blob/af8f79707248b872d5f3f1c43d1e5b76d5ebeb34/images/task-icon.png).

## Exact route to reproduce

Download: (1) fetch_file(repository_full_name, path, ref=immutable commit, encoding="base64"); (2) check encoding and blob SHA, reject LFS pointers; (3) explicitly transfer the returned Base64 string as text to a local Python call, without regenerating bytes from a seed, source file or a description; (4) remove CR/LF only after checking raw length; strict base64.b64decode(validate=True), require canonical re-encoding and exact expected byte count; (5) verify SHA-256 and Git SHA-1 over b"blob <length>\\0" + decoded bytes; (6) exclusive write (xb), re-read actual destination and independently compare hashes. Never silently overwrite.

Upload: (1) read the actual local original in Python; compute byte length, SHA-256, Git object SHA and standard Base64; (2) explicitly pass that complete Base64 text to GitHub create_blob with encoding="base64"; compare returned SHA with expected Git object ID; (3) create tree from existing tree with new fixture path and blob SHA, create commit with observed parent, move branch with expected_sha and no force; (4) fetch_file at immutable commit and verify the retrieved bytes by the download procedure above. This is the inverse of the manual Base64 bridge, not a verified reconstruction of the historical icon upload. No new credential, external service, Library staging, Actions artifact or user copy/paste is required for the small-file procedure.

## Progressive qualification

Begin at 512 bytes, double progressively, use independently generated binary fixtures, compare actual original and restored bytes locally, record exact hashes and immutable commit. Count a size only when both upload and download complete. Preserve results on failure. Stop at a reproducible failure or the practical limit of this Chat session, with 50 MB as an absolute test ceiling from earlier owner direction. A single message's text capacity, transcription reliability, and total context/tool budget are distinct from GitHub API limits. Do not extrapolate from repeating/compressible data or from connector-only verification. Group commits where feasible; use synthetic files only and retain the minimum evidence. Ordinary CI may run on branch changes; no workflow/artifact is used to transport files. No change to the installed plugin or release.

## Actual Chat round-trip sweep — 2026-12-08

Five independent high-entropy random byte files were generated locally with Python secrets.token_bytes. For every file, the actual original bytes were Base64-encoded and the complete text was explicitly copied to create_blob; returned Git blob SHA matched the original. An immutable commit containing that blob was created, and its actual fetch_file Base64 result was copied in full into a separate local Python call. Strict decode, canonical encoding, expected size and Git hash checks were performed; files were written exclusively and read back. The restored files were compared byte for byte to the original files, and SHA-256 was independently checked. No regenerated data, repeated pattern, external server, Library staging or Actions transport.

| Bytes | Base64 characters | Upload | Local download |
|---:|---:|---|---|
| 512 | 684 | Verified | Verified |
| 1024 | 1368 | Verified | Verified |
| 2048 | 2732 | Verified | Verified |
| 4096 | 5464 | Verified | Verified |
| 8192 | 10924 | Verified | Verified |
| 16384 | 21848 | Blocked before upload | Not attempted |

At 16 KiB, the Python output contained an explicit ellipsis/truncation marker in its middle. A final END marker was still visible; it is not sufficient evidence of full output. No upload was attempted using incomplete text, and no fixture of that size was committed. This is an observed text presentation boundary, not a GitHub blob API rejection, not a proven universal maximum, and not a measured download limit. Intermediate sizes (including 12 KiB) and repeatability of the 16 KiB failure remain untested. The largest successful full round-trip in this session is 8,192 bytes; do not promote a 5 MB ceiling. No 50 MB test was attempted on this route after the first blocking size. The explicit copy method is costly in context and error-prone at scale. Keep any future chunked transport a separately qualified strategy; fail closed on missing data or checksum disagreement.

Machine-readable hashes and exact source commits: [results.json](../tests/validation/chat-direct-base64/results.json). Only the five verified synthetic fixtures, totalling 15,872 original bytes, were retained in the repository. No new release, plugin update or merge. Normal branch CI may run automatically; no Action was used to transfer files.

### Reproduction snippets

Python source:
```python
import base64, hashlib
from pathlib import Path
original = Path("original.bin").read_bytes()
print(len(original), hashlib.sha256(original).hexdigest())
print(hashlib.sha1(f"blob {len(original)}\\0".encode() + original).hexdigest())
print(base64.b64encode(original).decode("ascii"))
```

GitHub connector: use create_blob with the complete copied string and encoding=base64, validate returned SHA against original, create_tree and create_commit with the current base, then fetch_file with immutable commit and encoding=base64. Publish the branch only by a guarded expected-head update. Do not use create_file (UTF-8 text) for binary files.

Python destination:
```python
import base64, hashlib
from pathlib import Path
def restore(copied, expected_size, expected_sha256, expected_git_sha, destination):
    encoded_length = 4 * ((expected_size + 2) // 3)
    if len(copied) > encoded_length + 2 * ((encoded_length + 59) // 60 + 1):
        raise ValueError("oversized response")
    encoded = copied.replace("\\r", "").replace("\\n", "")
    if len(encoded) != encoded_length:
        raise ValueError("incomplete or oversized Base64")
    data = base64.b64decode(encoded, validate=True)
    if len(data) != expected_size or base64.b64encode(data).decode("ascii") != encoded:
        raise ValueError("size or canonical encoding mismatch")
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise ValueError("SHA-256 mismatch")
    if hashlib.sha1(f"blob {len(data)}\\0".encode() + data).hexdigest() != expected_git_sha:
        raise ValueError("Git blob mismatch")
    with Path(destination).open("xb") as f:
        f.write(data)
    if Path(destination).read_bytes() != data:
        raise ValueError("read-back mismatch: destination may exist")
```

## Chunked variant

See [the 8 KiB PNG experiments](../tests/validation/chat-chunked-png/README.md). The single-message truncation is not the same as an overall transfer limit. 4,096- and 8,193-byte actual Chat round-trips passed; 50 MB local loopback only. Larger live sizes remain unqualified.

## Accepted target: 5 MB ordinary Chat direct transfer
Owner-approved ADR: docs/adr-chat-hybrid-transfer-0.2.1.md. Single block through 8,192 bytes, chunked through 5,000,000 bytes inclusive, established 0.2.0 fallback above that within supported limits; fail closed on integrity/auth/policy errors. 50 MB direct host gate superseded, retained as local algorithm evidence. Automatic direct transfer is not yet qualified; latest real PNG round-trip is 8,193 bytes. Complete staged live sweep through 5 MB and verify routing boundaries before release. No change to installed plugin or release.

## 2026-12-09: second transport blocker isolated
Ordinary Chat connector-only trials: existing 635,000/2,000,007/2,243,185-byte files fetched, reconstructed in 8 KiB chunks and idempotently submitted with matching Git object IDs. New independently checked high-entropy synthetic PNG generated in connector: 3,000,000-byte create_blob and immutable fetch_file byte readback passed (unpublished candidate c40b1630b5da0c2dcf7dffa765f932e04ab8e9ed); 3,100,000-byte create_blob passed only. 3,200,000/4,000,000/5,000,000-byte create_blob blocked by "h2 protocol error: error reading a body from connection". At 5 MB 611 chunks assembled correctly in memory. A 4 MiB serialized-message cap is a hypothesis, not confirmed; no exact maximum. No actual local file materialization or new high-entropy Chat roundtrip. No new binary fixtures added to branch; synthetic unreferenced Git objects remain, failed calls' server side effects unknown. No Actions transport or new credentials. Current native GitHub fetch_file has no file export reference; create_blob has no file input reference; current file tools cannot turn connector bytes into a file. DNS/gh/raw download unavailable. Proposed final native file-backed connector contract in docs/native-chat-binary-bridge-contract.md; do not treat as implemented. Existing 0.2.0 Library upload may also hit new create_blob body limit; preserve fallback within qualified limits only. Goal 5 MB unchanged; status BLOCKED_TRANSPORT. Evidence: tests/validation/chat-chunked-png/connector-boundary-20261209.json. Prior 8,193-byte high-entropy/16,384-byte compressible Chat results unchanged. No release, merge, installed-plugin update or current CI claim. Consulted installed GitHub, governance, security, Python, TypeScript, PowerShell, Bash, Java and Gradle adapters; pinned github/awesome-copilot source at 8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e verified for git-commit, update-implementation-plan, security-review and pytest-coverage. No new runtime/build language or dependency introduced; Pillow used only for independent fixture check.
