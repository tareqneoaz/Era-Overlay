"""Pearl Harbor 1941: Why Japan Struck — and Why the Gamble Failed (hybrid look). Writes story.json.

Built segment by segment through the workflow's gates (brand/PRODUCTION_WORKFLOW.md):
  * approved: treatment (TREATMENT.md), three-column script (script_av.md), the owner's recording, music sample
  * designed here: segment 4, the attack (Gate 3b pilot, scenes 18-26; approved 12 Dec 2026) and segment 1, the
    shock (the opening line, hook.wav, as scene 0, then scenes 1-2; Gate 3c)
  * segments 2-3 and 5-8: timing only for now (the narration, date, camera and mood of the first film's scenes,
    with no pictures); each is designed from script_av.md at Gate 3c and replaces its placeholder here.

Facts and coordinates: research/FACTS.md (the first film's research, the same script). Narration text: the first
film's on-screen text, which is what the owner's take says (scenes 7 and 32 re-recorded by the owner with the same
words). Aircraft paths, numbers drawn, the moments of each hit, flak, Nevada's route and the shells falling into
Honolulu follow the narration and are illustrative (meta.loss_note).

    python projects/pearl_harbor_1941_v2/research/build_story.py
"""
import copy
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, ROOT)
from engine.timeline import LEAD_IN                                     # noqa: E402

v1 = json.load(open(os.path.join(ROOT, "projects", "pearl_harbor_1941", "story.json"), encoding="utf-8"))

# ------------------------------------------------------------------ meta
meta = copy.deepcopy(v1["meta"])
for k in ("hook", "opening", "closing", "youtube", "hook_vo", "hook_sec"):
    meta.pop(k, None)                       # own opening and ending (treatment); designed with segments 1 and 8
meta.update({
    "open_in_motion": {"zoom": 1.08},       # no establishing glide: the film fades up already moving (segment 1)
    "title": "Pearl Harbor 1941: Why Japan Struck — and Why the Gamble Failed",   # the owner's title, exactly
    "hud": "clean", "captions": True, "timeline_bar": False, "unit_legend": False,
    "voice": "import", "sound_style": "punchy", "fx_gain": 0.55,
    "music": {"source": "file", "path": "projects/pearl_harbor_1941_v2/audio/music/score.mp3",
              "owner_words": "approved (Gate 3a sample, 11 Dec 2026)",
              "cue_sheet": "projects/pearl_harbor_1941_v2/research/music.json"},
    "loss_note": (
        "Japanese dead: 64 (55 airmen and nine midget-submarine crew), as in the script; some counts give about "
        "129-130. Civilian dead: at least 49 (US National Park Service) and possibly 68; the total of 2,403 counts "
        "68 civilians. Oil reserves: estimates run from about 18 months to less than two years. "
        "The attack scenes are animated: the aircraft formations, the number of aircraft drawn, their paths, the "
        "moment each bomb or torpedo lands, the anti-aircraft fire, USS Nevada's route down the channel and the "
        "shells falling into Honolulu follow the narration and the sources' account of what happened, not a "
        "minute-by-minute record; symbols show the kind of aircraft or ship, not number or size. Berths, airfields, "
        "Hospital Point, the Navy Yard and Honolulu are placed approximately. The warm morning colour and the "
        "darkening under smoke are a grade, not a record of the light. Satellite imagery shows the modern "
        "landscape (NASA GIBS, public domain; contains modified Copernicus Sentinel data 2023). The clock shows "
        "Hawaii time."),
})

# ------------------------------------------------------------------ places (FACTS.md section 6)
SHIPS = {"California": [202.0452, 21.3600], "Oklahoma": [202.0476, 21.3624], "West Virginia": [202.0489, 21.3638],
         "Arizona": [202.0499, 21.3648], "Nevada": [202.0511, 21.3661]}
