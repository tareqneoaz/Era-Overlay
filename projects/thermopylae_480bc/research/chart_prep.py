"""Dated shorelines of the Malian Gulf for the chart engine (engine/chart.py), Thermopylae.

Inputs (research/fetch_s2.py, research/trace_shorelines.py):
  gis/tci.npy, gis/sea.npy   today's Copernicus Sentinel-2 photo and sea (water class), 22.30-22.80 E, 38.68-38.98 N
  research/shorelines_kraft.json   the 480 BC shore traced from Rapp Fig. 6 (after Kraft et al. 1987), +/- 200-300 m
Outputs (gis/):
  shore_states.npz   land masks on a 0.0002 deg grid (about 20 m): "bc480", "today"; "bank" (empty); bbox, res
  chart_today.npz    the photo (tci, full 10 m) and a shallow-water proxy on the state grid
  shore_lines.json   the dated lines themselves (drawn as the soft band and the dashed 1830/1876 lines)

The 480 BC sea = today's sea plus everything inside the traced line (the line runs from the gulf's north shore
round the head of the gulf to the south shore east of the pass; it is closed across the open gulf, which is sea in
both periods). Approximate by construction: say so in meta.loss_note.

    python projects/thermopylae_480bc/research/chart_prep.py
"""
import json
import os

import numpy as np
from matplotlib.path import Path
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")
W, S, E, N = 22.30, 38.68, 22.80, 38.98
STEP = 2                                   # state grid = every 2nd cell of the 0.0001 deg photo grid


def main():
    tci = np.load(os.path.join(GIS, "tci.npy"))            # 3 x H x W, row 0 = north
    sea = np.load(os.path.join(GIS, "sea.npy"))
    sea_s = sea[::STEP, ::STEP]
    h, w = sea_s.shape
    lon = np.linspace(W, E, w)
    lat = np.linspace(N, S, h)
    gx, gy = np.meshgrid(lon, lat)
    lines = json.load(open(os.path.join(HERE, "shorelines_kraft.json"), encoding="utf-8"))
    ring = np.asarray(lines["480 BC"], float)
    inside = Path(np.vstack([ring, ring[:1]])).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(h, w)
    sea480 = ndi.binary_fill_holes(sea_s | inside)
    today_land = ~sea_s
    bc480_land = ~sea480
    # shallow-water proxy: light, turquoise water near the delta 1, deep blue 0 (as Tyre's fetch_chart.py)
    t = tci[:, ::STEP, ::STEP].astype(float)
    br = ndi.gaussian_filter((t[1] + t[2]) / 2, 2)
    deep, shal = np.percentile(br[sea_s], 20), np.percentile(br[sea_s], 95)
    shallow = (np.clip((br - deep) / (shal - deep + 1e-6), 0, 1) * sea_s).astype(np.float32)
    bbox = np.array([W, S, E, N])
    np.savez_compressed(os.path.join(GIS, "shore_states.npz"), bc480=bc480_land, today=today_land,
                        bank=np.zeros((h, w), np.float32), bbox=bbox, res=STEP * 0.0001)
    np.savez_compressed(os.path.join(GIS, "chart_today.npz"), tci=np.transpose(tci, (1, 2, 0)).astype(np.uint8),
                        shallow=shallow, bbox=bbox)
    out = {k: v for k, v in lines.items() if k != "_about"}
    out["causeway"] = [list(ring[0]), list(ring[1])]       # unused here (Tyre's road); the engine expects the key
    json.dump(out, open(os.path.join(GIS, "shore_lines.json"), "w"), indent=0)
    km2 = (sea480 & ~sea_s).sum() * (STEP * 0.0001 * 111.32) ** 2 * np.cos(np.radians(38.83))
    print(f"grid {w}x{h}; sea that became land since 480 BC about {km2:.0f} km2 (approx.)")


if __name__ == "__main__":
    main()
