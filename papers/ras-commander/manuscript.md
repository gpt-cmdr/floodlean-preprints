# RAS Commander: an open-source Python library for HEC-RAS automation and HDF results access

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

RAS Commander automates HEC-RAS 6.x and reads HEC-RAS HDF files from Python: project and plan management, plan execution, geometry and results extraction. The README states that it reads HDF through the native Rust engine ras-commander-fast-hdf (published separately, MIT) when it is installed, and falls back to h5py for any read that engine refuses.

## Where it is

Repository: https://github.com/gpt-cmdr/ras-commander

Commit described: `824b5c159e001bddd22095307132a54fbf768682` on `main` (https://github.com/gpt-cmdr/ras-commander/tree/824b5c159e001bddd22095307132a54fbf768682), following tagged release `v0.125.1` (`da77f2973e76eb2098656dddedf49474b3b09361`) and adding root `THIRD_PARTY_NOTICES.md`, sdist/wheel license bundling (`PR #1031`), and corrected citation metadata (`CITATION.cff`, `PR #1026`).

## How to check it

Shortened test recipe from `.github/workflows/fast-hdf.yml` lines 102-146 at `824b5c159e001bddd22095307132a54fbf768682` (https://github.com/gpt-cmdr/ras-commander/blob/824b5c159e001bddd22095307132a54fbf768682/.github/workflows/fast-hdf.yml; CI uses Python 3.12 and checks for a compatible native wheel):

```
python -m pip install --only-binary rasterio,scipy . pytest xarray geopandas shapely pyproj rasterio scipy && python -m pytest tests/test_hdf_plan_geometry_information.py tests/test_hdf_mesh_ghost_cells.py tests/test_fast_hdf.py tests/test_fast_hdf_pmtiles_columnar.py tests/test_hdf_result_view.py tests/test_hdf_results_mesh.py tests/test_hdf_mesh_cell_polygon_diagnostics.py tests/rust_engine_bridge/panic_guard_test.py tests/rust_engine_bridge/in_call_rewrite_test.py -q
```

Notice and citation regression tests at `824b5c159e001bddd22095307132a54fbf768682`:

```
python -m pytest tests/test_third_party_notices.py tests/test_citation_metadata.py -q
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, many carry co-author trailers naming Claude Opus 5.5 and Claude Sonnet 5.5, alongside Codex co-author trailers and commits from additional human contributors. The README describes the project as developed with large language models and names Claude Code and Codex as its production agent harnesses; the repository ships AGENTS.md, CLAUDE.md, .claude/, .codex/ and .agents/ instruction files. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: MIT (from its `LICENSE` file at `824b5c159e001bddd22095307132a54fbf768682`).

All adapted third-party code and verbatim upstream license notices are documented in root `THIRD_PARTY_NOTICES.md` (https://github.com/gpt-cmdr/ras-commander/blob/824b5c159e001bddd22095307132a54fbf768682/THIRD_PARTY_NOTICES.md), which is shipped in both sdist (`MANIFEST.in`) and wheel (`setup.py` `license_files`, requiring `setuptools>=77`):

- RAS2FIM-2D Step 05 (adapted in `ras_commander/fim/{_aoi,_engine,_prepare,_products}.py`; Andy Carter, PE, Center for Water and the Environment, The University of Texas at Austin): BSD-3-Clause (https://github.com/gpt-cmdr/ras-commander/blob/824b5c159e001bddd22095307132a54fbf768682/ras_commander/fim/THIRD_PARTY_NOTICES.md)
- fema-ffrd/rashdf (incorporated and adapted across `ras_commander/hdf/`): MIT (https://github.com/fema-ffrd/rashdf)
- pyHMT2D (adapted HDF utilities, Xiaofeng Liu, Penn State): MIT (https://github.com/psu-efd/pyHMT2D)
- pydsstools (Gyan Basyal; DSS architecture reference): MIT (https://github.com/gyanz/pydsstools)
- rivia (Gyan Basyal / WEST Consultants, Inc.; source of the `StoreAllMaps` approach in `RasProcess` and conceptual basis for `HdfResultsQuery`; Apache-2.0 license and upstream `NOTICE` reproduced in `THIRD_PARTY_NOTICES.md`, used with explicit author permission): Apache-2.0 (https://github.com/gyanz/rivia/blob/a7b9a211b62df5ef45d58154489935fe09a0c5ad/LICENSE)
- dssrip2 (Michael Koohafkan et al.; HEC Monolith dependency table adapted in `ras_commander/dss/_hec_monolith.py`; full MIT `LICENSE.md` reproduced in `THIRD_PARTY_NOTICES.md`): MIT (https://github.com/mkoohafkan/dssrip2/blob/0c6911207c/LICENSE.md)
- FunkShuns (Sean Micek; `unByte` helper adapted as `RasUtils.decode_byte_strings` in `ras_commander/RasUtils.py`; PyPI `funkshuns 0.1.2` ships no license file; adapted and redistributed with explicit author permission documented in `THIRD_PARTY_NOTICES.md` and `ras_commander/RasUtils.py`): Author permission (https://github.com/gpt-cmdr/ras-commander/blob/824b5c159e001bddd22095307132a54fbf768682/THIRD_PARTY_NOTICES.md)

Runtime library dependencies are installed from PyPI under their own licences.

## What This Does NOT Show

That results produced through the library are correct for a given project. The library automates HEC-RAS; it does not replace engineering review of the model or its results.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
