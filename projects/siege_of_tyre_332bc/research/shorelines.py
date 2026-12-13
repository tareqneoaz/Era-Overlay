"""Dated shorelines of Tyre for the drawn sea chart (engine/chart.py).

Today's coast is measured, not drawn: the water mask of one cloud-free Copernicus Sentinel-2 scene
(S2C_36SYB_20261110, 10 m; NDWI = (B03 - B08) / (B03 + B08) > 0, the sea = the largest connected water body),
reprojected to longitude/latitude in gis/chart_today.npz.

**The 332 BC coast is PROVISIONAL** (13 Dec 2026): drawn from the ancient strait width (four stades, about 700-750 m;
Diodorus 17.40.4, Curtius 4.2.7) and today's island head, until the owner sends the published reconstructions
(Marriner et al. 2007, PNAS; Brocard et al. 2024, Quaternary Science Reviews). Then the two lines below
(ISLAND_EAST, MAINLAND_332) and the bank outline are redrawn from those maps. The film's description says the 332 BC
coastline is an approximate reconstruction.

    python projects/siege_of_tyre_332bc/research/shorelines.py
Output: gis/shore_states.npz (land masks "bc332", "bc332_road", "today"; "bank" field; bbox, res) and
        gis/shore_lines.json (the causeway line and the provisional flags)
"""
import json
import os

import numpy as np
from matplotlib.path import Path
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")
PROVISIONAL = True

# The island's eastern shore in 332 BC, north to south (provisional)
ISLAND_EAST = [(35.1990, 33.2768), (35.2004, 33.2745), (35.2012, 33.2715), (35.2010, 33.2688), (35.1996, 33.2672),
               (35.1985, 33.2655)]
# The mainland shore in 332 BC, south to north (provisional): today's coast south of about 33.262 and north of
# about 33.281; between them a smooth line about four stades east of the island
MAINLAND_332 = [(35.2068, 33.2590), (35.2078, 33.2620), (35.2090, 33.2645), (35.2096, 33.2672), (35.2099, 33.2700),
                (35.2104, 33.2730), (35.2120, 33.2768), (35.2140, 33.2800), (35.2160, 33.2830)]
# The causeway (mole): from the mainland to the island, about 60 m wide (Diodorus 17.40.5); line provisional
CAUSEWAY = [(35.2099, 33.2712), (35.2060, 33.2713), (35.2030, 33.2713), (35.2011, 33.2712)]
# The submerged sand bank (proto-tombolo, "within 1-2 m of mean sea level", Marriner et al. 2007): the salient in
# the island's wave shadow, broad at the mainland and narrowing toward the island (provisional outline)
BANK = [(35.2016, 33.2726), (35.2045, 33.2738), (35.2075, 33.2752), (35.2100, 33.2765), (35.2102, 33.2660),
        (35.2075, 33.2674), (35.2045, 33.2690), (35.2016, 33.2700)]


def _poly_mask(poly, gx, gy):
    return Path(poly).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)


def main():
    z = np.load(os.path.join(GIS, "chart_today.npz"))
    land = z["land"].astype(bool)
    lon0, lat0, lon1, lat1 = z["bbox"]
    h, w = land.shape
    gx, gy = np.meshgrid(np.linspace(lon0, lon1, w), np.linspace(lat1, lat0, h))
    # the strait of 332 BC: between the island's east shore and the mainland shore, closed far out at sea
    strait = ISLAND_EAST + [(35.1960, 33.2600), (35.2050, 33.2560)] + MAINLAND_332 + [(35.2170, 33.2870),
                                                                                       (35.2000, 33.2830)]
    sea332 = _poly_mask(strait, gx, gy)
    bc332 = land & ~sea332
    lab, k = ndi.label(bc332)
    keep = np.zeros_like(bc332)
    for i in range(1, k + 1):                     # drop specks the cut leaves behind
        blob = lab == i
        if blob.sum() > 40:
            keep |= blob
    bc332 = keep
    # the causeway as a 60 m strip (about 0.00065 degrees of longitude at this latitude)
    cx = np.asarray(CAUSEWAY)
    road = np.zeros_like(land)
    for (x0, y0), (x1, y1) in zip(cx[:-1], cx[1:]):
        n = 200
        for u in np.linspace(0, 1, n):
            px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            road |= (np.hypot((gx - px) * np.cos(np.radians(33.27)), gy - py) < 0.00028)
    bc332_road = bc332 | road
    bank = ndi.gaussian_filter(_poly_mask(BANK, gx, gy).astype(float), 6) * sea332
    np.savez_compressed(os.path.join(GIS, "shore_states.npz"), bc332=bc332, bc332_road=bc332_road, today=land,
                        bank=bank.astype(np.float32), bbox=z["bbox"], res=z["res"])
    with open(os.path.join(GIS, "shore_lines.json"), "w") as f:
        json.dump({"provisional": PROVISIONAL, "causeway": CAUSEWAY, "island_east_332": ISLAND_EAST,
                   "mainland_332": MAINLAND_332, "bank": BANK,
                   "source_today": "Copernicus Sentinel-2 S2C_36SYB_20261110 (contains modified Copernicus Sentinel "
                                   "data 2026), NDWI water mask"}, f, indent=1)
    print("bc332 land", int(bc332.sum()), "today land", int(land.sum()), "tombolo cells", int((land & sea332).sum()))


if __name__ == "__main__":
    main()
