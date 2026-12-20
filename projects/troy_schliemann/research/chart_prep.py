"""Dated shorelines of the Troad for the chart engine (engine/chart.py), Troy.

Inputs (research/fetch_s2.py, research/kayan_bay.py):
  gis/tci.npy, gis/sea.npy   today's Copernicus Sentinel-2 photo and sea, 26.05-26.40 E, 39.85-40.08 N, 0.0001 deg
  gis/bay_4500bp.npy         the bay of about 4500 years ago (Troy I-II), traced from Kayan 2023 Fig. 17 (approx.)
Outputs (gis/):
  shore_states.npz   land masks on a 0.0002 deg grid (about 20 m): "bc2500" (the bay), "today"; "bank" (empty)
  chart_today.npz    the photo (tci, full 10 m) and a shallow-water proxy on the state grid
  shore_lines.json   the engine's line keys (none used for Troy; "causeway" is a placeholder the engine expects)

The bay is approximate by construction (Kayan's palaeogeographic map, georeferenced by its scale bar and Troy):
say so in meta.loss_note.

    python projects/troy_schliemann/research/chart_prep.py
"""
import json
import os

import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")
W, S, E, N = 26.05, 39.85, 26.40, 40.08
STEP = 2


def main():
    tci = np.load(os.path.join(GIS, "tci.npy"))
    sea = np.load(os.path.join(GIS, "sea.npy")).astype(bool)
    bay = np.load(os.path.join(GIS, "bay_4500bp.npy")).astype(bool)
    sea_s, bay_s = sea[::STEP, ::STEP], bay[::STEP, ::STEP]
    h, w = sea_s.shape
    old_sea = ndi.binary_fill_holes(sea_s | bay_s)
    t = tci[:, ::STEP, ::STEP].astype(float)
    br = ndi.gaussian_filter((t[1] + t[2]) / 2, 2)
    deep, shal = np.percentile(br[sea_s], 20), np.percentile(br[sea_s], 95)
    shallow = (np.clip((br - deep) / (shal - deep + 1e-6), 0, 1) * sea_s).astype(np.float32)
    bbox = np.array([W, S, E, N])
    np.savez_compressed(os.path.join(GIS, "shore_states.npz"), bc2500=~old_sea, today=~sea_s,
                        bank=np.zeros((h, w), np.float32), bbox=bbox, res=STEP * 0.0001)
    np.savez_compressed(os.path.join(GIS, "chart_today.npz"), tci=np.transpose(tci, (1, 2, 0)).astype(np.uint8),
                        shallow=shallow, bbox=bbox)
    json.dump({"causeway": [[26.24, 39.96], [26.24, 39.97]]}, open(os.path.join(GIS, "shore_lines.json"), "w"))
    km2 = (old_sea & ~sea_s).sum() * (STEP * 0.0001 * 111.32) ** 2 * np.cos(np.radians(39.96))
    print(f"grid {w}x{h}; bay that became land since about 2500 BC: about {km2:.0f} km2 (approx.)")


if __name__ == "__main__":
    main()
