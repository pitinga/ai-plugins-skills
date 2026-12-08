# 0.2.0 release audit checkpoint

## Proven historical rollback package

- Tag v0.1.0 points to 518fcaf9ff6d0b2d2ce4636a73f4fa3cf8854f5f.
- [Historical release](https://github.com/pitinga/ai-plugins-skills/releases/tag/v0.1.0), ZIP 18,903 bytes, SHA-256 bb409b7c7ebd11a7a78c23b63148f4d385f9ae6d386aa750983850d09b966bed.
- [Run 47972398550, job 147161457871](https://github.com/pitinga/ai-plugins-skills/actions/runs/47972398550/job/147161457871): 15 baseline tests passed, exact 11-file archive and all three release assets downloaded and compared, main stayed at baseline.
- Removed the one-time release job after success. Historical public source package is distinct from the private account archive.

## Manual review and changes

Reviewed the uploader, downloader, Library preparation, JS connector template, manifests, workflow trust boundaries and archive runbooks. Source uses Python standard library and existing authenticated gh; no new runtime package dependencies or credentials. Owner-only real write qualification retained; release publication removed from PR CI. Pinned security-review and github-actions-hardening references at upstream 8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e (blob IDs 5281fa2f537eadca9e078a770ae129e81b759179 and 61fa956e0ca6a0958ff6713b7b94ed22ecdc2e7e).

- Corrected downloader ancestor collision check (lexicographic adjacency missed a, a-, a/child) and directory casing aliases. Added regressions.
- Replaced repeated-group Base64 regex with bounded linear alphabet/padding checks to avoid large-payload regex stack exhaustion. Added Node 24 reference tests covering a two-chunk 635,000-byte fixture, missing/corrupt data and immutable read-back. Mocked tests are not host live validation.
- Added read-only scanner jobs using fixed Trivy 0.77.0 and Grype 0.122.1 archives with SHA-256 pinned from official GitHub release metadata, high/critical fail thresholds, JSON evidence artifacts. Scanner/database failures are not passing scans. Pinned Node 24 setup.
- Remaining security gates: actual scanner completion and review of findings, Copilot review request and disposition, all CI at final exact HEAD. Native larger sizes and arbitrary private repository support remain unqualified, and must not be represented as complete.

No merge, new release or account plugin update in this checkpoint.

## Owner-authorized 0.2.0 risk acceptance
Independent Copilot review completed (run 47974818379, job 147169504273, reviewed commit 3b45ea7aaecdd359d8853fd75ab5195ba32bf62d). All nine jobs passed. The report identifies two HIGH findings (Windows upload paths, unbounded raw Base64 processing) and one MEDIUM finding (partial-write receipt). The owner directed release 0.2.0 with these disclosed issues and remediation in 0.2.1. The risks are not fixed or dismissed. Operational restrictions are in the package; remediation and regression criteria are in docs/roadmap-0.2.1.md. This exception applies only to these three issues in 0.2.0. No application/helper code changed in this release-preparation commit. Package and release workflow must pass CI at final HEAD and on main. Previous Copilot review is retained in history; repeat reviews are manual to avoid unnecessary runs.
