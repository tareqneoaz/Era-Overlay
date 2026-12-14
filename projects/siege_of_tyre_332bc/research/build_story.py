"""Siege of Tyre: How an Island Became Mainland. Writes story.json.

Built segment by segment through the workflow's gates (brand/PRODUCTION_WORKFLOW.md):
  * approved: treatment (TREATMENT.md, #52-#53), the owner's recording (#54), music sample (#55), Gate 0 demo with
    the drawn chart, galleys, fire ship, walls, drift and the ancient effects (#56), three-column script
    (script_av.md, #57)
  * segment 4, Fire: the Gate 3b pilot, approved ("Approved, complete the film", #58; rendered once, not changed)
  * segments 1-3 and 5-7: designed from script_av.md at Gate 3c (#58: designed, checked and rendered without a
    preview stop each, as Pearl Harbor #47); segment 3 ends exactly as the pilot begins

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

OLD_TYRE = [35.2181, 33.2367]        # Tell Rashidieh, where Palaetyrus is placed (Wikipedia "Rashidieh"; approx.)
ISSUS = [36.1923, 36.7525]           # the battlefield (Wikipedia "Battle of Issus")
ARADUS, BYBLOS, SIDON = [35.8583, 34.8561], [35.6519, 34.1236], [35.3758, 33.5606]   # Wikipedia (FACTS.md)
THERMOPYLAE = [22.5628, 38.8053]     # Wikipedia "Thermopylae"
THERMO_SHORE_NOW = [22.5634, 38.8392]  # today's south shore of the Malian Gulf north of the pass (Natural Earth, smoothed; about 3.8 km)
STONES = [[35.2010, 33.2752], [35.2014, 33.2742], [35.2016, 33.2732], [35.2012, 33.2760], [35.2018, 33.2748]]
ANCHOR_SHIP, ANCHOR = [35.2034, 33.2750], [35.2019, 33.2744]
AREAS = json.load(open(os.path.join(HERE, "areas.json"), encoding="utf-8"))   # research/areas.py


def _square(c, r):
    return [[c[0] - r, c[1] - r * 0.84], [c[0] + r, c[1] - r * 0.84], [c[0] + r, c[1] + r * 0.84],
            [c[0] - r, c[1] + r * 0.84]]


def WT(k, phrase):
    """Seconds into scene k's narration at which the owner says `phrase` (audio/words, read only)."""
    from engine.explainer import _find
    words = json.load(open(os.path.join(PROJ, "audio", "words", f"beat_{k:03d}.json"), encoding="utf-8"))["words"]
    t = _find(words, phrase)
    assert t is not None, (k, phrase)
    return round(t, 2)


# views
WIDE = [35.170, 33.250, 35.228, 33.290]
TYRE_S = [35.176, 33.225, 35.236, 33.281]      # island and Old Tyre (Rashidieh), 4 km south
STRAIT = [35.196, 33.262, 35.218, 33.282]
EASTV = [35.1950, 33.2675, 35.2085, 33.2790]   # the east wall and the stones under it
NORTHV = [35.1880, 33.2715, 35.2120, 33.2885]  # the north harbour and the Cypriot ships off it
SOUTHV = [35.181, 33.255, 35.210, 33.279]      # the south wall
LEBANON = [34.6, 32.9, 37.0, 34.75]
REGION = [32.0, 32.7, 39.0, 37.2]              # Issus to Tyre, Cyprus
LEVANT = [32.1, 32.9, 36.6, 35.95]             # Aradus, Byblos, Sidon, Cyprus and Tyre
THERMO = [22.25, 38.64, 22.90, 39.00]
CLOSE = [35.186, 33.257, 35.220, 33.285]
HEADV = [35.193, 33.262, 35.215, 33.281]      # the road head with room for the diagram card on the right
FIRE = [35.1935, 33.2640, 35.2115, 33.2790]   # closer on the head for the fire
TYRE, ALLY = "primary", "secondary"