ROW_C = [202.0485, 21.3632]
HICKAM = [202.0506, 21.3353]
WHEELER = [201.9600, 21.4831]
KANEOHE = [202.2320, 21.4505]
HOSPITAL_POINT = [202.0310, 21.3460]       # approx. [NHHC]
HONOLULU = [202.1417, 21.3069]             # approx.
NAVY_YARD = [202.0450, 21.3505]            # approx. [W8]
# Nevada's run (illustrative): from her berth at the north-east end of the row, down the channel east of the other
# battleships, between Ford Island's south tip and the Navy Yard, then south onto the shore at Hospital Point
# (points traced on the satellite image so the route stays on the water)
NEVADA_RUN = [SHIPS["Nevada"], [202.0508, 21.3640], [202.0486, 21.3613], [202.0444, 21.3587], [202.0399, 21.3564],
              [202.0364, 21.3541], [202.0337, 21.3519], [202.0316, 21.3493], [202.0309, 21.3472],
              [202.0311, 21.3463]]

# views
WIDE = [201.66, 21.2, 202.42, 21.76]                  # Oahu
SOUTH = [201.955, 21.300, 202.125, 21.396]            # the harbor and Hickam together
HARBOR = [202.018, 21.342, 202.082, 21.382]           # Battleship Row and the south-east approach
ROW = [202.022, 21.349, 202.072, 21.377]
CHANNEL = [202.016, 21.337, 202.068, 21.374]          # the row down to Hospital Point
CITY = [201.985, 21.272, 202.185, 21.384]             # the harbor, Hickam and Honolulu
JP, US = "tertiary", "primary"
G = lambda x, y: [round(202.02027 + x * 2.7839e-5, 5), round(21.377 - y * 2.5926e-5, 5)]   # ROW pixel -> lon/lat


def ships(fates=None, scale=0.85, only=None):
    out = []
    for name, xy in SHIPS.items():
        if only and name not in only:
            continue
        ic = {"type": "warship", "name": name, "coordinates": xy, "heading": 228, "faction": US, "scale": scale}
        ic.update((fates or {}).get(name, {}))
        out.append(ic)
    return out


AFTER_ROW = {"West Virginia": {"fate": "list", "fate_at": -30},             # outcomes of the scenes before
             "Oklahoma": {"fate": "capsize", "fate_at": -30},
             "Arizona": {"fate": "explode", "fate_at": -30, "fire": False}}

# ------------------------------------------------------------------ beats
KEEP = ("datetime", "camera_bbox", "narration_text", "beat_id", "mood", "hide_time", "clock_cut", "clock_main",
        "clock_note", "tts_pause_before")


def base(i):
    """The first film's scene i stripped to its timing: date, camera, narration and mood (no pictures)."""
    return {k: copy.deepcopy(v) for k, v in v1["beats"][i].items() if k in KEEP}


def placeholder(i, seg):
    b = base(i)
    b["_placeholder"] = f"segment {seg}: designed at Gate 3c from script_av.md"
    return b


def scene(i, **kw):
    b = base(i)
    b.update(kw)
    b["hide_losses"] = True
    return b


SEGMENTS = {1: range(0, 2), 2: range(2, 11), 3: range(11, 17), 4: range(17, 26), 5: range(26, 30),
            6: range(30, 35), 7: range(35, 40), 8: range(40, 47)}
SEG_OF = {i: s for s, r in SEGMENTS.items() for i in r}

