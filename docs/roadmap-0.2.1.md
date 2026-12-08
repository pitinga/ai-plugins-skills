# GitHubBinaryTransfer 0.2.1 — remediation plan

Status: planned; start only after finalizing 0.2.0. No remediation is claimed in 0.2.0. Owner approved the 0.2.0 release with disclosed known issues; do not carry that exception automatically to 0.2.1.

Source: Copilot static review of commit 3b45ea7aaecdd359d8853fd75ab5195ba32bf62d, [run 47974818379](https://github.com/pitinga/ai-plugins-skills/actions/runs/47974818379/job/147169504273).

| Priority / ID | Implementation | Acceptance |
|---|---|---|
| P0 GBT-021-01 (HIGH) | Share one portable path policy across upload/download; reject Windows reserved names, NTFS streams, trailing dots/spaces, prohibited Git control paths, case-folded file/ancestor and existing-tree aliases. | Regression tests for CON, con.txt, NUL, COM1.log, a., a-space, a:stream, case duplicates, parent alias and existing tree conflicts; no remote writes before validation. Windows/Linux CI. |
| P0 GBT-021-02 (HIGH) | Bound raw Base64 before any normalization or decoding in Python and JavaScript; bound transport response where possible; derive expected encoded limits from trusted size and wrapping. | Valid canonical/wrapped inputs, invalid metadata, just-over-limit raw input and bounded large-payload failures; assert no normalization/decode on oversize. Do not allocate multi-GB fixtures in CI. |
| P0 GBT-021-03 (MEDIUM) | Record successful file publication immediately, then verify read-back separately. Return accurate partial receipts and explicit uncertain/crash state. | Simulate link success followed by read-back failure; target exists and receipt records it. Test first-file success then second-file failure. |
| P1 GBT-021-04 | Implement bounded, executable ZIP validator/extractor for native inverse artifact path; exact allowlist, path/size/link/duplicate/CRC checks, independent expected manifest, exclusive writes, receipts. | Malformed/hostile archives rejected without writes; real six-format round-trip passes. |
| P1 GBT-021-05 | Harden Git ref validation; add SHA-256 supported length boundaries; review source race safety and document exact Contents/Pull Requests token requirements. | Focused regressions and explicit security constraints. |

Release gates: all changed code reviewed, all applicable regressions and existing tests passing on Windows/Linux and Node 24; Trivy and Grype pass; independent Copilot review triaged with no unresolved release blockers unless separately authorized; verify native upload and inverse artifact download with immutable SHA-256 read-back. Larger native host sizes and private repository qualification remain separate outstanding work. No new credentials, external staging, or automatic publication.
