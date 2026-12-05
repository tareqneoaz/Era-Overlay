import json, subprocess, time, urllib.parse, sys
res = json.load(open("candidates.json"))
for f in sys.argv[1:]:
    for k in range(4):
        q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|extmetadata|size", "titles": "File:" + f})
        out = subprocess.run(["curl", "-s", "--max-time", "40", "-A", "EraOverlayResearch/1.0 (history map films)",
                              "https://commons.wikimedia.org/w/api.php?" + q], capture_output=True, text=True).stdout
        try:
            p = list(json.loads(out)["query"]["pages"].values())[0]; break
        except Exception:
            time.sleep(45)
    else:
        print(f, "FAILED"); continue
    ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
    g = lambda k: (md.get(k) or {}).get("value", "")
    res[f] = {"url": ii.get("url"), "page": ii.get("descriptionurl"), "size": [ii.get("width"), ii.get("height")],
              "license": g("LicenseShortName"), "artist": g("Artist")[:150], "credit": g("Credit")[:200],
              "date": g("DateTimeOriginal")[:60], "desc": g("ImageDescription")[:200]}
    print(f, "|", res[f]["license"], "|", res[f]["size"], "|", res[f]["date"], "|", res[f]["credit"][:90], "|", res[f]["desc"][:90], flush=True)
    json.dump(res, open("candidates.json", "w"), indent=1, ensure_ascii=False)
    time.sleep(30)