segment4 = [
    # 18 · 07:48 - the formations come in from the north over the whole island; the number lands on its word
    scene(17, camera_bbox=WIDE, tilt=0.45, climax=True, grade={"warm": 1.0, "dark": 0.0},
          flights=[{"type": "plane", "count": 7, "formation": "vee", "from": [202.03, 21.74], "to": [202.05, 21.40],
                    "fly_sec": 8.0, "faction": JP, "cue": "assault"},
                   {"type": "plane", "count": 5, "formation": "echelon", "from": [201.80, 21.69],
                    "to": [201.95, 21.42], "fly_sec": 8.0, "faction": JP, "cue": "carrier"}],
          cues=[{"type": "number", "at": "353", "count_to": 353, "count_sec": 1.3, "fmt": "about {:,.0f}",
                 "sub": "carrier aircraft", "pos": [0.78, 0.60]},
                {"type": "tag", "at": "coordinated", "name": "Pearl Harbor", "coordinates": [202.048, 21.362],
                 "color": "red", "side": "down"}]),
    # 19 · 07:53 - two waves: the first dives on the fleet and Hickam, the second comes in level; the guns wake up
    scene(18, camera_bbox=SOUTH, tilt=0.35, icons=ships(scale=0.5), grade={"warm": 1.0, "dark": 0.05},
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
                {"type": "ring", "at": "fleet", "coordinates": ROW_C, "r": 70},
                {"type": "tag", "at": "air installations", "name": "Hickam Field", "coordinates": HICKAM,
                 "color": "red", "side": "down"},
                {"type": "number", "at": "second", "count_to": 167, "count_sec": 0.9, "fmt": "{:,.0f}",
                 "sub": "second wave · about an hour later", "pos": [0.22, 0.62]}]),
    # 20 · 07:57 - shallow water: torpedoes run in low from the south-east, then armour-piercing bombs from above
    scene(19, camera_bbox=HARBOR, tilt=0.3, grade={"warm": 0.95, "dark": 0.1},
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
                {"type": "tag", "at": "Pearl Harbor", "name": "Battleship Row", "coordinates": ROW_C,
                 "color": "red", "side": "left", "until": "adapted"}]),
    # 21 · about 08:06 - one bomb, then the magazine: the explosion on its word; the fire stays for the whole film
    scene(20, camera_bbox=ROW, tilt=0.4, climax=True, grade={"warm": 0.9, "dark": 0.15},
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
    # 22 · Oklahoma: hit by torpedoes in the first minutes, she rolls over on the word "capsized"
    scene(21, camera_bbox=ROW, tilt=0.4, grade={"warm": 0.85, "dark": 0.18},
          icons=ships({"West Virginia": {"fate": "list", "fate_at": -30},
                       "Arizona": {"fate": "explode", "fate_at": -30, "fire": False},
                       "Oklahoma": {"fate": "capsize", "from_list": True, "fate_cue": "capsized"}}),
          cues=[{"type": "tag", "at": "Oklahoma", "name": "USS Oklahoma", "coordinates": SHIPS["Oklahoma"],
                 "color": "red", "side": "down"},
                {"type": "note", "at": "trapped", "text": "sailors trapped inside", "coordinates": SHIPS["Oklahoma"],
                 "offset": [-260, -150], "until": "total"},
                {"type": "number", "at": "429", "count_to": 429, "count_sec": 1.0, "fmt": "{:,.0f}",
                 "sub": "sailors and Marines killed", "pos": [0.76, 0.24]}]),
    # 23 · Nevada gets under way on her word, is bombed in the channel, and is run onto Hospital Point
    scene(22, camera_bbox=CHANNEL, tilt=0.35, grade={"warm": 0.8, "dark": 0.2},
          icons=ships(AFTER_ROW, scale=0.75, only=["California", "Oklahoma", "West Virginia", "Arizona"])
          + [{"type": "warship", "name": "Nevada", "coordinates": SHIPS["Nevada"], "heading": 228, "faction": US,
              "scale": 1.0, "path": NEVADA_RUN, "path_cue": "underway", "path_end_cue": "grounded",
              "hit_cue": "attack", "fate": "list", "fate_cue": "preserve"}],
          flights=[{"type": "plane", "count": 3, "formation": "vee", "from": [202.070, 21.372],
                    "to": [202.054, 21.360], "fly_sec": 2.2, "faction": JP, "attack": "dive", "peel_gap": 0.5,
                    "exit": 200, "targets": [[202.0446, 21.3568]], "track_icon": "Nevada", "hit_cue": "attack"}],
          cues=[{"type": "tag", "at": "Nevada", "name": "USS Nevada", "coordinates": SHIPS["Nevada"],
                 "color": "blue", "side": "right", "until": "attack"},
                {"type": "tag", "at": "grounded", "name": "Hospital Point", "coordinates": HOSPITAL_POINT,
                 "color": "gold", "side": "left"},
                {"type": "note", "at": "channel", "text": "the channel kept clear", "coordinates": [202.0337, 21.3519],
                 "offset": [-330, 90]}]),
    # 24 · the airfields: dives on Wheeler, Hickam and Kaneohe in turn; their fires stay
    scene(23, camera_bbox=WIDE, tilt=0.35, grade={"warm": 0.75, "dark": 0.24},
          flights=[{"type": "plane", "count": 3, "formation": "vee", "from": [201.92, 21.64], "to": [201.952, 21.52],
                    "fly_sec": 2.4, "faction": JP, "attack": "dive", "peel_gap": 0.5, "exit": 90,
                    "targets": [WHEELER], "hit_cue": "destroyed"},
                   {"type": "plane", "count": 3, "formation": "vee", "from": [202.17, 21.26], "to": [202.085, 21.32],
                    "fly_sec": 2.4, "faction": JP, "attack": "dive", "peel_gap": 0.5, "exit": 200,
                    "targets": [HICKAM], "hit_cue": "damaged"},
                   {"type": "plane", "count": 3, "formation": "vee", "from": [202.33, 21.58], "to": [202.26, 21.49],
                    "fly_sec": 2.4, "faction": JP, "attack": "dive", "peel_gap": 0.5, "exit": 30,
                    "targets": [KANEOHE], "hit_cue": "airfields"}],
          fires=[{"coordinates": WHEELER, "size": 1.1, "wind": 300, "persist": True, "smoke": "black", "cue": "Fires"},
                 {"coordinates": HICKAM, "size": 1.1, "wind": 300, "persist": True, "smoke": "black", "cue": "Fires"},
                 {"coordinates": KANEOHE, "size": 0.9, "wind": 300, "persist": True, "smoke": "black",
                  "cue": "Fires"}],
          cues=[{"type": "tag", "at": "destroyed", "name": "Wheeler Field", "coordinates": WHEELER, "color": "red",
                 "side": "left"},
                {"type": "tag", "at": "damaged", "name": "Hickam Field", "coordinates": HICKAM, "color": "red",
                 "side": "down"},
                {"type": "tag", "at": "airfields", "name": "Kaneohe", "coordinates": KANEOHE, "color": "red",
                 "side": "right"}]),
    # 25 · Honolulu: the city tagged; American anti-aircraft shells arc from the harbor and fall into it
    scene(24, camera_bbox=CITY, tilt=0.3, grade={"warm": 0.7, "dark": 0.27},
          guns=[{"from": [[202.047, 21.356], [202.043, 21.351], [202.052, 21.361]], "to": HONOLULU, "spread": 70,
                 "every": 1.3, "shell_sec": 2.4, "arc": 0.3, "faction": US, "cue": "anti-aircraft"}],
          fires=[{"coordinates": [202.1380, 21.3110], "size": 0.6, "wind": 300, "persist": True, "smoke": "grey",
                  "cue": "Honolulu"}],
          sfx_cues=["explosion_distant"],
          cues=[{"type": "tag", "at": "Civilians", "name": "Honolulu", "coordinates": HONOLULU, "color": "gold",
                 "side": "down"},
                {"type": "number", "at": "49", "text": "49–68", "sub": "civilians killed", "pos": [0.30, 0.30]}]),
    # 26 · fleet, airfields, people: three rings on their words, the smoke over all three
    scene(25, camera_bbox=CITY, tilt=0.3, grade={"warm": 0.65, "dark": 0.3},
          cues=[{"type": "ring", "at": "fleet", "coordinates": ROW_C, "r": 55},
                {"type": "ring", "at": "airfields", "coordinates": HICKAM, "r": 55},
                {"type": "ring", "at": "people", "coordinates": HONOLULU, "r": 70}]),
]

