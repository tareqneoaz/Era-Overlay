#!/usr/bin/env python3
"""Lock 2: snaps the places the film shows to OpenStreetMap (FACTS §6 lists the Wikipedia coordinates).

For each place, Overpass is asked for named OSM objects within `r` degrees of the Wikipedia point whose name (any
language tag) contains one of the search words; the nearest match of an acceptable kind wins. The result and the
distance moved are written to research/osm/snapped.json and printed, so FACTS §6 can record which points were
snapped and which stay at their Wikipedia position (no OSM match, or a match farther than `r`).

Run from the studio folder:  .venv\\Scripts\\python.exe projects/six_day_war_1967/research/snap_osm.py
Data © OpenStreetMap contributors (ODbL).
"""
import json
import math
import os
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "EraOverlayStudio/1.0 (historical map films)"}

# name: (Wikipedia [lon, lat] from FACTS §6, search words (regex, case-insensitive), search radius in degrees, kinds)
PLACE = ("place",)
AIR = ("aeroway",)
PLACES = {
    "Tel Aviv": ([34.7800, 32.0800], "Tel Aviv", 0.08, PLACE),
    "Jerusalem": ([35.2256, 31.7789], "^Jerusalem$", 0.06, PLACE),
    "Cairo": ([31.2358, 30.0444], "^Cairo$", 0.10, PLACE),
    "Amman": ([35.9328, 31.9497], "^Amman$", 0.08, PLACE),
    "Damascus": ([36.3094, 33.5131], "^Damascus$", 0.08, PLACE),
    "Rafah": ([34.2586, 31.2725], "^Rafah$", 0.05, PLACE),
    "Khan Yunis": ([34.3031, 31.3444], "Khan Y[ou]n[ie]s", 0.05, PLACE),
    "Gaza City": ([34.4597, 31.5075], "^Gaza( City)?$", 0.05, PLACE),
    "El Arish": ([33.8034, 31.1321], "Arish", 0.06, PLACE),
    "Abu Ageila": ([34.1177, 30.8431], "Ag[eu]il|Ojeila|Uje", 0.08, PLACE),
    "Bir Gifgafa": ([33.1542, 30.4072], "Gifgaf|Jifjaf|Gafgaf|Bardawil|Refidim", 0.10, AIR + PLACE),
    "El Arish airfield": ([33.8191, 31.0379], "Arish", 0.05, AIR),
    "Kibrit": ([32.4900, 30.2458], "Kibrit|Kabrit", 0.08, AIR + PLACE),
    "Mafraq airbase": ([36.2592, 32.3564], "Mafraq|King Hussein", 0.08, AIR),
    "Hatzor airbase": ([34.7272, 31.7625], "Hatzor|Hatsor|Chatzor", 0.06, AIR),
    "Ramat David": ([35.1833, 32.6667], "Ramat David", 0.06, AIR + PLACE),
    "Mitla Pass": ([32.8834, 30.0146], "Mitla", 0.10, ("natural", "mountain_pass", "place")),
    "Gidi Pass": ([33.1667, 30.2167], "Gidi|Giddi", 0.12, ("natural", "mountain_pass", "place")),
    "Qantara": ([32.3125, 30.8556], "Qantara|Kantara", 0.06, PLACE),
    "Ismailia": ([32.2667, 30.5833], "^Ismailia$", 0.06, PLACE),
    "Suez": ([32.5500, 29.9667], "^Suez$", 0.08, PLACE),
    "Nakhl": ([33.7500, 29.9000], "Nakhl|Nekhel", 0.10, PLACE),
    "Kuntilla": ([34.4281, 30.1861], "Kuntill|Quntill", 0.08, PLACE),
    "Ras Sudar": ([32.7056, 29.5917], "Sudr|Sudar", 0.08, PLACE),
    "Sharm el-Sheikh": ([34.3275, 27.9150], "Sharm", 0.08, PLACE),
    "Tiran Island": ([34.5619, 27.9567], "Tiran", 0.06, ("place",)),
    "Old City": ([35.2342, 31.7767], "Old City", 0.02, ("place", "boundary", "historic")),
    "Western Wall": ([35.2345, 31.7767], "Western Wall|Kotel", 0.01, ("historic", "religion", "tourism", "amenity")),
    "Lions' Gate": ([35.2369, 31.7808], "Lions'? ?Gate", 0.01, ("historic", "barrier", "tourism")),
    "Ammunition Hill": ([35.2281, 31.7994], "Ammunition Hill|Givat HaTahmoshet", 0.015, ("historic", "tourism", "place", "natural", "leisure")),
    "Mount Scopus": ([35.2442, 31.7925], "Scopus", 0.02, ("natural", "place")),
    "Augusta Victoria": ([35.2492, 31.7867], "Augusta Victoria", 0.01, ("amenity", "building", "healthcare", "historic")),
    "Government House": ([35.2350, 31.7500], "Armon Ha|Government House|UNTSO", 0.02, ("building", "office", "historic", "amenity")),
    "Latrun": ([34.9814, 31.8319], "Latrun", 0.04, ("place", "historic", "tourism")),
    "Ramallah": ([35.2044, 31.9050], "^Ramallah$", 0.05, PLACE),
    "Jenin": ([35.3000, 32.4611], "^Jenin$", 0.05, PLACE),
    "Nablus": ([35.2608, 32.2211], "^Nablus$", 0.05, PLACE),
    "Hebron": ([35.0969, 31.5286], "^Hebron$|^Al-Khalil", 0.05, PLACE),
    "Bethlehem": ([35.2064, 31.7044], "^Bethlehem$", 0.04, PLACE),
    "Jericho": ([35.4600, 31.8561], "^Jericho$", 0.05, PLACE),
    "Allenby Bridge": ([35.5408, 31.8742], "Allenby|King Hussein Bridge", 0.04, ("bridge", "man_made", "highway", "barrier")),
    "Givat HaEm": ([35.6586, 33.2117], "Givat Ha|Giv'at Ha", 0.03, ("natural", "place")),
    "Kfar Szold": ([35.6575, 33.1953], "Szold|Sold", 0.03, PLACE),
    "Tel Faher": ([35.6922, 33.2244], "Faher|Fakhr|Golani", 0.03, ("natural", "historic", "tourism", "place")),
    "Banias": ([35.6944, 33.2486], "Banias|Baniyas", 0.03, ("place", "natural", "waterway")),
    "Quneitra": ([35.8239, 33.1256], "Quneitra|Kuneitra", 0.05, PLACE),
    "Mount Hermon": ([35.8575, 33.4161], "Hermon|Jabal al-Shaykh", 0.06, ("natural",)),
    "Za'ura": ([35.7099, 33.2188], "Za'?ura|Zaoura", 0.03, ("place", "historic")),
}
KINDS = ("place", "aeroway", "natural", "historic", "tourism", "amenity", "building", "man_made", "bridge",
         "boundary", "office", "barrier", "religion", "leisure", "healthcare", "highway", "waterway", "mountain_pass")


