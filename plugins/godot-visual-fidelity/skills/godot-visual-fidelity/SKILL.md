---
name: godot-visual-fidelity
description: Use when implementing an approved Godot UI mockup, PNG, SVG or wireframe, correcting screenshot divergence, extracting visual assets, or preparing visual acceptance evidence for an existing game.
---

# Godot Visual Fidelity

## Contract
Approved artwork and measured specifications are binding; implementation is not a new design exercise. Preserve gameplay, simulation, HUD content and other out-of-scope behavior. Never claim visual approval from compilation, a mockup or a generated illustration. Use the project's engine, renderer, resolution, orientation, target device, scope and approved reviewer; do not impose a universal Full HD canvas. Follow current project governance and supported-version policy; do not migrate dependencies implicitly.

## Workflow
1. Pin the source commit, approved reference files and SHA-256. Read project AGENTS, HANDOFF, ROADMAP and relevant specifications. Record approved deviations, excluded regions, licenses, screen states and precise acceptance requirements. If reference conflicts with measurements, report conflict and do not silently stretch or redesign.
2. Inspect actual source images and existing runtime captures. Measure the canvas, panel bounds, controls, icons, hit targets and margins in a shared coordinate system. Use half-open pixel rectangles; separate logical resolution, physical resolution and rendering resolution. Record evidence in the [visual contract](references/visual-contract.md). If no actual reference is accessible, mark NOT VERIFIED.
3. Route technical work to available GodotPrompter and Awesome Gamedev Agent Skills (UI, GDScript, scene resources, input, mobile, testing, export). Consult their actual relevant skill files when available; otherwise use version-matched official Godot documentation. Do not install servers, dependencies or external tools without authorization. Use existing Python/Pillow or equivalent tooling for image extraction only when available and authorized.
4. Prefer original licensed/authorized layered assets or exact lossless crops. For flattened mockups, extract static regions, isolate interactive states, preserve alpha and edge sampling, remove concept labels only when approved. Document source hash, crop rectangles, output hashes and filtering. Never display a screenshot of the game as a substitute for functional gameplay or embed concept gameplay art in the live game. Avoid unrelated full-mockup runtime textures when cropped assets suffice. Do not approximate textures, gradients, materials, typography or icons with simplistic geometry merely to finish quickly. Use vector/Theme/StyleBoxTexture only where measured fidelity is maintained.
5. Implement actual scenes, resources and typed scripts using existing architecture. Align input hit regions to visible controls; test multitouch, pointer ownership, drag, cancellation, focus loss, keyboard and state feedback as applicable. Preserve aspect and safe-area policy; test supported ratios without stretching. Keep gameplay/rendering functions unchanged outside explicitly approved presentation transforms; compare protected file hashes and diffs.
6. Run existing regression, import, compile, smoke and new UI/input tests. Produce real rendered screenshots of exact candidate commit in all required states with native Godot capture, graphical Xvfb CI or existing authorized equivalent. Headless smoke alone is not visual evidence. Verify pixel dimensions, hashes, source commit, engine, state and artifact visibility. Do not expose private artifacts on public CI.
7. Give the actual reference AND actual captures to the independent visual reviewer specified by project (e.g. Copilot CLI through existing private GitHub Actions). Use the [review contract](references/review-contract.md). Preserve raw output, report, exit code and artifacts. Distinguish execution failure, missing coverage and genuine visual rejection. Check every relevant criterion; do not average away material discrepancies or penalize excluded gameplay art. Never change criteria to manufacture PASS.
8. For FAIL, identify precise discrepancies, make minimum scoped corrections, rerun regression and capture/review the new exact candidate. For NOT VERIFIED or infrastructure failure, repair evidence or tool access, not gameplay. Use bounded meaningful iterations, stop on repeated failure, budget/access limitations, or unresolved design decisions; report blockers honestly. Reuse unchanged verified artifacts only when provenance proves applicability.
9. Require independent explicit PASS plus developer's explicit approval when project requires both. Provide private QA APK only through authorized build workflow, with SHA, signature and package checks. Physical device testing is distinct from desktop capture. Never mark milestone complete or start dependent work before required gates. Update HANDOFF and ROADMAP with evidence, limitations and next action.

## Red flags
- Green CI is not visual approval.
- A visually plausible replacement is not fidelity.
- Missing image or reviewer output is NOT VERIFIED, not PASS.
- A failed shell grep does not prove reviewer rejection; inspect original report.
- A screenshot cannot prove touch functionality or device performance.
- No paid services, new secrets, public binaries, unapproved merges or release actions.

Read the reference contracts and [qualification scenarios](references/qualification.md) for acceptance and failure handling.
