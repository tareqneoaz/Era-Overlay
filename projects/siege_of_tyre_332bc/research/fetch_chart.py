"""Today's coast for the drawn sea chart (engine/chart.py), from one cloud-free Copernicus Sentinel-2 scene.

    python projects/siege_of_tyre_332bc/research/fetch_chart.py          # then research/shorelines.py

1. Finds the scene with the Element84 STAC search (free; commercial use allowed with the credit "contains modified
   Copernicus Sentinel data 2026", which goes in loss_note and the sources): S2C_36SYB_20261110_0_L2A, 10 Nov 2026,
   cloud 0.003%.
2. Reads only a small window (35.15-35.27 E, 33.235-33.315 N) of its true-colour, green, near-infrared and scene
   class images straight from the cloud-optimised files (a few MB, not the 370 MB scene).
3. Reprojects to a lon/lat grid of 0.00009 degrees (about 8.4 m x 10 m) and writes gis/chart_today.npz:
   land (everything but the open sea, from NDWI > 0, the largest water body, opened and closed), the photo (tci) and
   a shallow-water proxy from the water's brightness (turquoise shallows 1, deep blue 0), used to tint the chart sea.
Same steps as were run in the session of 13 Dec 2026 (results identical).
"""
import json
import os
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(HERE, "..", "gis")
SCENE = "S2C_36SYB_20261110_0_L2A"
BBOX = (35.150, 33.235, 35.270, 33.315)
RES = 0.00009


def fetch():
    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.warp import transform_bounds
    os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")
    url = f"https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{SCENE}"
    f = json.load(urllib.request.urlopen(url, timeout=60))
    assets = {k: f["assets"][k]["href"] for k in ("visual", "green", "nir", "scl")}
    out, meta = {}, {}
    for k, href in assets.items():
        with rasterio.open(href) as src:
            b = transform_bounds("EPSG:4326", src.crs, *BBOX)
            w = from_bounds(*b, transform=src.transform).round_offsets().round_lengths()
            out[k] = src.read(window=w)
            if k == "visual":
                meta = dict(crs=str(src.crs), transform=list(src.window_transform(w))[:6])
    np.savez_compressed(os.path.join(GIS, "s2_tyre_20261110.npz"), tci=out["visual"], green=out["green"],
                        nir=out["nir"], scl=out["scl"])
    json.dump(dict(scene=SCENE, bbox=BBOX, **meta), open(os.path.join(GIS, "s2_tyre_20261110.json"), "w"), indent=1)


def grid():
    from rasterio.warp import reproject, Resampling
    from rasterio.transform import from_origin, Affine
    from scipy import ndimage as ndi
    z = np.load(os.path.join(GIS, "s2_tyre_20261110.npz"))
    m = json.load(open(os.path.join(GIS, "s2_tyre_20261110.json")))
    src_tr, crs = Affine(*m["transform"]), m["crs"]
    lon0, lat0, lon1, lat1 = m["bbox"]
    W, H = int(round((lon1 - lon0) / RES)), int(round((lat1 - lat0) / RES))
    dst_tr = from_origin(lon0, lat1, RES, RES)

    def rp(a, dtype=np.float32):
        o = np.zeros((H, W), dtype)
        reproject(a.astype(dtype), o, src_transform=src_tr, src_crs=crs, dst_transform=dst_tr, dst_crs="EPSG:4326",
                  resampling=Resampling.bilinear)
        return o
    g, n = rp(z["green"][0]), rp(z["nir"][0])
    tci = np.stack([rp(z["tci"][i]) for i in range(3)], -1)
    water = (g - n) / (g + n + 1e-6) > 0
    lab, k = ndi.label(water)
    sea = lab == (np.argmax(ndi.sum(water, lab, range(1, k + 1))) + 1)
    sea = ndi.binary_closing(ndi.binary_opening(sea, iterations=1), iterations=2)
    lab, k = ndi.label(sea)
    sea = lab == (np.argmax(ndi.sum(sea, lab, range(1, k + 1))) + 1)
    land = ~sea
    br = ndi.gaussian_filter((tci[..., 1].astype(float) + tci[..., 2].astype(float)) / 2, 2)
    deep, shal = np.percentile(br[sea], 20), np.percentile(br[sea], 99)
    shallow = np.clip((br - deep) / (shal - deep), 0, 1) * sea
    np.savez_compressed(os.path.join(GIS, "chart_today.npz"), land=land, tci=tci.astype(np.uint8),
                        shallow=shallow.astype(np.float32), bbox=np.array([lon0, lat0, lon1, lat1]), res=RES)
    print(f"[Chart] {W}x{H} grid, land {land.mean():.3f}")


if __name__ == "__main__":
    os.makedirs(GIS, exist_ok=True)
    if not os.path.exists(os.path.join(GIS, "s2_tyre_20261110.npz")):
        fetch()
    grid()
