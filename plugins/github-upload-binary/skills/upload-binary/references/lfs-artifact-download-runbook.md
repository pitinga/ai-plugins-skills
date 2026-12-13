# LFS artifact handoff — verified public large-file download

## Scope and evidence (2026-12-13)

The ordinary Git blob helpers intentionally reject LFS pointers. Do not change that contract, raise the direct-first target or treat the pointer as the original binary. This alternative adapts the previously qualified [native artifact route](native-download-runbook.md) for actual LFS objects in an owner-authorized public repository. Live qualification used ordinary Chat, without a new API key, external staging, or desktop/Codex/Work dependency.

- Source: [immutable auxiliary tool tree](https://github.com/pitinga/ollama-benchmark/tree/8be5cf6dcb9ece04c3c74212cbb49ce3d220b217/tools/auxiliary).
- [Acquisition run 49169752153](https://github.com/pitinga/ollama-benchmark/actions/runs/49169752153): both original LFS objects uploaded, 88 MB; `git lfs fsck` passed, commit 39ab36bc695c183f1a8d7e9ac61d5c254f02e458.
- [Download run 49170419292](https://github.com/pitinga/ollama-benchmark/actions/runs/49170419292), job 151259678341, workflow at [immutable commit c344c976](https://github.com/pitinga/ollama-benchmark/blob/c344c9768c30ad881d65e741fb0505507d206dd1/.github/workflows/auxiliary-lfs-handoff-once.yml). Two artifacts delivered to the actual local sandbox and verified.

| Original | Bytes | SHA-256 / LFS OID | Artifact ID | ZIP bytes |
|---|---:|---|---:|---:|
| PowerShell 7.6.10 Linux x64 | 73423947 | `e261cabc91c78a9afe8d1e5f24731ab0d38204735ab2ec94b0af55102652e10d` | 16700066241 | 73425836 |
| PSScriptAnalyzer 1.24.0 | 14619371 | `e86c97d44bb1bc8a1de35e753b85ea1d938f6f9f881639a181507e079bca4556` | 16700265173 | 14619751 |

Both ZIP SHA-256 values and both reconstructed original SHA-256 values matched independently recorded metadata in the actual local runtime; rechecked on 2026-12-13. PowerShell 7.6.10 and PSScriptAnalyzer 1.24.0 executed a local diagnostic smoke test successfully (expected PSAvoidUsingWriteHost). PowerShell publisher digest matched; analyzer release lacks a publisher digest (exact official asset size and package identity validated, observed SHA-256 only). Total original bytes: **88043318**. Full [machine-readable evidence](../../../../../tests/validation/lfs-artifact-handoff/qualification-20261213.json).

## Reproduction procedure

1. Obtain explicit authorization for source, local destination, runner and potential LFS bandwidth usage. Read current restrictions. Resolve an immutable source commit, inspect exact regular pointer paths and parent/case aliases, validate strict LFS v1 pointer syntax, 64-hex OID and decimal size against independent approved manifest. Establish output bounds and paths before download. Never transfer the entire repository or reinterpret pointer bytes.
2. Use an existing approved runner or a temporary, owner-authorized read-only job with bounded duration, `contents: read`, SHA-pinned checkout, `persist-credentials: false`, exact source ref and no fork execution or ref writes. Public qualification used `GIT_LFS_SKIP_SMUDGE=1`, checkout with `lfs: false`, then `git lfs pull --include="$path1,$path2" --exclude=""`. For private LFS authentication use only a separately approved documented route; do not assume public behavior applies. Verify exact byte count and SHA-256 from the independent manifest and `git lfs fsck`. Do not run the binaries.
3. Stage only the approved files in new owned temp directories. For the 73423947-byte PowerShell archive, use `split --bytes=8M --numeric-suffixes=0 --suffix-length=2` and ordered part checksums. The smaller archive remains intact. Upload separate one-day artifacts using the pinned official upload-artifact action with compression-level 0 and if-no-files-found error. This splits *members inside one ZIP*, not the HTTP download into small messages: the larger successfully transported ZIP was 73425836 bytes.
4. Check exact workflow run/job success, artifact names, IDs, expiry, sizes and independently supplied artifact digests. Use the authenticated connector's documented download_workflow_artifact operation. Verify actual mounted path (not merely file ID or signed URL). Check entire ZIP size and SHA-256 before processing; fail closed on mismatch.
5. Verify exact permitted ZIP members (nine ordered PowerShell parts and SHA256SUMS; one analyzer archive and SHA256SUMS), regular types, safe portable names, no duplicates/links, size and total limits before reading. Bounded streaming, CRC and per-part checks; concatenate parts in numerical order into a new exclusive file only after verification. Verify final size and whole SHA-256 against immutable LFS OID, independently reread published file. Never call extractall on untrusted archives or overwrite existing bytes. For partial writes inspect every target and report uncertainty. Return VERIFIED_LOCAL only after actual bytes match. Separate authorization and safe extraction needed for executable tools.
6. Record immutable source, pointer blob SHA-1, original content SHA-256, sizes, run/job/artifact IDs, archive digests, local checks and limitations. Remove only the temporary authorized workflow, retain LFS originals, let short-lived artifacts expire. No plugin version/tag/release or account update is implied.

## Limits

This qualifies the artifact-based public LFS-to-local route for these exact two objects. It does not qualify generic LFS API support, arbitrary repositories, direct/no-Actions 5 MB transfer, arbitrary larger ZIPs, or a new universal byte limit. The current ordinary Git helpers continue to reject LFS pointers; the fallback requires authorized Actions and available artifact handoff. Known 0.2.0 restrictions still apply. Keep the 0.2.1 security and direct-first gates open.
