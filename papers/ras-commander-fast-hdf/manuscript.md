# ras-commander-fast-hdf: a native Rust reader for HEC-RAS HDF files

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

The crate reads HEC-RAS HDF files (plan results, geometry, terrain and land-cover sidecars) and builds the Python wheel that ras-commander installs on Windows x64, Linux x64 and macOS arm64. In ras-commander's default 'auto' mode the native path is used only where it is qualified, and any read it refuses goes to h5py.

## Where it is

Repository: https://github.com/gpt-cmdr/ras-commander-fast-hdf

Release described: `v0.5.2`, commit `5fbe074a7d0964aa6e7be33bc681cca0aa669843` (https://github.com/gpt-cmdr/ras-commander-fast-hdf/tree/v0.5.2).

## How to check it

Test command, copied from .github/workflows/ci.yml and docs/testing.md at `v0.5.2`:

```
cargo test --locked --no-default-features --features catalog,hdf,mesh,results
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

Tests or benchmarks behind the repository's speed, accuracy or parity statements: https://github.com/gpt-cmdr/ras-commander-fast-hdf/blob/v0.5.2/docs/testing.md

Test data: docs/testing.md at v0.5.2 points to the public HEC-RAS HDF test corpus, gpt-cmdr/ras-hdf-test-corpus tag v1.0.1. That release is archived on Zenodo as 'HEC-RAS HDF Test Corpus 1.0.1' under CC0-1.0, DOI 10.5281/zenodo.23641996 (https://doi.org/10.5281/zenodo.23641996).

Companion Lean pack: domains/calendar_hinnant_l1code in gpt-cmdr/floodproofs proves theorems in Lean 4 about Rust code machine-extracted (Charon and Aeneas) from this crate's src/hdf/time.rs civil-date functions, and from the HEC time base of ras-commander-fast-dss. Its own status line is HYPOTHESIS: Tier A CI and a cross-family audit are still pending. The pack pins fast-hdf commit 7e9428b3, not v0.5.2. A diff of src/hdf/time.rs between that commit and v0.5.2 shows one changed line (341, a module path), outside the extracted line ranges (20, 43-54, 61-93, 132-138, 156). The pack makes no claim about the HDF reader as a whole.

Companion proof pack: https://github.com/gpt-cmdr/floodproofs/tree/e2d0ae9a834db79e1ae60965700f38869870d956/domains/calendar_hinnant_l1code

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, most carry co-author trailers naming Claude Opus 5.5 (one names Claude Fable 5.1). The repository ships AGENTS.md and CLAUDE.md. Its history also records commits co-authored by another human contributor. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: MIT (from its LICENSE file at `v0.5.2`).

The repository LICENSE is MIT. Cargo.toml declares the crate as MIT AND ISC because it embeds modified freestiler-core source; THIRD-PARTY-NOTICES.md lists every linked crate and bundled C library.

- freestiler-core (embedded source, modified): MIT AND ISC (https://github.com/walkerke/freestiler)
- hdf5-reader and hdf5-core 0.12.1 (netcdf-rust): MIT OR Apache-2.0 (https://github.com/roteiro-gis/netcdf-rust)
- zstd C library, bundled by zstd-sys (BSD-3-Clause elected): BSD-3-Clause OR GPL-2.0 (https://github.com/facebook/zstd)

## What This Does NOT Show

That every HEC-RAS HDF file reads identically. The repository states identity with h5py for the qualified methods and files only; this submission did not re-run those checks.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