# ------------------------------------------------------------------ segment 1: the shock (Gate 3c)
AIRFIELDS = [201.90, 21.27, 202.30, 21.53]           # Wheeler, Hickam, Kaneohe and the harbor together
CLOSE = [202.036, 21.3575, 202.064, 21.3755]          # the burning row, close; set north of the row so the tilt
                                                      # puts the ships low and leaves the sky for the type
NEVADA_AGROUND = NEVADA_RUN[-1]
# the row after the attack: Arizona destroyed, Oklahoma keel-up, West Virginia and California settled and listing,
# Nevada aground at Hospital Point
AFTERMATH = ships({**AFTER_ROW, "California": {"fate": "list", "fate_at": -30}},
                  only=["California", "Oklahoma", "West Virginia", "Arizona"], scale=1.1) + [
    {"type": "warship", "name": "Nevada", "coordinates": NEVADA_AGROUND, "heading": 200, "faction": US, "scale": 1.1,
     "fate": "list", "fate_at": -30}]
# already burning when the film fades up (start -30 s: no ignition); not "persist", so the attack scenes later in
# the film begin before the fires
BURNING = [{"coordinates": SHIPS["Arizona"], "size": 1.5, "wind": 315, "smoke": "black", "start": -30},
           {"coordinates": SHIPS["West Virginia"], "size": 1.0, "wind": 315, "smoke": "black", "start": -30},
           {"coordinates": SHIPS["California"], "size": 0.7, "wind": 315, "smoke": "black", "start": -30}]
