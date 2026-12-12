# ras-commander-fast-map: native Rust 2D flood inundation mapping from computed HEC-RAS results

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

The engine maps computed physical 2D cells to Depth and WSE rasters with horizontal or sloping surfaces, bbox or polygon masks, shared terrain and bounded timestep concurrency. ras-commander's RasFim uses it. Its README at `v0.25.0` (https://github.com/gpt-cmdr/ras-commander-fast-map/blob/v0.25.0/README.md) states that ordinary qualified 2D mapping rejects models with 1D river or cross-section geometry (while separate opt-in 1D and coupled diagnostic routes accept supported prepared geometry when `allow_unqualified=True` and are explicitly marked unqualified) and that the Rust engine does not link GDAL.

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

Benchmarks: `docs/benchmarks.md` at `v0.25.0` includes a runnable synthetic benchmark and a named public HEC-RAS example alongside historical `v0.11.0` campaign figures whose archived artifacts are private (maintainer-reported and not independently replayable from the public tree). For each timing claim it states the fixture, software versions, options, hardware, clock boundary and parity gate, and warns against multiplying separate campaigns together. No timing or parity figure is repeated here, and none was re-run.

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, most carry co-author trailers naming Claude Opus 5.5 (a few name Claude Sonnet 5.5). The repository ships AGENTS.md and CLAUDE.md. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: MIT (from its LICENSE file at `v0.25.0`).

The repository LICENSE is MIT. Cargo.toml declares the crate as MIT AND BSD-3-Clause AND BSD-2-Clause AND BSL-1.0 because of the ported and adapted code listed below; THIRD_PARTY_NOTICES.md and licenses/ retain each notice.

- RAS2FIM-2D Step05 workflow and sample-preparation method (The University of Texas at Austin): BSD-3-Clause
- SciPy LinearNDInterpolator and Delaunay transform/walk logic: BSD-3-Clause (https://github.com/scipy/scipy)
- terrio 0.10.0 (CLB Engineering fork of opengeos/terrio at revision `47580aa1255e86529fa234ac5d890d1ce8dc0f25`, compiled with `default-features = false` and only its MIT-licensed `geotiff` feature; the crate manifest declares `MIT AND MPL-2.0 AND Apache-2.0` for uncompiled features): MIT (https://github.com/CLB-Engineering-Corporation/terrio)
- GDAL v3.13.3 scanline rasterizer rules adapted via `terrio::ops::rasterize` in `src/storage_area.rs` (Frank Warmerdam, Even Rouault, Qiusheng Wu and Terrio contributors): MIT (https://github.com/gpt-cmdr/ras-commander-fast-map/blob/v0.25.0/THIRD_PARTY_NOTICES.md)
- wbvector 0.1.6 and wbraster 0.2.1: MIT OR Apache-2.0 (https://github.com/jblindsay/whitebox_next_gen)
- clipper2-rust 1.2.0: BSL-1.0 (https://github.com/larsbrubaker/clipper2-rust)
- solidmesh-clipper 0.2.0 classic core (adapted, retaining MatterHackers BSD-2-Clause and Angus Johnson Clipper 6.2.1 rev 482 BSL-1.0 notices, plus Microsoft reference-source MIT sort adaptations): BSD-2-Clause AND BSL-1.0 AND MIT (https://github.com/gpt-cmdr/ras-commander-fast-map/blob/v0.25.0/THIRD_PARTY_NOTICES.md)

## What This Does NOT Show

That its maps match RASMapper for every model. The repository reports parity only for the fixtures and versions it names; ordinary qualified 2D mapping rejects models with 1D river or cross-section geometry, and separate opt-in 1D and coupled diagnostic routes (`allow_unqualified=True`) are explicitly marked unqualified.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
