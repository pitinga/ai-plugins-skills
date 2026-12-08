# Changelog

## 0.2.0 — candidate

- Display name GitHubBinaryTransfer; stable package ID preserved.
- Download and restore from immutable Git files, SHA-256 and Git blob verification, explicit pull synchronization and comparison.
- Portable path checks, atomic no-replace publication, batch preflight and partial-failure reporting.
- Added regression tests and an original synthetic PNG fixture for a real connector check.
- Native Library text fallback: two supplied PNGs and six synthetic formats, exact immutable SHA-256 read-back, multi-chunk ZIP and temporary cleanup verified.
- Package a self-contained runbook, deterministic Base64 preparation utility, regression tests and reusable connector orchestration reference. New helper tests require CI confirmation; the packaged orchestration reference has not yet been exercised end-to-end verbatim.
- Native reverse host transport, larger Library qualification, release/assets, Git LFS and release gates remain open.

## 0.1.0

- Original upload workflow, integrity verification, guarded Git commits and Python CLI helper.
- 15 offline tests.
- Public source import omits personal email in manifests and generalizes example path. Account plugin unchanged; no new release published.
- Historical private Page workflow later qualified four original PNGs; initial package import itself did not establish host transport.
