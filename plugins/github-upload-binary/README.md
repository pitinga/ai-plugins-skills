# GitHubBinaryTransfer — 0.2.0 candidate

Successor to GitHubUploadBinary. The stable package ID remains github-upload-binary to preserve compatibility. The source includes the original upload helper and a download/verify/restore/sync-pull helper for regular Git files. Both require an authorized runtime with actual bytes and authenticated GitHub CLI or a supported connector byte bridge. No custom server or native ChatGPT attachment bridge is deployed.

Read [the skill](skills/upload-binary/SKILL.md), [download instructions](skills/upload-binary/references/download.md) and [transport limitations](skills/upload-binary/references/transport.md).

```sh
python -m unittest discover -s skills/upload-binary/tests -v
```

No private account plugin update, GitHub Release or directory publication is implied by the candidate source. Live qualification of ChatGPT attachment transfer is still open.