def km(a, b):
    kx = 111.32 * math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((a[0] - b[0]) * kx, (a[1] - b[1]) * 110.57)


def query(lonlat, words, r):
    s, w, n, e = lonlat[1] - r, lonlat[0] - r, lonlat[1] + r, lonlat[0] + r
    q = (f'[out:json][timeout:60];(nwr[~"^name(:en)?$"~"{words}",i]({s},{w},{n},{e}););out center tags;')
    for attempt in range(5):
        try:
            r_ = requests.post(URL, data={"data": q}, headers=HEADERS, timeout=120)
            if r_.status_code == 200:
                return r_.json()["elements"]
        except requests.RequestException:
            pass
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Overpass failed for {words}")


def main():
    out, rows = {}, []
    for name, (wp, words, r, kinds) in PLACES.items():
        best = None
        for el in query(wp, words, r):
            tags = el.get("tags", {})
            if not any(k in tags for k in kinds) and not (kinds == AIR and tags.get("military") == "airfield"):
                continue
            pt = [el["lon"], el["lat"]] if "lon" in el else [el["center"]["lon"], el["center"]["lat"]]
            d = km(wp, pt)
            if best is None or d < best[0]:
                best = (d, pt, tags.get("name:en") or tags.get("name"), f"{el['type']}/{el['id']}",
                        next((f"{k}={tags[k]}" for k in KINDS if k in tags), ""))
        if best:
            d, pt, oname, oid, kind = best
            out[name] = {"coordinates": [round(pt[0], 4), round(pt[1], 4)], "osm": oid, "osm_name": oname,
                         "kind": kind, "moved_km": round(d, 2), "wikipedia": wp}
            rows.append(f"{name:18s} {d:6.2f} km  {oid:22s} {kind:28s} {oname}")
        else:
            out[name] = {"coordinates": wp, "osm": None, "wikipedia": wp}
            rows.append(f"{name:18s}   none   (kept the Wikipedia point)")
        time.sleep(1.0)
    os.makedirs(os.path.join(HERE, "osm"), exist_ok=True)
    with open(os.path.join(HERE, "osm", "snapped.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("\n".join(rows))


if __name__ == "__main__":
    main()
