#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a small synthetic urban block dataset for r.thermal.comfort.

Produces three GRASS ASCII raster maps (2 m resolution, 120 m x 120 m):
  * sample_dsm.asc        - DSM with buildings and existing tree canopies [m]
  * sample_landcover.asc  - land cover classes (1 building, 2 paved, 3 grass,
                            4 tree canopy, 5 water)
  * sample_trees.asc      - binary mask of a newly planted row of street trees

Only the Python standard library is used. Import with r.in.ascii.
"""

import math
import os

NCOLS = 60
NROWS = 60
RES = 2.0

# Buildings: (xmin, xmax, ymin, ymax, height)
BUILDINGS = (
    (8, 32, 18, 44, 18.0),
    (8, 32, 74, 100, 22.0),
    (76, 104, 30, 56, 16.0),
    (76, 104, 76, 102, 20.0),
)

# Existing trees: (cx, cy, radius, height)
EXISTING_TREES = (
    (20, 70, 3.5, 6.0),
    (48, 70, 3.5, 6.0),
    (94, 70, 3.5, 6.0),
    (60, 14, 4.0, 6.5),
)

# Scenario: a new row of street trees along the southern side of the street
NEW_TREES = tuple((x, 46, 3.2, 7.0) for x in range(12, 112, 10))


def cell_center(col, row):
    """Cell center coordinates; row 0 is the northernmost row."""
    x = (col + 0.5) * RES
    y = (NROWS - row - 0.5) * RES
    return x, y


def build_grids():
    dsm = []
    landcover = []
    trees = []
    for row in range(NROWS):
        dsm_row = []
        lc_row = []
        tree_row = []
        for col in range(NCOLS):
            x, y = cell_center(col, row)
            elev = 0.0
            lc = 3  # grass / soil by default

            # East-west street and crossing avenue
            if 48 <= y <= 66 or 56 <= x <= 70:
                lc = 2  # paved road

            # Small water pond in the south-west corner
            if 4 <= x <= 24 and 4 <= y <= 14:
                lc = 5
                elev = -0.2

            for xmin, xmax, ymin, ymax, height in BUILDINGS:
                if xmin <= x <= xmax and ymin <= y <= ymax:
                    elev = max(elev, height)
                    lc = 1

            for cx, cy, radius, height in EXISTING_TREES:
                dist = math.hypot(x - cx, y - cy)
                if dist <= radius:
                    crown = height * math.sqrt(max(0.0, 1.0 - (dist / radius) ** 2))
                    if crown > elev:
                        elev = crown
                        lc = 4

            new_crown = 0
            for cx, cy, radius, height in NEW_TREES:
                if math.hypot(x - cx, y - cy) <= radius:
                    new_crown = 1
                    break

            dsm_row.append("%.2f" % elev)
            lc_row.append(str(lc))
            tree_row.append(str(new_crown))
        dsm.append(dsm_row)
        landcover.append(lc_row)
        trees.append(tree_row)
    return dsm, landcover, trees


def write_grass_ascii(path, rows):
    header = (
        "north: %.1f\nsouth: %.1f\neast: %.1f\nwest: %.1f\nrows: %d\ncols: %d\n"
        % (NROWS * RES, 0.0, NCOLS * RES, 0.0, NROWS, NCOLS)
    )
    body = "\n".join(" ".join(row) for row in rows) + "\n"
    with open(path, "w", encoding="ascii") as stream:
        stream.write(header + body)


def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    dsm, landcover, trees = build_grids()
    write_grass_ascii(os.path.join(out_dir, "sample_dsm.asc"), dsm)
    write_grass_ascii(os.path.join(out_dir, "sample_landcover.asc"), landcover)
    write_grass_ascii(os.path.join(out_dir, "sample_trees.asc"), trees)
    print("Generated sample_dsm.asc, sample_landcover.asc, sample_trees.asc in", out_dir)


if __name__ == "__main__":
    main()
