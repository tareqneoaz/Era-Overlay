"""Siege of Tyre: How an Island Became Mainland. Writes story.json.

Built segment by segment through the workflow's gates (brand/PRODUCTION_WORKFLOW.md):
  * approved: treatment (TREATMENT.md, #52-#53), the owner's recording (#54), music sample (#55), Gate 0 demo with
    the drawn chart, galleys, fire ship, walls, drift and the ancient effects (#56), three-column script
    (script_av.md, #57)
  * designed here: segment 4, Fire (the Gate 3b pilot, scene 04)
  * segments 1-3 and 5-7: timing only for now (the owner's line, a camera and the chart state each scene leaves
    behind, so the pilot moves in from segment 3 as it will in the film); each is designed from script_av.md at
    Gate 3c and replaces its placeholder here.

One scene per segment: scene k is the owner's recording audio/import/0k.wav (read only), and every element arrives
on its spoken word (word times: python engine/explainer.py words siege_of_tyre_332bc).
The 332 BC coast, the sand bank and the causeway line are PROVISIONAL (research/shorelines.py) until the owner
sends the two papers (Marriner et al. 2007; Brocard et al. 2024); the description says the coast is an
approximate reconstruction. Ship numbers, routes and the moment each thing happens follow the narration and
Arrian 2.19 (meta.loss_note).

    python projects/siege_of_tyre_332bc/research/build_story.py
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, ROOT)
from engine.chart import end_state, DEFAULT          # noqa: E402
from engine.timeline import LEAD_IN                  # noqa: E402

SLUG = "siege_of_tyre_332bc"

# ------------------------------------------------------------------ places (FACTS.md; the island and road are on the
# provisional 332 BC chart, research/shorelines.py)
ISLAND = [35.1958, 33.2716]
MAINLAND = [35.2185, 33.2745]
HEAD = [35.2014, 33.2712]             # the road's head at 0.8 of its length (the towers stand here)
TOWER_N, TOWER_S = [35.2016, 33.2718], [35.2016, 33.2706]
N_HARB = [35.1978, 33.2772]           # approx.
S_HARB = [35.1962, 33.2655]           # approx.
BREACH = [35.1965, 33.2671]
EAST_WALL = [[35.1998, 33.2738], [35.2003, 33.2716], [35.1999, 33.2695]]   # archers' line on the east wall

# views
WIDE = [35.170, 33.250, 35.228, 33.290]
CLOSE = [35.186, 33.257, 35.220, 33.285]
HEADV = [35.193, 33.262, 35.215, 33.281]      # the road head with room for the diagram card on the right
FIRE = [35.1935, 33.2640, 35.2115, 33.2790]   # closer on the head for the fire
TYRE, ALLY = "primary", "secondary"

meta = {
    "title": "Siege of Tyre: How an Island Became Mainland",           # the owner's title, exactly
    "map_style": "chart", "base_mosaic": False, "hud": "clean", "captions": True, "timeline_bar": False,
    "unit_legend": False, "master_bbox": WIDE, "minimap_bbox": WIDE,
    "voice": "import", "sound_style": "punchy", "fx_gain": 0.55,
    "palette": {"faction_primary_navy": "#C83E3B", "faction_secondary_crimson": "#F5F3EE"},
    "music": {"source": "file", "path": f"projects/{SLUG}/audio/music/score.mp3",
              "owner_words": "music sample approved, go ahead (Gate 3a, 13 Dec 2026)",
              "cue_sheet": f"projects/{SLUG}/research/music.json"},
    "chart": {"states": "shore_states.npz", "stages": ["bc332", "bc332_road", "today"], "today": "chart_today.npz",
              "lines": "shore_lines.json", "island_box": [35.189, 33.2655, 35.2018, 33.2775], "breach": BREACH,
              "drift": [[[35.150, 33.302], [35.178, 33.290], [35.196, 33.281], [35.2045, 33.2728]],
                        [[35.162, 33.250], [35.183, 33.258], [35.198, 33.265], [35.2045, 33.2698]]],
              "haul": [[35.2175, 33.2735], [35.2125, 33.2716]]},
    "loss_note": (
        "The coastline of 332 BC, the sand bank and the line of the causeway are an approximate reconstruction "
        "(after Marriner et al. 2007 and Brocard et al. 2024); today's coast is measured from Copernicus "
        "Sentinel-2 imagery (contains modified Copernicus Sentinel data 2026). The fire ship's diagram is "
        "illustrative, after Arrian 2.19. Ships show the kind of vessel, not their number or size; their routes, "
        "the archers, the small boats, the swimmers, the towers' places and the moment each thing happens follow "
        "the narration and the ancient accounts, not a record. Ancient numbers are estimates and are given as "
        "ranges where the writers disagree."),
}


def chart_cue(at, dur, **to):
    return {"type": "chart", "at": at, "dur": dur, "to": to}


def galley(path, faction, scale=1.0, **kw):
    return dict({"type": "galley", "coordinates": path[0], "path": path, "faction": faction, "scale": scale}, **kw)


def sfx(at, eid, gain=0.7):
    """A library effect on a spoken word, with nothing drawn (the sound of an action the picture already shows)."""
    return {"type": "sfx", "at": at, "sfx": eid, "sfx_gain": gain}


# ------------------------------------------------------------------ the owner's lines (as recorded, #54)
LINES = json.load(open(os.path.join(HERE, "voice", "scenes.json"), encoding="utf-8"))


def scene(k, **kw):
    b = {"beat_id": k, "datetime": "1900-01-01", "narration_text": LINES[f"{k:02d}"], "hide_losses": True}
    b.update(kw)
    return b


def placeholder(k, seg_name, **kw):
    b = scene(k, **kw)
    b["_placeholder"] = f"segment {k} ({seg_name}): designed at Gate 3c from script_av.md"
    return b


# ------------------------------------------------------------------ segment 4: Fire (the pilot)
# The Tyrians' answer, in the order Arrian tells it (2.19.1-5): a horse transport packed with brushwood, pitch and
# sulphur, cauldrons hung from yard-arms on two masts, the stern weighed down so the bow rides high; towed in by
# triremes with a wind toward the mole, set alight and driven onto it; the crew swim off; the towers burn; archers
# on the warships stop the firefighting; men in small boats land and burn what is left. Then the mole is widened.
# the hulk comes down from the north with the wind, a trireme ahead on each side towing it; they cast off and
# turn away before the head of the road
FIRESHIP_RUN = [[35.2004, 33.2780], [35.2010, 33.2752], [35.2018, 33.2720]]
TOW_A = [[35.2016, 33.2774], [35.2022, 33.2748], [35.2036, 33.2752]]
TOW_B = [[35.1993, 33.2772], [35.1999, 33.2747], [35.1988, 33.2742]]
BOATS = [([[35.1985, 33.2665], [35.2000, 33.2685], [35.2030, 33.2702]], 0.6),
         ([[35.1975, 33.2672], [35.1995, 33.2690], [35.2042, 33.2703]], 0.6),
         ([[35.2010, 33.2660], [35.2030, 33.2680], [35.2055, 33.2702]], 0.6)]
ARCHER_SHIPS = [[35.1996, 33.2752], [35.2030, 33.2738], [35.2040, 33.2688]]

segment4 = scene(
    4, camera_bbox=HEADV, mood="battle", climax=True, clock_main="332 BC", hero=False,
    camera_cues=[{"at": "Warships", "bbox": FIRE, "sec": 2.4},
                 {"at": "ships", "bbox": CLOSE, "sec": 3.0}],
    cues=[
        # 4a-4b: the diagram card builds part by part on its words, then leaves when the wind comes
        {"type": "diagram", "kind": "fireship", "at": "old ship", "until": "wind", "side": "right",
         "title": "A HORSE TRANSPORT", "labels": ["Stern weighed down", "Wood, pitch, sulphur",
                                                 "Cauldrons on the yards"],
         "steps": {"hull": "horses", "heap": "dry", "rig": "cauldrons", "ballast": "weigh", "tip": "front"},
         "sfx": "tower_creak", "sfx_gain": 0.5},
        sfx("pack", "stone_work", 0.35),
        # 4b: the wind toward the road
        {"type": "note", "at": "wind", "text": "wind", "coordinates": [35.2020, 33.2738], "offset": [-230, 150],
         "until": "crew", "sfx": "wind_open", "sfx_gain": 0.8},
        # 4c: the ram onto the works, the crew swim off
        sfx("works", "battering_ram", 0.75),
        sfx("works", "battle_shouts_distant", 0.5),
        {"type": "swim", "at": "crew", "from": FIRESHIP_RUN[-1], "to": [35.1985, 33.2745], "n": 6, "sec": 5.5,
         "spread": 26},
        # 4d: the towers burn and char; the small boats land and set the rest alight
        chart_cue("Flames", 3.0, burnt=1),
        {"type": "tag", "at": "Flames", "name": "TWO TOWERS", "coordinates": TOWER_N, "color": "red",
         "side": "up", "until": "Archers"},
        sfx("Men in small", "battle_shouts_distant", 0.6),
        # 4e: the road is made wider and new towers stand; the camera pulls back on "ships"
        chart_cue("wider", 2.5, road_w=1.6),
        chart_cue("more towers", 1.5, burnt=0),
        {"type": "tag", "at": "wider", "name": "WIDER ROAD", "coordinates": [35.2060, 33.2712], "color": "gold",
         "side": "down", "until": "stone alone"},
        sfx("wider", "stone_work", 0.6),
    ],
    icons=[
        # the hulk: towed in, set alight on "alight", run onto the head of the road on "works"
        dict(galley(FIRESHIP_RUN, TYRE, path_cue="Warships tow", path_end_cue="works"), type="fireship",
             burning_cue="alight", wind=10, fate="sink", fate_cue="does not give"),
        galley(TOW_A, TYRE, path_cue="Warships tow", path_end_cue="crew"),
        galley(TOW_B, TYRE, path_cue="Warships tow", path_end_cue="crew"),
        # archers' warships close in on "Archers" and lie off the head
        *[galley([[p[0] - 0.004, p[1] + (0.003 if p[1] > 33.271 else -0.003)], p], TYRE, scale=0.9,
                 path_cue="Archers", path_end_cue="Men in small", appear_cue="Archers") for p in ARCHER_SHIPS],
        # small boats land on the road (illustrative)
        *[galley(path, TYRE, scale=sc, path_cue="small boats", path_end_cue="burning", appear_cue="Men in small") for path, sc in BOATS],
    ],
    guns=[{"kind": "arrows", "from": ARCHER_SHIPS, "to": HEAD, "spread": 26, "every": 1.5, "shell_sec": 1.3,
           "arc": 0.35, "faction": TYRE, "cue": "keep anyone", "dur": 9.0}],
    fires=[{"coordinates": HEAD, "size": 1.0, "wind": 20, "smoke": "black", "cue": "works", "end_cue": "does not give"},
           {"coordinates": TOWER_N, "size": 0.8, "wind": 20, "smoke": "black", "cue": "Flames", "end_cue": "does not give"},
           {"coordinates": TOWER_S, "size": 0.8, "wind": 20, "smoke": "black", "cue": "Flames", "end_cue": "does not give"},
           {"coordinates": [35.2034, 33.2713], "size": 0.7, "wind": 20, "smoke": "grey", "cue": "burn what", "end_cue": "does not give"},
           {"coordinates": [35.2050, 33.2711], "size": 0.6, "wind": 20, "smoke": "grey", "cue": "burning", "end_cue": "does not give"}],
)

# ------------------------------------------------------------------ the film
beats = [
    placeholder(1, "An island you can drive to", camera_bbox=WIDE, chart={"shore": 2, "photo": 1},
                clock_main="TODAY", mood="calm",
                cues=[chart_cue(1.0, 3.0, photo=0, shore=0), chart_cue(5.0, 1.5, island=1)]),
    placeholder(2, "A city you cannot walk to", camera_bbox=CLOSE, clock_main="332 BC", mood="calm",
                cues=[chart_cue(30.0, 2.0, walls=1), chart_cue(44.0, 2.0, bank=0.15)]),
    placeholder(3, "Easy at first", camera_bbox=HEADV, clock_main="332 BC", hero=False, mood="battle",
                cues=[chart_cue(1.0, 2.0, haul=1), chart_cue(4.0, 20.0, road=0.8),
                      chart_cue(26.0, 1.0, haul=0), chart_cue(33.0, 2.0, towers=1)]),
    segment4,
    placeholder(5, "The ring closes", camera_bbox=WIDE, clock_main="332 BC", hero=False, mood="battle"),
    placeholder(6, "The wall breaks", camera_bbox=CLOSE, clock_main="332 BC", hero=False, mood="battle",
                cues=[chart_cue(20.0, 1.5, breach=1)]),
    placeholder(7, "The road that stayed", camera_bbox=WIDE, clock_main="TODAY", mood="calm",
                cues=[chart_cue(20.0, 2.0, bank=1), chart_cue(40.0, 2.0, drift=1, road=1, towers=0, walls=0),
                      chart_cue(55.0, 8.0, road_w=2.4, shore=2), chart_cue(70.0, 3.0, photo=1, island=0)]),
]
for b in beats:
    b.setdefault("clock_note", "Tyre, Lebanon" if b.get("clock_main") == "TODAY" else "Tyre, an island off the coast")

# each scene starts where the one before ended (shore, road, towers, ...)
state = dict(DEFAULT)
for b in beats:
    start = dict(state)
    start.update(b.get("chart", {}))
    b["chart"] = start
    state = end_state(b)
    b["chart"] = {k: round(float(v), 3) for k, v in start.items()}


# Lengths from the owner's recording, spaced exactly as the build spaces them (build_full_video.py), so the score
# can be timed before the build runs; the build sets the same values again from the same files
def _sec(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "csv=p=0", path]))


for b in beats:
    b["duration_sec"] = round(max(4.5, LEAD_IN + _sec(os.path.join(PROJ, "audio", "import",
                                                                    f"{b['beat_id']:02d}.wav")) + 0.5), 2)

story = {"meta": meta, "settlements": [], "roads": [], "corps": [], "beats": beats}
json.dump(story, open(os.path.join(PROJ, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats) / 60:.1f} min; designed: segment 4 "
      f"(beat index 3, {beats[3]['duration_sec']:.1f} s)")
