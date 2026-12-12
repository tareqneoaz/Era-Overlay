"""Pearl Harbor 1941: Why Japan Struck — and Why the Gamble Failed (hybrid look). Writes story.json.

Built segment by segment through the workflow's gates (brand/PRODUCTION_WORKFLOW.md):
  * approved: treatment (TREATMENT.md), three-column script (script_av.md), the owner's recording, music sample
  * designed here: segment 4, the attack (Gate 3b pilot, scenes 18-26; approved 12 Dec 2026) and segment 1, the
    shock (the opening line, hook.wav, as scene 0, then scenes 1-2; Gate 3c)
  * segment 2, Japan's gamble (beats 3-11; Gate 3c): flat map, cool slate grade (approved 12 Dec 2026)
  * segment 3, the warnings (beats 12-17; approved 12 Dec 2026); segment 5, the losses (beats 27-30; Gate 3c)
  * segments 6-8: timing only for now (the narration, date, camera and mood of the first film's scenes,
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
        "darkening under smoke are a grade, not a record of the light. The strike force's crossing from Hitokappu Bay is shown "
        "by moving carrier symbols (illustrative: the sources give its general course, not a track), and the oil gauge "
        "shows the narration's point, not a measured level. The rescue boats and the oil slick in the opening are "
        "illustrative. In the warnings scenes the signal line, the radar sweep and its returns, the parked aircraft at "
        "Wheeler Field and the B-17s' path are illustrative (the sources give the radar contact's distance and the "
        "parking for fear of sabotage, not the picture). The midget submarines' positions off the harbor mouth "
        "are approximate; each aircraft symbol in the losses stands for 10 aircraft. The three US carriers' positions are "
        "approximate and the flights leaving them illustrative; the Japanese carriers' withdrawal course is illustrative. "
        "The salvage scenes (work boats, the hull's compartments) illustrate the narration, not a record of one ship. "
        "Japan's empire is shown in December 1941 as Japan, Korea and Taiwan in modern borders (occupied China and "
        "Indochina are not shaded). Satellite imagery shows the modern "
        "landscape (NASA GIBS, public domain; contains modified Copernicus Sentinel data 2023). The clock shows "
        "Hawaii time."),
})

# segment 8 goes east to Washington: the base tile ends at 265.5 E (the US West), so one more NASA tile covers the
# eastern US for every view (`always`: drawn on wide views too); the country outlines reach the US East Coast
meta["satellite_tiles"] = meta["satellite_tiles"] + [{"bbox": [255.0, -45.0, 320.0, 62.0], "px": 2400, "always": True},
                                                     {"bbox": [100.0, 55.0, 320.0, 85.0], "px": 3600, "always": True}]
meta["minimap_bbox"] = [90.0, -15.0, 300.0, 60.0]

# the upload kit (the owner's title, exactly as given; the owner's thumbnail text goes on the thumbnails)
meta["youtube"] = json.load(open(os.path.join(HERE, "youtube.json"), encoding="utf-8"))

# Wheeler Field close-up (segment 3): a cloud-free 10 m tile from the 13 Jan 2023 scene, for close views only
# (the 18 Jan scene has cloud over the central plain; max_view keeps the approved wide shots as they were)
meta["sentinel"]["scenes"].append({"path": "data/sentinel2/win/S2B_4QEJ_20230113_wheeler.png", "epsg": 32604,
                                   "transform": [10, 0, 592740, 0, -10, 2381710]})
meta["sentinel"]["tiles"].append({"bbox": [201.91, 21.455, 202.01, 21.515], "res_deg": 9e-05,
                                  "scenes": [len(meta["sentinel"]["scenes"]) - 1], "max_view": 0.13})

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

# ------------------------------------------------------------------ segment 2: Japan's gamble (Gate 3c)
# flat map in the cool slate grade: the background chapters are told off the morning's warm light (treatment)
COOL = dict(tilt=0.0, grade={"cool": 1.0, "dark": 0.08})
TOKYO = [139.6917, 35.6895]
TARAKAN = [117.58, 3.30]                      # Dutch East Indies oil (Borneo), approx. [W9]
MALAYA = [102.0, 4.0]                         # caption point for Malaya's rubber (approx.)
INDOCHINA_S = [106.2, 12.6]                   # caption point (FACTS section 6)
HITOKAPPU = [147.672, 44.965]                 # Hitokappu (Kasatka) Bay, Etorofu/Iturup [W]
LAUNCH = [202.0, 24.7]                        # the carriers at launch, north of Oahu, approx. (FACTS section 6)
PEARL = [202.05, 21.36]
EAST_ASIA = [97.0, 16.0, 150.0, 47.0]
SE_ASIA = [92.0, -11.0, 150.0, 27.0]
INDOCHINA_V = [95.0, 3.5, 119.0, 24.5]
ASIA_JAPAN = [92.0, -10.0, 160.0, 48.0]        # Southeast Asia and Japan together
JAPAN_V = [124.0, 22.0, 158.0, 46.0]
PACIFIC_US = [126.0, -2.0, 256.0, 56.0]       # across the Pacific to the US West Coast
PACIFIC = [90.0, -12.0, 240.0, 52.0]
NORTH_PACIFIC = [134.0, 14.0, 214.0, 52.0]    # Hitokappu Bay to Oahu
APPROACH = [190.0, 15.0, 214.0, 31.0]         # the carriers north of Oahu
# the strike force's crossing, 26 Nov - 7 Dec (illustrative: east across the North Pacific, then south-east to the
# launch point; no route line is drawn, only the carriers with their wakes)
CROSSING = [HITOKAPPU, [158.0, 43.5], [172.0, 42.0], [186.0, 39.0], [196.0, 32.0], LAUNCH]
CARRIERS = [(-1.2, 0.8), (0.0, 0.8), (1.2, 0.8), (-1.2, -0.8), (0.0, -0.8), (1.2, -0.8)]   # six, in two columns


def seg2(i, **kw):
    """A segment-2 scene: the first film's timing, with the date card only where the treatment wants a big date."""
    b = scene(i, **COOL)
    for k in ("clock_main", "clock_note", "clock_cut"):
        b.pop(k, None)
    b.update(kw)
    return b


def fill(at, country, color, label=None, label_at=None, alpha=0.5):
    c = {"type": "fill", "at": at, "country": country, "color": color, "alpha_fill": alpha}
    if label:
        c.update(label=label, label_at=label_at)
    return c