# an oil slick drifting from the row (illustrative): a soft, irregular blob around Arizona and West Virginia
OIL = [[round(202.0505 + 0.0036 * (1 + 0.18 * math.sin(3 * a) + 0.1 * math.cos(5 * a + 1)) * math.cos(a), 5),
        round(21.3638 + 0.0026 * (1 + 0.18 * math.sin(3 * a) + 0.1 * math.cos(5 * a + 1)) * math.sin(a), 5)]
       for a in [k * 2 * math.pi / 40 for k in range(40)]]
SHOCK = dict(tilt=0.4, grade={"warm": 0.65, "dark": 0.3}, icons=AFTERMATH)

hook_beat = {
    "beat_id": 0, "datetime": "1941-12-07T10:00", "hide_time": True, "mood": "calm",
    "narration_text": v1["meta"]["hook"]["narration"],     # the owner's opening line (hook.wav), read only
    "camera_bbox": CLOSE, "hide_losses": True, "hero_until": "surprise", **SHOCK,
    "fires": BURNING + [
        {"coordinates": SHIPS["Arizona"], "size": 0.9, "wind": 315, "smoke": "black", "cue": "burning"},
        {"coordinates": SHIPS["West Virginia"], "size": 0.7, "wind": 315, "smoke": "black", "cue": "burning"},
        {"coordinates": WHEELER, "size": 0.7, "wind": 300, "smoke": "black", "cue": "destroyed"},
        {"coordinates": HICKAM, "size": 0.7, "wind": 300, "smoke": "black", "cue": "destroyed"},
        {"coordinates": KANEOHE, "size": 0.6, "wind": 300, "smoke": "black", "cue": "destroyed"}],
    "camera_cues": [{"at": "Aircraft", "bbox": AIRFIELDS, "sec": 1.6},
                    {"at": "escape", "bbox": CLOSE, "sec": 2.0}],
    "sfx_cues": ["harbour_morning", "ship_alarm"],
    "cues": [{"type": "fade_up", "sec": 1.4},
             {"type": "fill", "at": -1.6, "area": OIL, "color": "#0B0907", "alpha_fill": 0.42, "edge": False},
             # the three airfields once the camera has landed on the island ("airfields" is at 11.7 s)
             {"type": "tag", "at": 11.6, "name": "Wheeler", "coordinates": WHEELER, "color": "red",
              "side": "left", "until": "fought"},
             {"type": "tag", "at": 11.9, "name": "Hickam", "coordinates": HICKAM, "color": "red",
              "side": "down", "until": "fought"},
             {"type": "tag", "at": 12.2, "name": "Kaneohe", "coordinates": KANEOHE, "color": "red",
              "side": "right", "until": "fought"},
             {"type": "number", "at": "2,403", "count_to": 2403, "count_sec": 1.2, "fmt": "{:,.0f}",
              "sub": "Americans killed", "pos": [0.5, 0.74]}],
}
# small boats between the burning ships (illustrative: rescue launches, not a record of particular boats)
for k, run in enumerate([[[202.0543, 21.3635], [202.0527, 21.3636], [202.0509, 21.364]], [[202.0539, 21.3673], [202.0521, 21.3662], [202.0507, 21.3653]], [[202.0509, 21.3615], [202.0496, 21.3622], [202.0484, 21.3631]]]):   # traced on the water (flat frame of the close view)
    hook_beat["icons"] = hook_beat["icons"] + [
        {"type": "warship", "name": f"launch {k + 1}", "coordinates": run[0], "heading": 150, "faction": US,
         "scale": 0.42, "path": run, "path_cue": "rescue", "path_end_cue": "Americans"}]

