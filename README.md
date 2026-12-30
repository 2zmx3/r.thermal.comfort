# r.thermal.comfort

[![Test / GRASS 8.4 & 8.6](https://github.com/2zmx3/r.thermal.comfort/actions/workflows/test.yml/badge.svg)](https://github.com/2zmx3/r.thermal.comfort/actions/workflows/test.yml)

**GRASS GIS native urban outdoor thermal comfort mapping** — from DSM and
meteorology to MRT, UTCI, and tree/shade cooling effects (ΔUTCI).

GRASS GIS 原生「城市室外热舒适度」制图插件：从 DSM 与气象数据出发，计算平均辐射温度
（MRT）与通用热气候指数（UTCI），并支持「加树 / 加遮阳」情景对比，直接输出降温幅度（ΔUTCI）。

| Item | Value |
| --- | --- |
| Platform | GRASS GIS 8.4+ (developed against 8.6 docs) |
| Language | Python 3 + `grass.script` + NumPy (bundled with GRASS) |
| Runtime dependencies | **Zero extra pip packages** |
| License | GPL-2.0-or-later |
| Version | 0.1.0 |

---

## Why this module / 定位与优势

GRASS already provides the *parts* (`r.sun`, `r.horizon`, `r.skyview`, `r.bioclim`),
but no native module turns them into human-centered thermal stress and
intervention analysis. SOLWEIG does this in the UMEP/QGIS ecosystem with heavier
dependencies; `r.thermal.comfort` keeps the whole chain inside GRASS:

```
DSM + landcover + Ta/RH/v + date/time
        │
        ├─ r.horizon ──► SVF (Zaksek 2011)
        ├─ r.sun (mode 1) ──► beam / diffuse / reflected irradiance [W/m²]
        │
        ▼
    MRT (ISO 7726 / Thorsson 2007 view-factor balance)
        │
        ▼
    UTCI (Bröde et al. 2012 6th-order polynomial) + 10-level stress classes
        │
        └─ [scenario_trees] ─► rebuild DSM/SVF/shadows ─► ΔUTCI + shade mask
```

![Processing chain](docs/images/workflow.svg)

## Install / 安装

**Linux / macOS** (GitHub repository URL or local source directory):

```bash
g.extension extension=r.thermal.comfort \
  url=https://github.com/2zmx3/r.thermal.comfort
```

For local development:

```bash
g.extension extension=r.thermal.comfort url=/path/to/r.thermal.comfort
```

**Windows**: `g.extension` on MS-Windows accepts only a ZIP URL (not a source
directory or plain GitHub URL). The ZIP must use the standard GRASS addon
layout: `bin/r.thermal.comfort.bat`, `scripts/r.thermal.comfort.py`, and
`docs/html/r.thermal.comfort.html`. Then run:

```bash
g.extension extension=r.thermal.comfort url=/path/to/r.thermal.comfort.zip
```

where `bin/r.thermal.comfort.bat` contains:
`@"%GRASS_PYTHON%" "%GRASS_ADDON_BASE%/scripts/r.thermal.comfort.py" %*`

**Optional addon**: `svf_method=r.skyview` requires `g.extension extension=r.skyview`.
The default `svf_method=horizon` uses only GRASS core modules.

## Quick start / 快速开始

A one-click demo with a synthetic 120 m urban block is included in `examples/`:

```bash
sh examples/run_demo.sh
```

Or run it on your own data inside a metric GRASS location:

```bash
g.region raster=city_dsm
r.thermal.comfort dsm=city_dsm landcover=lc \
  temperature=32.5 relative_humidity=60 wind_speed=1.5 \
  date=2026-07-15 time=14:00 \
  output=utci_1400 mrt_output=mrt_1400 stress_output=stress_1400 \
  scenario_trees=new_trees tree_height=7 \
  delta_output=dutci_trees shade_output=shade_trees
```

`delta_output` is `UTCI_baseline - UTCI_scenario`, so **positive values mean
cooling**. `stress_output` contains integer classes 1–10 (1 = extreme cold
stress, 6 = no thermal stress, 10 = extreme heat stress), already styled with
the standard UTCI color palette.

Full parameter reference and method equations: [`r.thermal.comfort.md`](r.thermal.comfort.md).

## Method notes / 方法学要点

* **Sky view factor**: `SVF = 1 - mean(sin(max(gamma_i, 0)))` over horizon
  elevation angles from `r.horizon` (Zaksek et al. 2011, Eq. 4; same relation
  as `r.skyview`). Six-directional human angle factors are `F_sky = 0.06·SVF`,
  `F_built = 0.06·(1−SVF) + 0.88`, `F_ground = 0.06` (0.22 per lateral
  direction, 0.06 up/down).
* **Radiation**: `r.sun` **mode 1** computes instantaneous irradiance [W/m²]
  at the requested date/time with terrain shading enabled, using slope and
  aspect from `r.slope.aspect`. Ground albedo is passed as `albedo` (land-cover
  raster) or `albedo_value=default_albedo` (no land cover), so `refl_rad` uses
  the same albedo as the surface energy balance and MRT. The concept draft
  mentioned mode 2, but mode 2 integrates sunrise-to-sunset energy [Wh/m²/day]
  and cannot represent a single analysis hour.
* **Surface temperature**: uses `lst` when provided, otherwise a simplified
  energy balance `T_g = T_a + (1−a_g)·(I_beam+I_diff)/(5.7+3.8v+4εσT_aK³)`.
* **MRT**: six-directional long-wave balance plus absorbed short-wave radiation
  with human absorptivity 0.70, emissivity 0.97, and projection factors 0.28
  (cylinder beam, Holmer et al. 2015) / 0.50 (hemispherical diffuse and reflected).
* **UTCI**: embedded official 211-term polynomial (Bröde et al. 2012); wind
  speed is prescribed at 10 m (UTCI standard), no CFD is performed.
* **Applicability**: `T_a ∈ [−50, 50] °C`, `MRT−T_a ∈ [−30, 70] K`,
  `v ∈ [0.5, 17] m/s`, `RH ∈ [5, 100] %`, vapour pressure ≤ 50 hPa. Cells
  outside the domain trigger a warning.
* **Scope**: 1–2 m DSM recommended for street-canyon studies. This is a
  simplified operational model, not a full 3D radiative transfer solver;
  validate against SOLWEIG or field measurements before policy use.

## Testing / 测试

```bash
# Inside GRASS (or CI with grass --tmp-location EPSG:32633 --exec ...)
python testsuite/test_r_thermal_comfort.py
```

The test suite covers:

* UTCI polynomial cross-check against `pythermalcomfort` (test-only dependency),
* 10-level thermal stress classification and applicability domain,
* MRT physical sanity (sunlit vs. shaded street canyon, six-directional view
  factors),
* parameter parsing, color rules and `r.sun` albedo/terrain argument wiring,
* end-to-end GRASS runs on the bundled synthetic dataset (UTCI, MRT, stress,
  ΔUTCI, shade mask) with and without land cover, verified with
  `grass.gunittest`.

GitHub Actions CI runs the suite on GRASS 8.4 and 8.6.

## Roadmap / 路线图

| Module | Purpose | Stage |
| --- | --- | --- |
| `r.thermal.comfort` | Full chain + scenario comparison | v0.1 (this release) |
| `r.thermal.utci` | Standalone MRT raster → UTCI | v0.2 |
| `r.thermal.scenario` | Multi-hour loop & comfort-hour statistics | v0.3 |
| `r.thermal.equity` | Population vulnerability overlay | Future |

## Cite / 引用

See [`CITATION.cff`](CITATION.cff). The UTCI method should be cited as
Bröde et al. (2012), *Int J Biometeorol* 56:481–494.

## License / 许可

GPL-2.0-or-later. See [`LICENSE`](LICENSE).
