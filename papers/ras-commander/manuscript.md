# RAS Commander: an open-source Python library for HEC-RAS automation and HDF results access

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

RAS Commander automates HEC-RAS 6.x and reads HEC-RAS HDF files from Python: project and plan management, plan execution, geometry and results extraction. The README states that it reads HDF through the native Rust engine ras-commander-fast-hdf (published separately, MIT) when it is installed, and falls back to h5py for any read that engine refuses.

## Where it is

Repository: https://github.com/gpt-cmdr/ras-commander

Release described: `v0.125.1`, commit `da77f2973e76eb2098656dddedf49474b3b09361` (https://github.com/gpt-cmdr/ras-commander/tree/v0.125.1).

## How to check it

Test command, copied from .github/workflows/fast-hdf.yml at `v0.125.1`:

```
python -m pip install --only-binary rasterio,scipy . pytest xarray geopandas shapely pyproj rasterio scipy && python -m pytest tests/test_hdf_plan_geometry_information.py tests/test_hdf_mesh_ghost_cells.py tests/test_fast_hdf.py tests/test_fast_hdf_pmtiles_columnar.py tests/test_hdf_result_view.py tests/test_hdf_results_mesh.py tests/test_hdf_mesh_cell_polygon_diagnostics.py tests/rust_engine_bridge/panic_guard_test.py tests/rust_engine_bridge/in_call_rewrite_test.py -q
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

The upstream CITATION.cff and paper/paper.md at v0.125.1 list an ORCID iD whose check digit is invalid. This submission uses the author's ORCID iD as the author supplied it; the upstream files should be corrected.

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, many carry co-author trailers naming Claude Opus 5.5 and Claude Sonnet 5.5. The README describes the project as developed with large language models and names Claude Code and Codex as its production agent harnesses; the repository ships AGENTS.md, CLAUDE.md, .claude/, .codex/ and .agents/ instruction files. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: MIT (from its LICENSE file at `v0.125.1`).

No vendored third-party source was found at the top level of the repository. Dependencies are installed from PyPI under their own licences.

## What This Does NOT Show

That results produced through the library are correct for a given project. The library automates HEC-RAS; it does not replace engineering review of the model or its results.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
