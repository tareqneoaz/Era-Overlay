"""Battle of Thermopylae on the Map: Where Did the Sea Go? Writes story.json.

Built segment by segment through the workflow's gates (brand/PRODUCTION_WORKFLOW.md):
  * approved: title (#63), thumbnails (#65, words #69), spine with Hook A (#66), script revision 2 and the
    Era Overlay Narrator voice (#75), the locked narration (#77), the music sample (#78)
  * segment 4, "Why the sea mattered in the battle": the Gate 3b pilot (designed here from research/script.md)
  * segments 1-3 and 5-7: placeholders (camera and map state only) until Gate 3c

One scene per segment: scene 0 is the opening (audio/import/hook.wav), scenes 1-6 are 01.wav-06.wav (read only);
every element arrives on its spoken word (word times: research/words.py, audio/words/).
The map: today's Copernicus Sentinel-2 photo is the ground everywhere (the mountain stays real); the 480 BC sea
(after Kraft et al. 1987, traced from Rapp Fig. 6: research/trace_shorelines.py, research/chart_prep.py) is painted
over it as a teal wash with a soft edge band (+/- 200-300 m in the gulf, narrower at the pass where the cores run
across the old shore). Battle positions, figure counts, the wall line, the Persian camp and the mountain path are
illustrative and said so in meta.loss_note.

    python projects/thermopylae_480bc/research/build_story.py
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

SLUG = "thermopylae_480bc"

# ------------------------------------------------------------------ places (FACTS.md coordinate table)
KOLONOS = [22.53829, 38.79651]        # Pleiades 541140 (DARE), "battle site, Kolonos Hill area", about 10 m
WALL = [[22.5352, 38.7930], [22.5356, 38.7962]]   # the Phocian wall's line west of the hill: approximate
WALL_MID = [22.5354, 38.7946]
TRACHIS = [22.44758, 38.79204]        # Pleiades 541157, rough (10 km)
ALPENOI = [22.58608, 38.80185]        # Pleiades 540624, rough (10 km)
SEA_PASS = [22.5300, 38.8040]         # open water of 480 BC off the pass (inside the traced line)
MOUNTAIN = [22.5300, 38.7850]         # the slope of Kallidromo above the pass
STRIP_W = [22.5030, 38.8010]          # the strip's western reach (the Persians' way in)
CAMP = [[22.438, 38.784], [22.478, 38.786], [22.488, 38.800], [22.470, 38.812], [22.440, 38.806]]   # probable camp (T54)
MOUNTAIN_PATH = [[22.462, 38.796], [22.474, 38.776], [22.500, 38.764], [22.535, 38.762], [22.565, 38.770],
                 [22.580, 38.790]]    # nominal: the route is not known (T26, T58); drawn dashed
INVASION = [[22.95, 41.05], [22.70, 40.30], [22.55, 39.60], [22.45, 38.95]]   # illustrative, from the north
NEAREST_SEA = [22.5555, 38.8330]     # today's nearest water of the gulf from Kolonos: about 4.3 km (T28, Sentinel-2)
CORES_N = [[22.5385, 38.7995], [22.5388, 38.8045], [22.5392, 38.8095], [22.5396, 38.8145]]   # illustrative: cores
#           were drilled from Kolonos northward across the plain (D13); not the published hole positions

# views (lon0, lat0, lon1, lat1); 1920x1080 frame
GREECE = [19.2, 36.0, 27.6, 41.6]
GULF = [22.36, 38.74, 22.72, 38.94]
PASS_MED = [22.47, 38.770, 22.61, 38.849]
PASS_W = [22.430, 38.770, 22.560, 38.843]     # the plain to the west and the pass
WALLV = [22.497, 38.781, 22.572, 38.823]      # the wall and the strip (wide enough for the 10 m photo)
MTNV = [22.430, 38.738, 22.610, 38.839]       # over the mountain: the path, the pass, Alpenoi
KOLV = [22.517, 38.785, 22.561, 38.8097]     # Kolonos Hill, as close as the 10 m photo allows
SEAV = [22.486, 38.783, 22.606, 38.851]      # Kolonos and today's nearest sea in one view
PLAIN = [22.420, 38.752, 22.660, 38.880]     # the whole plain in front of the pass (the first reveal)
TP2 = [22.5386, 38.7966]                     # core TP-2 at the old shore north of Kolonos: illustrative (D08, D13)
SHORE_TAG = [22.5000, 38.8046]               # a point on the traced 480 BC shore, west of the pass

CORE_LAYERS = [{"name": "Fields (today)", "color": "#7A8F3A", "h": 0.5},
               {"name": "Spring rock (travertine)", "color": "#D8CFB8", "h": 1.2},
               {"name": "River silt and sand", "color": "#A8865A", "h": 1.4},
               {"name": "Marsh mud", "color": "#55693F", "h": 0.8},
               {"name": "Sea mud", "color": "#3B5566", "h": 1.1}]     # T12, D08: illustrative, not to scale

GREEK, PERSIAN = "primary", "secondary"

meta = {
    "title": "Battle of Thermopylae on the Map: Where Did the Sea Go?",     # the owner's title (#63), exactly
    "map_style": "chart", "base_mosaic": False, "hud": "clean", "captions": True, "timeline_bar": False,
    "unit_legend": False, "master_bbox": GREECE, "minimap_bbox": GREECE,
    "map_credit": ("contains modified Copernicus Sentinel data 2025 · Copernicus DEM · 480 BC coast after Kraft et "
                   "al. 1987 (approx.) · Natural Earth"),
    "open_in_motion": {"zoom": 1.06},
    "voice": "import", "sound_style": "punchy", "fx_gain": 0.55,
    "palette": {"faction_primary_navy": "#4D8DFF", "faction_secondary_crimson": "#F0473E"},
    "music": {"source": "file", "path": f"projects/{SLUG}/audio/music/score.mp3",
              "owner_words": "Approve music sample (Gate 3a, 18 Dec 2026, DIRECTIONS #78)",
              "cue_sheet": f"projects/{SLUG}/research/music.json"},
    "chart": {"states": "shore_states.npz", "stages": ["bc480", "today"], "today": "chart_today.npz",
              "lines": "shore_lines.json", "photo_base": True, "band_m": 400,
              "band_near": {"at": KOLONOS, "radius_m": 2500, "band_m": 90},
              "wide_deg": 0.9, "fade_deg": 0.6, "pad_cells": 300},
    "loss_note": (
        "The coast of 480 BC is an approximate reconstruction after Kraft et al. (1987), traced by us from the map in "
        "G. Rapp, 'The Topography of the Pass at Thermopylae circa 480 BC' (2013), Fig. 6: about +/- 200-300 m out in "
        "the gulf, closer at the pass, where cores were drilled across the old shore; it is drawn as a soft band, not "
        "a line. Today's ground is Copernicus Sentinel-2 imagery (contains modified Copernicus Sentinel data 2025) "
        "with the Copernicus DEM GLO-30 (c) DLR/Airbus. The battle is drawn illustratively: the figures show the "
        "sides and what the narration says, not numbers or exact positions (one Greek figure stands for about 500 "
        "men); the wall's line, the Persian camp (a probable area, after Rapp and Green), the invasion arrow and "
        "the start of each attack are approximate; the mountain path is dashed because its route is not known. "
        "Kolonos Hill is placed from Pleiades (DARE); the distance to today's sea (about 4.3 km) is our own "
        "measurement on Sentinel-2. The core marks show that cores were drilled across the plain, not where."
        " Wide views use Natural Earth (public domain) with modern "
        "borders. The arrowhead marks show that Persian arrowheads were found on the hill in 1939, not where."),
}


def chart_cue(at, dur, **to):
    return {"type": "chart", "at": at, "dur": dur, "to": to}


def sfx(at, eid, gain=0.7):
    return {"type": "sfx", "at": at, "sfx": eid, "sfx_gain": gain}


def squad(sid, faction, glyph, n, cols, at, **kw):
    return dict({"id": sid, "faction": faction, "glyph": glyph, "n": n, "cols": cols, "coordinates": at}, **kw)


def script_lines():
    out = []
    for k in range(7):
        with open(os.path.join(PROJ, "audio", "words", f"beat_{k:03d}.json"), encoding="utf-8") as f:
            out.append(json.load(f)["script"])
    return out


LINES = script_lines()


def scene(k, **kw):
    b = {"beat_id": k, "datetime": "1900-01-01", "narration_text": LINES[k], "hide_losses": True}
    b.update(kw)
    return b


def placeholder(k, name, **kw):
    b = scene(k, **kw)
    b["_placeholder"] = f"segment {k + 1} ({name}): designed at Gate 3c from research/script.md"
    return b


# ------------------------------------------------------------------ segments 1-3 (placeholders; Gate 3c)
# ------------------------------------------------------------------ segment 1: The sea was here (Gate 3c)
# Script rows 0:00-0:36. Opens in motion on today's photo closing in on Kolonos; nothing drawn: the fields as they
# are. The line to today's nearest sea (4.3 km, T28), the question in the dark, the sea-level gauge (T47, "slightly
# higher", no number), the cores across the plain (T41, D13; illustrative positions), then the title (#63, exactly).
segment1 = scene(
    0, camera_bbox=WALLV, chart={"shore": 1, "wash": 0}, clock_main="TODAY", mood="calm", hold_after=2.8,
    camera_cues=[{"at": "Thermopylae.", "bbox": KOLV, "sec": 7.0},
                 {"at": "nearest", "bbox": SEAV, "sec": 2.6}],
    hero_steps=[{"at": 0.0, "main": "480 BC", "sub": "Thermopylae", "until": "But"},
                {"at": "today.", "main": "TODAY", "sub": "Thermopylae, Greece", "until": "So where"}],
    cues=[{"type": "fade_up", "sec": 1.4},
          sfx(0.0, "sea_surf_shore", 0.25),                  # faint: a sea that isn't there
          {"type": "note", "at": "Herodotus", "text": "Herodotus, Histories 7.223", "pos": [0.5, 0.22], "size": 40,
           "arrow": False, "until": "But"},
          sfx("today.", "wind_open", 0.6),
          # the line from the hill to today's nearest water; the view widens to follow it
          {"type": "measure", "at": "more than", "from": KOLONOS, "to": NEAREST_SEA, "color": "red", "draw_sec": 1.4,
           "label": "4.3 km", "until": "It didn't"},
          {"type": "tag", "at": "more than", "name": "KOLONOS HILL", "coordinates": KOLONOS, "color": "slate",
           "side": "down", "until": "It didn't"},
          sfx("away.", "gulls_coast", 0.5),
          # the question, asked on screen as the line lands; the dark for the spoken question
          {"type": "title", "at": "away.", "text": "Where did the sea go?", "size": 78, "pos": [0.28, 0.66],
           "until": "It didn't"},
          {"type": "dim", "at": "So where", "level": 0.45, "under_text": True, "until": "It didn't"},
          # back then the sea stood a little higher (T47: no number)
          {"type": "gauge", "at": "higher", "pos": [0.74, 0.36], "level": [0.55, 0.72], "dur": 1.6,
           "color": "blue", "label": "SEA LEVEL, 480 BC: SLIGHTLY HIGHER", "until": "geologists"},
          # cores drilled across the plain, one after another (illustrative positions, D13)
          *[{"type": "ring", "at": 34.15 + 0.3 * k, "coordinates": p, "r": 16, "color": "gold", "until": "to it"}
            for k, p in enumerate(CORES_N)],
          *[sfx(34.15 + 0.3 * k, "stone_work", 0.35) for k in range(len(CORES_N))],
          {"type": "tag", "at": "geologists", "name": "CORES (KRAFT ET AL. 1987)", "coordinates": CORES_N[-1],
           "color": "gold", "side": "right", "until": "to it"},
          # the title over the dimmed map
          {"type": "dim", "at": "to it", "level": 0.5},
          {"type": "title", "at": "to it", "text": "Battle of Thermopylae on the Map", "sub": "Where Did the Sea Go?",
           "size": 96, "pos": [0.5, 0.52], "sfx": "whoosh_2", "sfx_gain": 0.8}])
# ------------------------------------------------------------------ segment 2: Was Herodotus wrong? (Gate 3c)
# Script rows 0:41-1:36. Herodotus's road (7.176, T01; D09): the mountain named, a pale hint of water that fades;
# the core sinks through the ground (T41, T12, D08; an illustrative column, not to scale); the first reveal: the
# 480 BC sea fills in over today's plain (Kraft et al. 1987, approx.); the strip between the mountain and the sea;
# core TP-2's marsh (D08).
segment2 = scene(
    1, camera_bbox=KOLV, chart={"shore": 0, "wash": 0}, clock_main="TODAY", mood="calm", hold_after=1.0,
    camera_cues=[{"at": "found", "bbox": PLAIN, "sec": 3.2},
                 {"at": "Between", "bbox": WALLV, "sec": 2.8}],
    hero_steps=[{"at": "Around the time", "main": "480 BC", "sub": "the shore, from the cores", "until": "One core"}],
    cues=[{"type": "tag", "at": "mountain", "name": "MOUNTAIN", "coordinates": [22.545, 38.7895], "color": "slate",
           "side": "down", "until": "To find"},
          {"type": "note", "at": "describes", "text": "\u201c\u2026marshes and sea\u201d \u2014 Herodotus 7.176",
           "pos": [0.5, 0.80], "size": 40, "arrow": False, "until": "To find"},
          # a hint, not yet the reconstruction: a pale wash breathes over the fields and fades
          chart_cue("marshes", 1.2, wash=0.5),
          sfx("marshes", "sea_surf_shore", 0.3),
          chart_cue("To find", 1.6, wash=0),
          # the core: a drill rod goes down through the ground, layer on layer, to the old sea floor
          {"type": "dim", "at": "They drilled", "level": 0.45, "under_text": True, "until": "The geologists"},
          {"type": "diagram", "kind": "core", "at": "They drilled", "until": "The geologists", "side": "right",
           "title": "ONE OF 7 CORES (KRAFT ET AL. 1987)", "layers": CORE_LAYERS, "sink_sec": 1.6,
           "note": "illustrative column, not to scale"},
          sfx("They drilled", "battle_rumble", 0.35),
          # the first reveal: the 480 BC sea fills in up to a soft band along the mountain foot
          chart_cue("found", 3.0, wash=1),
          sfx("found", "sea_surf_shore", 0.6),
          {"type": "tag", "at": "old shoreline", "name": "SHORE, ABOUT 480 BC (APPROX.)", "coordinates": SHORE_TAG,
           "color": "blue", "side": "up", "until": "Between"},
          # the strip between the mountain and the sea
          {"type": "tag", "at": "Between", "name": "MOUNTAIN", "coordinates": [22.531, 38.7895], "color": "slate",
           "side": "down", "until": "One core"},
          {"type": "tag", "at": "sea was", "name": "SEA, 480 BC", "coordinates": [22.531, 38.8030], "color": "blue",
           "side": "up", "until": "One core"},
          {"type": "tag", "at": "narrow strip", "name": "THE STRIP", "coordinates": [22.5240, 38.7955],
           "color": "gold", "side": "left", "until": "One core"},
          # core TP-2: a marsh at the water's edge around that era (D08: about 2,300 years ago, radiocarbon)
          {"type": "ring", "at": "One core", "coordinates": TP2, "r": 18, "color": "gold"},
          {"type": "diagram", "kind": "core", "at": "One core", "side": "right", "title": "CORE TP-2",
           "layers": CORE_LAYERS, "highlight": 3, "mark": "ABOUT 2,300 YEARS AGO",
           "note": "illustrative column, not to scale"},
          sfx("marsh.", "wind_open", 0.4)])
# ------------------------------------------------------------------ segment 3: How narrow, and how sure? (Gate 3c)
# Script rows 1:37-2:21. A cut across the pass (not to scale): about 10-20 m of strip (T04), no sea cliff, a gentle
# slope to a marshy shore where boats could come in (T50); how sure: +/- 200-300 m out in the gulf (T41), cores
# straight across the old shore at the pass (D13); Herodotus wasn't wrong (T46, T01).
GULF_BAND = [22.470, 38.8174]          # a point on the traced 480 BC line out in the gulf
CORES_X = [[22.5383, 38.7950]] + CORES_N   # from the mountain foot out across the old shore (D13; illustrative)
segment3 = scene(
    2, camera_bbox=WALLV, chart={"shore": 0, "wash": 1}, clock_main="480 BC", mood="calm", hero_until="How",
    camera_cues=[{"at": "The line", "bbox": PLAIN, "sec": 3.0},
                 {"at": "But at", "bbox": WALLV, "sec": 2.8},
                 {"at": "So Herodotus", "bbox": PASS_MED, "sec": 3.2}],
    cues=[{"type": "dim", "at": "was that", "level": 0.45, "under_text": True, "until": "A word"},
          {"type": "diagram", "kind": "pass_section", "at": "was that", "until": "A word",
           "steps": {"bracket": "about ten", "shore": "gentle"}, "width_label": "ABOUT 10-20 m",
           "labels": {"mountain": "MOUNTAIN", "strip": "THE STRIP", "marsh": "MARSHY SHORE", "sea": "SHALLOW SEA"},
           "note": "diagram, not to scale"},
          sfx("boats", "oars_rowing", 0.3),
          # how sure: a soft band, wide out in the gulf
          {"type": "note", "at": "Out in", "text": "\u00b1 200-300 m out in the gulf", "coordinates": GULF_BAND,
           "offset": [120, 150], "size": 38, "until": "But at"},
          {"type": "ring", "at": "Out in", "coordinates": GULF_BAND, "r": 46, "color": "blue", "until": "But at"},
          # at the pass: cores drilled straight across the old shore, from the mountain foot toward the sea
          *[{"type": "ring", "at": 24.7 + 0.35 * k, "coordinates": p, "r": 16, "color": "gold",
             "until": "So Herodotus"} for k, p in enumerate(CORES_X)],
          *[sfx(24.7 + 0.35 * k, "stone_work", 0.3) for k in range(len(CORES_X))],
          {"type": "tag", "at": "drilled", "name": "CORES ACROSS THE PASS", "coordinates": CORES_N[-1],
           "color": "gold", "side": "right", "until": "So Herodotus"},
          sfx("stone's throw", "sea_surf_shore", 0.45),
          {"type": "tag", "at": "stone's throw", "name": "THE STRIP", "coordinates": [22.5240, 38.7955],
           "color": "gold", "side": "left"},
          {"type": "tag", "at": "battle was", "name": "THERMOPYLAE", "coordinates": KOLONOS, "color": "red",
           "side": "down"}])

# ------------------------------------------------------------------ segment 4: the pilot (Gate 3b)
# Script rows 2:13-4:00 (research/script.md). Herodotus 7.176, 7.201-233; FACTS T05, T18, T20-T32, T54, T58.
segment4 = scene(
    3, camera_bbox=GREECE, chart={"shore": 0, "wash": 1}, clock_main="480 BC", mood="battle", climax=True,
    hero_steps=[{"at": 0.0, "main": "480 BC", "sub": "late summer", "until": "Here"},
                {"at": "For two days", "main": "DAYS 1–2", "sub": "Thermopylae", "until": "The sea closed"},
                {"at": "On the last day", "main": "DAY 3", "sub": "Thermopylae", "until": "And there"},
                {"at": "That hill", "main": "TODAY", "sub": "Thermopylae, Greece"}],
    highlight=[{"country": "Greece", "start": 0.6}],
    camera_cues=[{"at": "Here", "bbox": PASS_MED, "sec": 3.2},
                 {"at": "A few", "bbox": WALLV, "sec": 2.6},
                 {"at": "The Persians had", "bbox": PASS_W, "sec": 2.8},
                 {"at": "For two days", "bbox": WALLV, "sec": 2.4},
                 {"at": "The mountain should", "bbox": MTNV, "sec": 2.8},
                 {"at": "Most of the Greeks", "bbox": WALLV, "sec": 2.4},
                 {"at": "Leonidas", "bbox": KOLV, "sec": 2.6}],
    vectors=[
        # the invasion from the north (illustrative line), then the waves of attack along the strip
        {"coordinates": INVASION, "faction": PERSIAN, "cue": "led a huge", "grow": 2.6, "until": "Here", "scale": 2.4},
        {"coordinates": [[22.512, 38.8012], [22.5335, 38.7952]], "faction": PERSIAN, "cue": "wave after",
         "grow": 1.2, "repulsed": True, "until": "For two days#2", "curve": 0.04},
        {"coordinates": [[22.514, 38.8018], [22.5335, 38.7958]], "faction": PERSIAN, "cue": "the Greeks held",
         "grow": 1.2, "repulsed": True, "until": "A local man", "curve": -0.04},
        # the mountain path: dashed, its route not known
        {"coordinates": MOUNTAIN_PATH, "faction": PERSIAN, "dashed": True, "cue": "path over", "grow": 4.5,
         "label": "THE MOUNTAIN PATH (ROUTE UNCERTAIN)", "until": "On the last day", "curve": 0.0},
    ],
    squads=[
        # the Greeks: about 7,000 (1 figure = about 500); the block that stays stands in front (west)
        squad("stay", GREEK, "hoplite", 3, 3, [22.5363, 38.7940], facing="left", appear_cue="few thousand",
              moves=[{"cue": "moved out", "to": [22.5290, 38.7938], "sec": 3.0},
                     {"cue": "fell back", "to": [KOLONOS[0], KOLONOS[1] - 0.0008], "sec": 3.2}],
              falls=[{"cue": "storm of arrows", "n": 3, "sec": 5.0}],
              fades=[{"cue": "nineteen thirty", "to": 0.0, "sec": 2.0}]),
        squad("leave", GREEK, "hoplite", 11, 6, [22.5410, 38.7950], facing="left", appear_cue="few thousand",
              moves=[{"cue": "Most of the Greeks", "to": [22.5560, 38.8000], "sec": 4.0}],
              fades=[{"cue": "The Spartans stayed", "to": 0.0, "sec": 2.4}]),
        # the Persians gather on the plain to the west, funnel into the strip and attack in waves
        squad("p1", PERSIAN, "persian", 10, 5, [22.468, 38.800], appear_cue="The Persians had",
              moves=[{"cue": "couldnt spread", "to": [22.505, 38.8010], "sec": 3.5},
                     {"cue": "For two days", "to": [22.5225, 38.7962], "sec": 2.4}],
              waves=[{"cue": "wave after", "until": "A local man", "toward": WALL_MID, "reach": 0.55,
                      "period": 2.8}],
              falls=[{"cue": "wave after", "n": 2, "sec": 5.0}],
              drown=[{"cue": "driven into", "n": 5, "sec": 4.0, "toward": SEA_PASS}],
              fades=[{"cue": "nineteen thirty", "to": 0.0, "sec": 2.0}]),
        squad("p2", PERSIAN, "persian", 10, 5, [22.458, 38.794], appear_cue="The Persians had",
              moves=[{"cue": "They had to attack", "to": [22.492, 38.8000], "sec": 3.5},
                     {"cue": "fell back", "to": [22.5310, 38.7936], "sec": 3.0}],
              fades=[{"cue": "nineteen thirty", "to": 0.0, "sec": 2.0}]),
        squad("p3", PERSIAN, "persian", 8, 4, [22.472, 38.807], appear_cue="The Persians had",
              fades=[{"cue": "For two days", "to": 0.0, "sec": 1.0}]),
        # the force over the mountain path, on the slope behind the Greeks by dawn
        squad("immortals", PERSIAN, "persian", 4, 4, [22.566, 38.776], facing="left", appear_cue="By dawn",
              moves=[{"cue": "heading down", "to": [22.578, 38.790], "sec": 4.0},
                     {"cue": "fell back", "to": [22.5440, 38.7952], "sec": 3.2}],
              fades=[{"cue": "nineteen thirty", "to": 0.0, "sec": 2.0}]),
    ],
    guns=[{"kind": "arrows", "from": [[22.5310, 38.7936], [22.5440, 38.7952], [22.5375, 38.7925]], "to": KOLONOS,
           "arrow_len": 28, "arrow_n": 14, "arrow_color": "#F5F3EE", "spread": 40, "src_spread": 60, "arc": 0.5, "every": 1.2, "shell_sec": 1.1, "faction": PERSIAN, "cue": "storm of arrows",
           "dur": 3.4, "water": False}],
    cues=[
        # Greece: the country (modern borders) and the army from the north
        {"type": "tag", "at": "Greece", "name": "GREECE (MODERN BORDERS)", "coordinates": [22.3, 39.6],
         "color": "slate", "side": "right", "until": "Here"},
        {"type": "tag", "at": "squeezed", "name": "THERMOPYLAE", "coordinates": KOLONOS, "color": "red",
         "side": "down", "until": "A few"},
        {"type": "note", "at": "mountain", "text": "mountain", "coordinates": [22.548, 38.782],
         "offset": [150, -90], "size": 38, "until": "A few"},
        {"type": "note", "at": "the sea", "text": "sea", "coordinates": [22.545, 38.815],
         "offset": [160, 80], "size": 38, "until": "A few"},
        # the wall rebuilt across the strip; the numbers
        {"type": "measure", "at": "rebuilt", "from": WALL[0], "to": WALL[1], "color": "gold", "draw_sec": 1.0,
         "until": "The Persians had"},
        {"type": "tag", "at": "rebuilt", "name": "THE WALL (APPROX.)", "coordinates": WALL[0], "color": "gold",
         "side": "down", "until": "The Persians had"},
        sfx("rebuilt", "stone_work", 0.5),
        {"type": "compare", "at": "far larger", "until": "The Persians had", "pos": [0.5, 0.74], "w": 1500, "cols": [0.16, 0.40, 0.73],
         "heads": [{"text": "Greeks", "color": "blue"}, {"text": "Persians", "color": "red"}],
         "rows": [["army", "about 7,000", "far larger"],
                  ["of them", "300 Spartans", ""],
                  ["Herodotus says", "", "1.7 million"],
                  ["modern estimates", "", "tens of thousands to ~300,000"]]},
        # the plain to the west: the probable camp; the strip between the sea and the mountain
        {"type": "fill", "at": "The Persians had", "until": "For two days", "area": CAMP, "color": "red",
         "alpha_fill": 0.18, "edge": False},
        {"type": "note", "at": "larger army", "text": "probable camp", "coordinates": [22.460, 38.786],
         "offset": [-40, -110], "size": 34, "until": "couldnt spread"},
        {"type": "tag", "at": "sea on one side", "name": "SEA", "coordinates": [22.505, 38.812], "color": "blue",
         "side": "up", "until": "For two days"},
        {"type": "tag", "at": "mountain on the other", "name": "MOUNTAIN", "coordinates": [22.505, 38.784],
         "color": "slate", "side": "down", "until": "For two days"},
        sfx("attacked", "melee_ancient", 0.7),
        sfx("wave after", "battle_shouts_distant", 0.6),
        sfx("the Greeks held", "melee_ancient", 0.6),
        # the mountain path, by night
        {"type": "dim", "at": "A local man", "level": 0.45, "under_text": True, "until": "Most of the Greeks"},
        {"type": "note", "at": "local man", "text": "Ephialtes, a Malian (Herodotus)", "coordinates": [22.462, 38.796],
         "offset": [-60, 130], "size": 36, "until": "By dawn"},
        sfx("A local man", "wind_open", 0.6),
        # most of the Greeks leave; three peoples stay
        {"type": "tag", "at": "The Spartans stayed", "name": "SPARTANS, THESPIANS, THEBANS",
         "coordinates": [22.5363, 38.7940], "color": "blue", "side": "down", "until": "On the last day"},
        # the last day: out into the wider part; Persians driven into the sea (Herodotus 7.223)
        sfx("moved out", "melee_ancient", 0.8),
        {"type": "note", "at": "Herodotus says", "text": "\u201c\u2026driven into the sea\u201d \u2014 Herodotus 7.223",
         "pos": [0.5, 0.17], "size": 40, "arrow": False, "until": "Leonidas"},
        # the hill of the last stand
        {"type": "tag", "at": "small hill", "name": "KOLONOS HILL", "coordinates": KOLONOS, "color": "red",
         "side": "up"},
        {"type": "tag", "at": "nineteen thirty", "name": "1939: PERSIAN ARROWHEADS (MARINATOS)",
         "coordinates": [KOLONOS[0] + 0.0016, KOLONOS[1] - 0.0006], "color": "gold", "side": "right",
         "until": "That hill"},
        {"type": "blip", "at": "Lots of them", "coordinates": KOLONOS, "n": 16, "spread": 28, "color": "red",
         "until": "That hill"},
        # today: the hill is still here, the sea beside it is not
        chart_cue("The sea beside", 2.6, wash=0),
        sfx("The sea beside", "wind_open", 0.7),
    ])

# ------------------------------------------------------------------ segments 5-7 (placeholders; Gate 3c)
segment5 = placeholder(4, "How did the sea disappear?", camera_bbox=GULF, chart={"shore": 1, "wash": 0},
                       clock_main="TODAY", mood="calm")
segment6 = placeholder(5, "What is left", camera_bbox=PASS_MED, chart={"shore": 1, "wash": 0},
                       clock_main="TODAY", mood="calm")
segment7 = placeholder(6, "End", camera_bbox=GULF, chart={"shore": 1, "wash": 0}, clock_main="TODAY", mood="calm")

# ------------------------------------------------------------------ the film
beats = [segment1, segment2, segment3, segment4, segment5, segment6, segment7]
for b in beats:
    b.setdefault("clock_note", "Thermopylae, Greece")

state = dict(DEFAULT)                    # each scene starts where the one before ended
for b in beats:
    start = dict(state)
    start.update(b.get("chart", {}))
    b["chart"] = start
    state = end_state(b)
    b["chart"] = {k: round(float(v), 3) for k, v in start.items()}


def _sec(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "csv=p=0", path]))


for b in beats:
    name = "hook.wav" if b["beat_id"] == 0 else f"{b['beat_id']:02d}.wav"
    b["duration_sec"] = round(max(4.5, LEAD_IN + _sec(os.path.join(PROJ, "audio", "import", name)) + 0.5
                                  + float(b.get("hold_after", 0.0))), 2)

story = {"meta": meta, "settlements": [], "roads": [], "corps": [], "beats": beats}
json.dump(story, open(os.path.join(PROJ, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats) / 60:.1f} min; designed: segment 4 "
      f"(scene 3, {beats[3]['duration_sec']:.1f} s); placeholders: " +
      ", ".join(str(b["beat_id"]) for b in beats if b.get("_placeholder")))
