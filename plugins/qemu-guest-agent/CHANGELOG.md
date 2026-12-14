# Changelog

## 0.1.3 — 2026-12-14

- DBG-03A: shorten the main skill entry point and state the external-VM-only rule in catalog description.
- Preserve full previous technical workflow in references/workflow.md and all five original references. No files deleted.
- Loading diagnostics must not inspect or install QEMU in the ChatGPT VM. Fail closed if required instructions cannot be loaded.
- No runtime qualification claimed.

## 0.1.2 - 2026-12-14

- DBG-02: align display name to QEMU Guest Agent in both manifests to test skill catalog resolution.
- Preserve package identity, Skill source and all technical references. Diagnostic only; runtime verification pending.

## 0.1.1 — 2026-12-14

- Mandatory execution boundary: never install or execute QEMU/libvirt in the ChatGPT local VM/sandbox, including TCG fallback.
- Provision an authorized separate external worker VM first; install hypervisor there, then create the test guest and install QGA in it.
- Explicit `BLOCKED_EXTERNAL_VM` without an approved external mechanism; offline mock tests remain allowed.
- No live VM provisioned or hypervisor installed by this documentation update.

## 0.1.0 — 2026-12-14

- Initial skill and reviewed technical references from user-provided QGA notes.
- Hardened execution status, synchronization, bounded file transfers, VM lifecycle and CI.
- Skills-only package; no bundled runtime or automatic operations.
- Live hypervisor/guest qualification remains pending.