MODERN = {"type": "note", "at": 0.0, "text": "modern borders", "pos": [0.88, 0.16], "size": 26, "arrow": False}

segment2 = [
    # 3 · 1937: back in time; China draws on and fills; Japan outlined; "fuel" points into Japan from the sea
    seg2(2, datetime="1937-07-07", clock_cut=True, clock_main="1937", clock_note="War in China", camera_bbox=EAST_ASIA,
         highlight=[{"country": "China"}, {"country": "Japan", "persist": True, "fill_alpha": 0.12}],
         cues=[{"type": "tag", "at": "Japan", "name": "Japan", "coordinates": TOKYO, "color": "red", "side": "right"},
               {"type": "tag", "at": "China", "name": "China", "coordinates": [111.0, 33.0], "color": "red",
                "side": "up"},
               {"type": "note", "at": "fuel", "text": "fuel", "coordinates": [137.0, 34.0], "offset": [210, -150]},
               dict(MODERN, at="Its")]),
    # 4 · what Southeast Asia offered, and whose it was: tags on their words, then each power's colonies fill
    seg2(3, datetime="1941-07-01", clock_main="1941", clock_note="The road to war", camera_bbox=SE_ASIA,
         cues=[{"type": "tag", "at": "oil", "name": "Oil", "coordinates": TARAKAN, "color": "gold", "side": "right",
                "until": "But"},
               {"type": "tag", "at": "rubber", "name": "Rubber", "coordinates": MALAYA, "color": "gold",
                "side": "left", "until": "But"},
               fill("Britain", "Malaysia", "gold", "BRITISH", [101.6, 2.6]),
               fill("Britain", "Singapore", "gold"),
               fill("Netherlands", "Indonesia", "green", "DUTCH", [113.8, -1.2]),
               fill("United", "Philippines", "blue", "US", [122.4, 12.0]),
               fill("United", "Guam", "blue"),
               dict(MODERN, at="Britain")]),
    # 5 · July 1941: southern Indochina occupied; the camera widens to Japan; ring on "freezing", the embargo line
    seg2(4, datetime="1941-07-28", hide_time=True, clock_main="July 1941", clock_note="Southern Indochina", camera_bbox=INDOCHINA_V,
         highlight=[{"country": c, "start": 4.1} for c in ("Vietnam", "Laos", "Cambodia")],
         camera_cues=[{"at": "United", "bbox": ASIA_JAPAN, "sec": 1.6}],
         sfx_cues=["morse_radio"],
         cues=[{"type": "tag", "at": "southern", "name": "Southern Indochina, July 1941", "coordinates": INDOCHINA_S,
                "color": "red", "side": "right", "until": "United"},
               {"type": "ring", "at": "freezing", "coordinates": [137.5, 36.5], "r": 80, "color": "gold"},
               {"type": "measure", "at": "embargo", "from": [124.0, 25.0], "to": [144.0, 25.0], "label": "OIL EMBARGO"},
               dict(MODERN, at="occupied")]),
    # 6 · Britain and the Dutch join: two more rings; the Dutch oil fades on "cutting off"
    seg2(5, datetime="1941-08-01", hide_time=True, camera_bbox=ASIA_JAPAN,
         cues=[{"type": "ring", "at": 0.0, "coordinates": [137.5, 36.5], "r": 80, "color": "gold"},
               {"type": "ring", "at": "Britain", "coordinates": [137.5, 36.5], "r": 104, "color": "gold"},
               {"type": "ring", "at": "Dutch", "coordinates": [137.5, 36.5], "r": 128, "color": "gold"},
               {"type": "tag", "at": "Dutch", "name": "Dutch East Indies oil", "coordinates": TARAKAN,
                "color": "green", "side": "right", "until": "cutting"},
               fill("cutting", "Indonesia", "#3A4550", alpha=0.45)]),
    # 7 · the oil running out: a gauge drains; 18-24 months lands; the window closes on Southeast Asia
    seg2(6, datetime="1941-08-01", hide_time=True, camera_bbox=ASIA_JAPAN,
         cues=[{"type": "gauge", "at": "Japan", "coordinates": [146.5, 30.0], "label": "oil reserves",
                "level": [0.9, 0.2], "dur": 10.0, "color": "gold"},
               {"type": "number", "at": "18", "text": "18–24", "sub": "months of oil (estimates)", "pos": [0.27, 0.66],
                "until": "narrowing"},
               {"type": "window", "at": "narrowing", "from": [92.0, -7.0, 150.0, 30.0], "to": [96.0, 0.5, 124.0, 21.0],
                "dur": 3.0}]),
    # 8 · Yamamoto at Tokyo; on "against" the camera pulls east across the Pacific to American industry
    seg2(7, datetime="1941-11-01", hide_time=True, clock_main="November 1941", clock_note="The plan", camera_bbox=JAPAN_V,
         camera_cues=[{"at": "against", "bbox": PACIFIC_US, "sec": 2.0}],
         cues=[{"type": "tag", "at": "Yamamoto", "name": "Admiral Yamamoto", "coordinates": TOKYO, "color": "red",
                "side": "right", "until": "danger"},
               {"type": "note", "at": "Combined", "text": "Combined Fleet", "coordinates": TOKYO, "offset": [150, -170]},
               fill("industrial", "United States of America", "blue", "UNITED STATES", [243.0, 41.0], alpha=0.42)]),
    # 9 · the strategy: resource rings in Southeast Asia, then the fleet at Pearl Harbor far to the east
    seg2(8, datetime="1941-11-01", hide_time=True, camera_bbox=PACIFIC,
         cues=[{"type": "ring", "at": "resource-rich", "coordinates": TARAKAN, "r": 55, "color": "gold"},
               {"type": "ring", "at": "territories", "coordinates": MALAYA, "r": 55, "color": "gold"},
               {"type": "ring", "at": "military", "coordinates": PEARL, "r": 60, "color": "red"},
               {"type": "tag", "at": "power", "name": "Pearl Harbor", "coordinates": PEARL, "color": "blue",
                "side": "down"}]),
    # 10 · 26 November: the six carriers leave Hitokappu Bay and cross to the launch point (illustrative)
    seg2(9, datetime="1941-11-26", hide_time=True, camera_bbox=NORTH_PACIFIC,
         icons=[{"type": "warship", "name": f"carrier {k + 1}", "faction": JP, "scale": 0.75, "heading": 0,
                 "coordinates": [HITOKAPPU[0] + dx, HITOKAPPU[1] + dy],
                 "path": [[x + dx, y + dy] for x, y in CROSSING], "path_cue": "central", "path_end_cue": "intervention"}
                for k, (dx, dy) in enumerate(CARRIERS)],
         cues=[{"type": "tag", "at": 0.0, "name": "Hitokappu Bay", "coordinates": HITOKAPPU, "color": "red",
                "side": "down", "until": "damage"},
               {"type": "tag", "at": "Pacific", "name": "US Pacific Fleet", "coordinates": PEARL, "color": "blue",
                "side": "down"}]),
    # 11 · the assumption: the map dims, one question in serif; the carriers keep steaming south
    seg2(10, datetime="1941-11-26", hide_time=True, camera_bbox=APPROACH,
         icons=[{"type": "warship", "name": f"carrier {k + 1}", "faction": JP, "scale": 0.8, "heading": -90,
                 "coordinates": [LAUNCH[0] + dx * 0.5, LAUNCH[1] + dy * 0.6], "drift": 14} for k, (dx, dy) in
                enumerate(CARRIERS)],
         cues=[{"type": "tag", "at": 0.0, "name": "Oahu", "coordinates": PEARL, "color": "blue", "side": "down"},
               {"type": "dim", "at": "assumption", "level": 0.55},
               {"type": "title", "at": "less", "text": "less willing, or less able?", "size": 76, "pos": [0.5, 0.42]}]),
]

