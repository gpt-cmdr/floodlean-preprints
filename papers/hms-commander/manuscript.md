# HMS Commander: an open-source Python library for HEC-HMS automation

Author: William M. Katzenmeyer, P.E., C.F.M. (ORCID 0009-0009-3288-8204), CLB Engineering Corporation.

## What it does

hms-commander automates HEC-HMS: simulation execution and results extraction, DSS operations for passing HEC-HMS hydrographs to HEC-RAS boundary conditions, Atlas 14, frequency-storm and SCS-type storm generation, and AORC and grid helpers. Its README carries a 'Beta Software - Engineering Oversight Required' notice and states that licensed engineers must verify all outputs. At `v0.6.1` and `6ffe92fc`, the default HEC Monolith DSS backend requires Java 8 or later and `pyjnius`; supported DSS operations can alternatively use the optional pure-Rust `ras-commander-fast-dss` backend without Java (see `docs/user_guide/dss_native_backend.md`: https://github.com/gpt-cmdr/hms-commander/blob/6ffe92fc365857765e4a0f5741cb874656936fb2/docs/user_guide/dss_native_backend.md).

## Where it is

Repository: https://github.com/gpt-cmdr/hms-commander

Commit described: `6ffe92fc365857765e4a0f5741cb874656936fb2` on `main` (https://github.com/gpt-cmdr/hms-commander/tree/6ffe92fc365857765e4a0f5741cb874656936fb2), following tagged release `v0.6.1` (`77c65bdc554ae974d5e52826274f531ebe206098`) and adding root `THIRD_PARTY_NOTICES.md` with PEP 639 sdist/wheel license bundling (`PR #73`).

## How to check it

General test recipe from `.github/workflows/native-dss.yml` at `6ffe92fc365857765e4a0f5741cb874656936fb2` (https://github.com/gpt-cmdr/hms-commander/blob/6ffe92fc365857765e4a0f5741cb874656936fb2/.github/workflows/native-dss.yml; the CI native-backend job additionally sets `HMS_COMMANDER_DSS_BACKEND=native` and `HMS_COMMANDER_TEST_OFFLINE=1` and checks JUnit pass thresholds):

```
python -m pip install -e ".[dss,gis,aorc]" pytest matplotlib && python -m pytest tests -p no:cacheprovider -q -rs
```

No test, benchmark or parity check was re-run for this submission; results stated in the linked documents are the repository's own.

## How it was built

Built with substantial LLM coding assistance under the author's direction. Of the 100 most recent commits on the default branch, most carry co-author trailers naming Claude Opus 5.5 (and a few Claude Sonnet 5.5). The README describes an LLM-forward development approach; the repository ships AGENTS.md, CLAUDE.md, .claude/, .codex/ and .agents/ instruction files. Changes are checked by the repository's continuous-integration tests and by the author before release. AI assistance is disclosed here as a fact about the work, not as a measure of its quality.

## Licence and third-party code

Licence of the repository: MIT (from its `LICENSE` file at `6ffe92fc365857765e4a0f5741cb874656936fb2`).

Adapted third-party code and verbatim upstream MIT license notices are documented in root `THIRD_PARTY_NOTICES.md` (https://github.com/gpt-cmdr/hms-commander/blob/6ffe92fc365857765e4a0f5741cb874656936fb2/THIRD_PARTY_NOTICES.md), which is shipped in both sdist and wheel distributions via PEP 639 `license-files` in `pyproject.toml`:

- HEC-Vortex (`v1.1.0`; grid metadata, cell positioning, and write sequence mirrored in `hms_commander/dss/hms_dss_grid.py` from `DssUtil.java` and `DssDataWriter.java`): MIT (https://github.com/HydrologicEngineeringCenter/Vortex/blob/v1.1.0/LICENSE.md)
- dssrip2 (HEC Monolith dependency entries transcribed from `requirements.yaml` in `hms_commander/dss/_hec_monolith.py`): MIT (https://github.com/mkoohafkan/dssrip2/blob/master/LICENSE.md)
- RAS Commander (shared architecture and DSS utilities): MIT (https://github.com/gpt-cmdr/ras-commander/blob/60f99ba4fd80aab9400ef6556c43f01c536f3848/LICENSE)
- HEC-HMS 4.13 bundled SCS pattern data (documented in `THIRD_PARTY_NOTICES.md` with link to HEC-HMS 4.13 Terms and Conditions of Use; redistribution status noted as unverified by this submission): https://www.hec.usace.army.mil/confluence/hmsdocs/hmsum/4.13/terms-and-conditions-of-use

Runtime library dependencies are installed from PyPI under their own licences.

## What This Does NOT Show

That the library has been tested on production watersheds. Its README states that many workflows have only been tested with HEC-HMS example projects.

Experimental open-source research software. It has not been reviewed, approved or accepted by FEMA, USACE or any other agency, and it carries no P.E. seal; posting it here is not a P.E. seal either. Do not use it as the sole basis for a design, regulatory or safety decision: a qualified engineer must check every result against the source model and established practice.
