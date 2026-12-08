# Chat-native literal Base64 binary transfer

## Scope and prior evidence

Required environment: ordinary ChatGPT Chat, with the existing authenticated GitHub connector and local file computation. No Work, Codex, custom MCP server, new credentials, external staging, GitHub Actions artifact or workflow dispatch is required by this method.

On 2026-12-08, the original Trivy task icon was recovered in Chat from repository pitinga/azure-pipelines-tasks-trivy, immutable commit af8f79707248b872d5f3f1c43d1e5b76d5ebeb34, path images/task-icon.png. The file is 348 bytes, PNG 32x32, Git blob SHA-1 2ffb71370777499356db3b7c65413111d6c38cbe, SHA-256 dab992e6e53ae18e485315ac0ade8bcc448b4f1e1a85fb367f0396bd825fd849. The actual local file was independently reread and both hashes rechecked in this session. The prior successful download passed the returned small Base64 string explicitly from the connector result to local Python; the original file bytes were decoded and saved, not regenerated from a description.

Historical icon commits (evidence of PNG publication, not evidence of the exact historical transport implementation):
- Flyway 12b83ba805a9cec8b21200e18cfdd41b9bbefb0e, 8b32a65b96db03b465d54a0f86b4393e559f24a8, 69cc302e45099ea20978c4abe0ed86943ac31df1.
- Vulnerability Reports 793d758ecf445593e7d53af6e79cb4448657c60e.

## Reproduce the exact small-file download

1. Resolve an immutable Git commit and exact regular-file path. Read trusted tree size and Git blob SHA.
2. Call GitHub fetch_file(repository_full_name, path, ref, encoding="base64"). Do not use the generic text fetch or fetch_blob for binaries.
3. Check encoding, exact blob SHA, expected encoded size and no LFS pointer. Accept CR/LF wrapping only. Copy the actual returned Base64 literal into the local computation call. Do not generate a replacement payload from a seed, infer missing characters, or substitute an image preview.
4. Decode strictly using Python base64.b64decode(encoded, validate=True), require canonical encoding and size, calculate SHA-256 and Git blob SHA-1 (SHA-1 over ASCII "blob <size>\0" plus bytes).
5. Write a new destination exclusively (xb), read it back, recompute hashes and compare. Never overwrite a destination. If any mismatch occurs, stop; do not claim success.

## Inverse upload

1. Generate a fresh local synthetic binary file (or use the approved source) and read its actual bytes; calculate length, SHA-256 and Git blob SHA.
2. Encode those exact bytes in local Python via base64.b64encode(data).decode("ascii"); return the literal. Explicitly pass that literal to GitHub create_blob with encoding="base64". Check returned SHA against local source before publishing any ref.
3. On a dedicated scratch branch, create a tree with the verified blob SHA and an unused test path; create a commit with the observed parent. Advance the ref guarded by expected_sha, no force. Read the new immutable commit via fetch_file.
4. Pass returned Base64 literal back to local Python as described above and write a separate file. Compare byte-for-byte to the original. Record independently observed SHA-256 and Git blob SHA, source path, immutable commit, size and outcome.
5. Increase sizes from 512 bytes by doubling. Use high-entropy synthetic bytes (not compressible repeated characters), one whole literal in each direction. Stop on first reproducible mismatch or tool/context limit, or at 50 MB decimal. Record the precise failing stage; an assistant/context copying limit is not necessarily a GitHub connector limit. A different chunked or Library route is a separate experiment and must not be reported as this method.

This route intentionally exposes Base64 to the model context; it is not an efficient or guaranteed lossless large-file transport. Treat every literal copy as untrusted until independent verification. Use only public synthetic fixtures in this public repository. Keep scratch files out of production/plugin assets; never force a branch. No large fixture commits merely to simulate success. Ordinary CI may run for documentation PR updates; it must not be used for transporting bytes.

The confirmed 348-byte result is a download only. New bidirectional tests are tracked separately; no larger size has been qualified by this exact method yet.