# ------------------------------------------------------------------ segment 3: The warnings (Gate 3c)
# the intercepts on the cool flat map; then Oahu in a dusk, then morning grade; the radar scope; the map goes dark
WASHINGTON = [282.9631, 38.8951]               # Washington, D.C. (Pacific mode: lon + 360)
OPANA = [201.9900, 21.6856]                    # Opana radar site [W4]
FORT_SHAFTER = [202.1210, 21.3470]             # approx.
BLIP = [201.99, 23.60]                         # the formation about 132 miles north of Opana [W4] (212 km)
US_HAWAII = [186.0, 4.0, 298.0, 60.0]          # Washington to Hawaii
OAHU_N = [201.45, 21.18, 202.65, 21.92]        # Oahu with room to the north for the incoming formation
RADAR_V = [198.7, 20.6, 205.3, 24.2]           # Opana and the formation 132 miles north
WHEELER_V = [201.925, 21.4648, 201.995, 21.5014]   # Wheeler Field close
BREAK = [round(WASHINGTON[0] + 0.85 * (PEARL[0] - WASHINGTON[0]), 3),
         round(WASHINGTON[1] + 0.85 * (PEARL[1] - WASHINGTON[1]), 3)]   # the signal line stops short of Hawaii


def oahu_outline():
    """Oahu's coastline from the film's Natural Earth land layer (for the locate border draw-on)."""
    g = json.load(open(os.path.join(HERE, "..", "gis", "natural_earth.geojson"), encoding="utf-8"))
    for f in g["features"]:
        if f["properties"].get("layer") != "land" or f["geometry"]["type"] not in ("Polygon", "MultiPolygon"):
            continue
        polys = [f["geometry"]["coordinates"]] if f["geometry"]["type"] == "Polygon" else f["geometry"]["coordinates"]
        for poly in polys:
            ring = poly[0]
            xs, ys = [c[0] for c in ring], [c[1] for c in ring]
            if 201.5 < min(xs) and max(xs) < 202.5 and 21.1 < min(ys) and max(ys) < 21.8:
                return [[round(x, 4), round(y, 4)] for x, y in ring]
    raise SystemExit("Oahu outline not found in gis/natural_earth.geojson")


def parked(center, rows=2, cols=8, gap0=(0.00306, 0.00305), gap1=(0.00153, 0.00163)):
    """Aircraft parked in rows at Wheeler Field (illustrative): spread out, then slid wingtip to wingtip on the
    narration's words (path_cue / path_end_cue), noses kept pointing north."""
    out = []
    for r in range(rows):
        for k in range(cols):
            fx, fy = k - (cols - 1) / 2, r - (rows - 1) / 2
            a = [round(center[0] + fx * gap0[0], 5), round(center[1] - fy * gap0[1], 5)]
            b = [round(center[0] + fx * gap1[0], 5), round(center[1] - fy * gap1[1], 5)]
            out.append({"type": "plane", "name": f"parked {r}-{k}", "faction": US, "scale": 0.55, "heading": 90,
                        "keep_heading": True, "coordinates": a, "path": [a, b], "path_cue": "parked", "appear_cue": "several",
                        "path_end_cue": "guard"})
    return out


WHEELER_ROW = [201.9640, 21.4800]              # the parked rows (illustrative placement on the field)
DUSK = {"warm": 0.75, "dark": 0.28}
MORNING = {"warm": 0.85, "dark": 0.05}

