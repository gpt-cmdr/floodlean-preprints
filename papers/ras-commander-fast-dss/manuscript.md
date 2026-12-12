# ras-commander-fast-dss: a native Rust HEC-DSS engine and gridded-data importer

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

The engine reads and writes DSS6 and DSS7 catalogs, regular and irregular time series, paired data, grids, and location records, and writes profile records on DSS7 (at `v0.2.0`, `tests/python/test_write_profile_location.py` requires refusal of profile writes on DSS6, and unconfirmed DSS6 irregular-pattern writes require explicit opt-in as documented in `README.md` at `v0.2.0`: https://github.com/gpt-cmdr/ras-commander-fast-dss/blob/v0.2.0/README.md). Its `dss-vortex` crate imports GRIB2, NCEP Stage IV GRIB1, NetCDF, GeoTIFF/ASCII rasters, PRISM BIL and ZIP packages, SNODAS and Zarr v2 into DSS grids. Its understanding of the format comes from reading the public HEC-DSS source at tag 7-IU-15; NOTICE states that no HEC code is copied or linked.

## Where it is

Repository: https://github.com/gpt-cmdr/ras-commander-fast-dss

Release described: `v0.2.0`, commit `b0615c4045f69315dc8ef9f81d1c7dc14e5d6535` (https://github.com/gpt-cmdr/ras-commander-fast-dss/tree/v0.2.0).

## How to check it

Test command, copied from .github/workflows/ci.yml at `v0.2.0`:

```
cargo test --locked --workspace --exclude ras-commander-fast-dss-py
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

Tests or benchmarks behind the repository's speed, accuracy or parity statements: https://github.com/gpt-cmdr/ras-commander-fast-dss/tree/v0.2.0/benchmarks

Benchmark: `benchmarks/bench_public.py` (https://github.com/gpt-cmdr/ras-commander-fast-dss/blob/v0.2.0/benchmarks/bench_public.py) is the reproducible synthetic and public-fixture benchmark; committed parity fixtures live under `tests/`. Separate production-corpus timing observations mentioned in the upstream README use private inputs and are upstream-reported and unverified by this submission. No timing figure is repeated here.

Companion Lean pack: domains/calendar_hinnant_l1code in gpt-cmdr/floodproofs proves theorems in Lean 4 about Rust code machine-extracted (Charon and Aeneas) from a byte-identical copy of crates/dss-core/src/time.rs at commit b0615c40, which is the v0.2.0 tag pinned here, together with the civil-date code of ras-commander-fast-hdf. Its own status line is HYPOTHESIS: Tier A CI and a cross-family audit are still pending. It covers only the extracted calendar and HEC-time functions, not the DSS reader or writer.

Companion proof pack: https://github.com/gpt-cmdr/floodproofs/tree/e2d0ae9a834db79e1ae60965700f38869870d956/domains/calendar_hinnant_l1code

## How it was built

Built with substantial LLM coding assistance under the author's direction. Commits on the default branch carry co-author trailers naming Claude Opus 5.5, and the repository ships an AGENTS.md agent instruction file. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: MIT (from its LICENSE file at `v0.2.0`).

The repository LICENSE is MIT. The dss-vortex and dss-py crates, and the Python wheel, declare MIT AND BSD-3-Clause because they port BSD-3-Clause code (AOCL-LibM, NetCDF-Java rules). NOTICE and THIRD_PARTY_NOTICES.md reproduce every upstream notice.

- AOCL-LibM (AMD), commit 29fd054f: BSD-3-Clause
- ARM optimized-routines pow, commit 2ee4b0d4: MIT OR Apache-2.0 WITH LLVM-exception
- PROJ 7.2.0 projection formulas: MIT
- GDAL 3.2.1 warp kernels and transformer logic: MIT
- HEC-Vortex 1.1.0 behaviour and five test files: MIT
- NetCDF-Java 5.5.3 rules: BSD-3-Clause
- hdf5-reader and netcdf-reader 0.12.1 (netcdf-rust), vendored with local changes: MIT OR Apache-2.0 (https://github.com/roteiro-gis/netcdf-rust)

## What This Does NOT Show

That it reads or writes every DSS record exactly as HEC software does. Its README and NOTICE state that the project is not affiliated with, endorsed by or supported by HEC or USACE.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
