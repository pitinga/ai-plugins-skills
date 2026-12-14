---
name: environment-discovery
description: "Use when auditing the current execution environment, OS, hardware, resource limits or producing a capability inventory."
---

# Environment Discovery

Run the bundled [inventory.py](scripts/inventory.py) only in an authorized execution environment with Python 3.10+ (prefer the latest supported runtime where available). It is Linux-oriented; report unsupported probes as unknown, not absent. Use actual available file or shell tools, never claim execution from the presence of this skill.

Default: `python inventory.py` (read-only local observations). Optional `--smoke` for temporary local tests; `--dns` for bounded DNS checks and `--auth` for GitHub CLI status only when network/auth diagnostics are in scope. No package installation, privilege escalation, network policy changes, credential extraction or host/VM introspection beyond the authorized runtime. Report visible and effective resource limits separately; cgroup readings are observations, not guarantees. Do not read or report secret values or private filesystem data.

Combine results from the other five skills if the user requests a complete audit. Return a concise human summary and a JSON file if supported. Use [the inventory contract](references/inventory-contract.md) for statuses and comparison. Save only in an authorized private destination; never publish a session inventory or private integration metadata to a public repository.