segment3 = [
    # 12 · 27 Nov: Washington and Hawaii; a dot-dash line runs on "intercepted"; the war warning pins at Pearl Harbor
    seg2(11, datetime="1941-11-27", hide_time=True, clock_cut=True, camera_bbox=US_HAWAII, hero_until="Diplomatic",
         cues=[{"type": "tag", "at": "United", "name": "Washington", "coordinates": WASHINGTON, "color": "blue",
                "side": "left"},
               {"type": "tag", "at": "Japan", "name": "Pearl Harbor", "coordinates": PEARL, "color": "blue",
                "side": "down"},
               {"type": "measure", "at": "intercepted", "from": WASHINGTON, "to": PEARL, "style": "morse",
                "color": "gold", "draw_sec": 2.4},
               {"type": "note", "at": "warnings", "text": "war warning · 27 Nov", "coordinates": PEARL,
                "offset": [250, 170]}]),
    # 13 · the line breaks before Hawaii on "not": diplomatic messages, not naval orders
    seg2(12, datetime="1941-12-06", hide_time=True, camera_bbox=US_HAWAII, hero_until="provide",
         cues=[{"type": "tag", "at": -30, "name": "Washington", "coordinates": WASHINGTON, "color": "blue",
                "side": "left"},
               {"type": "tag", "at": -30, "name": "Pearl Harbor", "coordinates": PEARL, "color": "blue",
                "side": "down"},
               {"type": "measure", "at": -30, "until": "not", "from": WASHINGTON, "to": PEARL, "style": "morse",
                "color": "gold"},
               {"type": "measure", "at": "not", "from": WASHINGTON, "to": BREAK, "style": "morse", "color": "gold",
                "cut": True, "draw_sec": 0.05},
               {"type": "note", "at": "diplomatic", "text": "diplomatic, not naval orders", "coordinates": BREAK,
                "offset": [60, 190]}]),
    # 14 · Oahu: the island's outline draws on; Wheeler Field close; the rows slide together; the red ring
    scene(13, camera_bbox=OAHU_N, tilt=0.3, grade=DUSK, hero_until="commanders",
          highlight=[{"area": oahu_outline(), "name": "Oahu", "start": 1.8, "fill_alpha": 0.10}],
          camera_cues=[{"at": "aircraft", "bbox": WHEELER_V, "sec": 2.0}],
          icons=parked(WHEELER_ROW),
          sfx_cues=["wind_open"],
          cues=[{"type": "tag", "at": "Oahu", "name": "Oahu", "coordinates": [201.98, 21.47], "color": "blue",
                 "side": "up", "until": "aircraft"},
                {"type": "tag", "at": "airfields", "name": "Wheeler Field", "coordinates": WHEELER,
                 "color": "blue", "side": "up"},
                {"type": "ring", "at": "vulnerability", "coordinates": WHEELER_ROW, "r": 190, "color": "red"},
                {"type": "note", "at": "sabotage", "text": "fear of sabotage", "pos": [0.25, 0.70], "arrow": False,
                 "until": "That"}]),
    # 15 · 07:02: the Opana radar sweeps; on "detected" a formation 132 miles north; the distance is measured
    scene(14, camera_bbox=RADAR_V, tilt=0.0, grade=MORNING, hero_until="operators",
          cues=[{"type": "radar", "at": "radar", "coordinates": OPANA, "reach": BLIP, "sweep_sec": 3.2,
                 "color": "radar"},
                {"type": "tag", "at": "network", "name": "Opana radar site", "coordinates": OPANA, "color": "blue",
                 "side": "down"},
                {"type": "note", "at": "George", "text": "Elliott and Lockard", "coordinates": OPANA,
                 "offset": [-330, 120]},
                {"type": "blip", "at": "detected", "coordinates": BLIP, "n": 9, "spread": 26, "color": "radar"},
                {"type": "measure", "at": "approaching", "from": OPANA, "to": [BLIP[0], BLIP[1] - 0.12],
                 "label": "about 132 miles"}]),
    # 16 · 07:20: reported to Fort Shafter; B-17s expected from California; the blip turns grey on "not treated"
    scene(15, camera_bbox=RADAR_V, tilt=0.0, grade=MORNING, hero_until="Tyler",
          flights=[{"type": "plane", "count": 4, "formation": "vee", "from": [205.6, 23.1], "to": [202.6, 21.9],
                    "fly_sec": 6.0, "faction": US, "cue": "B-17"}],
          cues=[{"type": "radar", "at": -30, "coordinates": OPANA, "reach": BLIP, "sweep_sec": 3.2, "color": "radar"},
                {"type": "blip", "at": -30, "coordinates": BLIP, "n": 9, "spread": 26, "color": "radar",
                 "grey": "not treated"},
                {"type": "tag", "at": "Tyler", "name": "Fort Shafter (approx.)", "coordinates": FORT_SHAFTER,
                 "color": "blue", "side": "down"},
                {"type": "measure", "at": "reported", "from": OPANA, "to": FORT_SHAFTER, "draw_sec": 0.9},
                {"type": "note", "at": "B-17", "text": "B-17s expected from California", "pos": [0.79, 0.80],
                 "arrow": False}]),
    # 17 · 07:45: the real formation, red, reaches the north coast as the sentence ends; the map goes nearly black
    scene(16, camera_bbox=OAHU_N, tilt=0.3, grade=MORNING, hero_until="information",
          flights=[{"type": "plane", "count": 7, "formation": "vee", "from": [202.03, 22.15], "to": [202.03, 21.62],
                    "fly_sec": 11.0, "faction": JP, "cue": "failure"}],
          cues=[{"type": "dim", "at": "not prepared", "level": 0.82}]),
]

# ------------------------------------------------------------------ segment 5: The losses (Gate 3c)
# the harbor in the dark under its smoke; the numbers, the aircraft pictograms, the ship ledger, then Japan's side
LOSS_GRADE = {"warm": 0.5, "dark": 0.55}
MOUTH = [201.95, 21.25, 202.11, 21.35]                 # the harbor entrance and the sea south of it
SHIPYARD = [202.025, 21.338, 202.075, 21.372]          # the Navy Yard's dry docks and the tank farms
TANKS = [202.0580, 21.3560]                            # tank farms, approx. (FACTS section 6)
# the five midget submarines lost (positions approx., illustrative: off the harbor mouth)
MIDGETS = [[201.995, 21.285], [202.012, 21.274], [202.030, 21.283], [202.048, 21.272], [202.066, 21.284]]
LEDGER = ["Arizona", "Oklahoma", "California", "West Virginia", "Nevada", "Pennsylvania", "Maryland", "Tennessee"]
LOSSES = dict(tilt=0.3, grade=LOSS_GRADE)

