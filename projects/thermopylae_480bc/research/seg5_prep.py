"""Segment 5 geometry ("How did the sea disappear?"): gis/seg5_geo.json (lon/lat).

  rivers today   OpenStreetMap (ODbL) waterways, Overpass query of 19 Dec 2026 (gis/osm_rivers.json): the Sperchios,
                 the Gorgopotamos (ancient Dyras), the Xerias (ancient Melas; OSM way 293466041, identified on Rapp
                 Fig. 5 after our fit of that figure to the ground) and the Asopos; the Xerolakkas channel links the
                 Asopos to the Sperchios. Rapp p. 4: the Dyras, Melas and Asopus "flowed directly into the Gulf of
                 Malia in 480BC now flow into the Sperchios".
  rivers 480 BC  today's courses cut where they meet the reconstructed 480 BC sea (after Kraft et al. 1987):
                 ILLUSTRATIVE mouths. Rapp: the Asopus "could have been anywhere over a 130 degree arc".
  delta          the Sperchios's mouth on the 480 BC coast and today's mouth (about 10.8 km apart on our tracing;
                 T14 says about 9 to more than 10 km).
  mud_279        a band of shallows off the 480 BC coast in front of the pass (Pausanias 10.21.4: "the mud that
                 extends far out to sea"): ILLUSTRATIVE width.
  young_plain    land today that was sea in 480 BC, in front of the pass (T48: the plain is about 200 years old).
  today_coast    today's coastline in the climax view (Sentinel-2 water class, gis/shore_states.npz "today").

    python projects/thermopylae_480bc/research/seg5_prep.py
"""
import json
import os

import numpy as np
from scipy import ndimage
from skimage import measure

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")
KX, KY = 111.32 * np.cos(np.radians(38.85)), 111.0

z = np.load(os.path.join(GIS, "shore_states.npz"))
BB = z["bbox"]; BC = z["bc480"]; TD = z["today"]; H, W = BC.shape
CELL_M = (BB[2] - BB[0]) / W * KX * 1000


def rc(lon, lat):
    return (int(np.clip((BB[3] - lat) / (BB[3] - BB[1]) * H, 0, H - 1)),
            int(np.clip((lon - BB[0]) / (BB[2] - BB[0]) * W, 0, W - 1)))


def land(m, p):
    return bool(m[rc(*p)])


def ll(r, c):
    return [round(float(BB[0] + (c + 0.5) / W * (BB[2] - BB[0])), 5),
            round(float(BB[3] - (r + 0.5) / H * (BB[3] - BB[1])), 5)]


osm = json.load(open(os.path.join(GIS, "osm_rivers.json"), encoding="utf-8"))
WAYS = {e["id"]: [(p["lon"], p["lat"]) for p in e["geometry"]] for e in osm["elements"] if e.get("geometry")}
NAME = {e["id"]: (e.get("tags", {}).get("name:en") or e.get("tags", {}).get("name") or "?") for e in osm["elements"]}


def chain(name=None, ids=None, start=None):
    """Joins the ways of one river end to end, from the way that starts at `start` (upstream)."""
    pool = {i: WAYS[i] for i in (ids or [i for i in WAYS if NAME[i] == name])}
    cur = min(pool, key=lambda i: np.hypot(pool[i][0][0] - start[0], pool[i][0][1] - start[1]))
    out = list(pool.pop(cur))
    while pool:
        end = out[-1]
        nxt = min(pool, key=lambda i: np.hypot(pool[i][0][0] - end[0], pool[i][0][1] - end[1]))
        if np.hypot(pool[nxt][0][0] - end[0], pool[nxt][0][1] - end[1]) > 0.002:
            break
        out += pool.pop(nxt)[1:]
    return out


def cut_at_sea(line, mask):
    for i, p in enumerate(line):
        if not land(mask, p):
            return line[:i + 1]
    return None


def thin(line, step_m=60.0):
    out = [line[0]]
    for p in line[1:]:
        if np.hypot((p[0] - out[-1][0]) * KX, (p[1] - out[-1][1]) * KY) * 1000 >= step_m:
            out.append(p)
    if out[-1] != line[-1]:
        out.append(line[-1])
    return [[round(x, 5), round(y, 5)] for x, y in out]


def nearest_sea(p, mask):
    r, c = rc(*p)
    win = 200
    r0, c0 = max(0, r - win), max(0, c - win)
    sub = ~mask[r0:r + win, c0:c + win]
    rr, cc = np.nonzero(sub)
    k = np.argmin((rr + r0 - r) ** 2 + (cc + c0 - c) ** 2)
    return ll(rr[k] + r0, cc[k] + c0)


def poly(mask, simplify=1.5):
    lab, n = ndimage.label(mask)
    if n == 0:
        return []
    big = lab == (1 + int(np.argmax(ndimage.sum(mask, lab, range(1, n + 1)))))
    cs = measure.find_contours(np.pad(big, 1).astype(float), 0.5)
    c = max(cs, key=len) - 1
    c = measure.approximate_polygon(c, simplify)
    return [ll(r, cc) for r, cc in c]


