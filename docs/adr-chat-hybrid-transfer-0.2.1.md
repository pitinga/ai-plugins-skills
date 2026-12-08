# ADR — hybrid binary transport for ChatGPT Chat (0.2.1)

Status: ACCEPTED by owner on 2026-12-08; implementation/qualification incomplete.

## Non-negotiable scope

All direct transfer qualification must use ordinary ChatGPT Chat with the authenticated GitHub connector and actual local file input/output. Work, Codex, desktop-only executors, external MCP infrastructure and local simulations do not qualify. No new credentials, paid hosting or third-party staging.

## Route selection

- 1 through 8,192 original bytes inclusive: single canonical Base64 block.
- 8,193 through 5,000,000 original bytes inclusive: numbered raw-byte chunks of exactly 8,192 bytes except final remainder. Encode each independently; reassemble bytes, never concatenate padded Base64 strings. Automatic selection and accumulation required.
- Above 5,000,000 bytes: established 0.2.0 mechanisms (Library-based upload, authorized Actions artifact download), within their respective qualified and configured safety limits. No forced direct attempt. This is not a claim that 0.2.0 is qualified for arbitrary sizes.
- Below the target: fallback only on verified transport/capability/size failure and with existing authorization. Stop on corruption, integrity mismatch, unsafe path, permission/auth failure or ambiguous partial state. No silent overwrite.
- Never enable a direct production threshold beyond actual verified ordinary-Chat end-to-end qualification. Current 8,193-byte result is experimental, not production release authorization.

## Acceptance gate

Progressive real PNG round trips at 16,384; 32,768; 65,536; 131,072; 262,144; 524,288; 1,000,000; 2,000,000; 5,000,000 bytes. Include the 8,192 / 8,193 and 5,000,000 / 5,000,001 routing boundaries. At 5 MB, 611 blocks each direction (610 full, final 2,880 bytes). Require actual original and restored files, per-block size/index/SHA-256, complete byte equality, whole-file SHA-256 and Git blob SHA, immutable Git readback, PNG verification, automated receiving state, no Actions for successful direct transport. Preserve existing 0.2.0 route and regression/security gates. Record first failed size, stage and evidence; do not substitute generated data or mark connector-only results end-to-end. Repeat in ordinary Chat on authorized public/private repositories before release. No artificial commits for intermediate chunks. No 50 MB direct host qualification required; previous 50 MB local algorithm results remain historical evidence.

## Current status

Previous verified live PNG sizes: 4,096 and 8,193 bytes, explicit relay. Local chunk algorithm: 16 sizes through 50 MB. Next priority: qualify actual transfer with two full blocks and then an automated durable receiver across independent tool calls. 5 MB not homologated. Existing installed plugin 0.2.0 unchanged. See tests/validation/chat-chunked-png/chat-results.json and docs/chat-direct-base64-transfer.md.