segment5 = [
    # 27 · the harbor darkens under its smoke; 2,403 lands, then 1,178 beside it
    scene(26, camera_bbox=CITY, **LOSSES,
          cues=[{"type": "number", "at": "2,403", "count_to": 2403, "count_sec": 1.4, "fmt": "{:,.0f}",
                 "sub": "killed, including 68 civilians", "pos": [0.32, 0.56]},
                {"type": "number", "at": "1,178", "count_to": 1178, "count_sec": 1.2, "fmt": "{:,.0f}",
                 "sub": "wounded", "pos": [0.72, 0.56]}]),
    # 28 · aircraft as pictograms (1 symbol = 10), then the ship ledger: four go under, Nevada beached, three amber
    scene(27, camera_bbox=CITY, **LOSSES,
          cues=[{"type": "planes", "at": "188", "n": 19, "color": "red", "cols": 7, "pos": [0.27, 0.64], "scale": 0.85, "gap": 66,
                 "label": "188 destroyed", "until": "Four"},
                {"type": "planes", "at": "159", "n": 16, "color": "#E8A33A", "cols": 7, "pos": [0.73, 0.64], "scale": 0.85, "gap": 66,
                 "label": "159 damaged", "until": "Four"},
                {"type": "note", "at": "188", "text": "1 symbol = 10 aircraft", "pos": [0.5, 0.86], "size": 32,
                 "arrow": False, "until": "Four"},
                {"type": "ledger", "at": "battleships", "names": LEDGER, "y": 0.30,
                 "fates": [{"at": "sank", "ships": [0, 1, 2, 3], "fate": "sink"},
                           {"at": "Nevada", "ships": [4], "fate": "beach"},
                           {"at": "three", "ships": [5, 6, 7], "fate": "damaged"}]}]),
    # 29 · Japan's side: 64 killed, Sakamaki captured, 29 aircraft, five midget submarines sink off the harbor mouth
    scene(28, camera_bbox=MOUTH, **LOSSES,
          icons=[{"type": "midget_sub", "name": f"midget {k + 1}", "faction": JP, "scale": 1.35, "heading": 20 + 25 * k,
                  "coordinates": xy, "appear_cue": "midget-submarine", "fate": "sink", "fate_cue": "five"}
                 for k, xy in enumerate(MIDGETS)],
          cues=[{"type": "number", "at": "Sixty-four", "count_to": 64, "count_sec": 0.9, "fmt": "{:,.0f}",
                 "sub": "killed: 55 airmen + 9 submariners", "pos": [0.5, 0.60], "until": "One"},
                {"type": "note", "at": "Sakamaki", "text": "Ensign Kazuo Sakamaki: captured", "pos": [0.5, 0.66],
                 "arrow": False, "until": 15.8},
                {"type": "number", "at": "29", "count_to": 29, "count_sec": 0.7, "fmt": "{:,.0f}",
                 "sub": "Japanese aircraft lost", "pos": [0.5, 0.60]}]),
    # 30 · the two ledgers side by side; they fade on "figures alone"; the dry docks and tank farms light up untouched
    scene(29, camera_bbox=CITY, tilt=0.3, grade={"warm": 0.45, "dark": 0.72},
          camera_cues=[{"at": "Important", "bbox": SHIPYARD, "sec": 2.2}],
          cues=[{"type": "compare", "at": "balance", "until": "figures",
                 "heads": [{"text": "United States", "color": "blue"}, {"text": "Japan", "color": "red"}],
                 "rows": [["killed", "2,403", "64"], ["aircraft lost", "188", "29"],
                          ["battleships sunk", "4", "—"], ["midget submarines lost", "—", "5"]],
                 "pos": [0.5, 0.56]},
                {"type": "ring", "at": "facilities", "coordinates": NAVY_YARD, "r": 70, "color": "gold"},
                {"type": "tag", "at": "facilities", "name": "Dry docks", "coordinates": NAVY_YARD, "color": "gold",
                 "side": "left"},
                {"type": "ring", "at": "available", "coordinates": TANKS, "r": 70, "color": "gold"},
                {"type": "tag", "at": "available", "name": "Fuel tank farms", "coordinates": TANKS, "color": "gold",
                 "side": "right"}]),
]

# ------------------------------------------------------------------ segment 6: What survived (Gate 3c; previews waived, #47)
# afternoon light; the three absent carriers on the open Pacific; the harbor's untouched yards and tanks; Nagumo turns away
AFTERNOON = {"warm": 0.55, "dark": 0.12}
ENTERPRISE = [199.0000, 21.1833]                       # TF 8, about 200 miles west of Oahu, approx. [W1]
LEXINGTON = [188.2000, 23.0000]                        # TF 12, about 500 miles south-east of Midway, approx. [W1]
SAN_DIEGO = [242.8350, 32.7157]                        # Saratoga at San Diego [W1]
MIDWAY = [182.6372, 28.2072]
SUB_BASE = [202.0545, 21.3575]                         # approx. (FACTS section 6)
US_CARRIERS = [("USS Enterprise", ENTERPRISE, 0), ("USS Lexington", LEXINGTON, 160), ("USS Saratoga", SAN_DIEGO, 180)]
KIDO = [{"type": "warship", "name": f"carrier {k + 1}", "faction": JP, "scale": 0.8, "heading": 90,
         "coordinates": [LAUNCH[0] + dx * 0.5, LAUNCH[1] + dy * 0.6]} for k, (dx, dy) in enumerate(CARRIERS)]
NAGUMO_V = [196.5, 18.5, 208.5, 28.5]
NAGUMO_AT = [LAUNCH[0] + 0.9, LAUNCH[1]]              # the tag beside the carrier group, not over it
CARRIERS_V = [174.0, 9.0, 252.0, 43.0]                 # Lexington to San Diego with room at the edges
FERRY_V = [180.0, 11.5, 208.0, 28.5]                   # closer on Lexington and Enterprise, Oahu between them
TANK_RING = {"type": "ring", "at": -30, "coordinates": TANKS, "r": 70, "color": "gold"}


def us_carriers(drift=10, planes_cue=None, scale=0.8, appear=None):
    out = []
    for name, xy, hdg in US_CARRIERS:
        moving = name != "USS Saratoga"                  # Saratoga lay at San Diego
        ic = {"type": "warship", "name": name, "coordinates": xy, "heading": hdg, "faction": US, "scale": scale,
              "drift": drift if moving else 0}
        if appear:
            ic["appear_cue"] = appear
        out.append(ic)
        if planes_cue and moving:                        # aircraft on the deck of the two ferrying carriers
            for k in (-1, 1):
                out.append({"type": "plane", "name": f"{name} aircraft {k}", "faction": US, "scale": 0.32,
                            "heading": hdg, "keep_heading": True, "drift": drift, "appear_cue": planes_cue,
                            "coordinates": [xy[0] + 0.55 * k * math.cos(math.radians(hdg)),
                                            xy[1] + 0.55 * k * math.sin(math.radians(hdg))]})
    return out


