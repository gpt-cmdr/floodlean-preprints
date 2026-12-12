# TauDEM-fast: a Rust port of TauDEM for hydrologic terrain analysis

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

TauDEM-fast provides pitremove, d8flowdir, aread8, stream-network and catchment tools and a fused pipeline as one executable, published on PyPI, crates.io and GitHub Releases. The GitHub repository is a fork of dtarb/TauDEM and retains the upstream C++ source and licence files. ras-commander and hms-commander install it and use it by default.

## Where it is

Repository: https://github.com/gpt-cmdr/TauDEM-fast

Release described: `v0.1.2`, commit `2c3b4f14671328a59359cb4ff808aeb6a46f10a2` (https://github.com/gpt-cmdr/TauDEM-fast/tree/v0.1.2).

## How to check it

Test command, copied from .github/workflows/ci.yml (MANIFEST: rust/Cargo.toml) and the README build section at `v0.1.2`:

```
cargo test --manifest-path rust/Cargo.toml --locked --release
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

Tests or benchmarks behind the repository's speed, accuracy or parity statements: https://github.com/gpt-cmdr/TauDEM-fast/blob/v0.1.2/README.md#parity-with-upstream-taudem

Parity: the README section 'Parity with upstream TauDEM' at v0.1.2 reports output comparisons against C++ TauDEM 5.5.0 (D-infinity delineation) and Windows TauDEM 5.3.7 (StreamNet and D8 end-to-end tests), with linked result files, and documents format differences such as DBF header dates and signed zero on flat D8 slopes. No figure is repeated here and none was re-run.

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, co-author trailers name Claude Opus 5.5 (most), GPT-6.2 Sol (Codex) and Gemini 4 Neon. The repository ships AGENTS.md, CLAUDE.md and .claude/. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: GPL-3.0-only (from its LICENSE file at `v0.1.2`).

TauDEM is developed by David Tarboton, Utah State University (https://github.com/dtarb/TauDEM), who is credited as its maintainer in the README. The D-infinity flow-direction method it implements is from Tarboton (1997), 'A new method for the determination of flow directions and upslope areas in grid digital elevation models', Water Resources Research 33(2), 309-319, cited in the README. Upstream TauDEM's license.txt grants the GNU General Public License version 3, 2007 (GitHub's licence detector reports no single SPDX identifier for the upstream repository). TauDEM-fast keeps that licence: rust/Cargo.toml declares GPL-3.0-only and the same license.txt carries no 'or any later version' clause. Credit for TauDEM's algorithms belongs to its authors; this submission credits only the port.

- TauDEM (Terrain Analysis Using Digital Elevation Models), David Tarboton, Utah State University: GPL-3.0-only (https://github.com/dtarb/TauDEM)

## What This Does NOT Show

That every TauDEM tool is ported or matches C++ TauDEM on every input. The README lists tools available only in upstream C++ and documents known format differences.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
