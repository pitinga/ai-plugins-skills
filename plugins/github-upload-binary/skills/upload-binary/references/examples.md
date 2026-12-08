# Invocation examples

Use the plugin naturally:

- `@GitHubUploadBinary Arquive os protótipos PNG aprovados na pasta docs/visual-targets/approved/ do repositório e confirme os SHA-256 originais.`
- `@GitHubUploadBinary Envie o ZIP e o PDF já gerados ao repositório privado autorizado; preserve os bytes originais e abra uma PR.`
- `@GitHubUploadBinary Verifique se os arquivos aprovados existem na main e se todos os SHA-256 conferem antes de encerrar a etapa.`
- `@GitHubUploadBinary Diagnostique a transferência das imagens geradas no ChatGPT para o GitHub sem me pedir upload manual.`

## Agent-executed local helper

After confirming that Python and authenticated GitHub CLI are available in the same environment as the actual source:

```sh
python skills/upload-binary/scripts/upload_binary.py --repo OWNER/REPO --base main --file /authorized/source.png docs/design/source.png --sha256 docs/design/source.png EXPECTED_64_HEX_SHA256
```

Without `--apply`, this only inspects and validates. For an already-authorized upload, rerun with `--apply`. Repeat `--file SOURCE DEST` for a batch and `--sha256 DEST DIGEST` for historical approvals. Use an explicit historical hash whenever one exists. Run the tool yourself via an available execution environment; these are instructions for the agent, not a request that the owner operate a terminal. Files already identical on the base are verified without a new commit. Different existing files cause a safe refusal, not replacement. Review branch/PR before retrying after errors. No automatic merge. The output receipt uses JSON; preserve it in the relevant handoff, excluding sensitive content.

## Acceptance checks

- Exact authorized repository, visibility and destination.
- Original bytes obtained, historical SHA-256 verified, no image conversion.
- Correct blob and tree IDs; committed path read-back verified.
- PR link, commit, target branch state, and per-file byte count and SHA-256.
- Approval manifest and roadmap/handoff linked if applicable; prior approvals immutable.
- Stage closure only after merged target branch verification, not merely PR creation.

## Development tests

`python -m unittest discover -s skills/upload-binary/tests -v`

Offline mock transport tests do not exercise GitHub authentication, network connectivity, server limits, or ChatGPT host attachment-to-connector interoperability. A live integration test requires an explicitly authorized destination and actual bytes. Use a small authorized test asset and verify byte-for-byte read-back. Then run the requested real file. Never claim live success based on test fixtures.
