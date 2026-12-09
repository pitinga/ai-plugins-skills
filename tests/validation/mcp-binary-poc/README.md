# MCP binary resource proof of concept

Synthetic test only; not production server, not a ChatGPT connector. Run from repository root with Python 3.10+ (without -O):

```sh
python tests/validation/mcp-binary-poc/mcp_binary_probe.py --report mcp-probe-results.json
```

The client starts an independent server subprocess, sends MCP JSON-RPC stdio initialize/tools/call/resources/read requests, follows a typed resource_link, verifies the response frame and Base64 length, decodes, writes exclusively in a temporary directory, reads the file back, verifies exact bytes, SHA-256 and Git blob SHA-1, and deletes each fixture. The synthetic data is deterministic and high entropy. A separate 50,000,001-byte request and a non-synthetic URI are rejected by the intentional PoC policy. This rejection is not a discovered transport limit.

Executed locally with Python 3.13.5 on 2026-12-08: 13/13 sizes, 100 KB through 50 MB decimal, 209,600,000 bytes total. Largest verified binary 50,000,000 bytes; largest JSON response 66,666,827 bytes. No GitHub Action, Actions artifact, network, credential, or remote binary fixture was needed for this experiment. All fixtures were removed. See the machine-readable results. Script SHA-256 765a7ccc9ac7dd0984bb61780b12b95614152e9c247f3755dae6b73da0640e86.

**Scope:** Local protocol-shaped stdio server/client, standard library only, not an official SDK interoperability test. No live GitHub-to-ChatGPT transfer, no ChatGPT host resource materialization, no remote HTTP/SSE/secure tunnel test, no verified host file reference. ChatGPT's materialization limit is unknown. A plugin directory search did not find a suitable existing native binary MCP bridge; available connector calls cannot register or attach this test server. No credentials or additional connections created. BT-D01/02/03 remain blocked for live qualification. Do not increase the direct qualified ceiling from this local test. 0.2.0 remains unchanged.

Next: attach a specifically authorized supported MCP server/client using the official SDK and host transport, repeat the same ascending sizes, verify host file handles and independent actual local bytes, stop at the first repeatable size failure (narrow boundary by bisection) or at 50 MB if all pass. Only after host qualification integrate authenticated immutable GitHub retrieval, enforce the measured/configured route ceiling and retain authorized fallback. Do not deploy an unauthenticated production server.

References: [MCP resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources), [DevSpace #307](https://github.com/Waishnav/devspace/issues/307), [Codexify reference](https://github.com/devnoname120/codexify/blob/main/docs/REFERENCE.md), [exec-mcp](https://github.com/3011/exec-mcp). Third-party reports are not evidence of this account's capabilities.

See [host qualification runbook](HOST-TEST.md) for the new linked/embedded test server and actual-file verifier. Local dual-route tests are in host_probe_results.json; actual ChatGPT test still blocked.
