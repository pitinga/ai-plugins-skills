# Roadmap

## 0.1.0 — GitHubUploadBinary baseline
- Source import and repository governance: initial baseline.
- Offline uploader tests: 15/15 passed.
- Historical private Page upload: qualified four original PNGs; preserved as route D.
- CI evidence, security scanning, release packaging and Copilot review: OPEN.

## 0.2.0 — GitHubBinaryTransfer (candidate)
| ID | Priority | Scope | Acceptance |
| --- | --- | --- | --- |
| BT-01 | P0 | Host file transport discovery and proof | Original bytes available in the same authorized execution context as GitHub API. Real synthetic binary upload and read-back match exactly; no public staging or credentials in chat. |
| BT-02 | P0 | Download ordinary Git files | Immutable commit/ref resolution, complete Base64 decode, Git blob SHA, size and SHA-256 verification, safe output paths; no overwrite by default. |
| BT-03 | P0 | Bidirectional batch transfer | Multi-format round-trip tests with valid PNG, JPEG, ZIP, PDF, arbitrary bytes, empty and large files; interrupted/partial transfers, invalid encoding, collisions and branch races tested. |
| BT-04 | P1 | Verify and restore | Compare without mutation; recover files from explicit commit/tag/ref; reject LFS pointers unless object transport is supported. |
| BT-05 | P1 | Sync | Dry-run, explicit direction, no deletions or overwrite without authorization; report exact changes. |
| BT-06 | P1 | Release and Actions artifact support | Separate transport contracts, authenticated download, checksums, archive safety, expiration and permissions. Upload support only where documented and authorized. |
| BT-07 | P0 | Plugin identity migration | Review existing account plugin identity and host rename constraints. Preserve 0.1.0 and avoid duplicate plugins; use GitHubBinaryTransfer display name and compatible packaging. |
| BT-08 | P0 | Qualification and release gates | CI on Windows and Linux, manifest validation, Trivy/Grype, Copilot review, live upload/download evidence and authorized release. |

Candidate checkpoint: BT-02 and BT-04 ordinary Git implementation, BT-03 offline round-trip coverage (partial), BT-05 safe add-only pull/push sync (partial), and BT-07 display name with stable package identifier implemented in source. BT-01 native attachment bridge remains P0: Files read returns an opaque image reference, not original Base64; container lacks authenticated gh and network DNS. Synthetic PNG blob creation succeeded with independently computed object ID; generic read routes rejected binary as UTF-8. Explicit Base64 path read-back must be verified on candidate ref. BT-06 and BT-08 remain open. CI and account update/release require evidence. No phase is complete on the basis of a mock alone. Live qualification must exercise actual bytes and the intended runtime. Release independent versions; no automatic public directory submission. Add standalone skills only when a real reusable workflow exists.

### Multiformat qualification checkpoint
Historical 0.1.0 upload qualification passed: four original PNGs, 7,110,305 bytes, all SHA-256 and Git object IDs verified. Preserve the private Page Base64 chunk method (now recorded in the transport reference). Current session does not expose that Page API; requalification and large-file download into ChatGPT remain pending, not a failure of the historical workflow. Five public synthetic fixtures PNG/JPG/PDF/ZIP/BIN added for real connector read-back and CI checks. BT-06 and BT-08 remain open; no release or account plugin update.

### Extended qualification cycle
Five small committed PNG/JPG/PDF/ZIP/BIN fixtures were verified via live connector at 03879e0dc04446eb21402fc03a123af622befc6b. CI 47961356048: Linux passed, Windows failed because autocrlf changed sample.pdf from 435 to 464 bytes. Add binary .gitattributes and keep original checksum assertions. New qualification: 16 exact-size synthetic PNG/JPG/PDF/ZIP fixtures (1, 5, 10, 25 MiB) via live REST Git blob round-trips; actual download helper mixed 40 MiB and boundary 50 MiB batches using unreferenced commits. No branch/release writes, only the owner's same-repo PR, job-specific ephemeral Contents write token. No new credentials. New tests and live job not yet verified. These do not qualify the current ChatGPT Library transport bridge. Keep BT-01 historical 0.1.0 success and current-session gap distinct. Security/Copilot gates remain open.

### Native Library upload breakthrough
BT-01: the earlier private Page route remains historically qualified. A new native private Library text upload + exact returned file-ID scoped rediscovery + paginated text read route successfully created blobs from two actual owner attachments (265,568 bytes total), matching locally computed object IDs. The two requested validation paths and their original SHA-256 are recorded under tests/validation/. Immutable ref read-back and temporary cleanup are required in PR evidence. The 0.1.0 and 0.2.0 folder labels do not imply the original Page route was rerun. Continue BT-03: full multi-format/large-file Library transport and inverse file-write qualification, then BT-06/07/08. No release or installed plugin update.

### Native Library multiformat qualification
Six synthetic formats BIN/PNG/JPG/WAV/PDF/ZIP (979256 bytes) passed private Library text staging, exact-ID rediscovery, bounded reads and original Git blob ID comparison. ZIP crossed 800,000 encoded-character chunk boundary; grouped reads prevented per-execution tool-call exhaustion. Immutable read-back and temporary cleanup evidence required in PR #1. Prior native PNG candidate CI 47964769022 passed. BT-03 reverse local host transfer and larger Library sizes still open; no release/account update.

### Reproducibility package
Prior native multiformat candidate CI 47967130566 passed. All 6/6 immutable read-backs and 7/7 temporary staging cleanup operations passed at 72f6918553ed1b27e469d3d6a3eb36b251a38b78. BT-01 native upload proven in the tested host; new self-contained runbook, local preparation script, unit tests and connector reference code packaged under the existing plugin ID. Run candidate CI and qualify the exact reusable code in the host. BT-03 larger native Library sizes and reverse local transfer remain open. No release or account update.

