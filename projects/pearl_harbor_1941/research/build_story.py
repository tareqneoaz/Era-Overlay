#!/usr/bin/env python3
"""Writes projects/pearl_harbor_1941/story.json: "Pearl Harbor 1941: Why Japan Struck, and Why the Gamble Failed".

The owner's own script (research/owner_script.md, narration in research/narration.py with the fixes approved on 11 Dec
2026), one beat per narration part, so the owner's AI Studio take cut by transcript lands beat by beat
(audio/import/hook.wav, 01.wav ... 47.wav). Facts and places: research/FACTS.md.

Format (owner's brief): a documentary explainer with geographically grounded maps, archival photographs and restrained
data visualisations. Scene 4 rule: no reconstructed attack routes or tactical movements, so the attack is told by
stamps, restrained damage markers at the berths and airfields, and real photographs. The film is told out of date
order (background years, the attack, a flash-forward to the salvage, back to December 1941), so those beats jump
with "clock_cut" and name the span on the clock card ("clock_main" / "clock_note").

Coordinates use longitudes 0-360 (Hawaii = lon + 360) so views can cross the date line (engine Pacific mode).

Run from the studio folder:  .venv\\Scripts\\python.exe projects/pearl_harbor_1941/research/build_story.py
Rerunning drops the narration timings the build writes into story.json; the next full build restores them.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
REL = "projects/pearl_harbor_1941"
sys.path.insert(0, HERE)
import narration  # noqa: E402

TEXT = dict(narration.SCENES)

# Places [lon, lat] (FACTS §6; Hawaii and points east as lon + 360)
P = {
    "Arizona": [202.0499, 21.3648], "Battleship Row": [202.0480, 21.3625], "Oklahoma": [202.0476, 21.3624],
    "California": [202.0452, 21.3600], "West Virginia": [202.0489, 21.3638],
    "Hospital Point": [202.0310, 21.3460], "Ford Island": [202.0397, 21.3644], "Navy Yard": [202.0450, 21.3505],
    "Tank farms": [202.0580, 21.3560], "Submarine base": [202.0545, 21.3575],
    "Hickam": [202.0506, 21.3353], "Wheeler": [201.9600, 21.4831], "Kaneohe": [202.2320, 21.4505],
    "Opana": [201.9900, 21.6856], "Fort Shafter": [202.1210, 21.3470], "Honolulu": [202.1417, 21.3069],
    "Pearl Harbor": [202.0500, 21.3600],
    "Tokyo": [139.6917, 35.6895], "Manila": [120.9842, 14.5995], "Hong Kong": [114.1694, 22.3193],
    "Kota Bharu": [102.2386, 6.1254], "Singapore": [103.8198, 1.3521], "Guam": [144.7937, 13.4443],
    "Wake": [166.6406, 19.2833], "Midway": [182.6372, 28.2072], "Tarakan": [117.5800, 3.3000],
    "Enterprise": [199.0000, 21.1833], "Lexington": [188.2000, 23.0000], "San Diego": [242.8350, 32.7157],
}
# Approximate label points (regions, not places; FACTS §7)
X = {
    "China label": [111.0, 33.0], "Japan label": [138.5, 37.6], "Malaya label": [101.6, 4.4],
    "DEI label": [114.0, -2.0], "Philippines label": [122.0, 12.2], "S Indochina": [106.2, 12.6], "N Indochina": [105.8, 21.0],
    "Kido Butai": [202.0, 24.7],          # the Japanese carriers north of Oahu: position approximate [W1]
}
P.update(X)

# Camera views [lon0, lat0, lon1, lat1]
PACIFIC = [96.0, -12.0, 246.0, 52.0]
ASIA = [92.0, -12.0, 162.0, 46.0]
CHINA = [97.0, 16.0, 150.0, 47.0]
SEA = [92.0, -11.0, 150.0, 27.0]
INDOCHINA = [95.0, 3.5, 119.0, 24.5]
JAPAN_HAWAII = [128.0, 8.0, 214.0, 48.0]
HAWAII = [197.2, 17.6, 207.2, 23.6]
OAHU = [201.66, 21.20, 202.42, 21.76]
OAHU_N = [201.70, 21.28, 202.34, 21.74]
HARBOR = [201.985, 21.318, 202.112, 21.392]
ROW = [202.022, 21.349, 202.072, 21.377]
NORTH = [196.5, 18.5, 208.5, 28.5]
CENTRAL = [176.0, 12.0, 248.0, 40.0]
DEI = [94.0, -11.0, 142.0, 10.0]

US, JP = "primary", "tertiary"        # colours in meta.palette


def beat(dt, key, camera, card, **kw):
    b = {"datetime": dt, "camera_bbox": camera, "narration_text": TEXT[key], "bottom_card": card,
         "sfx_cues": kw.pop("sfx", []), "mood": kw.pop("mood", "calm"), "hide_losses": True,
         "factions": [], "corps": [], "vectors": [], "markers": kw.pop("markers", []),
         "callouts": kw.pop("callouts", []), "_key": key}
    b.update(kw)
    return b


def ev(header, body):
    return {"type": "event", "header": header, "body": body}


def pt(p):
    return P[p] if isinstance(p, str) else p


def co(text, place, detail=None):
    c = {"text": text, "coordinates": pt(place)}
    if detail:
        c["detail"] = detail
    return c


def stamp(name, place, detail=None, approx=False):
    s = {"name": name, "coordinates": pt(place)}
    if detail:
        s["detail"] = detail
    if approx:
        s["approx"] = True
    return s


def hit(*places, label=None):
    """Restrained damage markers (owner's brief): a red dot in a soft ring at a ship's berth or an airfield."""
    return [dict({"coordinates": pt(p), "style": "damage"}, **({"label": label} if label else {})) for p in places]


def icons(kind, spots, faction=US, drift=0.0, **kw):
    return [dict({"type": kind, "coordinates": pt(s), "heading": h, "faction": faction, "drift": drift}, **kw)
            for s, h in spots]


# ---- Archival photographs (FACTS §8; public domain, photos/raw/licences.json) ----
LIC_PATH = os.path.join(PROJ, "photos", "raw", "licences.json")
LIC = json.load(open(LIC_PATH, encoding="utf-8")) if os.path.exists(LIC_PATH) else {}
CREDIT = {
    "west_virginia": "U.S. Navy / National Archives", "arizona": "U.S. Navy / National Archives",
    "torpedo_run": "Imperial Japanese Navy, captured photo (U.S. Navy)", "oklahoma": "U.S. Navy / NHHC",
    "nevada": "U.S. Navy / National Archives", "hickam": "U.S. Army Air Forces", "wheeler": "U.S. Army",
    "radar_plot": "U.S. Army", "radar_set": "U.S. Army", "ha19": "U.S. Navy / NHHC",
    "tank_farm": "U.S. Navy / National Archives", "enterprise": "U.S. Navy / NHHC",
    "california_salvage": "U.S. Navy / NHHC", "west_virginia_dock": "U.S. Navy / National Archives",
    "oklahoma_righting": "U.S. Navy / NHHC", "fdr_signing": "Library of Congress",
    "yamamoto": "Public domain (Japan)", "nagumo": "Public domain (Japan)", "wallin": "U.S. Navy / NHHC",
}


def img(key):
    hits = sorted(glob.glob(os.path.join(PROJ, "photos", "raw", key + ".*")))
    hits = [h for h in hits if not h.endswith(".json")]
    return f"{REL}/photos/raw/{os.path.basename(hits[0])}" if hits else f"{REL}/photos/raw/{key}.jpg"


def photo(key, caption, side="right", width=600, anchor=None, focus=None):
    p = {"img": img(key), "caption": caption, "credit": CREDIT[key] + " · public domain", "side": side,
         "width": width}
    if anchor:
        p["anchor"] = pt(anchor)
    if focus:
        p["focus"] = focus
    return p


def portrait(key, name, role, anchor=None):
    pc = {"img": img(key), "name": name, "role": role}
    if anchor:
        pc["anchor"] = pt(anchor)
    return pc


# ---- Areas (Natural Earth outlines; research/build_areas.py writes osm/areas.json after the map data fetch) ----
AREAS_PATH = os.path.join(HERE, "osm", "areas.json")
AREAS = json.load(open(AREAS_PATH, encoding="utf-8")) if os.path.exists(AREAS_PATH) else {}
OAHU_AREA = AREAS.get("oahu") or [[201.73, 21.58], [201.97, 21.72], [202.07, 21.58], [202.28, 21.44], [202.35, 21.29],
                                  [202.18, 21.25], [202.00, 21.30], [201.78, 21.37], [201.72, 21.47]]
HL_OAHU = {"area": OAHU_AREA, "name": "Oahu", "lift": True, "draw_sec": 2.4}
HL_CHINA = {"country": "China"}
HL_JAPAN = {"country": "Japan"}
HL_INDOCHINA = [{"country": c} for c in ("Vietnam", "Laos", "Cambodia")]
HL_DEI = {"country": "Indonesia", "lift": True}

# ---- The loss panel (Scene 5; FACTS §3): people and equipment apart, only the 7 Dec ship status ----
COLS = [{"name": "United States", "color": "#4D8DFF"}, {"name": "Japan", "color": "#F0473E"}]


def tally(stage):
    """stage 1: people (US), 2: + equipment (US) and ships, 3: + Japan, 4: all (no new counts)."""
    new = lambda s: stage == s
    us_people = stage >= 1
    jp = stage >= 3
    rows_people = [
        {"label": "Killed", "cells": [{"v": 2403, "new": new(1)} if us_people else {},
                                      {"v": 64, "new": new(3)} if jp else {}]},
        {"label": "Wounded", "cells": [{"v": 1178, "new": new(1)} if us_people else {},
                                       {"v": None} if jp else {}]},
        {"label": "Captured", "cells": [{"v": None} if us_people else {}, {"v": 1, "new": new(3)} if jp else {}]},
    ]
    groups = [{"name": "PEOPLE", "rows": rows_people}]
    if stage >= 2:
        groups.append({"name": "EQUIPMENT", "rows": [
            {"label": "Aircraft destroyed or lost", "cells": [{"v": 188, "new": new(2)}, {"v": 29, "new": new(3)} if jp else {}]},
            {"label": "Aircraft damaged", "cells": [{"v": 159, "new": new(2)}, {"v": None} if jp else {}]},
            {"label": "Midget submarines lost", "cells": [{"v": None}, {"v": 5, "new": new(3)} if jp else {}]},
        ]})
    t = {"title": "7 DECEMBER 1941 · THE TOLL", "columns": COLS, "groups": groups}
    if stage >= 2:
        t["ships"] = {"label": "US BATTLESHIPS, 7 DEC",
                      "status": ["sunk", "sunk", "sunk", "sunk", "beached", "damaged", "damaged", "damaged"],
                      "note": "4 sank · Nevada beached · 3 damaged"}
    return t


TOLL_NOTE = "US dead include 68 civilians; at least 49 by the Park Service count"

BEATS = [
    # ---------------- SCENE 1: THE SHOCK ----------------
    beat("1941-12-07T07:55", "why", HAWAII,
         ev("7 DECEMBER 1941", "Pearl Harbor, Oahu, Territory of Hawaii"),
         highlight=HL_OAHU, stamp=stamp("PEARL HARBOR", "Pearl Harbor", "US Pacific Fleet base"),
         photo=photo("west_virginia", "USS West Virginia burning, 7 December 1941"), mood="calm", hide_time=True),
    beat("1941-12-07T08:00", "answers", PACIFIC,
         ev("THREE ANSWERS", "Resources · readiness · a miscalculation"), hide_time=True,
         callouts=[co("JAPAN", "Japan label"), co("PEARL HARBOR", "Pearl Harbor")]),

    # ---------------- SCENE 2: JAPAN'S STRATEGIC GAMBLE ----------------
    beat("1937-07-07", "china", CHINA, ev("SINCE JULY 1937", "Japan at war in China"),
         clock_cut=True, clock_main="1937", clock_note="War in China",
         highlight=[HL_CHINA, dict(HL_JAPAN, persist=True)],
         callouts=[co("CHINA", "China label"), co("JAPAN", "Japan label")]),
    beat("1941-07-01", "resources", SEA, ev("WHAT JAPAN NEEDED", "Oil, rubber and other strategic materials"),
         clock_cut=True, clock_main="1941", clock_note="The road to war",
         callouts=[co("BRITISH MALAYA", "Malaya label", "rubber, tin"),
                   co("DUTCH EAST INDIES", "DEI label", "oil"),
                   co("PHILIPPINES", "Philippines label", "US territory"),
                   co("HONG KONG", "Hong Kong", "British")]),
    beat("1941-07-28", "indochina", INDOCHINA, ev("JULY 1941", "Japan occupies southern French Indochina"),
         highlight=HL_INDOCHINA, hide_time=True,
         callouts=[co("SOUTHERN INDOCHINA", "S Indochina", "occupied 24–28 July"),
                   co("NORTHERN INDOCHINA", "N Indochina", "occupied Sept 1940")]),
    beat("1941-08-01", "embargo", ASIA, ev("26 JULY – 1 AUGUST 1941", "Assets frozen; US oil embargo"), hide_time=True,
         callouts=[co("JAPAN", "Japan label", "cut off from oil"), co("DUTCH EAST INDIES", "DEI label")]),
    beat("1941-08-01T12:00", "reserves", ASIA, ev("OIL IN RESERVE", "Perhaps 18 months to two years"),
         hide_time=True, clock_note="August 1941",
         callouts=[co("JAPAN", "Japan label", "18 months to 2 years of oil")]),
    beat("1941-11-01", "yamamoto", JAPAN_HAWAII,
         ev("ADMIRAL ISOROKU YAMAMOTO", "Commander-in-chief, Combined Fleet"),
         clock_cut=True, clock_main="1941", clock_note="The plan",
         portrait=portrait("yamamoto", "Isoroku Yamamoto", "Commander-in-chief, Combined Fleet"),
         callouts=[co("TOKYO", "Tokyo")]),
    beat("1941-11-05", "strategy", PACIFIC, ev("THE PLAN", "Take the resource areas; weaken the fleet that could stop it"),
         clock_main="1941", clock_note="The plan",
         callouts=[co("PHILIPPINES", "Philippines label", "US"), co("GUAM", "Guam", "US"), co("WAKE", "Wake", "US"),
                   co("HAWAII", "Pearl Harbor", "US Pacific Fleet"), co("MALAYA", "Malaya label", "British")]),
    beat("1941-11-15", "calculation", HAWAII, ev("THE TARGET", "The US Pacific Fleet at Pearl Harbor"),
         clock_main="1941", clock_note="The plan",
         callouts=[co("PEARL HARBOR", "Pearl Harbor", "US Pacific Fleet"), co("HONOLULU", "Honolulu")]),
    beat("1941-11-20", "assumption", JAPAN_HAWAII,
         ev("THE ASSUMPTION", "A sudden disaster would sap America's will for a long war"),
         clock_main="1941", clock_note="The plan",
         callouts=[co("JAPAN", "Japan label"), co("PEARL HARBOR", "Pearl Harbor")]),

    # ---------------- SCENE 3: WARNINGS AND VULNERABILITIES ----------------
    beat("1941-11-27", "warnings", OAHU, ev("27 NOVEMBER 1941", "War warning sent to Pacific commanders"),
         clock_cut=True, hide_time=True,
         callouts=[co("PEARL HARBOR", "Pearl Harbor"), co("HONOLULU", "Honolulu")]),
    beat("1941-12-06", "intercepts", OAHU, ev("THE INTERCEPTS", "Diplomatic traffic; nothing pointed directly to Pearl Harbor"),
         hide_time=True,
         callouts=[co("PEARL HARBOR", "Pearl Harbor")]),
    beat("1941-12-06T18:00", "sabotage", OAHU, ev("AGAINST SABOTAGE", "Aircraft parked close together, easy to guard"),
         hide_time=True,
         callouts=[co("WHEELER FIELD", "Wheeler"), co("HICKAM FIELD", "Hickam")]),
    beat("1941-12-07T07:02", "radar", OAHU_N, ev("7:02 A.M.", "Opana radar: a large formation, about 132 miles north"),
         stamp=stamp("OPANA RADAR SITE", "Opana", "SCR-270 mobile radar"),
         photo=photo("radar_plot", "The Opana radar plot of 7 December 1941", side="right")),
    beat("1941-12-07T07:20", "tyler", OAHU_N, ev("ABOUT 7:20 A.M.", "Lt Kermit Tyler expects B-17s from California"),
         stamp=stamp("FORT SHAFTER", "Fort Shafter", "Information Center", approx=True)),
    beat("1941-12-07T07:45", "unprepared", HARBOR, ev("ABOUT 7:45 A.M.", "The radar report went no further"),
         callouts=[co("BATTLESHIP ROW", "Battleship Row"), co("FORD ISLAND", "Ford Island")]),

    # ---------------- SCENE 4: THE ATTACK ----------------
    beat("1941-12-07T07:48", "assault", OAHU, ev("7:48 A.M.", "About 353 carrier aircraft, in two waves"),
         mood="battle", climax=True, sfx=["cannon_salvo"], highlight=dict(HL_OAHU, lift=False, fill_alpha=0.08),   # light tint: real clouds over the ranges turn pink
         markers=hit("Wheeler", "Hickam", "Kaneohe"),
         photo=photo("torpedo_run", "Battleship Row under torpedo attack, photographed from a Japanese aircraft")),
    beat("1941-12-07T07:53", "waves", OAHU, ev("TWO WAVES", "The second came about an hour after the first"),
         mood="battle", sfx=["cannon_salvo"],
         photo=photo("hickam", "Hickam Field after the attack")),
    beat("1941-12-07T07:57", "shallow", HARBOR, ev("A SHALLOW HARBOR", "Torpedoes adapted; armor-piercing bombs"),
         mood="battle", sfx=["cannon_salvo"], markers=hit("West Virginia", "California"),
         callouts=[co("BATTLESHIP ROW", "Battleship Row"), co("FORD ISLAND", "Ford Island")]),
    beat("1941-12-07T08:06", "arizona", ROW, ev("ABOUT 8:06 A.M.", "USS Arizona: 1,177 of her crew killed"),
         mood="battle", climax=True, sfx=["cannon_salvo"], markers=hit("Arizona"),
         stamp=stamp("USS ARIZONA", "Arizona", "forward magazines explode"),
         photo=photo("arizona", "USS Arizona burning, 7 December 1941", side="left")),
    beat("1941-12-07T08:10", "oklahoma", ROW, ev("USS OKLAHOMA", "Capsized; 429 sailors and Marines killed"),
         mood="battle", hide_time=True, markers=hit("Oklahoma"),
         photo=photo("oklahoma", "USS Oklahoma capsized, beside USS Maryland", side="left")),
    beat("1941-12-07T09:10", "nevada", HARBOR, ev("USS NEVADA", "Underway, then beached at Hospital Point"),
         hide_time=True, mood="battle", markers=hit("Hospital Point"),
         stamp=stamp("HOSPITAL POINT", "Hospital Point", "Nevada beached", approx=True),
         photo=photo("nevada", "USS Nevada beached at Hospital Point, 9:25 a.m.", side="left")),
    beat("1941-12-07T09:20", "airfields", OAHU, ev("THE AIRFIELDS", "Aircraft destroyed or damaged across Oahu"),
         hide_time=True, mood="battle",
         callouts=[co("WHEELER", "Wheeler"), co("HICKAM", "Hickam"), co("KANEOHE", "Kaneohe")],
         photo=photo("wheeler", "Wheeler Field under attack")),
    beat("1941-12-07T09:30", "civilians", OAHU, ev("CIVILIANS", "At least 49 killed, possibly 68"),
         hide_time=True, callouts=[co("HONOLULU", "Honolulu", "anti-aircraft shells fell here")]),
    beat("1941-12-07T10:00", "struck", OAHU, ev("BY MID-MORNING", "Fleet, airfields and people of Oahu struck"),
         hide_time=True),

    # ---------------- SCENE 5: THE TOLL ----------------
    beat("1941-12-07T12:00", "toll", OAHU, ev("THE TOLL", TOLL_NOTE), hide_time=True, tally=tally(1)),
    beat("1941-12-07T12:01", "losses", OAHU, ev("AIRCRAFT AND SHIPS", "Ship status on 7 December"),
         hide_time=True, tally=tally(2)),
    beat("1941-12-07T12:02", "japan_losses", OAHU, ev("JAPAN'S LOSSES", "64 killed (55 airmen, 9 submariners); other counts about 130"),
         hide_time=True, tally=tally(3)),
    beat("1941-12-07T12:03", "balance", OAHU, ev("THE BALANCE", "Far greater American losses"),
         hide_time=True, tally=tally(4)),

    # ---------------- SCENE 6a: WHAT SURVIVED ----------------
    beat("1941-12-07T12:04", "carriers", CENTRAL, ev("NOT IN HARBOR", "Enterprise, Lexington, Saratoga"),
         hide_time=True, climax=True, chapter={"kicker": "PART SIX", "title": "WHAT SURVIVED"},
         icons=icons("warship", [("Enterprise", 0), ("Lexington", 135), ("San Diego", 200)]),
         callouts=[co("USS ENTERPRISE", "Enterprise", "about 200 miles west (approx.)"),
                   co("USS LEXINGTON", "Lexington", "bound for Midway (approx.)"), co("MIDWAY", "Midway"),
                   co("USS SARATOGA", "San Diego", "San Diego"), co("PEARL HARBOR", "Pearl Harbor")]),
    beat("1941-12-07T12:05", "carrier_age", CENTRAL, ev("THE CARRIERS", "Air power across ocean distances"),
         hide_time=True,
         icons=icons("warship", [("Enterprise", 0), ("Lexington", 135), ("San Diego", 200)]),
         photo=photo("enterprise", "USS Enterprise, June 1941")),
    beat("1941-12-07T12:06", "infrastructure", HARBOR,
         ev("LEFT INTACT", "Shipyard, submarine base, fuel: more than 4 million barrels"),
         hide_time=True,
         callouts=[co("TANK FARMS", "Tank farms"), co("NAVY YARD", "Navy Yard"), co("SUBMARINE BASE", "Submarine base")],
         photo=photo("tank_farm", "Submarine base and fuel tank farms, October 1941", side="left")),
    beat("1941-12-07T13:00", "nagumo", NORTH, ev("VICE ADMIRAL CHUICHI NAGUMO", "Strike-force commander"),
         hide_time=True, portrait=portrait("nagumo", "Chuichi Nagumo", "Vice Admiral, strike-force commander"),
         icons=icons("warship", [("Kido Butai", 135)], faction=JP),
         callouts=[co("JAPANESE CARRIERS", "Kido Butai", "north of Oahu (position approx.)"), co("OAHU", "Pearl Harbor")]),
    beat("1941-12-07T13:30", "withdrew", NORTH, ev("NAGUMO WITHDRAWS", "No further strike"),
         hide_time=True, icons=icons("warship", [("Kido Butai", 135)], faction=JP, drift=14.0)),

    # ---------------- SCENE 6b: THE FLEET RECOVERED (flash-forward) ----------------
    beat("1942-01-09", "recovered", HARBOR, ev("SIX OF EIGHT", "battleships later returned to service"),
         clock_cut=True, clock_main="1942 – 1944", clock_note="Flash-forward", climax=True,
         chapter={"kicker": "PART SEVEN", "title": "THE FLEET RECOVERED"},
         photo=photo("california_salvage", "USS California during salvage, early 1942")),
    beat("1942-06-09", "salvaged", HARBOR, ev("RAISED AND RESTORED", "Nevada, California, West Virginia"),
         clock_main="1942 – 1944", clock_note="Flash-forward",
         photo=photo("west_virginia_dock", "USS West Virginia entering dry dock, 9 June 1942")),
    beat("1943-03-08", "lost_ships", ROW, ev("NEVER RETURNED", "Arizona, Oklahoma, and the old Utah"),
         clock_main="1942 – 1944", clock_note="Flash-forward",
         stamp=stamp("USS ARIZONA", "Arizona", "a permanent wreck"),
         photo=photo("oklahoma_righting", "Righting USS Oklahoma, 1943", side="left")),
    beat("1943-03-09", "wallin", HARBOR, ev("CAPTAIN HOMER N. WALLIN", "Led the salvage at Pearl Harbor"),
         clock_main="1942 – 1944", clock_note="Flash-forward",
         portrait=portrait("wallin", "Homer N. Wallin", "Salvage officer (later photo)")),
    beat("1944-01-01", "rebuild", HARBOR, ev("THE FLEET REBUILT", "Damaged, not eliminated"),
         clock_main="1942 – 1944", clock_note="Flash-forward"),

    # ---------------- SCENE 7: THE GAMBLE THAT FAILED ----------------
    beat("1941-12-08", "offensive", PACIFIC,
         ev("7–8 DECEMBER 1941", "American and British positions struck"),
         clock_cut=True, hide_time=True, clock_main="7–8 December 1941", clock_note="Local dates · back to 1941",
         markers=hit("Kota Bharu", "Singapore", "Hong Kong", "Manila", "Guam", "Wake", label="8 Dec")
         + hit("Midway", label="7 Dec"),   # Midway lies east of the date line: shelled on the evening of 7 Dec local
         callouts=[co("MALAYA", "Kota Bharu"), co("HONG KONG", "Hong Kong"), co("PHILIPPINES", "Manila"),
                   co("GUAM", "Guam"), co("WAKE", "Wake"), co("MIDWAY", "Midway")]),
    beat("1942-01-11", "dei", DEI, ev("11 JANUARY 1942", "First landings in the Dutch East Indies"),
         clock_cut=True, hide_time=True, clock_note="Ahead to January 1942",
         highlight=HL_DEI, stamp=stamp("TARAKAN", "Tarakan", "first landing", approx=True)),
    beat("1941-12-08T09:00", "opinion", PACIFIC, ev("AMERICAN OPINION", "Divided before; transformed after"),
         clock_cut=True, hide_time=True, clock_note="Back to December 1941",
         callouts=[co("PEARL HARBOR", "Pearl Harbor")]),
    beat("1941-12-08T12:30", "congress", PACIFIC,
         ev("8 DECEMBER 1941", "War on Japan; Germany and Italy follow on 11 December"), hide_time=True, climax=True,
         photo=photo("fdr_signing", "Roosevelt signs the declaration of war, 8 December 1941")),
    beat("1941-12-11", "weakness", PACIFIC, ev("THE FATAL WEAKNESS", "American power could still become decisive"),
         hide_time=True, clock_main="December 1941", clock_note="The gamble's weakness",
         callouts=[co("JAPAN", "Japan label"), co("PEARL HARBOR", "Pearl Harbor")]),
    beat("1941-12-12", "retained", HARBOR, ev("WHAT AMERICA KEPT", "Industry, bases, carriers, a fleet to salvage"),
         hide_time=True, clock_main="December 1941", clock_note="What America kept",
         callouts=[co("TANK FARMS", "Tank farms"), co("NAVY YARD", "Navy Yard")]),
    beat("1941-12-13", "failed", PACIFIC, ev("THE GAMBLE", "Time bought; the power that would confront Japan intact"),
         hide_time=True, clock_main="1941 – 1945", clock_note="The long war",
         callouts=[co("JAPAN", "Japan label"), co("PEARL HARBOR", "Pearl Harbor")]),
]


def main():
    assert [b["_key"] for b in BEATS] == [k for k, _ in narration.SCENES], "beats must follow the narration order"
    for i, b in enumerate(BEATS, 1):
        b["beat_id"] = i
        b.pop("_key")
    yt_path = os.path.join(HERE, "youtube.json")
    youtube = json.load(open(yt_path, encoding="utf-8")) if os.path.exists(yt_path) else {}
    story = {
        "meta": {
            "title": "Pearl Harbor 1941: Why Japan Struck, and Why the Gamble Failed",
            "unit_scale": 1000,
            "unit_legend": False,
            "timeline_bar": False,
            "fps": 60,
            "master_bbox": PACIFIC,
            "map_style": "satellite",
            "satellite_source": "nasa",
            "satellite_grade": "ocean",
            "sentinel_prefer": True,          # cloud-free Sentinel-2 over Oahu on the wider views too
            "base_mosaic": False,
            "satellite_tiles": [
                {"bbox": [197.0, 17.5, 207.5, 23.8], "px": 4000},       # the Hawaiian islands
                {"bbox": [201.60, 21.15, 202.45, 21.80], "px": 3000},   # Oahu
            ],
            "sentinel": {
                "year": 2023,
                # one clear pass on 18 Jan 2023 (tiles 4QEJ and 4QFJ of the same orbit, so no seam): only the Oahu
                # window of each was read from the open Sentinel-2 archive (data/sentinel2/win/oahu_20230118.json)
                "scenes": [{"path": "data/sentinel2/win/S2A_4QEJ_20230118_0_L2A_oahu.png", "epsg": 32604,
                            "transform": [10, 0, 570320, 0, -10, 2400000]},
                           {"path": "data/sentinel2/win/S2A_4QFJ_20230118_0_L2A_oahu.png", "epsg": 32604,
                            "transform": [10, 0, 600000, 0, -10, 2400000]}],
                "tiles": [{"bbox": [201.96, 21.30, 202.13, 21.40], "res_deg": 0.00009},   # Pearl Harbor
                          {"bbox": [201.68, 21.24, 202.38, 21.695], "res_deg": 0.00025}],  # Oahu
            },
            "region_label": "PACIFIC · MODERN BORDERS",
            "minimap_bbox": [90.0, -15.0, 250.0, 55.0],
            "clock": "hours",
            "clock_suffix": "Hawaii time",
            "palette": {"faction_primary_navy": "#4D8DFF", "faction_tertiary_slate": "#F0473E"},
            "intro_zoom": 1.1,
            "sound_style": "punchy",
            "voice": "import",
            "loss_label": "KILLED",
            "hook": {
                "kicker": "7 December 1941 · Oahu, Hawaii",
                "count_to": 2403,
                "count_label": "Americans killed",
                "line": "The air attack began at 7:48 on a Sunday morning.",
                "narration": narration.HOOK,
            },
            "opening": {"kicker": "7 December 1941", "title": "PEARL HARBOR",
                        "spot": [960, 580, 1810, 1000, "right"],   # open sea below Hawaii: the pins and markers stay clear
                        "subtitle": "Why Japan struck, and why the gamble failed"},
            "closing": {
                "stat": "6 of 8",
                "stat_detail": "US battleships hit at Pearl Harbor returned to service",
                "question": "Was Pearl Harbor a blunder, or Japan's only gamble left?",
                "prompt": "Tell us in the comments.",
                "cta": "History mapped on its real clock, on the real ground.",
                "tagline": "History mapped on its real clock, layer by layer.",
                "anchor": P["Pearl Harbor"],
            },
            "pronunciations": {"Oahu": "Oh-ah-hoo", "Nagumo": "Nah-goo-moh", "Sakamaki": "Sah-kah-mah-kee",
                               "Yamamoto": "Yah-mah-moh-toh"},
            "loss_note": (
                "Japanese dead: 64 (55 airmen and nine midget-submarine crew), as in the script; some counts give about "
                "129-130. Civilian dead: at least 49 (US National Park Service) and possibly 68; the total of 2,403 "
                "counts 68 civilians. Oil reserves: estimates run from about 18 months to less than two years. No attack "
                "routes or tactical movements are drawn: places and damage only. Damage markers sit at the ships' "
                "berths and the airfields; berth positions are approximate. Carrier positions on 7 December and the "
                "Japanese carrier force north of Oahu are approximate; ship symbols show the kind of ship, not number "
                "or size. The film is told out of date order: background (1937-1941), the attack, a flash-forward to "
                "the salvage (1942-1944) and back to December 1941; the clock card says so. Highlighted areas and the "
                "minimap use modern borders (Natural Earth, public domain): French Indochina is shown as today's "
                "Vietnam, Laos and Cambodia, the Dutch East Indies as today's Indonesia. Satellite imagery shows the "
                "modern landscape (NASA GIBS, public domain; contains modified Copernicus Sentinel data 2023). "
                "Photographs: public domain, from the US National Archives, the Naval History and Heritage Command "
                "and the Library of Congress via Wikimedia Commons; the portraits of Yamamoto and Nagumo and the "
                "torpedo-attack photograph taken from a Japanese aircraft are Japanese photographs in the public domain. "
                "Hospital Point, Fort Shafter, the Navy Yard, the submarine base, the tank farms and the Japanese "
                "carriers are placed approximately. The clock shows Hawaii time; the attacks west of the date line "
                "fell on 8 December local time, the same morning as Pearl Harbor. The film also jumps ahead to January "
                "1942 (the Dutch East Indies) and back. 'More than four million barrels' rounds the roughly 4.5 million "
                "barrels in the tank farms."),
            "youtube": youtube,
        },
        "settlements": [
            {"name": "Honolulu", "coordinates": P["Honolulu"], "major": True, "max_view": 3.0},
            {"name": "Tokyo", "coordinates": P["Tokyo"], "major": True},
            {"name": "Manila", "coordinates": P["Manila"], "major": False},
            {"name": "Singapore", "coordinates": P["Singapore"], "major": False},
        ],
        "roads": [],
        "thumbnails": {"frame_sec": 120, "focus": [960, 540], "zoom": 1.2, "a_big": "7 DEC 1941",
                       "a_banner": "PEARL HARBOR", "a_small": "Why Japan struck",
                       "b_date": "7 Dec 1941", "b_time": "7:48 a.m.", "b_banner": "THE GAMBLE"},
        "beats": BEATS,
    }
    out = os.path.join(PROJ, "story.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(story, f, indent=2, ensure_ascii=False)
    words = sum(len(b["narration_text"].split()) for b in BEATS) + len(narration.HOOK.split())
    print(f"[Story] {len(BEATS)} beats, {words} narration words (about {words / 145:.1f} min) -> {out}")


if __name__ == "__main__":
    main()