segment1 = [
    # 1 · the three questions: the map dims, one question word at a time over the burning row
    scene(0, datetime="1941-12-07T10:00", hide_time=True, camera_bbox=CLOSE, **SHOCK, fires=BURNING,
          cues=[{"type": "fill", "at": -1.6, "area": OIL, "color": "#0B0907", "alpha_fill": 0.42, "edge": False},
                {"type": "dim", "at": "why", "level": 0.6},
                {"type": "title", "at": "why", "text": "Why?", "size": 120, "pos": [0.5, 0.50], "until": "What"},
                {"type": "title", "at": "What", "text": "What for?", "size": 120, "pos": [0.5, 0.50],
                 "until": "how"},
                {"type": "title", "at": "how", "text": "How did it fail?", "size": 120, "pos": [0.5, 0.50]}]),
    # 2 · the answers: a flash, the film's title rises over the harbor, its three words pin on their words, and the
    # camera pulls up and away towards the Pacific (segment 2)
    scene(1, datetime="1941-12-07T10:00", hide_time=True, camera_bbox=CLOSE, **SHOCK, fires=BURNING,
          camera_cues=[{"at": "fundamental", "bbox": WIDE, "sec": 2.6}],
          sfx_cues=["wind_open"],
          cues=[{"type": "fill", "at": -1.6, "area": OIL, "color": "#0B0907", "alpha_fill": 0.42, "edge": False},
                {"type": "dim", "at": -1.6, "level": 0.6, "hold_in": True, "until": "answers"},
                {"type": "flash", "at": "answers"},
                {"type": "title", "at": "answers", "text": "Pearl Harbor 1941",
                 "sub": "Why Japan Struck — and Why the Gamble Failed", "size": 104, "pos": [0.5, 0.74],
                 "words": [{"text": "resources", "at": "resources"}, {"text": "prepare", "at": "prepare"},
                           {"text": "miscalculation", "at": "miscalculation"}]}]),
]

beats = [hook_beat]
for i in range(len(v1["beats"])):
    if SEG_OF[i] == 4:
        beats.append(segment4[i - 17])
    elif SEG_OF[i] == 1:
        beats.append(segment1[i])
    else:
        beats.append(placeholder(i, SEG_OF[i]))


# Lengths from the owner's recording, spaced exactly as the build spaces them (build_full_video.py), so the score
# can be timed before the build runs; the build sets the same values again from the same files
def _sec(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "csv=p=0", path]))


for b in beats:
    lead = (LEAD_IN if "datetime" in b else 0.0) + float(b.get("tts_pause_before", 0.0))
    name = "hook.wav" if b["beat_id"] == 0 else f"{b['beat_id']:02d}.wav"
    b["duration_sec"] = round(max(4.5, lead + _sec(os.path.join(PROJ, "audio", "import", name)) + 0.5), 2)

story = {"meta": meta, "settlements": v1.get("settlements", []), "roads": v1.get("roads", []), "beats": beats}
json.dump(story, open(os.path.join(PROJ, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
# story.json indices: scene 0 is the opening line, so v1 scene i is beat i + 1 (segment 1 = beats 0-2, segment 4 =
# beats 18-26); research/music.json uses the same indices
seg = {s: sum(b["duration_sec"] for b in beats[(0 if s == 1 else r.start + 1):r.stop + 1]) for s, r in SEGMENTS.items()}
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats) / 60:.1f} min; designed: segments 1 "
      f"({seg[1]:.1f} s, beats 0-2) and 4 ({seg[4]:.1f} s, beats 18-26)")