### Native inverse qualification attempt
Prior reusable preparation package CI passed (47968182475). Direct raw GitHub download unavailable in current local environment. Test existing authenticated GitHub connector artifact download and authorized file materialization: read-only owner PR job retrieves six known synthetic fixtures at immutable commit 72f6918553ed1b27e469d3d6a3eb36b251a38b78 using Base64/verified download helper, uploads a one-day artifact. Confirm local ChatGPT file bytes independently before closing BT-03. Separate from direct inverse private Library text staging; no account update/release.

### Native inverse qualification passed (alternative artifact route)
BT-03 six-format native round-trip: 6/6 files, 979,256 bytes, all original SHA-256 and Git object IDs match after local ChatGPT extraction and re-read. Runner read-only Base64 download job 147149503062 in run 47968861133 succeeded; artifact 16127317181 was handed off by the authenticated connector and independently verified (826,602 bytes, SHA-256 ce101425275880fe38c31ced628c64b8e4f8beeea3a24db9c72e18f6f8203752). Source 72f6918553ed1b27e469d3d6a3eb36b251a38b78; workflow fd52b4bae789b3f41ac786ca4b030d6b5185c538. Reproducible native download runbook and inverse-evidence.json added. Literal reverse Library text writing is not proven; larger native host sizes and generalization/security/release gates remain. No release or account update.

### Historical release gate
Owner approved archival v0.1.0 before v0.2.0 merge. Scoped CI job targets only 518fcaf9ff6d0b2d2ce4636a73f4fa3cf8854f5f; verifies exact ZIP, SHA-256, file inventory and restored assets. Pending actual release evidence. Remove job before merge; keep security, Copilot and release qualification gates.

### Rollback gate completed; security audit
v0.1.0 release and tag verified at original main commit. ZIP 18,903 bytes; SHA-256 bb409b7c7ebd11a7a78c23b63148f4d385f9ae6d386aa750983850d09b966bed. 15 baseline tests, 11 exact restored files and three release assets verified by CI 47972398550. One-time archive job removed. New security jobs and regression tests require actual passing evidence; request Copilot review before merge. See docs/release-audit-0.2.0.md.

### Independent release review
All eight prior CI jobs passed, including both scanners. Direct PR Copilot review not registered. Scoped read-only Copilot CLI audit job added; inspect real report and address validated blockers before merge. Baseline v0.1.0 remains preserved.

## Owner-authorized 0.2.0 risk acceptance
Independent Copilot review completed (run 47974818379, job 147169504273, reviewed commit 3b45ea7aaecdd359d8853fd75ab5195ba32bf62d). All nine jobs passed. The report identifies two HIGH findings (Windows upload paths, unbounded raw Base64 processing) and one MEDIUM finding (partial-write receipt). The owner directed release 0.2.0 with these disclosed issues and remediation in 0.2.1. The risks are not fixed or dismissed. Operational restrictions are in the package; remediation and regression criteria are in docs/roadmap-0.2.1.md. This exception applies only to these three issues in 0.2.0. No application/helper code changed in this release-preparation commit. Package and release workflow must pass CI at final HEAD and on main. Previous Copilot review is retained in history; repeat reviews are manual to avoid unnecessary runs.

Next development cycle: [0.2.1 remediation plan](docs/roadmap-0.2.1.md). Release candidate finalization must verify tag, GitHub release and private account update separately.

## 0.2.1 hybrid download investigation
Version 0.2.0 is finalized and preserved; owner approved a configurable direct-first download target of 5 MB, with Actions fallback for larger or transport-blocked files. Six existing immutable files (979,256 bytes; max 635,000) decoded and independently verified in connector execution context, without Actions or new binary fixtures. Local write bridge unavailable; no local success claimed, 5 MB unqualified. See docs/roadmap-0.2.1.md and tests/validation/library-multiformat/direct-download-probe-0.2.1.json. Preserve all prior P0 security fixes in the 0.2.1 plan. No change to the released plugin, tag, main or release assets. Git commit reference adapter consulted at upstream 8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e (blob 3cf0dfdc89329ef1854e3aafa20ccf24130effa6).

## 0.2.1 MCP proof-of-concept size sweep
Owner requested progressive tests up to a discovered limit or 50 MB. Executed the separate-process local MCP stdio test: 13/13 sizes, 209,600,000 bytes, largest 50,000,000 bytes, largest wire frame 66,666,827 bytes, all exact-byte, SHA-256 and Git blob SHA-1 comparisons passed after exclusive local writes/read-back; fixtures deleted. No Actions/artifacts used for probe. Code and full evidence: [tests/validation/mcp-binary-poc](tests/validation/mcp-binary-poc/README.md). This is VERIFIED_LOCAL_TEST_CLIENT, not live host materialization. No supported tool to attach the synthetic server to ChatGPT in this session; no host limit discovered, 5 MB direct cutoff still unqualified. Do not advance BT-D01/02/03 or alter installed 0.2.0. Previous candidate CI 47981312232 passed 6/6 applicable jobs at d9551e0489c664f5fcce0f4cbcb2e5841271af1e; that is not validation of a later commit. GitHub git-commit and governance update-implementation-plan adapters consulted at upstream 8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e (blobs 3cf0dfdc89329ef1854e3aafa20ccf24130effa6 and 4bd64725f520d8b9971f30bb321740be5ac1d08b). No dependency or release change.
