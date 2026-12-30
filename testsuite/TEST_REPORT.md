# Test Report — GRASS 8.6 Local Verification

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

## CI Cross-check

GitHub Actions run `52734188017` (commit `f416204`): **GRASS 8.4 and GRASS 8.6 both
completed successfully**, including `g.extension` installation and the `gunittest` suite.
