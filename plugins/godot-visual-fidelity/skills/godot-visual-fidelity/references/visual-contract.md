# Visual contract

Record before editing:
- Source repository/ref/commit, engine version, language, renderer, target platforms.
- Approved reference path, SHA-256, pixel dimensions, owner approval evidence.
- Logical canvas and physical rendering policy; aspect, orientation, safe area, scaling and filtering.
- Regions: ID, half-open x/y/width/height, expected visual features, input hit region, state, source crop and output hash if extracted.
- Required states and resolutions; exact invariants and any owner-approved tolerance.
- Protected gameplay files, hashes and excluded visual regions; approved presentation-only changes.
- Reviewer, approval criteria, artifact visibility, permitted tools and budget.
- Missing evidence or conflicting dimensions: stop the affected decision; never assume approval.

For captures record source SHA, engine, state, resolution, filename, SHA-256, runner/device, test run and immutable artifact link. Capture actual interactive scene, not a reference texture or synthetic reconstruction. Check for unintended margins, clipping, sampling artifacts, mismatched hit regions and unapproved modifications. For dynamic game areas compare scoped masks or stable UI regions, not whole-frame pixel equality. Pixel metrics supplement, never replace, visual review and functional tests.
