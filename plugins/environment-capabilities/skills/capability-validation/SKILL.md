---
name: capability-validation
description: "Use when testing runtime capabilities, comparing audit snapshots, or verifying prerequisites for a workflow."
---

# Capability Validation

Use `--smoke` on the [local inventory helper](../environment-discovery/scripts/inventory.py) for isolated temporary checks of ZIP/SHA-256, Node, Git, Java, C and loopback. Missing executable means not tested, not failed; errors must not be called successes. Run only the smallest authorized test for other capabilities. No remote writes, uploads, installs or auth changes without specific approval. Compare snapshots by capability identifier, status and timestamp; do not infer platform-wide support. Follow [the inventory contract](../environment-discovery/references/inventory-contract.md).
