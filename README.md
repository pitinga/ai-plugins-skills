# AI Plugins & Skills

Public monorepo of reusable AI-agent plugins, independent skills, and supporting tooling.

## Plugins

| Plugin | Version | Scope | Status |
| --- | --- | --- | --- |
| [GitHubUploadBinary](plugins/github-upload-binary/README.md) | 0.1.0 | Verified binary upload | Initial source baseline; live host transfer not yet qualified |
| GitHubBinaryTransfer | 0.2.0 (planned) | Upload, download and verification | See [roadmap](ROADMAP.md); successor to GitHubUploadBinary |

The current plugin includes a Python 3.10+ GitHub CLI helper and offline tests. It does not deploy a server or create a ChatGPT file bridge. No additional Python dependencies are required.

```sh
python -m unittest discover -s plugins/github-upload-binary/skills/upload-binary/tests -v
```

## Repository layout

- `plugins/`: independently versioned installable plugin sources.
- `skills/`: standalone reusable agent skills.
- `docs/`: architecture decisions and development documentation.
- `.github/workflows/`: CI and future release automation.

Read [AGENTS.md](AGENTS.md), [HANDOFF.md](HANDOFF.md), [ROADMAP.md](ROADMAP.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). MIT licensed. No plugin-directory publication or live transfer is implied by this public source repository.
