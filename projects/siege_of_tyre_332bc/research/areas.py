"""Shapes for the wide views of the Siege of Tyre film, from the film's Natural Earth land (gis/natural_earth.geojson,
1:10m, public domain). Writes research/areas.json:
  cyprus        the island's coastline (the border draw-on in segment 5: the whole island, so the modern
                line across it is not drawn)
  thermo_sea    Thermopylae, segment 7: ground that is land today between the foot of the hills at the pass and
                today's shore of the Malian Gulf, drawn as sea for 480 BC. APPROXIMATE BAND, not a surveyed coast:
                the ancient shore ran close under the cliffs at the pass and the Spercheios delta has since pushed
                it several kilometres north (Kraft et al. 1987, J. Field Archaeology 14: 181-198, as summarised by
                Wikipedia "Thermopylae"); the band follows the foot of the hills at about 38.80 N
  thermo_shore  a thin strip along today's shore (the morph's end shape)
  strait        the strip of sea between the island and the mainland in 332 BC (segment 1): the ground that is land
                today but sea on the provisional 332 BC chart (gis/shore_states.npz), in the box round the strait
  march         Alexander's march from Issus to Tyre, nominal points kept on land (Arrian 2.13.7-2.15.6 names
                Marathus, Byblos and Sidon on the way; the line is illustrative)

    python projects/siege_of_tyre_332bc/research/areas.py
"""
import json
import os

from shapely.geometry import LineString, Point, Polygon, box, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")

land = unary_union([shape(f["geometry"]) for f in json.load(open(os.path.join(GIS, "natural_earth.geojson")))["features"]
                    if f["properties"]["layer"] == "land"])


def ring(g, tol):
    g = g.simplify(tol, preserve_topology=True)
    if g.geom_type == "MultiPolygon":
        g = max(g.geoms, key=lambda p: p.area)
    return [[round(x, 4), round(y, 4)] for x, y in g.exterior.coords]


cyprus = max((p for p in getattr(land, "geoms", [land]) if p.intersects(Point(33.3, 35.05))), key=lambda p: p.area)

# Thermopylae: the band between the foot of the hills (west to east, about 38.80 N; the pass at 38.805 N 22.563 E
# lies right on it) and today's shore, clipped to the gulf's head
import numpy as np
sea_now = box(22.40, 38.78, 22.75, 38.95).difference(land)               # today's Malian Gulf at its head


def foot_lat(lon):                     # the foot of the hills, about 38.80 N under the pass (approximate)
    return float(np.interp(lon, [22.52, 22.56, 22.61, 22.66, 22.70], [38.808, 38.800, 38.800, 38.806, 38.814]))


def shore_lat(lon):                    # today's south shore of the gulf at this longitude (None: no sea)
    hit = LineString([(lon, 38.79), (lon, 38.95)]).intersection(sea_now)
    return None if hit.is_empty else round(hit.bounds[1], 4)


lons = [round(x, 4) for x in np.arange(22.535, 22.701, 0.002) if shore_lat(x) is not None]
raw = np.array([shore_lat(x) for x in lons])
k = 7                                   # smooth the shore line (Natural Earth's coast is coarse at this scale)
smooth = np.convolve(np.pad(raw, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
north = [(x, float(y)) for x, y in zip(lons, smooth)]
# the band tapers to nothing at its west and east ends (the old shore meets today's there), not a boxed cut
u = (np.array(lons) - lons[0]) / (lons[-1] - lons[0])
taper = np.clip(np.minimum(u, 1 - u) / 0.30, 0, 1)
taper = taper * taper * (3 - 2 * taper)
south = [(x, float(n - (n - foot_lat(x)) * tp)) for (x, n), tp in zip(north, taper)][::-1]
thermo_sea = Polygon(north + south).buffer(0)
shore = Polygon(north + [(x, float(n - 0.0012 * tp - 0.0002)) for (x, n), tp in list(zip(north, taper))[::-1]]).buffer(0)
if shore.geom_type != "Polygon":
    shore = max(shore.geoms, key=lambda g: g.area)
if thermo_sea.geom_type != "Polygon":
    thermo_sea = max(thermo_sea.geoms, key=lambda g: g.area)

march = [[36.225, 36.76], [36.22, 36.49], [36.27, 36.10], [36.08, 35.55], [36.00, 35.05], [35.98, 34.75], [36.03, 34.50],
         [35.83, 34.25], [35.58, 33.92], [35.43, 33.58], [35.29, 33.33], [35.2185, 33.2745]]
off = [p for p in march if not land.contains(Point(p))]
assert not off, f"march points in the sea: {off}"
assert LineString(march).difference(land.buffer(0.01)).length < 0.02, "march crosses water"

def strait_ring():
    from matplotlib import pyplot as plt
    from scipy.ndimage import gaussian_filter, label
    st = np.load(os.path.join(GIS, "shore_states.npz"))
    lon0, lat0, lon1, lat1 = [float(v) for v in st["bbox"]]
    h, w = st["bc332"].shape
    gx, gy = np.meshgrid(np.linspace(lon0, lon1, w), np.linspace(lat1, lat0, h))
    reg = (st["today"].astype(bool) & ~st["bc332"].astype(bool) & (gx > 35.197) & (gx < 35.216) & (gy > 33.262)
           & (gy < 33.282))
    lab, n = label(reg)
    m = lab == 1 + int(np.argmax([(lab == k).sum() for k in range(1, n + 1)]))
    seg = max(plt.contour(gx, gy, gaussian_filter(m.astype(float), 2.0), levels=[0.5]).allsegs[0], key=len)
    plt.close("all")
    return [[round(float(x), 5), round(float(y), 5)] for x, y in seg[::max(1, len(seg) // 80)]]


out = {"strait": strait_ring(), "cyprus": ring(cyprus, 0.01), "thermo_sea": ring(thermo_sea, 0.0004), "thermo_shore": ring(shore, 0.001),
       "march": march}
json.dump(out, open(os.path.join(HERE, "areas.json"), "w"), indent=0)
print({k: len(v) for k, v in out.items()}, "thermo_sea km2 ~", round(thermo_sea.area * 111 * 111 * 0.78, 1))
