# GitHubBinaryTransfer — 0.2.0 candidate

Successor to GitHubUploadBinary. The stable package ID remains github-upload-binary to preserve compatibility. The source includes the original upload helper and a download/verify/restore/sync-pull helper for regular Git files. Both require an authorized runtime with actual bytes and authenticated GitHub CLI or a supported connector byte bridge. No custom server is deployed. A native private Library text staging workflow has been validated for upload and is included as agent instructions and reusable helper/reference code.

Read [the skill](skills/upload-binary/SKILL.md), [download instructions](skills/upload-binary/references/download.md), [native download runbook](skills/upload-binary/references/native-download-runbook.md), [transport limitations](skills/upload-binary/references/transport.md), and the [self-contained native Library upload runbook](skills/upload-binary/references/library-upload-runbook.md).

```sh
python -m unittest discover -s skills/upload-binary/tests -v
```

No private account plugin update, GitHub Release or directory publication is implied by the candidate source. Native upload and the alternative artifact-based inverse download have verified end-to-end multiformat evidence. Larger native host sizes, literal reverse Library text writing, arbitrary repository qualification and release gates remain open.
