"""Hybrid look demo (workflow Gate 0; owner direction 11 Dec 2026: "incorporate this with Motion library demo reel
so that hybrid animation will make the film strong"). Five attack scenes of the Pearl Harbor film (beats 18-22),
redrawn with the living-motion library (engine/motion_fx.py: formations, dives, torpedo runs, flak, a magazine
explosion, a capsize, fires that stay, 3D tilt) AND the explainer layer (engine/explainer.py: clean screen, hero
time, tags, rings, numbers and captions), every element on the owner's OWN spoken word (only read, never changed).
Facts and places from projects/pearl_harbor_1941/research/FACTS.md; aircraft paths, counts and gun positions are
illustrative (disclosed in loss_note).

    python projects/hybrid_demo/research/build_story.py
    python engine/explainer.py words hybrid_demo            # word timings from the owner's recording
    python projects/hybrid_demo/research/render_demo.py
Map data: projects/hybrid_demo/gis is Pearl Harbor's gis folder (a link in the cloud; on the PC copy
projects/pearl_harbor_1941/gis there)."""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
film = json.load(open(os.path.join(HERE, "..", "..", "pearl_harbor_1941", "story.json"), encoding="utf-8"))
meta = copy.deepcopy(film["meta"])
for k in ("hook", "opening", "closing", "youtube", "hook_vo", "hook_sec"):
    meta.pop(k, None)
meta.update({"title": "Hybrid look demo (Pearl Harbor scenes)", "hud": "clean", "captions": True,
             "timeline_bar": False, "fx_gain": 0.55,
             "loss_note": "Demonstration of the hybrid look. Ship berths and airfields from the film's FACTS.md "
                          "(airfields approximate). Aircraft paths, numbers of aircraft drawn, flak and the moment "
                          "each ship is hit follow the narration, not a minute-by-minute record."})

# FACTS.md section 6 (coordinate table)
SHIPS = {"California": [202.0452, 21.3600], "Oklahoma": [202.0476, 21.3624], "West Virginia": [202.0489, 21.3638],
         "Arizona": [202.0499, 21.3648], "Nevada": [202.0511, 21.3661]}
HICKAM = [202.0506, 21.3353]
WHEELER = [201.9600, 21.4831]
KANEOHE = [202.2320, 21.4505]
WIDE = [201.66, 21.2, 202.42, 21.76]
SOUTH = [201.955, 21.300, 202.125, 21.396]       # the harbor and Hickam together
HARBOR = [202.018, 21.342, 202.082, 21.382]      # Battleship Row and the south-east approach
ROW = [202.022, 21.349, 202.072, 21.377]
JP = "tertiary"                                   # Japanese aircraft: the film's red
G = lambda x, y: [round(202.02027 + x * 2.7839e-5, 5), round(21.377 - y * 2.5926e-5, 5)]   # ROW pixel -> lon/lat


def ships(fates=None, scale=0.85):
    out = []
    for name, xy in SHIPS.items():
        ic = {"type": "warship", "coordinates": xy, "heading": 228, "faction": "primary", "scale": scale}
        ic.update((fates or {}).get(name, {}))
        out.append(ic)
    return out


def scene(i, **kw):
    b = copy.deepcopy(film["beats"][i])
    for k in ("bottom_card", "photo", "stamp", "callouts", "sfx_cues", "highlight"):
        b.pop(k, None)
    b.update(kw)
    return b


