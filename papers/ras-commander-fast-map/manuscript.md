# ras-commander-fast-map: native Rust 2D flood inundation mapping from computed HEC-RAS results

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

The engine maps computed physical 2D cells to Depth and WSE rasters with horizontal or sloping surfaces, bbox or polygon masks, shared terrain and bounded timestep concurrency. ras-commander's RasFim uses it. Its README states that models with 1D river or cross-section geometry are rejected and that the Rust engine does not link GDAL.

## Where it is

Repository: https://github.com/gpt-cmdr/ras-commander-fast-map

Release described: `v0.25.0`, commit `1c5763a8ca6442b36f815b37c46b2bd876e6e316` (https://github.com/gpt-cmdr/ras-commander-fast-map/tree/v0.25.0).

## How to check it

Test command, copied from .github/workflows/ci.yml at `v0.25.0`:

```
cargo test --locked --all-targets
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

Tests or benchmarks behind the repository's speed, accuracy or parity statements: https://github.com/gpt-cmdr/ras-commander-fast-map/blob/v0.25.0/docs/benchmarks.md

Benchmarks: docs/benchmarks.md at v0.25.0 states, for each timing claim, the fixture, software versions, options, hardware, clock boundary and parity gate, and warns that separate campaigns must not be multiplied together. No timing or parity figure is repeated here, and none was re-run.

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, most carry co-author trailers naming Claude Opus 5.5 (a few name Claude Sonnet 5.5). The repository ships AGENTS.md and CLAUDE.md. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: MIT (from its LICENSE file at `v0.25.0`).

The repository LICENSE is MIT. Cargo.toml declares the crate as MIT AND BSD-3-Clause AND BSD-2-Clause AND BSL-1.0 because of the ported and adapted code listed below; THIRD_PARTY_NOTICES.md and licenses/ retain each notice.

- RAS2FIM-2D Step05 workflow and sample-preparation method (The University of Texas at Austin): BSD-3-Clause
- SciPy LinearNDInterpolator and Delaunay transform/walk logic: BSD-3-Clause (https://github.com/scipy/scipy)
- terrio 0.10.0: MIT (https://github.com/opengeos/terrio)
- wbvector 0.1.6 and wbraster 0.2.1: MIT OR Apache-2.0 (https://github.com/jblindsay/whitebox_next_gen)
- clipper2-rust 1.2.0: BSL-1.0 (https://github.com/larsbrubaker/clipper2-rust)
- solidmesh-clipper 0.2.0 classic core (adapted): BSD-2-Clause AND BSL-1.0 (https://github.com/larsbrubaker/solidmesh)

## What This Does NOT Show

That its maps match RASMapper for every model. The repository reports parity only for the fixtures and versions it names, and it rejects models with 1D river or cross-section geometry.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
