"""The bay at Troy about 5000-4500 years ago (Troy I-II), traced from Kayan's map onto the Sentinel-2 grid.

Source: İ. Kayan (2023), Fig. 17 "Karamenderes (Scamander) ovasının jeomorfolojik gelişimi" (after Kayan 2000),
kept in the git-ignored sources/private/kayan2023_fig17.jpg (ledger T21-T23, K23).
Georeference (19 Dec 2026): the figure is north-up; its scale bar gives 3 km = 214.5 px (71.5 px/km); anchored on the
TROIA dot (617, 506) = Pleiades 550595 (39.95744 N, 26.23852 E). Checks against Sentinel-2 2025: the Beşik headland,
the Beşik bay beach and the Karamenderes bend south of Pınarbaşı fall within about 0.3 km; the figure is a generalised
drawing, so the line is drawn dashed and called approximate.
Water = the figure's sea north of its "5000-4500 BP" delta front (traced by hand below), west of the mouth of the
Dümrek valley, east of the coastal ridge, holes filled (the later delta lobes, the arrows and the labels drawn on it),
plus today's sea (Sentinel-2 water class). The marsh fringe Kayan draws along the shore is left as land.

    python projects/troy_schliemann/research/kayan_bay.py
Writes gis/bay_4500bp.npy (bool, on the gis/tci.npy grid).
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")
FIG = os.path.join(HERE, "sources", "private", "kayan2023_fig17.jpg")
W, S, E, N, RES = 26.05, 39.85, 26.40, 40.08, 0.0001
TROY = (26.23852, 39.95744)
FX, FY, PXKM = 617.0, 506.0, 214.5 / 3
KM_LON, KM_LAT = 111.32 * np.cos(np.radians(39.957)), 110.99
# the 5000-4500 BP delta front, figure pixels west to east (x, y); water lies north (smaller y)
FRONT = [(0, 500), (337, 492), (345, 478), (360, 470), (400, 466), (450, 465), (500, 466), (540, 468),
         (558, 476), (566, 494), (590, 508), (700, 508), (1300, 508)]
EAST_LIMIT = 700          # figure x: keep the bay west of the Dümrek valley mouth (no dated line further east)


def fig_water():
    a = np.asarray(Image.open(FIG).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    land = (b < 175) & (r > 150)                                      # yellow plain, green marsh, brown hills
    dark = (r < 90) & (g < 90) & (b < 90)                             # black coast and hachure strokes
    w = ~land & ~dark
    h, wd = w.shape
    fy = np.interp(np.arange(wd), [p[0] for p in FRONT], [p[1] for p in FRONT])
    keep = np.arange(h)[:, None] < fy[None, :]
    keep &= np.arange(wd)[None, :] < EAST_LIMIT
    keep &= ~((np.arange(wd)[None, :] < 300) & (np.arange(h)[:, None] < 470))   # the Aegean beyond the coastal ridge
    keep[:, :250] = False
    w &= keep
    w = ndimage.binary_opening(w, iterations=2)
    lab, n = ndimage.label(w)
    sizes = ndimage.sum(w, lab, range(1, n + 1))
    w = lab == 1 + int(np.argmax(sizes))                              # the bay itself
    return ndimage.binary_fill_holes(ndimage.binary_closing(w, iterations=6)) & keep


def main():
    w = fig_water()
    gw, gh = int(round((E - W) / RES)), int(round((N - S) / RES))
    lon = W + (np.arange(gw) + 0.5) * RES
    lat = N - (np.arange(gh) + 0.5) * RES
    x = np.round(FX + (lon - TROY[0]) * KM_LON * PXKM).astype(int)
    y = np.round(FY - (lat - TROY[1]) * KM_LAT * PXKM).astype(int)
    inside = (x[None, :] >= 0) & (x[None, :] < w.shape[1]) & (y[:, None] >= 0) & (y[:, None] < w.shape[0])
    bay = np.zeros((gh, gw), bool)
    yy, xx = np.clip(y, 0, w.shape[0] - 1), np.clip(x, 0, w.shape[1] - 1)
    bay = w[yy[:, None], xx[None, :]] & inside
    sea = np.load(os.path.join(GIS, "sea.npy"))
    bay |= sea
    bay = ndimage.binary_opening(bay, iterations=3)
    np.save(os.path.join(GIS, "bay_4500bp.npy"), bay)
    print("bay share %.3f (sea %.3f)" % (bay.mean(), sea.mean()))


if __name__ == "__main__":
    main()
