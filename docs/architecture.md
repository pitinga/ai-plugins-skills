# Architecture

The monorepo separates installable plugin packages from standalone skills. Package sources remain independently versioned. The initial GitHubUploadBinary package combines reusable instructions and a Python helper; it does not include a deployed MCP server.

## Transport decision (provisional)
GitHub Git Data accepts arbitrary binary bytes via Base64. A successful transfer requires original file bytes and authorized API access in the same execution context. A connector that accepts Base64 does not itself supply the missing file transport. Compare connector-native transfer and authorized local execution; qualify a file-reference MCP bridge only if supported by the host. No final ADR selecting a ChatGPT-native solution until an actual round-trip succeeds.

## Storage
Use normal Git blobs for appropriately sized files; evaluate LFS, Releases and Actions artifacts separately. Do not confuse an LFS pointer, release asset or expiring artifact with a committed file. No external staging without explicit authorization.
