"""Motion library demo reel (workflow Gate 0): every new living-motion technique once, on the real Pearl Harbor
map, with the approved effects library. Not a film: positions of aircraft, guns and timings are illustrative
(berths from projects/pearl_harbor_1941/research/FACTS.md section 6). Writes ../story.json.
Map data: projects/motion_demo/gis is Pearl Harbor's gis folder (a link in the cloud; on the PC copy
projects/pearl_harbor_1941/gis there, or run engine/gis_fetcher.py --project motion_demo)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PH = json.load(open(os.path.join(HERE, "..", "..", "pearl_harbor_1941", "story.json"), encoding="utf-8"))

meta = {k: PH["meta"][k] for k in ("map_style", "satellite_source", "satellite_grade", "satellite_tiles", "sentinel",
                                    "sentinel_prefer", "base_mosaic", "minimap_bbox", "palette", "unit_legend",
                                    "timeline_bar", "region_label", "clock", "clock_suffix", "master_bbox")
        if k in PH["meta"]}
meta.update({"title": "Motion library demo", "loss_label": "", "unit_scale": 1000, "fx_gain": 0.55,
             "loss_note": "Demonstration of animation techniques. Aircraft numbers, paths, gun positions and timings "
                          "are illustrative; ship berths are approximate (Pearl Harbor FACTS.md)."})

WIDE = [201.7, 21.28, 202.34, 21.74]
ROW = [202.022, 21.349, 202.072, 21.377]         # Battleship Row, the film's close view
SOUTH = [201.93, 21.27, 202.13, 21.385]
SHIPS = {"California": [202.0452, 21.3600], "Oklahoma": [202.0476, 21.3624], "West Virginia": [202.0489, 21.3638],
         "Arizona": [202.0499, 21.3648], "Nevada": [202.0511, 21.3661]}


def ships(fates=None):
    fates = fates or {}
    out = []
    for name, xy in SHIPS.items():
        ic = {"type": "warship", "coordinates": xy, "heading": 228, "faction": "primary", "scale": 0.85}
        if name in fates:
            ic.update(fates[name])
        out.append(ic)
    return out


def card(n, title, body):
    return {"type": "event", "header": f"MOTION LIBRARY {n} / 7 · {title}", "body": body}


G = lambda x, y: [round(202.02027 + x * 2.7839e-5, 5), round(21.377 - y * 2.5926e-5, 5)]   # close-view pixel -> lon/lat
JP = "tertiary"                                   # Japanese aircraft: the film's red

beats = [
    {"datetime": "1941-12-07T07:40", "camera_bbox": WIDE, "duration_sec": 10, "tilt": 0.5,
     "bottom_card": card(1, "AIRCRAFT FORMATIONS", "Planes fly in formation with their shadows; the map tilts in 3D"),
     "flights": [{"type": "plane", "count": 7, "formation": "vee", "from": [202.03, 21.73], "to": [202.05, 21.40],
                  "fly_sec": 8.5, "faction": JP},
                 {"type": "plane", "count": 5, "formation": "echelon", "from": [201.80, 21.67],
                  "to": [201.95, 21.40], "fly_sec": 8.5, "faction": JP, "start": 0.8}]},
    {"datetime": "1941-12-07T07:55", "camera_bbox": ROW, "duration_sec": 12, "tilt": 0.35, "icons": ships(),
     "bottom_card": card(2, "DIVE-BOMBING", "Planes peel off one by one, dive, release and pull out; flak bursts"),
     "flights": [{"type": "plane", "count": 5, "formation": "vee", "from": G(1500, 150), "to": G(1150, 330),
                  "fly_sec": 2.4, "faction": JP, "attack": "dive", "peel_gap": 0.75, "start": 1.4,
                  "targets": [SHIPS["California"], SHIPS["Nevada"], SHIPS["Arizona"], SHIPS["Oklahoma"],
                              SHIPS["West Virginia"]], "exit": 120}],
     "flak": [{"coordinates": G(1000, 450), "radius": 200, "rate": 5, "start": 1.0,
               "from": [SHIPS["California"], SHIPS["Nevada"]]}]},
    {"datetime": "1941-12-07T07:57", "camera_bbox": ROW, "duration_sec": 13, "tilt": 0.35,
     "icons": ships({"Oklahoma": {"fate": "capsize", "fate_at": 8.9}, "West Virginia": {"fate": "list", "fate_at": 9.4}}),
     "bottom_card": card(3, "TORPEDO ATTACK", "A low run, the torpedo's wake, a water column; a ship rolls over"),
     "flights": [{"type": "plane", "count": 3, "formation": "line", "from": G(1650, 880), "to": G(1210, 700),
                  "fly_sec": 2.5, "faction": JP, "attack": "torpedo", "peel_gap": 0.5, "torpedo_sec": 1.8,
                  "start": 1.4, "targets": [SHIPS["California"], SHIPS["Oklahoma"], SHIPS["West Virginia"]]}]},
    {"datetime": "1941-12-07T08:06", "camera_bbox": ROW, "duration_sec": 12, "tilt": 0.4,
     "icons": ships({"Oklahoma": {"fate": "capsize", "fate_at": -30}, "West Virginia": {"fate": "sink", "fate_at": 5.0},
                     "Arizona": {"fate": "explode", "fate_at": 3.0, "fire": False}}),
     "fires": [{"coordinates": SHIPS["Arizona"], "size": 1.5, "wind": 315, "start": 1.8, "persist": True,
                "smoke": "black"},
               {"coordinates": SHIPS["West Virginia"], "size": 0.8, "wind": 315, "start": 3.8, "persist": True,
                "smoke": "black"}],
     "bottom_card": card(4, "EXPLOSION, FIRE AND SMOKE", "A magazine blows up; fires burn with rolling smoke; a ship sinks")},
    {"datetime": "1941-12-07T08:30", "camera_bbox": SOUTH, "duration_sec": 10, "tilt": 0.3,
     "bottom_card": card(5, "ARTILLERY AND GUNFIRE", "Muzzle flashes, shells on an arc, bursts scattered round the target"),
     "guns": [{"from": [[202.040, 21.335], [202.047, 21.332], [202.054, 21.329], [202.061, 21.326],
                        [202.068, 21.323]], "to": [202.0, 21.29],
               "spread": 70, "every": 1.2, "shell_sec": 1.2, "arc": 0.25, "water": True, "start": 1.6}]},
    {"datetime": "1941-12-07T09:00", "camera_bbox": ROW, "duration_sec": 10, "tilt": 0.0,
     "icons": ships({"Oklahoma": {"fate": "capsize", "fate_at": -30}, "West Virginia": {"fate": "sink", "fate_at": -30},
                     "Arizona": {"fate": "explode", "fate_at": -30, "fire": False}}),
     "photo": {"img": "projects/pearl_harbor_1941/photos/raw/arizona.jpg", "side": "left", "width": 760,
               "caption": "USS Arizona burning, 7 December 1941",
               "credit": "U.S. National Archives 195617 · public domain",
               "pan": {"from": [0.25, 0.35], "to": [0.75, 0.55], "zoom": 1.8}},
     "bottom_card": card(6, "PHOTO PAN", "An archival photograph, travelling slowly across the picture")},
    {"datetime": "1941-12-07T10:00", "camera_bbox": [201.66, 21.2, 202.42, 21.76], "duration_sec": 8,
     "bottom_card": card(7, "FIRES STAY", "Fires set earlier keep burning wherever the camera goes (persist)")},
]
for i, b in enumerate(beats):
    b["hide_losses"] = True
    b["beat_id"] = i                              # clip names (build_full_video.encode_beat_clip)
story = {"meta": meta, "settlements": PH.get("settlements", []), "roads": [], "beats": beats}
json.dump(story, open(os.path.join(HERE, "..", "story.json"), "w", encoding="utf-8"), indent=1)
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats)} s")
