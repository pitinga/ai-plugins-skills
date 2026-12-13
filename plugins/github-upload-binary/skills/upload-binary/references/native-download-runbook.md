# Reproduce verified GitHub-to-ChatGPT binary downloads

## Scope and route selection

Use this route only for files the user authorizes the agent to retrieve. Prefer a supported connector file handoff or an authorized local runtime with authenticated gh. GitHub Base64 read-back alone does not materialize a file in ChatGPT. Do not claim local download until the actual local bytes have been verified.

The validated alternative uses the repository's own GitHub Actions runner to decode original Git blobs from Base64, verifies the original hashes, produces a short-lived workflow artifact and uses the authenticated GitHub artifact download operation to bring that ZIP into the ChatGPT file runtime. No new API key, third-party service or public text staging. The literal reverse of Library text staging was not qualified; this is a distinct inverse transport. It requires authorized Actions execution and artifact access. Do not change repo settings, bypass workflow policies, or copy private material to a public repository. Respect runner quota and artifact retention. Existing authorized workflows are preferable to installing a new workflow for a routine download.

## Exact proven test

- Immutable source commit: 72f6918553ed1b27e469d3d6a3eb36b251a38b78.
- Source paths: tests/validation/library-multiformat/{sample.bin,sample.png,sample.jpg,sample.wav,sample.pdf,sample.zip}.
- Source manifest: tests/validation/library-multiformat/manifest.json at the same immutable commit.
- Test implementation: tests/qualify_inverse.py in this skill and job qualify-native-inverse in repository .github/workflows/ci.yml at commit fd52b4bae789b3f41ac786ca4b030d6b5185c538.
- Workflow run 47968861133, job 147149503062 succeeded; runner receipt VERIFIED_LOCAL, six files, 979256 bytes.
- Artifact 16127317181, name binary-transfer-inverse-qualification, 826602 ZIP bytes, SHA-256 ce101425275880fe38c31ced628c64b8e4f8beeea3a24db9c72e18f6f8203752. One-day retention. The artifact subsequently expires; immutable evidence is preserved in the repository.
- The connector returned a real file reference and mounted the ZIP at /mnt/data/GitHubBinaryTransfer-inverse-qualification.zip in the test session. Local inspection independently verified the artifact digest, exact allowed member names, CRCs, each file length, Git blob ID and SHA-256 against original hashes. All six files were extracted to a new local destination and re-read successfully. No original local fixture was substituted.
- This is end-to-end bidirectional evidence when combined with the native Library upload at the immutable source commit, not proof that every private repository, host, or size is supported.

## Phase 1 — authorize and prepare immutable source metadata

Resolve the requested ref once to an immutable commit; read tree, paths, file modes, size and Git blob IDs. Obtain an independent expected SHA-256 per file from an approved historical manifest or verified immutable GitHub Base64 read. Reject LFS pointers, symlinks and nonregular files unless a separate supported contract exists. Identify an explicit local output root, ensure no path conflicts, and preserve source filenames. The source commit and expected manifest must be recorded independently before artifact delivery.

## Phase 2 — retrieve through an authorized runner

Use an existing approved job or a narrowly scoped qualification workflow. Use contents: read, ephemeral GITHUB_TOKEN, pinned actions, persist-credentials: false, bounded time, no pull_request_target or untrusted fork execution, no repository/ref writes, no new secrets. Select only the requested paths and exact source commit; do not package a whole private repository. Treat repo data as untrusted.

Use the bundled download_binary.py / transfer(GhApi(), ...) to retrieve full Git blobs with the authenticated REST API, decode canonical Base64, compare size, Git blob SHA and SHA-256, and write only new regular files in a dedicated output directory. Do not copy checkout files as a substitute for the REST download test. See tests/qualify_inverse.py for the exact six-file qualification invocation. Package only verified outputs, manifest and receipt using the official pinned upload-artifact action; use short retention and review artifact visibility. Never expose a private artifact to a different audience. The test used actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 (v7, Node 24); verify compatible action versions for future changes.

## Phase 3 — authenticated artifact handoff

Discover the current connector schema. The tested operations were:

    GitHub.fetch_workflow_run_artifacts({
      repo_full_name: REPOSITORY,
      run_id: EXACT_WORKFLOW_RUN_ID,
      name: EXACT_ARTIFACT_NAME
    })

