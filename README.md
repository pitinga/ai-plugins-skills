# AI Plugins & Skills

Public monorepo of reusable AI-agent plugins, independent skills, and supporting tooling.

## Plugins

| Plugin | Version | Scope | Status |
| --- | --- | --- | --- |
| GitHubUploadBinary | 0.1.0 | Verified binary upload | Initial source baseline; live host transfer not yet qualified |
| [GitHubBinaryTransfer](plugins/github-upload-binary/README.md) | 0.2.0 candidate | Upload, download, verification, restore and safe sync | See [roadmap](ROADMAP.md); host qualification pending |

| [Godot Visual Fidelity](plugins/godot-visual-fidelity/README.md) | 0.1.0 candidate | Approved Godot UI fidelity and visual QA | Source candidate; qualification pending |

| [EnvironmentCapabilities](plugins/environment-capabilities/README.md) | 0.1.0 | Runtime and toolchain inventory, diagnostics and capability discovery | Private package created; local tests passed; fresh-chat qualification pending |

The binary-transfer plugin includes a Python 3.10+ GitHub CLI helper and offline tests. It does not deploy a server or create a ChatGPT file bridge. No additional Python dependencies are required.

```sh
python -m unittest discover -s plugins/github-upload-binary/skills/upload-binary/tests -v
```

## Repository layout

- `plugins/`: independently versioned installable plugin sources.
- `skills/`: standalone reusable agent skills.
- `docs/`: architecture decisions and development documentation.
- `.github/workflows/`: CI and future release automation.

Read [AGENTS.md](AGENTS.md), [HANDOFF.md](HANDOFF.md), [ROADMAP.md](ROADMAP.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). MIT licensed. No plugin-directory publication or live transfer is implied by this public source repository.
