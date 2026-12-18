"""Put the Kraft et al. (1987) shorelines on today's map: research/shorelines_kraft.json (lon/lat).

Source figures (copyright; kept in research/sources/private/rapp_figures/, git-ignored): Rapp, "The Topography of
the Pass at Thermopylae circa 480 BC" (2013), Fig. 5 (geology and today's gulf, 5 km bar) and Fig. 6 ("The migration
of shorelines of the Gulf of Malia from 4500 BP to the present", same base map).

Method (18 Dec 2026):
  1. Fig. 5 -> ground: a similarity transform (shift, rotation, scale) that best matches Fig. 5's dark areas (the sea
     and the hard-rock hills) to today's sea (Sentinel-2 water class) plus slopes over 6 degrees (Copernicus DEM).
  2. Fig. 6 -> Fig. 5: a similarity transform matching Fig. 6's lines to Fig. 5's lines (contours, rivers, coast).
  3. The 480 BC line: Fig. 6's thick solid line, found automatically (stroke width >= 5 px, long component), thinned
     to a centre line and ordered. The 1830 and 1876 lines: waypoints read by hand on Fig. 6 (HAND below).
Accuracy: the 480 BC line on Fig. 6 is about 6 px (140 m) wide and both fits agree to a few pixels, so +/- 200-300 m
on the gulf. At the pass use the text instead (shore 20-100 m from the cliffs; Rapp p. 11): the traced line passes
about 40 m from Kolonos Hill.

    python projects/thermopylae_480bc/research/trace_shorelines.py      (needs gis/ from research/fetch_s2.py)
"""
import json
import os

import networkx as nx
import numpy as np
from PIL import Image
from scipy import ndimage, optimize
from skimage.morphology import skeletonize

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")
FIGS = os.path.join(HERE, "sources", "private", "rapp_figures")
W, S, E, N = 22.30, 38.68, 22.80, 38.98
LON0, LAT0 = 22.55, 38.85
KX, KY = 111.32 * np.cos(np.radians(LAT0)), 111.0
F5_PX_PER_KM = 36.5                       # Fig. 5 scale bar
# hand-read waypoints on Fig. 6 (original pixels)
HAND = {
    "1876": [(750, 402.5), (745, 440), (741, 490), (736, 540), (737.5, 575), (750, 610), (765, 640), (782.5, 654), (805, 652.5), (820, 640), (834, 632.5), (846, 640), (847.5, 660), (862.5, 675), (885, 662.5), (910, 652.5), (935, 654), (944, 672.5), (949, 700), (962.5, 722.5), (982.5, 730), (991, 735)],
    "1830": [(725, 685), (745, 680), (765, 672.5), (777.5, 670), (780, 675), (760, 690), (747.5, 700), (752.5, 715), (770, 725), (790, 740), (820, 755), (845, 760), (865, 752.5), (875, 735), (885, 752.5), (900, 760), (925, 757.5), (955, 752.5), (975, 750), (987.5, 742.5), (990, 737.5)],
}


def fit_fig5():
    dem = np.load(os.path.join(GIS, "dem.npy"))[::4, ::4]
    sea = np.load(os.path.join(GIS, "sea.npy"))[::4, ::4]
    H, Wd = dem.shape
    dx = (E - W) / Wd * KX * 1000; dy = (N - S) / H * KY * 1000
    gy, gx = np.gradient(ndimage.gaussian_filter(dem, 2), dy, dx)
    dark = ndimage.gaussian_filter((sea | (np.degrees(np.arctan(np.hypot(gx, gy))) > 6)).astype(float), 1.5)
    g = ndimage.gaussian_filter(np.array(Image.open(os.path.join(FIGS, "fig5_gulf_rivers_today.jpg")).convert("L"))
                                .astype(float), 2)
    fd = (g < 150).astype(float); fd[0:170, 810:] = np.nan                          # drop the legend box
    ys, xs = np.mgrid[0:g.shape[0]:3, 0:g.shape[1]:3]
    ok = ~np.isnan(fd[ys, xs]); fx, fy, fv = xs[ok].astype(float), ys[ok].astype(float), fd[ys, xs][ok] * 2 - 1

    def cost(p):
        ox, oy, th, sc = p; k = sc / F5_PX_PER_KM; c, s = np.cos(th), np.sin(th)
        lon = (ox + (fx * c - fy * s) * k) / KX + LON0; lat = (oy - (fx * s + fy * c) * k) / KY + LAT0
        v = ndimage.map_coordinates(dark, [(N - lat) / (N - S) * H, (lon - W) / (E - W) * Wd], order=1, cval=np.nan)
        m = ~np.isnan(v)
        return 1.0 if m.mean() < 0.6 else -np.mean((v[m] * 2 - 1) * fv[m])
    best = min(((cost((ox, oy, 0, 1)), ox, oy) for ox in np.arange(-22, -8, 0.4) for oy in np.arange(4, 16, 0.4)))
    return optimize.minimize(cost, [best[1], best[2], 0, 1], method="Nelder-Mead",
                             options={"maxiter": 3000, "xatol": 1e-4, "fatol": 1e-6}).x


