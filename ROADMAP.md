# Roadmap

## 0.1.0 — GitHubUploadBinary baseline
- Source import and repository governance: initial baseline.
- Offline uploader tests: 15/15 passed.
- Live ChatGPT-to-GitHub byte transport: OPEN, blocking qualification.
- CI evidence, security scanning, release packaging and Copilot review: OPEN.

## 0.2.0 — GitHubBinaryTransfer (planned)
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

No phase is complete on the basis of a mock alone. Live qualification must exercise actual bytes and the intended runtime. Release independent versions; no automatic public directory submission. Add standalone skills only when a real reusable workflow exists.