meta = {
    "title": "Siege of Tyre: How an Island Became Mainland",           # the owner's title, exactly
    "map_style": "chart", "base_mosaic": False, "hud": "clean", "captions": True, "timeline_bar": False,
    "unit_legend": False, "master_bbox": REGION, "minimap_bbox": REGION,
    "open_in_motion": {"zoom": 1.08},       # no establishing glide: the film fades up already moving (segment 1)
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
        "ranges where the writers disagree. Old Tyre is placed at Tell Rashidieh, approximately; the temple tags mark "
        "the island and Old Tyre, not the temples' exact sites; the harbours are placed approximately. Alexander's "
        "march from Issus is drawn on a nominal line by way of the coast (Arrian names Marathus, Byblos and Sidon). "
        "The stones under the wall, the anchor line and the ships at anchor are illustrative. Wide views use "
        "Natural Earth coastlines (public domain) with modern borders; today's streets © OpenStreetMap contributors (ODbL). At Thermopylae the sea of 480 BC is an "
        "approximate band along the foot of the hills, not a surveyed coast."),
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

# ------------------------------------------------------------------ segment 1: An island you can drive to (Gate 3c)
# opens in motion on today's photo; the sea floods back on "island", fills in again on "drive", opens again on
# "Lebanon"; the strait glows; the thin road; today's wide neck round it; the question in the dark, the title
# rises, and the camera pulls out to Lebanon (segment 2 goes on out to the eastern Mediterranean)
segment1 = scene(
    1, camera_bbox=WIDE, chart={"shore": 2, "photo": 1}, clock_main="TODAY", mood="calm", hero_until="water",
    hold_after=2.6, camera_cues=[{"at": "from", "bbox": LEBANON, "sec": 3.2}],
    hero_steps=[{"at": "Lebanon", "main": "332 BC", "sub": "Tyre, an island", "until": "strip"},
                {"at": "today#2", "main": "TODAY", "sub": "Tyre, Lebanon", "until": "Where"}],
    sfx_cues=["sea_surf_shore"],
    cues=[{"type": "fade_up", "sec": 1.4},
          sfx(0.0, "gulls_coast", 0.35),
          # 1a: the photo gives way to the chart and the sea floods back; on "drive" the sand fills in again
          chart_cue("island", 1.6, photo=0),
          chart_cue("island", 2.6, shore=0, island=1),
          chart_cue("drive", 1.6, shore=2, island=0.6),
          sfx("straight", "ui_hit", 0.8),
          # 1b: the sea opens again; the strait glows between TYRE and the MAINLAND
          chart_cue("Lebanon", 2.2, shore=0, island=1),
          {"type": "fill", "at": "strip", "until": "So he", "area": AREAS["strait"], "color": "blue", "alpha_fill": 0.5,
           "edge": False},
          {"type": "tag", "at": "strip", "name": "TYRE", "coordinates": ISLAND, "color": "red", "side": "left",
           "until": "Where"},
          {"type": "tag", "at": "sea kept", "name": "MAINLAND", "coordinates": MAINLAND, "color": "slate",
           "side": "up", "until": "Where"},
          # 1c: the thin road, then today's wide neck grows round it; the question in the dark, then the title
          chart_cue("road", 2.0, road=1),
          {"type": "tag", "at": "sixty", "name": "ROAD: ABOUT 60 m", "coordinates": [35.2060, 33.2713],
           "color": "gold", "side": "down", "until": "Where"},
          chart_cue("today#2", 2.6, shore=2),
          {"type": "dim", "at": "Where", "level": 0.6},
          {"type": "title", "at": "from", "text": "Siege of Tyre", "sub": "How an Island Became Mainland",
           "size": 112, "pos": [0.5, 0.52], "sfx": "whoosh_2", "sfx_gain": 0.8}])

