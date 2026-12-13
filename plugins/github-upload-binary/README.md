# GitHubBinaryTransfer — 0.2.0

Successor to GitHubUploadBinary. The stable package ID remains github-upload-binary to preserve compatibility. The source includes the original upload helper and a download/verify/restore/sync-pull helper for regular Git files. Both require an authorized runtime with actual bytes and authenticated GitHub CLI or a supported connector byte bridge. No custom server is deployed. A native private Library text staging workflow has been validated for upload and is included as agent instructions and reusable helper/reference code.

Read [the skill](skills/upload-binary/SKILL.md), [download instructions](skills/upload-binary/references/download.md), [native download runbook](skills/upload-binary/references/native-download-runbook.md), [transport limitations](skills/upload-binary/references/transport.md), and the [self-contained native Library upload runbook](skills/upload-binary/references/library-upload-runbook.md).

```sh
python -m unittest discover -s skills/upload-binary/tests -v
```

Native upload and the alternative artifact-based inverse download have verified end-to-end multiformat evidence. This release has three disclosed, unresolved findings (two HIGH and one MEDIUM), accepted for 0.2.0 only and scheduled for 0.2.1. Read [known issues and mandatory operational restrictions](skills/upload-binary/references/known-issues-0.2.0.md) before use. Larger native host sizes, literal reverse Library text writing and arbitrary repository qualification remain open. A GitHub release does not imply public directory publication or account installation.

Development evidence for 0.2.1: [public LFS artifact download runbook](skills/upload-binary/references/lfs-artifact-download-runbook.md) (88,043,318 original bytes verified locally). Not direct download or a released feature.