segment6 = [
    # 31 · the open Pacific: the three carriers tagged on their names, each under way; aircraft on two decks
    # (Gate 4 motion audit: the camera closes on the two ferrying carriers on their names, then pulls back out
    # to Saratoga at San Diego, so the map never holds still for more than a few seconds)
    scene(30, camera_bbox=CARRIERS_V, tilt=0.0, grade=AFTERNOON, hero_until="Several",
          camera_cues=[{"at": "Enterprise#2", "bbox": FERRY_V, "sec": 4.5},
                       {"at": "Saratoga#2", "bbox": CARRIERS_V, "sec": 3.2}],
          icons=us_carriers(planes_cue="aircraft-ferrying"),
          sfx_cues=["warship_underway"],
          cues=[{"type": "tag", "at": 0.0, "name": "Pearl Harbor", "coordinates": PEARL, "color": "blue",
                 "side": "down", "until": "Enterprise"},
                {"type": "tag", "at": "Enterprise", "name": "Enterprise (approx.)", "coordinates": ENTERPRISE,
                 "color": "blue", "side": "down"},
                {"type": "tag", "at": "Lexington", "name": "Lexington (approx.)", "coordinates": LEXINGTON,
                 "color": "blue", "side": "up"},
                {"type": "tag", "at": "Saratoga", "name": "Saratoga · San Diego", "coordinates": SAN_DIEGO,
                 "color": "blue", "side": "left", "until": "Enterprise#2"},
                {"type": "tag", "at": "Saratoga#2", "name": "Saratoga · San Diego", "coordinates": SAN_DIEGO,
                 "color": "blue", "side": "left"},
                {"type": "note", "at": "aircraft-ferrying", "text": "ferrying aircraft", "coordinates": LEXINGTON,
                 "offset": [-40, -170]}]),
    # 32 · on "project air power" a flight leaves each ferrying carrier and a range ring opens round all three
    scene(31, camera_bbox=CARRIERS_V, tilt=0.0, grade=AFTERNOON,
          icons=us_carriers(),
          flights=[{"type": "plane", "count": 3, "formation": "vee", "from": ENTERPRISE, "to": [193.0, 30.0],
                    "fly_sec": 5.0, "faction": US, "cue": "project"},
                   {"type": "plane", "count": 3, "formation": "vee", "from": LEXINGTON, "to": [181.0, 16.0],
                    "fly_sec": 5.0, "faction": US, "cue": "project"},
                   {"type": "plane", "count": 3, "formation": "vee", "from": SAN_DIEGO, "to": [233.0, 24.0],
                    "fly_sec": 5.0, "faction": US, "cue": "project"}],
          cues=[{"type": "tag", "at": -30, "name": "Enterprise", "coordinates": ENTERPRISE, "color": "blue",
                 "side": "down"},
                {"type": "tag", "at": -30, "name": "Lexington", "coordinates": LEXINGTON, "color": "blue",
                 "side": "up"},
                {"type": "tag", "at": -30, "name": "Saratoga", "coordinates": SAN_DIEGO, "color": "blue",
                 "side": "left"},
                {"type": "ring", "at": "air", "coordinates": ENTERPRISE, "r": 150, "color": "blue"},
                {"type": "ring", "at": "power", "coordinates": LEXINGTON, "r": 150, "color": "blue"},
                {"type": "ring", "at": "across", "coordinates": SAN_DIEGO, "r": 150, "color": "blue"},
                {"type": "note", "at": "central", "text": "the carrier age", "pos": [0.5, 0.80], "arrow": False,
                 "until": "Their#2"}]),
    # 33 · back to the harbor: the yard, the submarine base and the tank farms tagged on their words; 4 million+
    scene(32, tilt=0.3, grade=AFTERNOON,
          cues=[{"type": "tag", "at": "shipyard", "name": "Navy Yard", "coordinates": NAVY_YARD, "color": "gold",
                 "side": "left"},
                {"type": "ring", "at": "repair", "coordinates": NAVY_YARD, "r": 60, "color": "gold"},
                {"type": "tag", "at": "submarine", "name": "Submarine base", "coordinates": SUB_BASE,
                 "color": "gold", "side": "up"},
                {"type": "tag", "at": "fuel-storage", "name": "Fuel tank farms", "coordinates": TANKS,
                 "color": "gold", "side": "right"},
                dict(TANK_RING, at="fuel-storage"),
                {"type": "number", "at": "four", "text": "4 million+", "sub": "barrels of fuel oil",
                 "pos": [0.5, 0.30]}]),
    # 34 · the Kido Butai north of Oahu; Nagumo; three short notes; flak over Oahu; a "?" for the US carriers
    scene(33, camera_bbox=NAGUMO_V, tilt=0.0, grade=AFTERNOON, hero_until="Nagumo",
          icons=KIDO,
          flak=[{"coordinates": PEARL, "radius": 70, "rate": 5, "cue": "defenses"}],
          cues=[{"type": "tag", "at": "Nagumo", "name": "Vice Admiral Nagumo", "coordinates": NAGUMO_AT,
                 "color": "red", "side": "right"},
                {"type": "tag", "at": 0.0, "name": "Oahu", "coordinates": PEARL, "color": "blue", "side": "down"},
                {"type": "note", "at": "surprise", "text": "surprise: gone", "pos": [0.78, 0.66], "arrow": False},
                {"type": "note", "at": "defenses", "text": "defenses: firing", "pos": [0.78, 0.58], "arrow": False},
                {"type": "number", "at": "carriers", "text": "?", "sub": "the US carriers", "pos": [0.20, 0.42]}]),
    # 35 · on "withdrew" the six carriers steam north-west off the map; the harbor and a carrier pulse once
    scene(34, camera_bbox=NAGUMO_V, tilt=0.0, grade=AFTERNOON,
          icons=[dict(ic, path=[ic["coordinates"], [ic["coordinates"][0] - 7.0, ic["coordinates"][1] + 6.0]],
                      path_cue="withdrew", path_sec=8.0, heading=140) for ic in KIDO]
                + [{"type": "warship", "name": "USS Enterprise", "coordinates": ENTERPRISE, "heading": 0,
                    "faction": US, "scale": 0.8, "drift": 10, "appear_cue": "infrastructure"}],
          sfx_cues=["warship_underway"],
          cues=[{"type": "tag", "at": -30, "name": "Vice Admiral Nagumo", "coordinates": NAGUMO_AT, "color": "red",
                 "side": "right", "until": "withdrew"},
                {"type": "tag", "at": -30, "name": "Oahu", "coordinates": PEARL, "color": "blue", "side": "down"},
                {"type": "ring", "at": "infrastructure", "coordinates": PEARL, "r": 70, "color": "gold"},
                {"type": "ring", "at": "carriers#2", "coordinates": ENTERPRISE, "r": 70, "color": "blue"},
                {"type": "tag", "at": "carriers#2", "name": "Enterprise (approx.)", "coordinates": ENTERPRISE,
                 "color": "blue", "side": "down"}]),
]