# ------------------------------------------------------------------ segment 2: A city you cannot walk to (Gate 3c)
segment2 = scene(
    2, camera_bbox=REGION, chart={"road": 0, "road_w": 1, "shore": 0, "island": 1}, clock_main="332 BC", mood="calm",
    hero_until="Issus", highlight=[{"country": "Lebanon", "start": 0.6, "end": WT(2, "Tyre sends")}],
    camera_cues=[{"at": "Tyre sends", "bbox": TYRE_S, "sec": 3.4},
                 {"at": "He cannot", "bbox": CLOSE, "sec": 2.2},
                 {"at": "under this", "bbox": STRAIT, "sec": 2.6}],
    vectors=[{"coordinates": AREAS["march"], "faction": ALLY, "cue": "marching", "grow": 2.6, "until": "Its walls"},
             {"coordinates": [[35.26, 33.15], [35.23, 33.00], [35.21, 32.88]], "faction": ALLY, "cue": "Egypt",
              "grow": 1.0}],
    cues=[{"type": "tag", "at": 0.2, "name": "LEBANON (MODERN BORDERS)", "coordinates": [35.95, 33.95],
           "color": "slate", "side": "right", "until": "Tyre sends"},
          {"type": "tag", "at": "Issus", "name": "ISSUS, 333 BC", "coordinates": ISSUS, "color": "white",
           "side": "right", "until": "Tyre sends"},
          sfx("marching", "whoosh", 0.6),
          # 2b: the landing on Tyre; the temple tags on their words, a faint line between them
          {"type": "tag", "at": "envoys", "name": "TYRE, JANUARY 332 BC", "coordinates": ISLAND, "color": "red",
           "side": "left", "until": "Heracles"},
          {"type": "tag", "at": "Heracles", "name": "TEMPLE OF HERACLES", "coordinates": ISLAND, "color": "gold",
           "side": "left", "until": "He cannot"},
          {"type": "tag", "at": "old temple", "name": "OLD TYRE (APPROX.)", "coordinates": OLD_TYRE,
           "color": "gold", "side": "right", "until": "He cannot"},
          {"type": "measure", "at": "old temple", "from": ISLAND, "to": OLD_TYRE, "color": "gold", "draw_sec": 1.2,
           "until": "He cannot"},
          # 2c: Tyre's ships row out of both harbours; Alexander has none (the arrow's tip on the shore pulses)
          {"type": "ring", "at": "none", "coordinates": AREAS["march"][-1], "r": 46, "color": "white",
           "until": "walls"},
          # 2d: the walls rise, highest on the side facing land
          chart_cue("walls", 2.4, walls=1),
          sfx("walls", "stone_work", 0.45),
          {"type": "tag", "at": "forty-five", "name": "WALLS: ABOUT 45 m (ARRIAN)", "coordinates": [35.2008, 33.2735],
           "color": "red", "side": "right", "until": "So Alexander"},
          sfx("facing", "wind_open", 0.5),
          # 2e: a plan only: the road's course sketched in gold; under the water, a faint pale shape (unnamed)
          chart_cue("sea into", 2.0, plan=1),
          chart_cue("under this", 3.0, bank=0.15)],
    icons=[galley([N_HARB, [35.1960, 33.2810], [35.1935, 33.2850]], TYRE, scale=0.8, appear_cue="Persian navy",
                  path_cue="Persian navy", path_end_cue="none"),
           galley([[35.1985, 33.2768], [35.2000, 33.2805], [35.2005, 33.2848]], TYRE, scale=0.8,
                  appear_cue="Persian navy", path_cue="Persian navy", path_end_cue="none"),
           galley([S_HARB, [35.1945, 33.2625], [35.1925, 33.2590]], TYRE, scale=0.8, appear_cue="Persian navy",
                  path_cue="Persian navy", path_end_cue="none")])

