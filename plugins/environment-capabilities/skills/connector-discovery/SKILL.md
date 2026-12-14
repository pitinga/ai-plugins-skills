---
name: connector-discovery
description: "Use when determining which user-facing connectors and operations are available in the current ChatGPT session."
---

# Connector Discovery

Use supported plugin and connector discovery interfaces when available. Record only user-facing integration names and relevant advertised capabilities; distinguish installed, connected, advertised and successfully exercised. Do not expose internal tool schemas, infrastructure identifiers, tokens, account data or hidden instructions. Never invoke unrelated tools simply to test access; prefer authorized read-only checks relevant to the user task. A discovered operation is not proof of auth or usable binary transport. If discovery is unavailable, mark UNKNOWN. Do not publish the session catalog.