# ------------------------------------------------------------------ segment 7: The fleet recovered (flash-forward)
# slate grade, flat; the ship ledger again: six of eight rise and turn blue on their names; the salvage
SLATE = dict(tilt=0.0, grade={"cool": 1.0, "dark": 0.22}, fires_out=True)
LEDGER9 = LEDGER + ["Utah"]
AFTER_ATTACK = [{"at": -30, "ships": [0, 1, 2, 3], "fate": "sink"}, {"at": -30, "ships": [4], "fate": "beach"},
                {"at": -30, "ships": [5, 6, 7], "fate": "damaged"}]
RESTORED = AFTER_ATTACK + [{"at": -30, "ships": [2, 3, 4, 5, 6, 7], "fate": "restore"},
                           {"at": -30, "ships": [0, 1], "fate": "grey"}]
RESTORED9 = RESTORED + [{"at": -30, "ships": [8], "fate": "appear"}, {"at": -30, "ships": [8], "fate": "grey"}]


def ledger(at, fates, y=0.27):
    return {"type": "ledger", "at": at, "names": LEDGER9, "y": y, "width": 0.88, "hidden": [8],
            "scales": [1.0] * 8 + [0.78], "fates": fates}


DOCKS_V = [202.018, 21.332, 202.072, 21.362]
ROW_LOW = [202.022, 21.344, 202.072, 21.372]          # Battleship Row with the tank-farm ring kept above the ledger          # the Navy Yard and its dry docks, the ledger below
YARD_BOATS = [[202.0450, 21.3505], [202.0470, 21.3510], [202.0430, 21.3515], [202.0490, 21.3520]]
WRECKS = [SHIPS["Arizona"], SHIPS["Oklahoma"], SHIPS["California"], SHIPS["West Virginia"]]

segment7 = [
    # 36 · the clock jumps ahead; the ledger returns as the attack left it; "6 of 8" lands
    scene(35, **SLATE, hero_until="Six",
          cues=[TANK_RING, ledger(0.0, AFTER_ATTACK),
                {"type": "number", "at": "Six", "text": "6 of 8", "sub": "battleships returned to service",
                 "pos": [0.5, 0.62]}]),
    # 37 · each raised and repaired ship rises and turns blue on its name
    # (Gate 4 motion audit: the camera moves slowly in on Battleship Row while Nevada, California and West Virginia
    # are named, then across to the Navy Yard's dry docks for the three repaired ships)
    scene(36, **SLATE,
          camera_cues=[{"at": "Nevada", "bbox": ROW_LOW, "sec": 9.0},
                       {"at": "Pennsylvania", "bbox": DOCKS_V, "sec": 5.0}],
          cues=[TANK_RING, ledger(-30, AFTER_ATTACK + [
              {"at": "Nevada", "ships": [4], "fate": "restore", "sec": 2.0},
              {"at": "California", "ships": [2], "fate": "restore", "sec": 2.0},
              {"at": "West", "ships": [3], "fate": "restore", "sec": 2.0},
              {"at": "Pennsylvania", "ships": [5], "fate": "restore", "sec": 1.2},
              {"at": "Tennessee", "ships": [7], "fate": "restore", "sec": 1.2},
              {"at": "Maryland", "ships": [6], "fate": "restore", "sec": 1.2}])]),
    # 38 · Arizona and Oklahoma stay wrecks (grey); the Utah, a ninth and smaller hull, greys beside the row;
    # on the map the Arizona's berth keeps its oil
    scene(37, **SLATE,
          cues=[{"type": "fill", "at": -1.6, "area": OIL, "color": "#0B0907", "alpha_fill": 0.42, "edge": False},
                {"type": "tag", "at": "permanent", "name": "USS Arizona wreck", "coordinates": SHIPS["Arizona"],
                 "color": "red", "side": "up"},
                ledger(-30, AFTER_ATTACK + [{"at": -30, "ships": [2, 3, 4, 5, 6, 7], "fate": "restore"},
                                            {"at": "Arizona", "ships": [0], "fate": "grey"},
                                            {"at": "Oklahoma", "ships": [1], "fate": "grey"},
                                            {"at": "Utah", "ships": [8], "fate": "appear", "sec": 0.8},
                                            {"at": "Utah", "ships": [8], "fate": "grey"}]),
                {"type": "note", "at": "former", "text": "Utah: a former battleship, by 1941 a target ship",
                 "pos": [0.5, 0.80], "arrow": False}]),
    # 39 · Wallin and the salvage crews: work boats gather at the wrecks; a hull's compartments are sealed one by one
    scene(38, **SLATE,
          icons=[{"type": "landing_craft", "name": f"work boat {k + 1}", "faction": "neutral", "scale": 0.9,
                  "coordinates": YARD_BOATS[k], "path": [YARD_BOATS[k], [WRECKS[k][0] - 0.0012, WRECKS[k][1] - 0.0010]],
                  "path_cue": "crews", "path_end_cue": "remove"} for k in range(4)],
          cues=[TANK_RING,
                {"type": "tag", "at": "Wallin", "name": "Capt. Homer N. Wallin · salvage", "coordinates": NAVY_YARD,
                 "color": "gold", "side": "left", "until": "seal"},
                {"type": "hull", "at": "seal", "pos": [0.5, 0.56], "length": 980, "n": 7, "each": 0.32,
                 "order": [3, 2, 4, 1, 5, 0, 6]}]),
    # 40 · the ledger with six blue ships; the screen dims on the dead; the dry docks glow on "rebuild"
    # (Gate 4 motion audit: on "But" the camera glides in on the dry docks, arriving as they glow on "rebuild")
    scene(39, **SLATE,
          camera_cues=[{"at": "But", "bbox": DOCKS_V, "sec": 5.5}],
          cues=[TANK_RING, ledger(-30, RESTORED9),
                {"type": "dim", "at": "could", "until": "But", "level": 0.72},
                {"type": "ring", "at": "rebuild", "coordinates": NAVY_YARD, "r": 70, "color": "gold"},
                {"type": "tag", "at": "rebuild", "name": "Dry docks", "coordinates": NAVY_YARD, "color": "gold",
                 "side": "left"}]),
]

