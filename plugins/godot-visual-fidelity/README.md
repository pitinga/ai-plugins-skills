# Godot Visual Fidelity

Version 0.1.0 candidate. Portable instruction-only plugin for implementing approved Godot mockups with measured geometry, exact assets, real captures, independent visual review and developer acceptance. No bundled MCP, external executable, credentials or paid service. It uses existing authorized tools; the project defines engine, resolution, renderer and scope.

[Skill](skills/godot-visual-fidelity/SKILL.md) · [Visual contract](skills/godot-visual-fidelity/references/visual-contract.md) · [Review contract](skills/godot-visual-fidelity/references/review-contract.md) · [Qualification](skills/godot-visual-fidelity/references/qualification.md)

## When to use
Implementing or correcting a Godot UI against an approved PNG, SVG or wireframe; fixing divergence between a runtime screenshot and a reference; extracting assets from a mockup; preparing visual acceptance evidence. Not for new design, free prototyping, gameplay changes or art generation.

## Workflow
Eight gates, each with exit evidence: pin sources, measure, assets, implement, capture and test, independent review, iterate, acceptance. Results use PASS, FAIL or NOT VERIFIED; missing evidence is never PASS. Defaults: 1 px geometric tolerance and 3 fix-capture-review cycles, both overridable in the visual contract. An optional mobile/CI profile covers device testing, QA builds and private artifacts.

## Optional companions
GodotPrompter and Awesome Gamedev Agent Skills can supply technical Godot guidance when installed and authorized. Without them the skill uses version-matched official Godot documentation.

## Usage
Activation: `@godot-visual-fidelity` once available in the host, or load SKILL.md in a compatible agent. Example prompt: Implement this approved mockup in the existing Godot project and verify real screenshots against it.

## Limits
No scripts are bundled: measurement, cropping and capture use tools already available in the project. Run `python -m unittest discover -s skills/godot-visual-fidelity/tests -v` from this directory for structural checks. Source candidate is not proof of host activation or live qualification.