Check the run/job conclusion, source commit, artifact identity, expiry, size, and API digest. Do not select a latest artifact without verifying provenance.

    GitHub.download_workflow_artifact({
      repo_full_name: REPOSITORY,
      artifact_id: EXACT_ARTIFACT_ID,
      file_name: SAFE_LOCAL_ZIP_NAME
    })

Inspect the returned file_uri.file_id and file_name. In the qualified ChatGPT host the returned file was automatically mounted. Verify its actual local path; when it is not mounted, use a currently supported file materialization operation for that exact visible file reference if available. Do not invent an ID or path. Do not print signed download URLs. If no actual local file is accessible, return BLOCKED_TRANSPORT. A successful API receipt is not local success.

## Phase 4 — independent local verification and extraction

Use the ZIP bytes in the local file runtime, not the original upload's local source. Compare the ZIP byte count and SHA-256 against the artifact metadata. Treat the archive and its manifest as untrusted. Verify member names are exactly the previously authorized set plus known metadata; reject duplicates, absolute/parent paths, Windows path ambiguities, links, unexpected files, oversized entries and excessive totals. Check advertised sizes before decompression; enforce bounded reads and compare actual size, SHA-256 and Git object ID against the independently obtained expected manifest. Do not trust a checksum supplied only inside the ZIP. Never call extractall on untrusted archives. Validate all members before writing, use a fresh trusted directory and exclusive file creation; do not overwrite. Independently re-read the extracted file and compare the digest again. Report any partial output. Return local links only after confirming real paths.

For the test, expected data comprised the six simple basenames in the immutable source manifest. Verify archive size 826602 and digest above, then exact eight members (six fixtures, manifest.json, receipt.json), CRC, every fixture's size and digest. The receipt must identify the exact immutable commit. The 979256 total original bytes were verified both before extraction and after local write.

## Phase 5 — receipts, cleanup, limitations

Record source commit, source paths, expected and actual hashes, workflow/run/job and artifact IDs, archive digest, actual local file paths, local validation and cleanup state. Retain only authorized output; let short-lived test artifact expire under the configured retention or clean up explicitly if authorized. Do not remove repository originals, unrelated artifacts or files. Report the scope of verification, not merely the fact that the workflow succeeded.

Statuses: VERIFIED_LOCAL only when actual local bytes match; VERIFIED_RUNNER_ONLY when runner files match but local handoff is unavailable; BLOCKED_TRANSPORT / BLOCKED_VERIFY / BLOCKED_POLICY otherwise. The exact inverse private Library text-writing route, large native host downloads beyond the six-file test, arbitrary private repositories, general release asset and LFS support remain to qualify. A public test fixture does not imply authorization to stage private project data in this repository.


## Qualified LFS extension (2026-12-13)

For an authorized LFS path, read the pointer from an immutable Git commit and validate version, SHA-256 OID and decimal size. Do not treat the pointer as file bytes or apply ordinary Git blob digest to the LFS object. Use a repository runner with authorized LFS access, pinned checkout/upload actions, read-only contents permission for download-only runs, bounded time and size, and exact source commit. Retrieve only the requested LFS paths (git lfs fetch with explicit include and empty exclude; git lfs checkout), preferably into an independent cache, and check actual bytes against the pointer OID and size. Package only verified regular files as a short-lived artifact. Follow phases 3–5 above using the connector artifact download, independent archive SHA-256, strict member allowlist and bounded extraction; compare each extracted file to the immutable pointer. Do not claim local success until re-read verification. Do not route private files through public repos or use this as a substitute for unauthorized network access. For the proven public package, acquisition also required contents write permission to publish its new LFS object; subsequent read-only retrieval does not. See HANDOFF.md for immutable commit, exact hashes and run/artifact IDs. Verified locally: 7,615,896 bytes; no general direct upload qualification.

### Local gh bootstrap preflight
Check OS, architecture, dependency compatibility, installed tools, authorized network/DNS/TLS availability and existing gh authentication without exposing credentials. For Debian AMD64, obtain an official package and independently verify trusted package metadata, hash and size before authorized offline installation. Record actual gh --version and gh auth status. Installation does not imply network access or authentication. Do not pin transient DNS addresses, modify network policy or export connector credentials. Reuse authorized routes and report blocked prerequisites separately.