# ------------------------------------------------------------------ segment 8: Why the gamble failed
# the whole Pacific, flat: the offensive's targets ring at once; January 1942; the United States; the end
PACIFIC_WIDE = [100.0, -10.0, 300.0, 62.0]               # Southeast Asia to the US East Coast
US_V = [228.0, 18.0, 298.0, 54.0]
MIDWEST = [272.0, 40.0]                                  # caption point for American industry
STRUCK = [("Kota Bharu (Malaya)", [102.2386, 6.1254], "right"), ("Hong Kong", [114.1694, 22.3193], "up"),
          ("Philippines", [120.9842, 14.5995], "right"), ("Guam", [144.7937, 13.4443], "down"),
          ("Wake", [166.6406, 19.2833], "up")]
REACH = [fill(-30, c, "red", alpha=0.5) for c in ("Japan", "North Korea", "South Korea", "Taiwan")]
END = dict(tilt=0.0, grade={"cool": 0.6, "dark": 0.18})

segment8 = [
    # 41 · back to 7-8 December: the offensive's targets ring at the same moment, each with a distant blast
    scene(40, **END, camera_bbox=[90.0, -12.0, 250.0, 54.0], hero_until="immediately",
          cues=[{"type": "tag", "at": "Pearl", "name": "Pearl Harbor", "coordinates": PEARL, "color": "red",
                 "side": "down"}]
          + [c for k, (name, xy, side) in enumerate(STRUCK) for c in (
              {"type": "ring", "at": 7.0 + 0.45 * k, "coordinates": xy, "r": 34, "color": "red",
               "sfx": "explosion_distant", "sfx_gain": 0.45},
              {"type": "tag", "at": 7.1 + 0.45 * k, "name": name, "coordinates": xy, "color": "red", "side": side,
               "sfx": None})]),
    # 42 · January 1942: the Dutch East Indies (modern Indonesia) draw on and fill red; Tarakan
    scene(41, **END,
          highlight=[{"country": "Indonesia", "color": "#D9433E", "fill_alpha": 0.32}],
          cues=[{"type": "tag", "at": "first", "name": "Tarakan (approx.) · 11 Jan 1942", "coordinates": TARAKAN,
                 "color": "red", "side": "up"},
                dict(MODERN, at="Dutch")]),
    # 43 · across to the United States: divided (grey), then on "Afterward" one blue
    scene(42, **END, camera_cues=[{"at": "transformed", "bbox": US_V, "sec": 2.6}],
          cues=[fill("divided", "United States of America", "#8E959E", alpha=0.45),
                {"type": "note", "at": "divided", "text": "divided over entering the war", "pos": [0.5, 0.78],
                 "arrow": False, "until": "Afterward"},
                fill("Afterward", "United States of America", "blue", alpha=0.5)]),
    # 44 · Washington; 8 December lands; Germany and Italy three days later (a note: the map stays on the US)
    scene(43, **END, camera_bbox=US_V,
          cues=[fill(-30, "United States of America", "blue", alpha=0.5),
                {"type": "tag", "at": "Roosevelt", "name": "Washington", "coordinates": WASHINGTON, "color": "blue",
                 "side": "left"},
                {"type": "number", "at": "approved", "text": "8 December 1941", "sub": "war declared on Japan",
                 "pos": [0.5, 0.36], "until": "Germany"},
                {"type": "number", "at": "Germany", "text": "11 December 1941",
                 "sub": "Germany and Italy declare war on the US", "pos": [0.5, 0.36]}]),
    # 45 · the whole Pacific: Japan's empire in red; on "American power" the United States glows blue
    scene(44, **END, camera_bbox=PACIFIC_WIDE,
          cues=REACH + [fill("American", "United States of America", "blue", alpha=0.55),
                        {"type": "tag", "at": "opening", "name": "Japan", "coordinates": TOKYO, "color": "red",
                         "side": "left"},
                        dict(MODERN, at=0.0)]),
    # 46 · the ending begins: from the harbor out to the whole Pacific; what America kept, tagged on its words
    scene(45, **END, fires_out=True, camera_cues=[{"at": "retained", "bbox": PACIFIC_WIDE, "sec": 3.2}],
          icons=us_carriers(drift=0, scale=0.7, appear="carriers"),
          cues=[TANK_RING] + REACH + [fill(-30, "United States of America", "blue", alpha=0.5),
                {"type": "tag", "at": "industrial", "name": "Industrial capacity", "coordinates": MIDWEST,
                 "color": "blue", "side": "up"},
                {"type": "tag", "at": "naval", "name": "Naval infrastructure", "coordinates": PEARL,
                 "color": "gold", "side": "down"},
                {"type": "tag", "at": "carriers", "name": "Carriers", "coordinates": LEXINGTON, "color": "blue",
                 "side": "up"},
                ledger("battleships", RESTORED, y=0.22)]),
    # 47 · a ring closes round Japan on "time"; the map dims; the last line stands alone
    scene(46, **END, camera_bbox=PACIFIC_WIDE,
          cues=REACH + [fill(-30, "United States of America", "blue", alpha=0.5),
                        {"type": "ring", "at": "time", "coordinates": [138.0, 36.5], "r": 120, "color": "gold"},
                        {"type": "dim", "at": "That", "level": 0.8},
                        {"type": "title", "at": "That", "text": "That calculation failed.", "size": 84,
                         "pos": [0.5, 0.5]}]),
]

beats = [hook_beat]
for i in range(len(v1["beats"])):
    if SEG_OF[i] == 4:
        beats.append(segment4[i - 17])
    elif SEG_OF[i] == 1:
        beats.append(segment1[i])
    elif SEG_OF[i] == 2:
        beats.append(segment2[i - 2])
    elif SEG_OF[i] == 3:
        beats.append(segment3[i - 11])
    elif SEG_OF[i] == 5:
        beats.append(segment5[i - 26])
    elif SEG_OF[i] == 6:
        beats.append(segment6[i - 30])
    elif SEG_OF[i] == 7:
        beats.append(segment7[i - 35])
    elif SEG_OF[i] == 8:
        beats.append(segment8[i - 40])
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
      f"({seg[1]:.1f} s, beats 0-2), 2 ({seg[2]:.1f} s, beats 3-11) and 4 ({seg[4]:.1f} s, beats 18-26)")