# ------------------------------------------------------------------ segment 3: Easy at first (Gate 3c)
# ends exactly as the approved pilot (segment 4) begins: the head view, the road at 0.8, two towers, no haul
TIP = [35.2030, 33.2713]
segment3 = scene(
    3, camera_bbox=TYRE_S, clock_main="332 BC", hero=False, mood="battle",
    camera_cues=[{"at": "creep", "bbox": CLOSE, "sec": 2.4},
                 {"at": "Then the work", "bbox": HEADV, "sec": 2.4}],
    cues=[{"type": "tag", "at": -1.6, "name": "OLD TYRE (APPROX.)", "coordinates": OLD_TYRE, "color": "gold",
           "side": "right", "until": "Stakes"},
          chart_cue("old city", 1.2, haul=1),
          sfx("carry", "stone_work", 0.55),
          chart_cue("Stakes", 1.6, stakes=0.45),
          sfx("Stakes", "stone_work", 0.4),
          chart_cue("Rubble", 1.4, road=0.08),
          sfx("Rubble", "splash_heavy", 0.35),
          chart_cue("creep", 2.2, road=0.25),
          chart_cue("first", 3.6, road=0.55, stakes=0.75),
          sfx("first", "stone_work", 0.6),
          {"type": "tag", "at": "shallow", "name": "SHALLOW, MUDDY", "coordinates": [35.2080, 33.2740],
           "color": "slate", "side": "up", "until": "Then the work"},
          chart_cue("nears", 4.0, road=0.66, stakes=0.85),
          {"type": "tag", "at": "five and", "name": "ABOUT 5.5 m DEEP", "coordinates": [35.2034, 33.2735],
           "color": "blue", "side": "up", "until": "shot"},
          chart_cue("vanishes", 6.0, road=0.8),
          sfx("vanishes", "splash_heavy", 0.5),
          sfx("attack", "battle_shouts_distant", 0.55),
          # 3e: two towers at the head; the plan line, the stakes and the haul are done
          chart_cue("two wooden", 1.6, towers=1),
          chart_cue("two wooden", 1.6, plan=0, stakes=0, haul=0),
          {"type": "tag", "at": "two wooden", "name": "TWO TOWERS", "coordinates": TOWER_N, "color": "slate",
           "side": "up", "until": "works"},
          sfx("two wooden", "tower_creak", 0.6)],
    guns=[{"kind": "arrows", "from": EAST_WALL, "to": TIP, "spread": 22, "every": 1.4, "shell_sec": 1.1,
           "arc": 0.35, "faction": TYRE, "cue": "shot", "dur": 6.5}],
    icons=[galley([[35.1990, 33.2772], [35.2032, 33.2724], [35.2000, 33.2780]], TYRE, scale=0.85,
                  appear_cue="Tyrian ships", path_cue="slide", path_end_cue="works"),
           galley([[35.1992, 33.2655], [35.2034, 33.2702], [35.2002, 33.2650]], TYRE, scale=0.85,
                  appear_cue="Tyrian ships", path_cue="slide", path_end_cue="works")])

# ------------------------------------------------------------------ segment 5: The ring closes (Gate 3c)
CYPRIOTS = [[35.1958, 33.2812], [35.1984, 33.2822], [35.2010, 33.2815]]


def squadron(path, n, cue, end, dx=0.035, dy=0.03, scale=0.62, appear=None):
    """n galleys sailing one route in a loose line (regional view: offsets of a few hundredths of a degree)."""
    return [galley([[x + k * dx, y + k * dy] for x, y in path], ALLY, scale=scale, path_cue=cue, path_end_cue=end,
                   appear_cue=appear or cue) for k in range(n)]


