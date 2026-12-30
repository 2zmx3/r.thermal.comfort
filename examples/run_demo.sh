#!/usr/bin/env sh
# One-click demonstration of r.thermal.comfort on a synthetic 120 m urban block.
#
# Prerequisites:
#   - GRASS GIS 8.4+ on PATH
#   - r.thermal.comfort installed, e.g.
#       g.extension extension=r.thermal.comfort url=/path/to/r.thermal.comfort
#
# Usage: sh run_demo.sh

set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
TMP_SCRIPT=$(mktemp)
trap 'rm -f "$TMP_SCRIPT"' EXIT

cat > "$TMP_SCRIPT" <<'EOF'
set -eu
DATA_DIR="$1"

g.region n=120 s=0 e=120 w=0 res=2
r.in.ascii input="$DATA_DIR/sample_dsm.asc" output=city_dsm --overwrite
r.in.ascii input="$DATA_DIR/sample_landcover.asc" output=lc --overwrite
r.in.ascii input="$DATA_DIR/sample_trees.asc" output=new_trees --overwrite

r.thermal.comfort dsm=city_dsm landcover=lc \
    temperature=32.5 relative_humidity=60 wind_speed=1.5 \
    date=2026-07-15 time=14:00 \
    output=utci_1400 mrt_output=mrt_1400 stress_output=stress_1400 \
    svf_output=svf \
    scenario_trees=new_trees tree_height=7 \
    delta_output=dutci_trees shade_output=shade_trees \
    scenario_utci_output=utci_trees --overwrite

echo "--- Baseline UTCI statistics [deg C] ---"
r.univar map=utci_1400
echo "--- Tree scenario cooling (delta UTCI) [deg C] ---"
r.univar map=dutci_trees
echo "--- Newly shaded cell count ---"
r.univar map=shade_trees
EOF

grass --tmp-location EPSG:32633 --exec sh "$TMP_SCRIPT" "$SCRIPT_DIR"
