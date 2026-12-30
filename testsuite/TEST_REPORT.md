# Test Report — GRASS 8.6 Local & Dual-Version CI Verification

Date: 2026-12-30
Commit: `f416204`

## Environment

| Item | Value |
| --- | --- |
| OS | Windows |
| GRASS GIS | 8.6.0 (conda-forge, environment `grass86`) |
| Location | Temporary metric location `EPSG:32633` |
| Command | `conda run -n grass86 grass --tmp-project EPSG:32633 --exec python testsuite/test_r_thermal_comfort.py -v` |

## Result

```
Ran 11 tests in 47.189s
OK
```

| Test | Category | Result |
| --- | --- | --- |
| `test_utci_matches_pythermalcomfort` | Numerical core (3240 grid points, < 1e-6 C) | ok |
| `test_utci_known_reference_values` | Numerical core | ok |
| `test_applicability_domain` | Numerical core | ok |
| `test_stress_classes` | Numerical core | ok |
| `test_mrt_sunlit_vs_shaded` | Numerical core | ok |
| `test_surface_temperature_and_sky` | Numerical core | ok |
| `test_wind_speed_clamping` | Numerical core | ok |
| `test_color_rules` | Numerical core | ok |
| `test_parsers` | Numerical core | ok |
| `test_full_chain_with_scenario` | GRASS call-chain mock | ok |
| `test_baseline_and_scenario` | Real GRASS end-to-end | ok |

The end-to-end test exercises the complete chain with real GRASS modules:
`r.horizon` -> SVF -> `r.sun` (mode 1) -> MRT -> UTCI -> tree-canopy scenario -> delta UTCI,
including color table assignment (`r.thermal.comfort finished successfully.`).

Note: `WARNING: Concurrent mapset locking is not supported on Windows` is a platform
informational message from GRASS and does not affect the test outcome.

## GitHub Actions Dual-Version Cross-check

Run: `52734188017` (`test`, commit `f416204`, branch `main`, 2026-12-30 10:48:46Z - 10:54:02Z)
Conclusion: **success** — https://github.com/2zmx3/r.thermal.comfort/actions/runs/52734188017

| Step | GRASS 8.4 (job `163211000653`) | GRASS 8.6 (job `163211000180`) |
| --- | --- | --- |
| Set up job | success | success |
| Checkout | success | success |
| Set up conda | success | success |
| Install GRASS GIS and test dependencies | success | success |
| Verify `g.extension` installation from repository root | success (`Makefile`) | success (`CMakeLists.txt`) |
| Run `gunittest` suite | success | success |
| Post Set up conda / Post Checkout / Complete job | success | success |
| Job conclusion | **success** (10:48:53Z - 10:50:27Z, 94 s) | **success** (10:48:53Z - 10:54:02Z, 309 s) |

Both versions ran the same matrix workflow on `ubuntu-latest` with conda-forge
`grass=8.4.*` / `grass=8.6.*`, Python 3.11, `numpy`, and `pythermalcomfort`.
GRASS 8.4 installs the addon via `Makefile`; GRASS 8.6 installs it via the
`CMakeLists.txt` `build_addon` target (with a direct-install fallback in CI).
The local Windows GRASS 8.6 result above is therefore independently confirmed on
Linux for both supported GRASS versions.

## Follow-up after OSGeo review (uploaded)

Date: 2026-12-30 22:15 GMT+8 (local work), uploaded 22:20-22:30 GMT+8 as
`b68360e` on `2zmx3/r.thermal.comfort` main and `835b6b2` on the official PR
branch, with a follow-up PR comment `issuecomment-8224075125`.

Fixes addressing the four review remarks were already pushed (`a0b533b`,
`dcc776a`, fork `c119b6e` / `4cae605`). CI run `52764929071` (commit `dcc776a`)
completed **success** on both GRASS 8.4 and 8.6 jobs.

Additional local hardening (review remark 4, ground-reflected radiation):

* `compute_radiation()` now always passes the same albedo to `r.sun` that is
  used by the surface energy balance and MRT: `albedo` for the land-cover
  raster, or `albedo_value=default_albedo` when no land cover is supplied.
* `r.slope.aspect` explicitly requests `format=degrees` (matches what `r.sun`
  expects in 8.4/8.6).
* Manual (`.md` and `.html`) documents both albedo paths and clarifies that
  ground-reflected radiation is outgoing and therefore excluded from the
  surface energy balance.
* Range validation for `default_albedo` and `tree_albedo` (0-1) in `main()`,
  with `default_albedo` reused for `parse_albedo_table()` and `albedo_value`;
  manual parameter descriptions updated accordingly.
* New tests: `test_r_sun_albedo_and_terrain_wiring` (argument wiring for both
  albedo paths), `test_no_landcover_albedo_value` (real GRASS end-to-end run
  without land cover), plus assertions in the call-chain mock and an invalid
  albedo entry case in `test_parsers`.

Local verification (this working tree, not yet uploaded):

| Check | Result |
| --- | --- |
| `python testsuite/test_r_thermal_comfort.py -v` | 12 tests OK (numerical core + call-chain mock) |
| GRASS 8.6 gunittest, `EPSG:32633` | 14 tests OK in 66.768 s |
| `r.sun` log, land-cover case | `Using albedo map ...`, `Using slope map`, `Using aspect map` |
| `r.sun` log, no-land-cover case | `Using albedo constant: 0.350000`, `Using slope map`, `Using aspect map` |
| Official PR directory (`ruff check`, `ruff format --check`) | all pass (3 files) |
| Official PR directory local unittest | 12 tests OK |

Post-upload CI: run `52770281137` (commit `b68360e`) completed **success** on
both GRASS 8.4 and 8.6 jobs. The official fork PR CI (check-runs: 0) still
requires maintainer approval before it starts.
