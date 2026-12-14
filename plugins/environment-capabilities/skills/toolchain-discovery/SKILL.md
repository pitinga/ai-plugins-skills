---
name: toolchain-discovery
description: "Use when checking installed CLIs, languages, SDKs, libraries and package versions before a task."
---

# Toolchain Discovery

Use the [local inventory helper](../environment-discovery/scripts/inventory.py). Distinguish an executable on PATH, an installed package, a discoverable Python module, and a successful functional check. Do not install dependencies automatically. Report versions with probe results, avoid arbitrary commands and use bounded timeouts. For a requested tool not in the helper list, check a trusted executable and its documented local version command only. Never infer availability on another execution surface from this one.