SALLY = [galley([[N_HARB[0] + 0.0006 * (k % 4) - 0.001, N_HARB[1] - 0.0004 * (k // 4)],
                 [CYPRIOTS[k % 3][0] + 0.0007 * (k % 4 - 1.5), CYPRIOTS[k % 3][1] - 0.0010 - 0.0003 * (k // 4)],
                 [N_HARB[0] + 0.0008 * (k % 4 - 1.5), N_HARB[1] + 0.0012]],
                TYRE, scale=0.5, appear_cue="thirteen", path_cue="slip", path_end_cue="near the harbour")
         for k in range(13)]
segment5 = scene(
    5, camera_bbox=CLOSE, clock_main="332 BC", hero=False, mood="battle",
    highlight=[{"area": AREAS["cyprus"], "name": "Cyprus", "start": WT(5, "Cyprus") + 0.4}],
    camera_cues=[{"at": "rulers", "bbox": LEVANT, "sec": 3.4},
                 {"at": "outnumbered", "bbox": CLOSE, "sec": 3.2},
                 {"at": "tricks", "bbox": EASTV, "sec": 2.2},
                 {"at": "midday", "bbox": NORTHV, "sec": 2.4}],
    cues=[{"type": "tag", "at": "Aradus", "name": "ARADUS", "coordinates": ARADUS, "color": "white", "side": "right",
           "until": "outnumbered"},
          {"type": "tag", "at": "Byblos", "name": "BYBLOS", "coordinates": BYBLOS, "color": "white", "side": "right",
           "until": "outnumbered"},
          {"type": "tag", "at": "Sidon", "name": "SIDON", "coordinates": SIDON, "color": "white", "side": "right",
           "until": "outnumbered"},
          {"type": "tag", "at": "hundred", "name": "ABOUT 120 FROM CYPRUS", "coordinates": [33.35, 35.05],
           "color": "white", "side": "down", "until": "outnumbered"},
          {"type": "number", "at": "more than", "count_to": 200, "count_sec": 1.4, "fmt": "more than {:,.0f}",
           "sub": "ships with Alexander", "pos": [0.30, 0.26], "until": "outnumbered"},
          # 5c: back at Tyre the harbour mouths close; Carthage's help stops short
          {"type": "tag", "at": "harbour mouths", "name": "NORTH HARBOUR", "coordinates": N_HARB, "color": "red",
           "side": "up", "until": "tricks"},
          {"type": "tag", "at": "harbour mouths", "name": "SOUTH HARBOUR", "coordinates": S_HARB, "color": "red",
           "side": "down", "until": "tricks"},
          sfx("block", "chain_rattle", 0.5),
          {"type": "measure", "at": "Carthage", "from": [35.1790, 33.2742], "to": [35.1880, 33.2734],
           "label": "HELP FROM CARTHAGE", "cut": True, "draw_sec": 1.2, "until": "tricks"},
          # 5d: stones under the wall; the anchor rope cut; chains; the stones lifted out
          *[{"type": "fill", "at": "Great stones", "until": "lifted", "area": _square(c, 0.00022), "color": "slate",
             "alpha_fill": 0.95, "edge": False} for c in STONES],
          {"type": "tag", "at": "Great stones", "name": "STONES", "coordinates": STONES[1], "color": "slate",
           "side": "left", "until": "Divers"},
          {"type": "measure", "at": "anchor", "from": ANCHOR_SHIP, "to": ANCHOR, "color": "white", "draw_sec": 0.6,
           "until": "ropes#2"},
          {"type": "measure", "at": "ropes#2", "from": ANCHOR_SHIP, "to": ANCHOR, "color": "white", "cut": True,
           "draw_sec": 0.3, "until": "chains"},
          {"type": "measure", "at": "chains", "from": ANCHOR_SHIP, "to": ANCHOR, "color": "gold", "style": "morse",
           "draw_sec": 0.6, "until": "midday"},
          {"type": "tag", "at": "chains", "name": "ROPE → CHAIN", "coordinates": [35.2027, 33.2752],
           "color": "gold", "side": "up", "until": "looped"},
          sfx("chains", "chain_rattle", 0.7),
          {"type": "tag", "at": "looped", "name": "STONES LIFTED OUT", "coordinates": STONES[1], "color": "white",
           "side": "left", "until": "midday"},
          sfx("looped", "tower_creak", 0.6),
          sfx("lifted", "splash_heavy", 0.5),
          # 5e: the midday sally; three Cypriot ships sink, one of them a king's; Alexander comes back
          {"type": "number", "at": "midday", "text": "MIDDAY", "sub": "Alexander at rest", "pos": [0.5, 0.80],
           "until": "thirteen"},
          {"type": "tag", "at": "thirteen", "name": "13 SHIPS", "coordinates": [N_HARB[0] - 0.0012, N_HARB[1]],
           "color": "red", "side": "left", "until": "sink"},
          sfx("strike", "melee_ancient", 0.6),
          {"type": "tag", "at": "kings", "name": "A KING'S SHIP", "coordinates": CYPRIOTS[1], "color": "white",
           "side": "up", "until": "near the harbour"}],
    icons=[*squadron([[35.80, 34.86], [35.62, 34.30], [35.32, 33.70], [35.17, 33.33]], 2, "Aradus", "outnumbered",
                     dx=-0.06, dy=0.06),
           *squadron([[35.58, 34.12], [35.40, 33.80], [35.16, 33.36]], 2, "Byblos", "outnumbered", dx=-0.06, dy=0.06),
           *squadron([[35.32, 33.56], [35.20, 33.40], [35.14, 33.31]], 2, "Sidon", "outnumbered", dx=-0.06, dy=0.06),
           *squadron([[34.10, 35.10], [34.65, 34.40], [35.05, 33.42]], 3, "Cyprus", "outnumbered", dx=-0.09, dy=-0.05),
           # the harbour mouths closed by lines of Tyrian triremes
           *[galley([[N_HARB[0] - 0.0010 + 0.0010 * k, N_HARB[1] - 0.0012], [N_HARB[0] - 0.0012 + 0.0012 * k, N_HARB[1] + 0.0004]],
                    TYRE, scale=0.55, appear_cue="block", path_cue="block", path_end_cue="mouths") for k in range(3)],
           *[galley([[S_HARB[0] - 0.0010 + 0.0010 * k, S_HARB[1] + 0.0012], [S_HARB[0] - 0.0012 + 0.0012 * k, S_HARB[1] - 0.0004]],
                    TYRE, scale=0.55, appear_cue="block", path_cue="block", path_end_cue="mouths") for k in range(3)],
           # the ship whose anchor rope is cut
           dict(galley([ANCHOR_SHIP, [ANCHOR_SHIP[0] - 0.0001, ANCHOR_SHIP[1]]], ALLY, scale=0.7,
                       appear_cue="Great stones"), heading=180),
           # the Cypriot ships at anchor off the north harbour; three sink
           *[dict(galley([c, c], ALLY, scale=0.6, appear_cue="midday"), heading=0, fate="sink", fate_cue=w)
             for c, w in zip(CYPRIOTS, ("sink", "Cypriot", "kings"))],
           *[dict(galley([[c[0] + 0.0028, c[1] + 0.0004], [c[0] + 0.0028, c[1] + 0.0004]], ALLY, scale=0.6,
                         appear_cue="midday"), heading=0) for c in CYPRIOTS[:2]],
           *SALLY,
           # Alexander's ships cut across the harbour mouth
           *[galley([[35.2060 + 0.0008 * k, 33.2770 + 0.0006 * k], [35.1990 - 0.0006 * k, 33.2792 + 0.0005 * k]],
                    ALLY, scale=0.6, appear_cue="rushes", path_cue="rushes", path_end_cue="near the harbour")
             for k in range(4)]])

# ------------------------------------------------------------------ segment 6: The wall breaks (Gate 3c)
RAMS_1 = [[[35.1950, 33.2610], [35.1960, 33.2650], [35.1952, 33.2625]], [[35.1985, 33.2608], [35.1975, 33.2648], [35.1982, 33.2622]]]
RAMS_2 = [[[35.1948, 33.2615], [35.1962, 33.2655]], [[35.1984, 33.2612], [35.1972, 33.2652]]]
segment6 = scene(
    6, camera_bbox=CLOSE, clock_main="332 BC", hero=False, mood="battle", climax=True,
    camera_cues=[{"at": "not at", "bbox": SOUTHV, "sec": 2.6},
                 {"at": "same moment", "bbox": CLOSE, "sec": 2.4}],
    vectors=[{"coordinates": [[35.1966, 33.2612], [35.1966, 33.2652]], "faction": ALLY, "repulsed": True,
              "cue": "first try", "grow": 1.0},
             {"coordinates": [[35.1962, 33.2632], [35.1964, 33.2668], [35.1950, 33.2700]], "faction": ALLY,
              "cue": "follows", "grow": 1.6}],
    cues=[{"type": "tag", "at": "south", "name": "SOUTH WALL", "coordinates": [35.1948, 33.2668], "color": "red",
           "side": "left", "until": "third day"},
          sfx("hammer", "battering_ram", 0.8),
          sfx("back", "battle_shouts_distant", 0.5),
          {"type": "number", "at": "third day", "text": "THE THIRD DAY", "sub": "a calm sea", "pos": [0.22, 0.30],
           "until": "stretch"},
          sfx("calm", "catapult_release", 0.6),
          sfx("stretch", "battering_ram", 0.8),
          chart_cue("comes down", 1.4, breach=1),
          sfx("comes down", "wall_collapse", 1.0),
          {"type": "tag", "at": "comes down", "name": "BREACH", "coordinates": BREACH, "color": "red", "side": "right",
           "until": "Admetus"},
          {"type": "measure", "at": "bridges", "from": RAMS_2[0][-1], "to": [35.1962, 33.2665], "color": "gold",
           "draw_sec": 0.8, "until": "same moment"},
          {"type": "measure", "at": "bridges", "from": RAMS_2[1][-1], "to": [35.1968, 33.2665], "color": "gold",
           "draw_sec": 0.8, "until": "same moment"},
          {"type": "tag", "at": "Admetus", "name": "ADMETUS", "coordinates": [35.1965, 33.2668], "color": "white",
           "side": "right", "until": "kills"},
          sfx("follows", "melee_ancient", 0.8),
          sfx("follows", "battle_shouts_distant", 0.6),
          # 6d: both harbours forced at once (Phoenicians the south, Cypriots the north; Arrian 2.24.1)
          {"type": "tag", "at": "both harbours", "name": "CYPRIOTS", "coordinates": N_HARB, "color": "white",
           "side": "up", "until": "terrible"},
          {"type": "tag", "at": "both harbours", "name": "PHOENICIANS", "coordinates": S_HARB, "color": "white",
           "side": "down", "until": "terrible"},
          # 6e: no battle animation; the numbers land quietly, as ranges
          {"type": "dim", "at": "terrible", "level": 0.72, "under_text": True},
          sfx("terrible", "wind_open", 0.5),
          {"type": "number", "at": "six", "text": "6,000 to 8,000", "sub": "killed", "pos": [0.68, 0.72]},
          {"type": "number", "at": "two thousand", "text": "about 2,000", "sub": "executed on the shore (some sources)",
           "pos": [0.68, 0.51]},
          {"type": "number", "at": "thirteen", "text": "13,000 to 30,000", "sub": "sold into slavery",
           "pos": [0.68, 0.30]},
          {"type": "tag", "at": "temple", "name": "TEMPLE OF HERACLES", "coordinates": ISLAND, "color": "gold",
           "side": "left"}],
    icons=[*[galley(p, ALLY, scale=0.85, path_cue="engines", path_end_cue="back") for p in RAMS_1],
           *[galley(p, ALLY, scale=0.85, appear_cue="calm", path_cue="calm", path_end_cue="comes down") for p in RAMS_2],
           *[galley([[35.2000 + 0.0010 * k, 33.2850], [N_HARB[0] + 0.0006 * k, N_HARB[1] + 0.0002]], ALLY,
                    scale=0.6, appear_cue="fleets", path_cue="fleets", path_end_cue="terrible") for k in range(2)],
           *[galley([[35.1935 + 0.0010 * k, 33.2590], [S_HARB[0] + 0.0006 * k, S_HARB[1] - 0.0002]], ALLY,
                    scale=0.6, appear_cue="fleets", path_cue="fleets", path_end_cue="terrible") for k in range(2)]])

# ------------------------------------------------------------------ segment 7: The road that stayed (Gate 3c)
segment7 = scene(
    7, camera_bbox=CLOSE, clock_main="332 BC", hero=False, mood="calm",
    camera_cues=[{"at": "beginning", "bbox": WIDE, "sec": 2.6},
                 {"at": "Some battlefields", "bbox": THERMO, "sec": 3.8}],
    hero_steps=[{"at": "Land becomes", "main": "TODAY", "sub": "Tyre, Lebanon", "until": "look again"},
                {"at": "three thirty", "main": "332 BC", "sub": "the island", "until": "Tyre today"},
                {"at": "Tyre today", "main": "TODAY", "sub": "Tyre, Lebanon", "until": "People"},
                {"at": "Thermopylae", "main": "480 BC", "sub": "Thermopylae, Greece", "until": "sea is now"},
                {"at": "kilometres", "main": "TODAY", "sub": "Thermopylae, Greece", "until": "story"}],
    vectors=[{"coordinates": [[35.2135, 33.2805], [35.2152, 33.2720], [35.2162, 33.2640]], "faction": ALLY,
              "label": "on toward Egypt", "cue": "marches", "grow": 1.8, "until": "beginning"}],   # head inside the view
    cues=[{"type": "ring", "at": "does not", "coordinates": [35.2060, 33.2713], "r": 60, "color": "gold",
           "until": "beginning"},
          # 7b: back to before the road: the island as a shield, calm water behind it, the bank of sand
          chart_cue("beginning", 2.2, road=0, towers=0, burnt=0, breach=0, walls=0, road_w=1, bank=0),
          {"type": "note", "at": "shield", "text": "waves", "coordinates": [35.1915, 33.2716], "offset": [-240, 110],
           "until": "calm"},
          sfx("force", "sea_surf_shore", 0.6),
          chart_cue("calm", 2.4, bank=0.45),
          chart_cue("bank of sand", 2.4, bank=1),
          {"type": "note", "at": "metre", "text": "sand bank, 1–2 m down", "coordinates": [35.2050, 33.2735],
           "offset": [-40, 150], "size": 38, "until": "engineers"},
          # 7c: the road along the bank
          chart_cue("follow", 3.0, road=1),
          {"type": "tag", "at": "follow", "name": "THE HIDDEN HELP", "coordinates": [35.2060, 33.2722],
           "color": "gold", "side": "up", "until": "Then the road"},
          # 7d: drift stopped by the road; both sides thicken; one core, six times faster
          chart_cue("drift", 2.0, drift=1),
          chart_cue("piles", 4.0, road_w=1.7),
          {"type": "number", "at": "six times", "text": "6 → 36 mm a year", "sub": "one core (T14)",
           "pos": [0.30, 0.24], "until": "Year after"},
          # 7e: the thin road grows fat; water, beach, land, streets
          chart_cue("grows", 2.4, road_w=2.4),
          chart_cue("Water becomes", 2.0, shore=1),
          chart_cue("Beach becomes", 2.6, shore=2, drift=0),
          chart_cue("Land becomes", 3.0, streets=1),
          sfx("Land becomes", "harbour_morning", 0.35),
          {"type": "tag", "at": "Land becomes", "name": "THE CITY BECAME A PENINSULA (DIODORUS)",
           "coordinates": [35.2060, 33.2735], "color": "slate", "side": "up", "until": "look again"},
          # 7f: today's photo; the 332 BC island outline in red over it; war in 2026 (no explosions)
          chart_cue("look again", 2.4, photo=1, road=0, island=0),
          chart_cue("three thirty", 1.6, island=1),
          {"type": "tag", "at": "Tyre today", "name": "TYRE TODAY", "coordinates": [35.2055, 33.2718],
           "color": "slate", "side": "up", "until": "war"},
          {"type": "tag", "at": "war", "name": "2026: STRIKES · WORLD HERITAGE IN DANGER",
           "coordinates": [35.2045, 33.2702], "color": "slate", "side": "down", "until": "Homes"},
          # 7g: three layers: the streets, Alexander's road, the sand
          chart_cue("Homes", 1.5, streets=1.4),
          chart_cue("Alexanders road", 1.8, road=1),
          chart_cue("sand that", 2.0, photo=0.55, bank=1),
          # 7h: Thermopylae: the sea of 480 BC (an approximate band) slides back to today's shore
          {"type": "tag", "at": "three hundred", "name": "THERMOPYLAE", "coordinates": THERMOPYLAE,
           "color": "slate", "side": "down"},
          {"type": "fill", "at": "Spartans", "until": "sea is now", "area": AREAS["thermo_sea"], "color": "blue",
           "alpha_fill": 0.7, "edge": False},
          {"type": "note", "at": "their stand", "text": "the sea in 480 BC (approx.)", "coordinates": [22.60, 38.818],
           "offset": [160, -170], "size": 34, "until": "sea is now"},
          # the band fades; a line runs from the pass to today's shore, about 3 km north (no number on screen)
          {"type": "measure", "at": "kilometres", "from": THERMOPYLAE, "to": THERMO_SHORE_NOW, "color": "white",
           "draw_sec": 1.2},
          {"type": "tag", "at": "kilometres", "name": "TODAY'S SHORE", "coordinates": THERMO_SHORE_NOW,
           "color": "white", "side": "up"}])

# ------------------------------------------------------------------ the film
beats = [segment1, segment2, segment3, segment4, segment5, segment6, segment7]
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
                                                                    f"{b['beat_id']:02d}.wav")) + 0.5
                                  + float(b.get("hold_after", 0.0))), 2)

story = {"meta": meta, "settlements": [], "roads": [], "corps": [], "beats": beats}
json.dump(story, open(os.path.join(PROJ, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats) / 60:.1f} min; all seven segments "
      f"designed: " + ", ".join(f"{b['beat_id']}: {b['duration_sec']:.1f} s" for b in beats))
