#!/usr/bin/env python3
"""Downloads the film's archival photographs and portraits (FACTS §9) from Wikimedia Commons into photos/raw/ and
records each file's licence as Commons states it (extmetadata) in photos/raw/licences.json. Only public-domain
files are kept (US Navy / National Archives / Library of Congress work, or Japanese photographs out of copyright);
anything else is reported and skipped. The owner approved these downloads on 11 Dec 2026.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/pearl_harbor_1941/research/fetch_photos.py
"""
import json
import os
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "photos", "raw")
API = "https://commons.wikimedia.org/w/api.php"
# Wikimedia's robot policy asks for a contact in the user-agent; it is read from the environment (ERA_CONTACT),
# never stored in this file
HEADERS = {"User-Agent": "EraOverlayStudio/1.0 (historical map films" +
           (f"; {os.environ['ERA_CONTACT']}" if os.environ.get("ERA_CONTACT") else "") + ")"}
WIDTH = 960                       # a standard Commons thumbnail step (cached; cards are at most ~700 px wide)
FILES = {
    # 7 December 1941
    "west_virginia": "File:USS West Virginia (BB-48) burning at Pearl Harbor 1941.jpg",
    "arizona": "File:The USS Arizona (BB-39) burning after the Japanese attack on Pearl Harbor - NARA 195617 - Edit.jpg",
    "torpedo_run": "File:Battleship-row-torpedos.jpg",
    "oklahoma": "File:USS Oklahoma (BB-37) capsized at Pearl Harbor 1941.jpg",
    "nevada": "File:USS Nevada temporarily beached on hospital point 925AM NARA-80-G-19940.jpg",
    "hickam": "File:Hickam Field (7 Dec. 41).jpg",
    "wheeler": "File:Wheeler Field under attack 1941.jpg",
    "radar_plot": "File:Opana SCR-270 radar display Dec 7, 1941.jpeg",
    "radar_set": "File:SCR-270 Radar Antenna.jpg",
    "ha19": "File:HA-19 Japanese midget submarine grounded on an Oahu Beach, December 1941.jpg",
    # what survived
    "tank_farm": "File:Aerial view of the Pearl Harbor submarine base and adjacent fuel tank farms on 13 October 1941 (80-G-182880).jpg",
    "enterprise": "File:USS Enterprise (CV-6) underway in June 1941.jpg",
    # the fleet recovered
    "california_salvage": "File:USS California (BB-44) during salvage at Pearl Harbor early 1942.jpg",
    "west_virginia_dock": "File:USS West Virginia Progress picture No.2 6-9-42, Entering drydock (FCP) - NARA - 296918.jpg",
    "oklahoma_righting": "File:Oklahoma Righting 01.jpg",
    # the gamble that failed
    "fdr_signing": "File:Franklin Roosevelt signing declaration of war against Japan.jpg",
    # portraits
    "yamamoto": "File:Yamamoto-Isoroku.jpg",
    "nagumo": "File:Chuichi Nagumo.jpg",
    "wallin": "File:NH 95691 Rear Admiral Homer N. Wallin, USN.jpg",
}
OK = ("public domain", "pd", "cc0")


def get(url, **kw):
    for attempt in range(8):          # Commons asks for gentle use: wait as long as it says on 429
        r = requests.get(url, headers=HEADERS, timeout=120, **kw)
        if r.status_code != 429 and (not kw.get("params") or r.text.startswith("{")):
            return r
        wait = int(r.headers.get("retry-after") or 0) + 15 * (attempt + 1)
        print(f"  (rate-limited, waiting {wait} s)", flush=True)
        time.sleep(wait)
    r.raise_for_status()
    return r


def _shrink(path, long_side=1600):
    """Keeps the film's copy at a sensible size (cards are at most ~700 px wide on screen)."""
    from PIL import Image
    im = Image.open(path)
    if max(im.size) > long_side:
        im.thumbnail((long_side, long_side), Image.LANCZOS)
        im.convert("RGB").save(path, quality=92)


def main():
    os.makedirs(OUT, exist_ok=True)
    lp = os.path.join(OUT, "licences.json")
    info = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
    todo = {k: t for k, t in FILES.items()
            if not (k in info and os.path.exists(os.path.join(OUT, info[k].get("file", "-"))))}
    if not todo:
        return
    # one batched API request for every file (the API rate-limits scripts per request)
    r = get(API, params={"action": "query", "titles": "|".join(todo.values()), "prop": "imageinfo", "format": "json",
                         "iiprop": "url|extmetadata|size", "iiurlwidth": WIDTH})
    q = r.json()["query"]
    norm = {n["to"]: n["from"] for n in q.get("normalized", [])}
    pages = {norm.get(p["title"], p["title"]): p for p in q["pages"].values()}
    for key, title in todo.items():
        page = pages.get(title) or pages.get(title.replace("_", " "))
        if not page or "imageinfo" not in page:
            print(f"{key}: not found ({title})", flush=True)
            continue
        ii = page["imageinfo"][0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "?")
        rec = {"title": title, "licence": lic, "size": [ii["width"], ii["height"]],
               "artist": md.get("Artist", {}).get("value", "")[:300],
               "credit": md.get("Credit", {}).get("value", "")[:300],
               "date": md.get("DateTimeOriginal", {}).get("value", "")[:80],
               "description": md.get("ImageDescription", {}).get("value", "")[:500]}
        if not any(lic.lower().startswith(p) for p in OK):
            print(f"{key}: SKIPPED, licence {lic!r}", flush=True)
            info[key] = rec
        else:
            # a standard thumbnail step (Wikimedia asks scripts to use those sizes, not originals)
            url = (ii.get("thumburl") or ii["url"]).split("?")[0].replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/")
            try:
                img = get(url)
                img.raise_for_status()
            except requests.RequestException as e:
                print(f"{key}: download failed ({str(e)[:80]}); run again later", flush=True)
                continue
            path = os.path.join(OUT, key + os.path.splitext(url)[1].lower())
            with open(path, "wb") as f:
                f.write(img.content)
            _shrink(path)
            rec["file"] = os.path.basename(path)
            info[key] = rec
            print(f"{key}: {lic} {ii['width']}x{ii['height']} -> {path}", flush=True)
        with open(lp, "w", encoding="utf-8") as f:
            json.dump(info, f, indent=1, ensure_ascii=False)
        time.sleep(45)                # gentle pacing: Commons throttles shared cloud addresses


if __name__ == "__main__":
    main()