def fit_fig6_to_fig5():
    g5 = np.array(Image.open(os.path.join(FIGS, "fig5_gulf_rivers_today.jpg")).convert("L")).astype(float)
    lines5 = g5 < ndimage.gaussian_filter(g5, 6) - 22; lines5[0:170, 810:] = False
    dt5 = ndimage.distance_transform_edt(~lines5)
    g6 = np.array(Image.open(os.path.join(FIGS, "fig6_shorelines_4500bp_1972.jpg")).convert("L")).astype(float)
    ys, xs = np.nonzero(g6 < 110); k = np.random.RandomState(1).choice(len(xs), 30000, replace=False)
    fx, fy = xs[k].astype(float), ys[k].astype(float)

    def cost(p):
        a, b, tx, ty = p
        v = ndimage.map_coordinates(dt5, [b * fx + a * fy + ty, a * fx - b * fy + tx], order=1, cval=8.0)
        return np.minimum(v, 8.0).mean()
    best = min(((cost((sc, 0, tx, ty)), sc, tx, ty) for sc in (0.80, 0.84, 0.865, 0.89, 0.93)
                for tx in range(-150, 200, 10) for ty in range(-200, 150, 10)))
    return optimize.minimize(cost, [best[1], 0, best[2], best[3]], method="Nelder-Mead",
                             options={"maxiter": 4000, "xatol": 1e-5, "fatol": 1e-6}).x


def line_480():
    g = np.array(Image.open(os.path.join(FIGS, "fig6_shorelines_4500bp_1972.jpg")).convert("L")).astype(float)
    dark = g < 120
    thick = ndimage.binary_dilation(ndimage.distance_transform_edt(dark) >= 2.6, iterations=3) & dark
    lab, n = ndimage.label(thick, structure=np.ones((3, 3)))
    comp = [i + 1 for i, s in enumerate(ndimage.find_objects(lab)) if s[1].stop > 1350 and s[1].stop - s[1].start > 150]
    sk = skeletonize(ndimage.binary_closing(lab == comp[0], iterations=2))
    ys, xs = np.nonzero(sk); idx = {(y, x): k for k, (y, x) in enumerate(zip(ys, xs))}
    G = nx.Graph()
    for (y, x), k in idx.items():
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dy or dx) and (y + dy, x + dx) in idx:
                    G.add_edge(k, idx[(y + dy, x + dx)], weight=np.hypot(dy, dx))
    a = int(np.argmax(xs)); dist = nx.single_source_dijkstra_path_length(G, a)
    path = nx.dijkstra_path(G, a, max(dist, key=dist.get))
    return np.array([[xs[k], ys[k]] for k in path], float)[::3]


def main():
    f5, f65 = fit_fig5(), fit_fig6_to_fig5()

    def to_ll(P):
        x, y = P[:, 0], P[:, 1]
        a, b, tx, ty = f65; x5, y5 = a * x - b * y + tx, b * x + a * y + ty
        ox, oy, th, sc = f5; k = sc / F5_PX_PER_KM; c, s = np.cos(th), np.sin(th)
        return np.c_[(ox + (x5 * c - y5 * s) * k) / KX + LON0, (oy - (x5 * s + y5 * c) * k) / KY + LAT0]
    out = {"_about": __doc__.strip().split("\n\n")[0] + " Fit fig5->ground %s; fig6->fig5 %s." % (
        np.round(f5, 5).tolist(), np.round(f65, 5).tolist()),
        "480 BC": np.round(to_ll(line_480()), 5).tolist()}
    for key, pts in HAND.items():
        out[key] = np.round(to_ll(np.array(pts, float)), 5).tolist()
    json.dump(out, open(os.path.join(HERE, "shorelines_kraft.json"), "w"), indent=0)
    P = np.array(out["480 BC"])
    print("480 BC line: %d points; nearest to Kolonos Hill %.0f m" % (
        len(P), 1000 * np.hypot((P[:, 0] - 22.53829) * KX, (P[:, 1] - 38.79651) * KY).min()))


if __name__ == "__main__":
    main()
