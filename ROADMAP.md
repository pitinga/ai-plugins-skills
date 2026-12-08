# Roadmap

## 0.1.0 — GitHubUploadBinary baseline
- Source import and repository governance: initial baseline.
- Offline uploader tests: 15/15 passed.
- Live ChatGPT-to-GitHub byte transport: OPEN, blocking qualification.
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
