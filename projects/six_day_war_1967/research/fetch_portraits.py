#!/usr/bin/env python3
"""Downloads the portrait candidates of FACTS §8 from Wikimedia Commons into portraits/raw/ and prints each file's
licence as Commons states it (extmetadata), so the final picks can be recorded in FACTS §8.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/six_day_war_1967/research/fetch_portraits.py
"""
import json
import os
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "portraits", "raw")
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "EraOverlayStudio/1.0 (historical map films)"}
FILES = {
    "nasser": "File:Nasser portrait2.jpg",
    "hussein_1967": "File:King-Hussein-bin-Talal-al-Hashemi-of-Jordan-during-a-press-conference-352047190422.jpg",
    "hussein_1965": "File:King Hussein in uniform in 1965.jpg",
    "dayan_nixon": "File:Moshe Dayan and Richard Nixon.jpg",
    "amer": "File:Abdel Hakim Amer, 1955.jpg",
    "gur": "File:Mordechai Gur (997009327010205171).jpg",
    "sharon_group": "File:D705-051 Begin, Sharon. Yoffe.jpg",
    "golan_trio": "File:אשכול דיין ודדו ב-10 ביוני 1967.jpg",
}


def main():
    os.makedirs(OUT, exist_ok=True)
    lp = os.path.join(OUT, "licences.json")
    info = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
    for key, title in FILES.items():
        if key in info and os.path.exists(os.path.join(OUT, info[key]["file"])):
            continue
        for attempt in range(5):
            r = requests.get(API, params={"action": "query", "titles": title, "prop": "imageinfo", "format": "json",
                                          "iiprop": "url|extmetadata|size", "iiurlwidth": 960}, headers=HEADERS, timeout=60)
            if r.status_code == 200 and r.text.startswith("{"):
                break
            time.sleep(30 * (attempt + 1))
        page = next(iter(r.json()["query"]["pages"].values()))
        if "imageinfo" not in page:
            print(f"{key}: not found ({title})")
            continue
        ii = page["imageinfo"][0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "?")
        url = (ii.get("thumburl") or ii["url"]).replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/")
        for attempt in range(5):          # Commons asks for gentle use: standard thumbnail sizes, pauses on 429
            img = requests.get(url, headers=HEADERS, timeout=120)
            if img.status_code != 429:
                break
            time.sleep(20 * (attempt + 1))
        img.raise_for_status()
        path = os.path.join(OUT, key + os.path.splitext(url.split("?")[0])[1].lower())
        time.sleep(5)
        with open(path, "wb") as f:
            f.write(img.content)
        info[key] = {"title": title, "licence": lic, "size": [ii["width"], ii["height"]], "file": os.path.basename(path),
                     "artist": md.get("Artist", {}).get("value", "")[:200], "date": md.get("DateTimeOriginal", {}).get("value", "")[:80]}
        print(f"{key}: {lic} {ii['width']}x{ii['height']} -> {path}")
        with open(lp, "w", encoding="utf-8") as f:
            json.dump(info, f, indent=1, ensure_ascii=False)
        time.sleep(10)


if __name__ == "__main__":
    main()
