# Known issues — GitHubBinaryTransfer 0.2.0

The repository owner explicitly accepted publishing 0.2.0 with the three confirmed findings below and requested their remediation in 0.2.1. This is a release-specific decision, not a general security-gate waiver. The implementation defects remain unresolved. Trivy/Grype and test success do not negate these findings.

Review: [CI 47974818379, Copilot job 147169504273](https://github.com/pitinga/ai-plugins-skills/actions/runs/47974818379/job/147169504273), reviewed commit `3b45ea7aaecdd359d8853fd75ab5195ba32bf62d`, report artifact 16130750117 (ZIP SHA-256 c61552e3118b2c8faf5d2c26d7b9945eebabb89b5d5b86544b6944d8a6989e59). Independent static review identified two HIGH issues and one MEDIUM issue.

| ID | Severity | Known defect | Required interim restriction |
|---|---|---|---|
| GBT-021-01 | HIGH | The uploader's destination validation does not fully reject Windows device names, alternate data stream syntax, trailing dots/spaces, or case and directory aliases in requested/existing Git paths. | Independently validate all target and parent paths against the downloader's portable-path policy and check case-folded collisions against the existing immutable Git tree before upload; refuse ambiguous paths. Do not rely on the uploader alone. |
| GBT-021-02 | HIGH | Remote Base64 content can be copied, whitespace-normalized or decoded before enforcing the expected length/size in upload read-back, download, and JavaScript immutable read-back. | Use only trusted GitHub endpoints/repositories, verify expected blob metadata and size, prefer a transport with response bounds, and stop if the raw response cannot be safely bounded before processing. Do not accept arbitrary/untrusted Base64 responses. The helper's nominal size limit is not an enforced HTTP response cap. |
| GBT-021-03 | MEDIUM | A local file can be published successfully and omitted from the partial-write receipt if its read-back fails. | Treat any partial-write or verification error as uncertain state; inspect all exact destination paths and independently verify hashes before retrying. Do not infer that an empty written list means no publication. |

These are operational restrictions, not code fixes. Use 0.2.0 only for controlled, authorized transfers. Never overwrite an existing different file. For uncontrolled inputs or when these preflight restrictions cannot be enforced, stop rather than assume a safe transfer. A general-purpose production-safe implementation is not claimed.

## 0.2.1 follow-up

Correct the three confirmed defects with regression tests and real transfer qualification. Also assess the optional Copilot recommendations: executable safe ZIP validator/extractor, complete Git ref validation, SHA-256 length-boundary coverage, source open/symlink race hardening where in scope, and precise GitHub token-scope documentation. Re-run the security scanners and independent review before 0.2.1 publication. Preserve the 0.2.0 release and its known-issue history.
