"""Today's ground for Thermopylae: Copernicus Sentinel-2 L2A true colour + water class, and the Copernicus DEM 30 m,
on one lon/lat grid (22.30-22.80 E, 38.68-38.98 N, 0.0001 deg, about 10 m).

Scenes (eo:cloud_cover < 0.01%, found with the Element84 STAC search, 18 Dec 2026):
  S2C_34SFJ_20250726_0_L2A (north) and S2B_34SFH_20250830_0_L2A (south, fills the rest).
Today's sea = the largest connected body of the scene-classification water class (SCL 6), holes filled.
Credit (description): "Contains modified Copernicus Sentinel data 2025"; "Copernicus DEM GLO-30, (c) DLR/Airbus,
provided under COPERNICUS by the European Union and ESA".

    python projects/thermopylae_480bc/research/fetch_s2.py
Writes gis/tci.npy (3 x 2999 x 5000 uint8), gis/sea.npy (bool), gis/dem.npy (float32 m); needs rasterio.
Reads only small windows of the cloud-optimised files (a few tens of MB), not whole scenes.
"""
import os

import numpy as np
import rasterio
import requests
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
GIS = os.path.join(os.path.dirname(HERE), "gis")
W, S, E, N = 22.30, 38.68, 22.80, 38.98
RES = 0.0001
SCENES = ["S2C_34SFJ_20250726_0_L2A", "S2B_34SFH_20250830_0_L2A"]
DEM = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N38_00_E022_00_DEM/"
       "Copernicus_DSM_COG_10_N38_00_E022_00_DEM.tif")


def grid():
    w, h = int(round((E - W) / RES)), int(round((N - S) / RES))
    return w, h, from_bounds(W, S, E, N, w, h)


def warp(href, bands, resampling, dtype):
    w, h, t = grid()
    out = np.zeros((bands, h, w), dtype)
    with rasterio.open(href) as src:
        for b in range(bands):
            reproject(rasterio.band(src, b + 1), out[b], src_transform=src.transform, src_crs=src.crs,
                      dst_transform=t, dst_crs="EPSG:4326", resampling=resampling)
    return out


def main():
    os.makedirs(GIS, exist_ok=True)
    os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    tci, scl = None, None
    for sid in SCENES:
        f = requests.get(f"https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{sid}",
                         timeout=60).json()
        t = warp(f["assets"]["visual"]["href"], 3, Resampling.bilinear, np.uint8)
        c = warp(f["assets"]["scl"]["href"], 1, Resampling.nearest, np.uint8)[0]
        if tci is None:
            tci, scl = t, c
        else:
            empty = tci.sum(0) == 0
            tci = np.where(empty[None], t, tci)
            scl = np.where(empty, c, scl)
    water = scl == 6
    lab, n = ndimage.label(water)
    sea = ndimage.binary_fill_holes(lab == (np.argmax(ndimage.sum(water, lab, range(1, n + 1))) + 1))
    dem = warp(DEM, 1, Resampling.bilinear, np.float32)[0]
    np.save(os.path.join(GIS, "tci.npy"), tci)
    np.save(os.path.join(GIS, "sea.npy"), sea)
    np.save(os.path.join(GIS, "dem.npy"), dem)
    print("sea share %.3f, DEM %.0f-%.0f m" % (sea.mean(), dem.min(), dem.max()))


if __name__ == "__main__":
    main()