sperchios = chain("Sperchios", start=(22.2644, 38.9183))
sperchios = [p for p in sperchios if p[0] >= 22.30]
dyras = chain("Gorgopotamos", start=(22.3266, 38.7759))
melas = WAYS[293466041]
asopus = chain(ids=[i for i in WAYS if NAME[i] == "Asopos" and WAYS[i][0][1] < 38.8095], start=(22.3461, 38.7617))
link = chain(ids=[i for i in WAYS if NAME[i] == "Xerolakkas"], start=(22.4464, 38.8496))[::-1]   # Asopos -> Sperchios

then = {}
for name, line in (("dyras", dyras), ("melas", melas), ("asopus", asopus), ("sperchios", sperchios)):
    c = cut_at_sea(line, BC)
    if c is None:                          # ends on 480 BC land: run on to the nearest 480 BC water
        c = line + [tuple(nearest_sea(line[-1], BC))]
    then[name] = thin(c)

today = {"sperchios": thin(sperchios), "dyras": thin(dyras), "melas": thin(melas),
         "asopus": thin(asopus), "link": thin(link)}
mouth_then, mouth_now = then["sperchios"][-1], today["sperchios"][-1]
delta_km = np.hypot((mouth_now[0] - mouth_then[0]) * KX, (mouth_now[1] - mouth_then[1]) * KY)

# 279 BC: a band of shallow mud off the 480 BC coast in front of the pass (illustrative: 0-700 m out)
yy, xx = np.mgrid[0:H, 0:W]
lon = BB[0] + (xx + 0.5) / W * (BB[2] - BB[0]); lat = BB[3] - (yy + 0.5) / H * (BB[3] - BB[1])
dist_m = ndimage.distance_transform_edt(~BC) * CELL_M
win_pass = (lon > 22.50) & (lon < 22.60) & (lat < 38.835)
taper = np.clip(np.sin(np.pi * (lon - 22.50) / 0.10), 0, 1) ** 0.6     # thin at both ends, no straight cut
mud = (~BC) & (dist_m < 650 * taper) & win_pass
# the young plain: land today, sea in 480 BC, in front of the pass
young = TD & ~BC & (((lon - 22.545) / 0.058) ** 2 + ((lat - 38.800) / 0.062) ** 2 < 1.0)   # a soft lens on the pass
# today's coast in the climax view, as a line
CLIMAX = (22.47, 38.775, 22.64, 38.875)
sub = (lon > CLIMAX[0]) & (lon < CLIMAX[2]) & (lat > CLIMAX[1]) & (lat < CLIMAX[3])
cs = measure.find_contours(np.where(sub, TD, True).astype(float), 0.5)
r0, c0 = rc(CLIMAX[0], CLIMAX[3]); r1, c1 = rc(CLIMAX[2], CLIMAX[1])


def inside_runs(pts, ok):
    runs, cur = [], []
    for p, k in zip(pts, ok):
        if k:
            cur.append(p)
        elif cur:
            runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    return max(runs, key=len) if runs else []


coast = []
for cc in cs:                               # drop the stretches that run along the window's own edge
    ok = [(r0 + 3 < r < r1 - 3) and (c0 + 3 < c < c1 - 3) for r, c in cc]
    run = inside_runs(list(cc), ok)
    if len(run) > len(coast):
        coast = run
coast = [ll(r, c) for r, c in measure.approximate_polygon(np.array(coast), 1.0)]
lines = json.load(open(os.path.join(GIS, "shore_lines.json")))
old480 = inside_runs(lines["480 BC"], [CLIMAX[0] < x < CLIMAX[2] and CLIMAX[1] < y < CLIMAX[3]
                                       for x, y in lines["480 BC"]])
old480 = thin(old480, 40.0)
# the mud band's outer edge in front of Kolonos (where the warships stop short)
mr, mc = np.nonzero(mud & (lon > 22.552) & (lon < 22.562))
edge = ll(int(mr.min()), int(mc[np.argmin(mr)]))

out = {"_about": __doc__.split("\n\n")[0], "then": then, "today": today,
       "delta": {"from": mouth_then, "to": mouth_now, "km": round(float(delta_km), 2)},
       "mud_279": poly(mud), "young_plain": poly(young), "today_coast": coast,
       "old480_climax": old480, "mud_edge": edge}
json.dump(out, open(os.path.join(GIS, "seg5_geo.json"), "w"), indent=0)
print(f"[seg5] delta {delta_km:.2f} km; mouths then: " +
      ", ".join(f"{k} {v[-1]}" for k, v in then.items()) +
      f"; mud edge {edge}; old480 {len(old480)} pts; mud {len(out['mud_279'])} pts, plain {len(out['young_plain'])} pts, coast {len(coast)} pts")
