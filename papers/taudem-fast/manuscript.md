# TauDEM-fast: a Rust port of TauDEM for hydrologic terrain analysis

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

TauDEM-fast provides pitremove, d8flowdir, aread8, dinfdistdown (including HAND), stream-network and catchment tools and a fused pipeline as one executable, published on PyPI, crates.io and GitHub Releases. The GitHub repository is a fork of `dtarb/TauDEM` and retains the upstream C++ source and licence files. `ras-commander` and `hms-commander` install its wheels by default on supported wheel platforms (Windows x64 and Linux x86_64) and fall back to C++ TauDEM on unsupported platforms or unported tools.

## Where it is

Repository: https://github.com/gpt-cmdr/TauDEM-fast

Commit described: `56da9fc1cb0755bfcef351e2af0322b4c35d5d14` on `main` (https://github.com/gpt-cmdr/TauDEM-fast/tree/56da9fc1cb0755bfcef351e2af0322b4c35d5d14), following tagged release `v0.1.2` (`2c3b4f14671328a59359cb4ff808aeb6a46f10a2`) and adding `THIRD_PARTY_NOTICES.md` and verbatim `licenses/` bundling across Windows x64 and Linux x86_64 release archives and PyPI wheels (`PR #16`). Note: the previously published `v0.1.2` PyPI wheels predated `PR #16`; the updated 15-file notice bundle will ship in the next tagged release.

## How to check it

Test command, copied from `.github/workflows/ci.yml` (`MANIFEST: rust/Cargo.toml`) and the README build section at `56da9fc1cb0755bfcef351e2af0322b4c35d5d14`:

```
cargo test --manifest-path rust/Cargo.toml --locked --release
```

Wheel and release notice bundling tests at `56da9fc1cb0755bfcef351e2af0322b4c35d5d14`:

```
python -I -B -m unittest discover -s tests -p "test_*.py" -v
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

Tests or benchmarks behind the repository's speed, accuracy or parity statements: https://github.com/gpt-cmdr/TauDEM-fast/blob/56da9fc1cb0755bfcef351e2af0322b4c35d5d14/README.md#parity-with-upstream-taudem

Parity: the README section 'Parity with upstream TauDEM' reports output comparisons against C++ TauDEM 5.5.0 (D-infinity delineation) and Windows TauDEM 5.3.7 (StreamNet and D8 end-to-end tests), with linked result files, and documents format differences such as DBF header dates and signed zero on flat D8 slopes. No figure is repeated here and none was re-run.

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, co-author trailers name Claude Opus 5.5 (most), GPT-6.2 Sol (Codex) and Gemini 4 Neon, alongside commits from additional human contributors. The repository ships AGENTS.md, CLAUDE.md and .claude/. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: GPL-3.0-only (from its `LICENSE` and untouched `license.txt` at `56da9fc1cb0755bfcef351e2af0322b4c35d5d14`).

TauDEM is developed by David Tarboton, Utah State University (https://github.com/dtarb/TauDEM), who is credited as its maintainer in the README and first in `THIRD_PARTY_NOTICES.md`. The D-infinity flow-direction method it implements is from Tarboton (1997), 'A new method for the determination of flow directions and upslope areas in grid digital elevation models', Water Resources Research 33(2), 309-319, cited in the README. Upstream TauDEM's `license.txt` grants the GNU General Public License version 3, 2007 (GitHub's licence detector reports no single SPDX identifier for the upstream repository). TauDEM-fast keeps that licence: `rust/Cargo.toml` declares `GPL-3.0-only` and the same `license.txt` carries no 'or any later version' clause. Credit for TauDEM's algorithms belongs to its authors; this submission credits only the port.

Full third-party notices for all 166 compiled runtime dependencies are documented in `THIRD_PARTY_NOTICES.md` (https://github.com/gpt-cmdr/TauDEM-fast/blob/56da9fc1cb0755bfcef351e2af0322b4c35d5d14/THIRD_PARTY_NOTICES.md) and staged under `licenses/` into both Windows x64 and Linux x86_64 release archives and PyPI wheels (`scripts/release/build-wheels.py`, `build-release.ps1`, `build-release.sh`):

- TauDEM (Terrain Analysis Using Digital Elevation Models), David Tarboton, Utah State University: GPL-3.0-only (https://github.com/dtarb/TauDEM)
- taudem-fast-terrio `0.10.1` (CLB Engineering Corporation fork of `opengeos/terrio` at `a2bc99859cba4d97d5412a7c4485eabfda5ab3a4`, Qiusheng Wu and Terrio contributors; crate manifest declares `MIT AND MPL-2.0 AND Apache-2.0`; `TauDEM-fast` compiles with `default-features = false, features = ["geotiff", "parquet"]`, excluding the `MPL-2.0` `pointcloud` module; verbatim `LICENSE` and `NOTICE` bundled under `licenses/taudem-fast-terrio/`): MIT AND MPL-2.0 AND Apache-2.0 (https://github.com/CLB-Engineering-Corporation/terrio)
- terrio-crs `0.3.1` (Qiusheng Wu and Terrio contributors; always-enabled CRS dependency; verbatim MIT `LICENSE` matches `licenses/taudem-fast-terrio/LICENSE`, plus EPSG/PROJ `9.9.0` attribution for `data/datum_anchor_epochs.tsv` in `THIRD_PARTY_NOTICES.md`): MIT (https://crates.io/crates/terrio-crs/0.3.1)
- Compiled Rust dependency binary-distribution notices bundled verbatim under `licenses/` and `THIRD_PARTY_NOTICES.md` Appendix A (`snap 1.1.2` BSD-3-Clause, `lz4_flex 0.14.2` MIT, `arrow`/`parquet 59.3.3` Apache-2.0 + MIT, `brotli 8.0.4` BSD-3-Clause + MIT, `encoding_rs 0.8.44` Apache-2.0/MIT + BSD-3-Clause, `jpeg-encoder 0.7.1` IJG, and `libm 0.2.16` MIT + David Schultz `exp2` BSD-2-Clause): https://github.com/gpt-cmdr/TauDEM-fast/blob/56da9fc1cb0755bfcef351e2af0322b4c35d5d14/THIRD_PARTY_NOTICES.md

## What This Does NOT Show

That every TauDEM tool is ported or matches C++ TauDEM on every input. The README lists tools available only in upstream C++ and documents known format differences.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