beats = [
    # 07:48 - the formations come in from the north over the whole island; the number lands on its word
    scene(17, beat_id=18, camera_bbox=WIDE, tilt=0.45, markers=[],
          flights=[{"type": "plane", "count": 7, "formation": "vee", "from": [202.03, 21.74], "to": [202.05, 21.40],
                    "fly_sec": 8.0, "faction": JP, "cue": "assault"},
                   {"type": "plane", "count": 5, "formation": "echelon", "from": [201.80, 21.69],
                    "to": [201.95, 21.42], "fly_sec": 8.0, "faction": JP, "cue": "carrier"}],
          cues=[{"type": "number", "at": "353", "count_to": 353, "count_sec": 1.3, "fmt": "about {:,.0f}",
                 "sub": "carrier aircraft", "pos": [0.78, 0.60]},
                {"type": "tag", "at": "coordinated", "name": "Pearl Harbor", "coordinates": [202.048, 21.362],
                 "color": "red", "side": "down"}]),
    # 07:53 - two waves: the first dives on the fleet and Hickam, the second comes in level; the guns wake up
    scene(18, beat_id=19, camera_bbox=SOUTH, tilt=0.35, icons=ships(scale=0.5),
          flights=[{"type": "plane", "count": 5, "formation": "vee", "from": [202.11, 21.392], "to": [202.075, 21.372],
                    "fly_sec": 2.4, "faction": JP, "attack": "dive", "peel_gap": 0.6, "exit": 150,
                    "targets": [SHIPS["Arizona"], SHIPS["California"], HICKAM, SHIPS["Nevada"], HICKAM],
                    "hit_cue": "catastrophic"},
                   {"type": "plane", "count": 4, "formation": "line", "from": [202.125, 21.30], "to": [202.075, 21.318],
                    "fly_sec": 2.6, "faction": JP, "attack": "level", "peel_gap": 0.5,
                    "targets": [HICKAM], "hit_cue": "destruction"}],
          flak=[{"coordinates": [202.045, 21.355], "radius": 190, "rate": 6, "cue": "defenses",
                 "from": [SHIPS["Nevada"], SHIPS["California"]]}],
          cues=[{"type": "number", "at": "first", "count_to": 183, "count_sec": 0.9, "fmt": "{:,.0f}",
                 "sub": "first wave", "pos": [0.22, 0.62], "until": "second"},
                {"type": "ring", "at": "fleet", "coordinates": [202.0485, 21.3632], "r": 70},
                {"type": "tag", "at": "air installations", "name": "Hickam Field", "coordinates": HICKAM,
                 "color": "red", "side": "down"},
                {"type": "number", "at": "second", "count_to": 167, "count_sec": 0.9, "fmt": "{:,.0f}",
                 "sub": "second wave · about an hour later", "pos": [0.22, 0.62]}]),
    # 07:57 - shallow water: torpedoes run in low from the south-east, then armour-piercing bombs from above
    scene(19, beat_id=20, camera_bbox=HARBOR, tilt=0.3, markers=[],
          icons=ships({"West Virginia": {"fate": "list", "fate_cue": "deeply"},
                       "Oklahoma": {"fate": "list", "fate_cue": "sink"}}, scale=0.7),
          flights=[{"type": "plane", "count": 3, "formation": "line", "from": [202.080, 21.343],
                    "to": [202.064, 21.351], "fly_sec": 2.4, "faction": JP, "attack": "torpedo", "peel_gap": 0.55,
                    "torpedo_sec": 1.8, "targets": [SHIPS["Oklahoma"], SHIPS["West Virginia"], SHIPS["California"]],
                    "hit_cue": "conventional"},
                   {"type": "plane", "count": 3, "formation": "vee", "from": [202.077, 21.381],
                    "to": [202.063, 21.373], "fly_sec": 2.2, "faction": JP, "attack": "dive", "peel_gap": 0.7,
                    "exit": 120, "targets": [SHIPS["Arizona"], SHIPS["Nevada"], SHIPS["Arizona"]],
                    "hit_cue": "decks"}],
          cues=[{"type": "note", "at": "shallow", "text": "a shallow harbor", "coordinates": [202.03, 21.352],
                 "offset": [-170, -120], "until": "Japanese"},
                {"type": "tag", "at": "Pearl Harbor", "name": "Battleship Row", "coordinates": [202.0485, 21.3632],
                 "color": "red", "side": "left", "until": "adapted"}]),
    # about 08:06 - one bomb, then the magazine: the explosion on its word, the fire stays for the rest of the film
    scene(20, beat_id=21, camera_bbox=ROW, tilt=0.4, markers=[],
          icons=ships({"West Virginia": {"fate": "list", "fate_at": -30},
                       "Oklahoma": {"fate": "list", "fate_at": -30},
                       "Arizona": {"fate": "explode", "fate_cue": "explosion", "fire": False}}),
          flights=[{"type": "plane", "count": 3, "formation": "vee", "from": G(1600, 120), "to": G(1250, 300),
                    "fly_sec": 2.2, "faction": JP, "attack": "dive", "peel_gap": 0.8, "exit": 120,
                    "targets": [SHIPS["Arizona"], SHIPS["Nevada"], SHIPS["California"]], "hit_cue": "suffered"}],
          fires=[{"coordinates": SHIPS["Arizona"], "size": 1.5, "wind": 315, "persist": True, "smoke": "black",
                  "cue": "explosion"}],
          flak=[{"coordinates": G(950, 430), "radius": 160, "rate": 4, "cue": "Battleship Row",
                 "from": [SHIPS["California"], SHIPS["Nevada"]]}],
          cues=[{"type": "tag", "at": "Arizona", "name": "USS Arizona", "coordinates": SHIPS["Arizona"],
                 "color": "red", "side": "left"},
                {"type": "number", "at": "1,177", "count_to": 1177, "count_sec": 1.3, "fmt": "{:,.0f}",
                 "sub": "of her crew killed", "pos": [0.76, 0.24]}]),
    # Oklahoma: hit by torpedoes in the first minutes, she rolls over on the word "capsized"
    scene(21, beat_id=22, camera_bbox=ROW, tilt=0.4, markers=[],
          icons=ships({"West Virginia": {"fate": "list", "fate_at": -30},
                       "Arizona": {"fate": "explode", "fate_at": -30, "fire": False},
                       "Oklahoma": {"fate": "capsize", "from_list": True, "fate_cue": "capsized"}}),
          cues=[{"type": "tag", "at": "Oklahoma", "name": "USS Oklahoma", "coordinates": SHIPS["Oklahoma"],
                 "color": "red", "side": "down"},
                {"type": "note", "at": "trapped", "text": "sailors trapped inside", "coordinates": SHIPS["Oklahoma"],
                 "offset": [-260, -150], "until": "total"},
                {"type": "number", "at": "429", "count_to": 429, "count_sec": 1.0, "fmt": "{:,.0f}",
                 "sub": "sailors and Marines killed", "pos": [0.76, 0.24]}]),
]
for b in beats:
    b["hide_losses"] = True
story = {"meta": meta, "settlements": film.get("settlements", []), "roads": film.get("roads", []), "beats": beats}
json.dump(story, open(os.path.join(HERE, "..", "story.json"), "w", encoding="utf-8"), indent=1)
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats):.1f} s")
