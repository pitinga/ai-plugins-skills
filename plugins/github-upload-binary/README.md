# GitHubUploadBinary 0.1.0

Private skill-based plugin for preservation of arbitrary repository file bytes. The name is intentionally not restricted to PNG or images. It supplies the complete GitHub connector workflow, an executable Python 3.10+ / authenticated GitHub CLI helper, tests and acceptance criteria. No custom cloud endpoint, new GitHub OAuth grant or automatic ChatGPT file bridge is deployed by this package. Reuse the connected GitHub plugin when both bytes and connector are accessible in the same supported runtime. Local execution requires access to source files and a configured `gh` CLI. No external Python packages required.

See `skills/upload-binary/SKILL.md` and its references. Run tests with `python -m unittest discover -s skills/upload-binary/tests -v`. All uploads must be user-authorized and verified against the committed original bytes; no implicit publish/merge. No user project files or credentials are included.
