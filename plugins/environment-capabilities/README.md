# EnvironmentCapabilities

A skills-only plugin for ChatGPT that inventories the accessible execution environment, detects toolchain capabilities, and separates advertised integration support from actual verification. No MCP server, paid service, or new credentials.

Six skills: environment-discovery, toolchain-discovery, network-diagnostics, connector-discovery, skill-discovery, capability-validation.

Local helper (Linux-oriented, Python 3.10+, standard library only):

```sh
python skills/environment-discovery/scripts/inventory.py
python skills/environment-discovery/scripts/inventory.py --smoke
```

Optional `--dns` and `--auth` are for explicitly relevant network diagnostics. Actual ChatGPT discovery requires supported host interfaces; the Python script does not enumerate connected apps or installed skills by itself. No automatic background execution or cross-plugin runtime API. Store real inventories only in authorized private locations.

Tests: `python -m unittest discover -s tests -v`.
