# GitHubBinaryTransfer 0.2.1 — remediation plan

Status: investigation started after finalizing 0.2.0. No remediation is claimed in 0.2.0. Owner approved the 0.2.0 release with disclosed known issues; do not carry that exception automatically to 0.2.1.

Source: Copilot static review of commit 3b45ea7aaecdd359d8853fd75ab5195ba32bf62d, [run 47974818379](https://github.com/pitinga/ai-plugins-skills/actions/runs/47974818379/job/147169504273).

| Priority / ID | Implementation | Acceptance |
|---|---|---|
| P0 GBT-021-01 (HIGH) | Share one portable path policy across upload/download; reject Windows reserved names, NTFS streams, trailing dots/spaces, prohibited Git control paths, case-folded file/ancestor and existing-tree aliases. | Regression tests for CON, con.txt, NUL, COM1.log, a., a-space, a:stream, case duplicates, parent alias and existing tree conflicts; no remote writes before validation. Windows/Linux CI. |
| P0 GBT-021-02 (HIGH) | Bound raw Base64 before any normalization or decoding in Python and JavaScript; bound transport response where possible; derive expected encoded limits from trusted size and wrapping. | Valid canonical/wrapped inputs, invalid metadata, just-over-limit raw input and bounded large-payload failures; assert no normalization/decode on oversize. Do not allocate multi-GB fixtures in CI. |
| P0 GBT-021-03 (MEDIUM) | Record successful file publication immediately, then verify read-back separately. Return accurate partial receipts and explicit uncertain/crash state. | Simulate link success followed by read-back failure; target exists and receipt records it. Test first-file success then second-file failure. |
| P1 GBT-021-04 | Implement bounded, executable ZIP validator/extractor for native inverse artifact path; exact allowlist, path/size/link/duplicate/CRC checks, independent expected manifest, exclusive writes, receipts. | Malformed/hostile archives rejected without writes; real six-format round-trip passes. |
| P1 GBT-021-05 | Harden Git ref validation; add SHA-256 supported length boundaries; review source race safety and document exact Contents/Pull Requests token requirements. | Focused regressions and explicit security constraints. |

Release gates: all changed code reviewed, all applicable regressions and existing tests passing on Windows/Linux and Node 24; Trivy and Grype pass; independent Copilot review triaged with no unresolved release blockers unless separately authorized; verify native upload and inverse artifact download with immutable SHA-256 read-back. Larger native host sizes and private repository qualification remain separate outstanding work. No new credentials, external staging, or automatic publication.

## P0 — hybrid download without unnecessary Actions artifacts

Owner direction: qualify direct binary download for the most common files (up to 5 MB), and retain the Actions artifact route for larger or transport-blocked files. Define the initial configurable cutoff as 5,000,000 bytes (decimal MB); the existing 25 MiB helper safety limit is independent. No claim of support at 5 MB until real host write and read-back pass.

| ID | Task | Acceptance |
|---|---|---|
| BT-D01 | Discover supported connector-to-local byte/file handoff. | No workflow or artifact, no large Base64 in model text, no invented file reference, no third-party staging, no new credentials. |
| BT-D02 | Investigate native Library write from a verified byte buffer, or direct authorized local gh/raw HTTPS download. | Actual host path/file handle, exclusive write, byte length, SHA-256 and Git object verification after read-back. |
| BT-D03 | Qualify bounded direct Git retrieval and response sizes. | 100 KB, 500 KB, 1 MB, 2 MB, 5 MB; optional 10/25 MB if supported. Prefer existing known fixtures; do not commit large synthetic files merely for a probe. |
| BT-D04 | Implement configurable route selection. | Direct first within qualified cutoff; prefer direct on larger files only when qualified; fallback only on capability or size limitation and authorized workflow access. No fallback on integrity, authorization or path-policy failure; stop and diagnose. |
| BT-D05 | Qualify public and private repository transfer. | Same independently verified immutable source/target; preserve repository visibility. |
| BT-D06 | Manage fallback artifact lifecycle. | Use existing authorized read-only workflow, minimal selected files, bounded retention, exact artifact ID, cleanup only after local integrity success and only when supported; otherwise report expiry/cleanup status. |
| BT-D07 | Assess native MCP binary resources and upstream connector improvements. | Use only available supported tool contracts; never assume GitHub MCP server changes apply to the ChatGPT connector. |

### Initial direct retrieval probe — 2026-12-08

All six existing public synthetic files at immutable commit 72f6918553ed1b27e469d3d6a3eb36b251a38b78 were returned by the connector fetch_file with encoding=base64 and independently decoded and verified inside the tool execution context. SHA-256 and Git blob SHA were computed from the returned bytes; original manifest matched 6/6 (979,256 bytes total, largest 635,000 bytes). No Actions executions, artifacts, new fixture commits or model-context transfer of the large payloads. See [direct retrieval evidence](../tests/validation/library-multiformat/direct-download-probe-0.2.1.json).

This is **VERIFIED_IN_CONNECTOR_CONTEXT_ONLY**, not VERIFIED_LOCAL. The response provides a string, not a file reference. No supported local writer accepting that buffer was found. The local runtime has no gh and DNS failed for the exact public raw URL; the alternate container download path required an accessible web-open result, which was unavailable. No write or 5 MB end-to-end test was performed. Do not increase a qualified cutoff based on connector read-back alone. Issue references: openai/codex#45448, #43923, #58586, #52739; github/github-mcp-server#3312, #3097, #3313, #3098. The upstream #3098 fix does not establish host file handoff. Existing 0.2.0 fallback remains unchanged; 0.2.1 corrections and implementation are pending.

## 0.2.1 P0 implementation checkpoint
Shared portable path preflight across upload/download, case-folded requested/existing tree alias rejection, bounded raw Base64 string checks before normalization (Python and JS immutable read-back), and immediate published-file receipts plus uncertain-state reporting added. New download_route.py selects direct vs explicitly authorized fallback only using an actual qualified ceiling; 5,000,000 bytes is a configurable target, not observed host support. Mock regression tests added; not yet CI-qualified. The raw string bound does not cap the already received connector/gh subprocess response; transport-level bounds remain pending. No native local bridge discovered and no Actions artifact generated for this investigation. Do not mark BT-D01/02/03 complete. Independent security-review source pinned at 8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e, blob 5281fa2f537eadca9e078a770ae129e81b759179. Keep release 0.2.0 intact.
