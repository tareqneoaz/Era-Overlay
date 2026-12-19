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
import math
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
                   "al. 1987 (approx.) · Natural Earth · rivers © OpenStreetMap contributors"),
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
        "borders. The arrowhead marks show that Persian arrowheads were found on the hill in 1939, not where."
        " Rivers: OpenStreetMap (ODbL); their mouths of 480 BC are drawn where today's courses meet the reconstructed"
        " coast, and the Sperchios branch of the early 1800s, the fan of silt and the width of the mud of 279 BC are"
        " illustrative; the delta measure (about 10 km) is at the river's mouth, not at the pass. The section through"
        " the spring rock is a diagram, not to scale. The 1830 and 1876 coasts were read by us from Rapp's Fig. 6"
        " (after Kraft et al. 1987)."),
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
# ------------------------------------------------------------------ segment 5: How did the sea disappear? (Gate 3c)
# Script rows 4:00-5:50. The land came out (T10, D03): the Sperchios carries silt to its mouth (OpenStreetMap course);
# three rivers with their own mouths in 480 BC, all into the Sperchios today (T52, Rapp p. 4; the old mouths are
# where today's courses meet the reconstructed coast: illustrative); 279 BC, Pausanias's mud (T09; the band's width
# illustrative); the delta about 10 km at the river mouth (T14; 10.8 km on our tracing), not at the pass (T28); the
# hot-spring rock, mostly after 480 BC (T06, T11; diagram not to scale); the branch of the early 1800s (T48, D11;
# its course illustrative); the overlay moment: 480 BC, 1830, 1876, today (Kraft et al. 1987 via Rapp Fig. 6, T41,
# D06); the plain about 200 years old (T48).
G5 = json.load(open(os.path.join(PROJ, "gis", "seg5_geo.json"), encoding="utf-8"))
SHORES = json.load(open(os.path.join(PROJ, "gis", "shore_lines.json"), encoding="utf-8"))
RIVV = [22.345, 38.750, 22.60, 38.880]          # the west of the gulf: the river mouths of 480 BC
DOCKV = [22.51, 38.770, 22.65, 38.849]          # the pass on the left, the section card docked on the right
CLIMAXV = [22.47, 38.775, 22.64, 38.875]        # Kolonos and the four coasts
MOUTH_NOW = G5["delta"]["to"]
FAN = [[round(MOUTH_NOW[0] - 0.002 + 0.024 * math.cos(math.radians(a)), 5),
        round(MOUTH_NOW[1] + 0.013 * math.sin(math.radians(a)), 5)] for a in range(-80, 81, 10)]   # illustrative fan
FAN0 = [[MOUTH_NOW[0] + 0.0005 * (x - MOUTH_NOW[0]) / 0.01, MOUTH_NOW[1] + 0.0005 * (y - MOUTH_NOW[1]) / 0.01]
        for x, y in FAN]
BRANCH = [[22.446, 38.8490], [22.468, 38.8420], [22.490, 38.8320], [22.510, 38.8220], [22.528, 38.8130],
          [22.546, 38.8065], [22.566, 38.8060]]             # illustrative: swings east past the pass (T48)
RIVER = "#4FC3F7"


def river(at, line, until=None, **kw):
    c = dict({"type": "line", "at": at, "line": line, "color": RIVER, "width": 3.6, "draw_sec": 1.6}, **kw)
    if until:
        c["until"] = until
    return c


def galley5(path, at, end):
    return {"type": "galley", "coordinates": path[0], "path": path, "faction": GREEK, "scale": 1.4, "heading": 200,
            "path_cue": at, "path_end_cue": end, "appear_cue": at, "vanish_cue": "Where the"}


segment5 = scene(
    4, camera_bbox=GULF, chart={"shore": 1, "wash": 0}, clock_main="TODAY", mood="calm", hold_after=2.4,
    camera_cues=[{"at": "Back then", "bbox": RIVV, "sec": 3.0},
                 {"at": "Two hundred", "bbox": PASS_MED, "sec": 3.0},
                 {"at": "Where the", "bbox": GULF, "sec": 3.0},
                 {"at": "But the pass", "bbox": KOLV, "sec": 3.0},
                 {"at": "So the sea", "bbox": DOCKV, "sec": 2.6},
                 {"at": "Even so", "bbox": PASS_MED, "sec": 2.6},
                 {"at": "Then, early", "bbox": PASS_W, "sec": 2.8},
                 {"at": "Here it is", "bbox": CLIMAXV, "sec": 3.0}],
    hero_steps=[{"at": 0.0, "main": "TODAY", "sub": "Gulf of Malia", "until": "The land"},
                {"at": "Back then", "main": "480 BC", "sub": "the rivers", "until": "Today all"},
                {"at": "Today all", "main": "TODAY", "sub": "the rivers", "until": "Two hundred"},
                {"at": "Two hundred", "main": "279 BC", "sub": "Pausanias", "until": "Pausanias"},
                {"at": "comes in", "main": "TODAY", "sub": "the delta", "until": "That's at"},
                {"at": "didn't just", "main": "480 BC", "sub": "the old sea", "until": "The land itself"},
                {"at": "early in", "main": "EARLY 1800s", "sub": "Thermopylae", "until": "In geological"},
                {"at": "Here it is", "main": "TODAY", "sub": "Thermopylae, Greece", "until": "Four eighty"}],
    icons=[galley5([[22.626, 38.8300], [22.590, 38.8200], [22.5570, 38.8140]], "Athenian", "close."),
           galley5([[22.634, 38.8230], [22.598, 38.8160], [22.5700, 38.8128]], "warships", "close.")],
    cues=[
        # the question answered: the land came out to meet the sea
        {"type": "title", "at": "The land", "text": "THE LAND CAME OUT", "size": 84, "pos": [0.5, 0.50],
         "until": "Rivers", "sfx": "whoosh_2", "sfx_gain": 0.7},
        {"type": "dim", "at": "The land", "level": 0.4, "under_text": True, "until": "Rivers"},
        # the Sperchios: it draws on, then silt drifts down it and settles at the mouth in a growing fan
        river("Rivers", G5["today"]["sperchios"], until="Back then", draw_sec=3.0, flow=26, flow_sec=5.0,
              label="SPERCHIOS", label_at=[22.40, 38.868], label_side="up"),
        {"type": "morph", "at": "drops", "from": {"area": FAN0}, "to": {"area": FAN}, "dur": 3.6, "color": "#C8A060",
         "alpha_fill": 0.75, "until": "Back then"},
        sfx("drops", "sea_surf_shore", 0.35),
        # 480 BC: the sea comes back; three smaller rivers, each with its own mouth (illustrative mouths)
        chart_cue("Back then", 2.4, shore=0, wash=1),
        sfx("Back then", "sea_surf_shore", 0.5),
        river("Back then", G5["then"]["sperchios"], until="Today all", draw_sec=2.0, head=True),
        *[river(22.2 + 0.45 * k, G5["then"][n], until="Today all", draw_sec=1.4, head=True)
          for k, n in enumerate(("dyras", "melas", "asopus"))],
        {"type": "tag", "at": "their own", "name": "THREE MOUTHS (APPROX.)", "coordinates": G5["then"]["melas"][-1],
         "color": "blue", "side": "right", "until": "Today all"},
        # today: the coast far out; all three end in the Sperchios
        chart_cue("Today all", 2.4, shore=1),
        river("Today all", G5["today"]["sperchios"], until="Two hundred", draw_sec=1.6),
        river(26.4, G5["today"]["dyras"], until="Two hundred", draw_sec=1.4),
        river(26.6, G5["today"]["melas"] + G5["today"]["asopus"][-1:], until="Two hundred", draw_sec=1.4),
        river(26.6, G5["today"]["asopus"] + G5["today"]["link"], until="Two hundred", draw_sec=1.8),
        {"type": "tag", "at": "Sperchios.", "name": "ALL INTO THE SPERCHIOS", "coordinates": G5["today"]["link"][-1],
         "color": "blue", "side": "up", "until": "Two hundred"},
        # 279 BC: the coast still near the old line, the mud far out; warships stop short
        chart_cue("Two hundred", 2.2, shore=0),
        {"type": "fill", "at": "the mud", "area": G5["mud_279"], "color": "#8A6A3E", "alpha_fill": 0.6,
         "edge": False, "until": "Where the"},
        {"type": "tag", "at": "far out", "name": "MUD (WIDTH ILLUSTRATIVE)", "coordinates": [22.548, 38.8040],
         "color": "gold", "side": "down", "until": "Where the"},
        {"type": "note", "at": "Pausanias", "text": "\u201c\u2026the mud that extends far out to sea\u201d \u2014 Pausanias 10.21",
         "pos": [0.5, 0.80], "size": 40, "arrow": False, "until": "Where the"},
        sfx("Athenian", "oars_rowing", 0.55),
        {"type": "measure", "at": "close.", "from": [22.5570, 38.8140], "to": G5["mud_edge"], "color": "white",
         "draw_sec": 0.6, "cut": True, "until": "Where the"},
        # the delta at the river mouth: about 10 km since the battle (not at the pass)
        river("Where the", G5["then"]["sperchios"], until="But the pass", draw_sec=1.2, head=True),
        chart_cue("grown", 4.0, shore=1),
        sfx("grown", "sea_surf_shore", 0.4),
        {"type": "measure", "at": "about ten", "from": G5["delta"]["from"], "to": G5["delta"]["to"], "color": "gold",
         "draw_sec": 1.2, "label": "DELTA: ABOUT 10 km", "until": "But the pass"},
        {"type": "tag", "at": "river's mouth", "name": "RIVER MOUTH", "coordinates": G5["delta"]["to"],
         "color": "blue", "side": "up", "until": "But the pass"},
        {"type": "tag", "at": "not at", "name": "THE PASS", "coordinates": KOLONOS, "color": "red", "side": "down",
         "until": "The hot"},
        chart_cue("But the pass", 2.0, wash=0),
        # the second builder: the hot springs and their rock
        {"type": "tag", "at": "The hot", "name": "HOT SPRINGS (MIDDLE GATE)", "coordinates": KOLONOS, "color": "gold",
         "side": "up", "until": "Their water"},
        {"type": "note", "at": "hot gates", "text": "Thermopylae = \u201chot gates\u201d", "pos": [0.5, 0.80],
         "size": 40, "arrow": False, "until": "Their water"},
        {"type": "dim", "at": "Their water", "level": 0.45, "under_text": True, "until": "So the sea"},
        {"type": "diagram", "kind": "travertine", "at": "Their water", "until": "Even so",
         "steps": {"steam": "Their water", "stack": "Layer on", "label": "most of", "dock": "So the sea"},
         "layers": 7, "layer_sec": 0.62, "note": "diagram, not to scale"},
        sfx("Layer on", "stone_work", 0.35),
        # the land rebuilt: the old sea beside the docked section
        chart_cue("didn't just", 2.2, shore=0, wash=1),
        # the strip survived for over 2,000 years; then the branch of the early 1800s filled the shore in
        {"type": "tag", "at": "narrow strip", "name": "THE STRIP", "coordinates": [22.5240, 38.7955], "color": "gold",
         "side": "left", "until": "Then, early"},
        {"type": "line", "at": "branch", "line": BRANCH, "color": RIVER, "width": 4.0, "dashed": True,
         "draw_sec": 2.4, "label": "SPERCHIOS BRANCH (COURSE APPROX.)", "label_side": "up", "until": "Here it is"},
        chart_cue("filled", 3.2, shore=1),
        sfx("filled", "sea_surf_shore", 0.4),
        {"type": "note", "at": "astonishingly", "text": "\u201cgeologically rapid\u201d \u2014 Rapp", "pos": [0.5, 0.80],
         "size": 40, "arrow": False, "until": "Here it is"},
        # the overlay moment: today's map, the sea put back, then the coast steps out to today
        chart_cue("Here it is", 1.6, wash=0),
        chart_cue("Four eighty", 1.6, shore=0, wash=1),
        {"type": "line", "at": "Four eighty", "line": G5["old480_climax"], "color": "blue", "width": 3.4,
         "dashed": True, "draw_sec": 1.2, "label": "480 BC", "label_at": [22.5165, 38.8035], "label_side": "up"},
        {"type": "line", "at": "Eighteen thirty", "line": SHORES["1830"], "color": "gold", "width": 3.4,
         "dashed": True, "draw_sec": 1.0, "label": "1830", "label_at": SHORES["1830"][10], "label_side": "down"},
        {"type": "line", "at": "seventy-six", "line": SHORES["1876"], "color": "white", "width": 3.4,
         "dashed": True, "draw_sec": 1.0, "label": "1876", "label_at": SHORES["1876"][6], "label_side": "left"},
        chart_cue("And today", 2.2, shore=1),
        {"type": "line", "at": "And today", "line": G5["today_coast"], "color": "red", "width": 3.4,
         "dashed": True, "draw_sec": 1.4, "label": "TODAY", "label_at": NEAREST_SEA, "label_side": "right"},
        sfx("And today", "wind_open", 0.7),
        {"type": "tag", "at": "narrow strip#2", "name": "THE STRIP", "coordinates": [22.5240, 38.7955],
         "color": "gold", "side": "left", "until": "In its"},
        # in its place, a wide plain about 200 years old
        {"type": "fill", "at": "wide plain", "area": G5["young_plain"], "color": "gold", "alpha_fill": 0.30, "edge": False},
        {"type": "title", "at": "only about", "text": "THE PLAIN IS ABOUT 200 YEARS OLD", "size": 60,
         "pos": [0.5, 0.90]},
    ])
# ------------------------------------------------------------------ segment 6: What is left (Gate 3c-4, #84)
# Script rows 5:50-6:35. The section returns: the old ground underneath (T12); from Kolonos today you look up at a
# bank of spring rock, in 480 BC down as much as 20 m (D10, T12; diagram not to scale); the 1955 stone with the
# epitaph (T36, Herodotus 7.228; T38); the geologists: "bound to be misleading" (T42, Kraft et al. 1987); the sea put
# back (the reconstruction, approx.).
segment6 = scene(
    5, camera_bbox=KOLV, clock_main="TODAY", mood="calm", hero_until=0.1, hold_after=2.6,
    camera_cues=[{"at": "The geologists", "bbox": SEAV, "sec": 3.2}],
    cues=[{"type": "dim", "at": 0.0, "level": 0.45, "under_text": True, "until": "On the hill"},
          {"type": "diagram", "kind": "travertine", "at": 0.0, "until": "On the hill", "layers": 7, "pre_layers": 7,
           "steps": {"steam": 0.0, "stack": 0.0, "bank": "Stand", "eye": "look up", "down": "looking down",
                     "depth": "as much"},
           "viewer": {"x": 0.60}, "depth_x": 0.47, "depth_label": "UP TO 20 m",
           "note": "diagram, not to scale"},
          sfx("springs,", "wind_open", 0.3),
          # the stone on the hill and the epitaph Herodotus recorded
          {"type": "tag", "at": "stone", "name": "STONE OF 1955 (EPITAPH)", "coordinates": KOLONOS, "color": "gold",
           "side": "up", "until": "The geologists"},
          {"type": "dim", "at": "Foreigner", "level": 0.42, "under_text": True, "until": "The geologists"},
          {"type": "title", "at": "Foreigner", "text": "\u201cForeigner, go tell the Spartans", "size": 64,
           "pos": [0.5, 0.36], "until": "The geologists"},
          {"type": "title", "at": "that we", "text": "that we lie here, obedient to their commands.\u201d", "size": 64,
           "sub": "the epitaph, Herodotus 7.228", "pos": [0.5, 0.26], "until": "The geologists"},
          # the geologists' warning, and the sea put back
          {"type": "note", "at": "plainly", "text": "\u201c\u2026is bound to be misleading\u201d \u2014 Kraft et al. 1987",
           "pos": [0.5, 0.80], "size": 40, "arrow": False, "until": "To see"},
          chart_cue("put the sea", 2.6, shore=0, wash=1),
          sfx("put the sea", "sea_surf_shore", 0.65)])

# ------------------------------------------------------------------ segment 7: End (Gate 3c-4, #84)
# Script rows 6:35-7:11. A slow pull-back from Kolonos over the fields to the whole gulf; the sea fades to its dashed
# line; the mountain and the hill still here, the sea 4.3 km away (T28); then east across the Aegean to Troy (pin
# only: Pleiades 550595) and the "Up next" frame for YouTube's end screen (about 19 s).
TROY = [26.23852, 39.95744]          # Pleiades 550595, Ilium/Troia (representative point)
AEGEAN = [21.2, 37.3, 27.3, 41.2]
segment7 = scene(
    6, camera_bbox=PASS_MED, clock_main="TODAY", mood="calm", hero_until=0.1, hold_after=18.0,
    camera_cues=[{"at": "The men", "bbox": GULF, "sec": 13.0},
                 {"at": "Next,", "bbox": AEGEAN, "sec": 4.0}],
    cues=[{"type": "tag", "at": "mountain", "name": "MOUNTAIN", "coordinates": [22.545, 38.7845], "color": "slate",
           "side": "down", "until": "But the sea"},
          {"type": "tag", "at": "Kolonos", "name": "KOLONOS HILL", "coordinates": KOLONOS, "color": "red",
           "side": "up", "until": "Next,"},
          chart_cue("pushed", 2.6, wash=0),
          {"type": "line", "at": "pushed", "line": SHORES["480 BC"], "color": "#8FD8F0", "width": 3.0, "dashed": True,
           "draw_sec": 2.2, "until": "Next,"},
          {"type": "measure", "at": "kilometres", "from": KOLONOS, "to": NEAREST_SEA, "color": "red", "draw_sec": 1.2,
           "label": "4.3 km", "until": "Next,"},
          sfx("pushed", "wind_open", 0.5),
          {"type": "tag", "at": "go to", "name": "THERMOPYLAE", "coordinates": KOLONOS, "color": "red", "side": "down"},
          {"type": "line", "at": "go to", "line": [KOLONOS, [24.4, 39.75], TROY], "color": "white", "width": 3.0,
           "dashed": True, "draw_sec": 1.6},
          {"type": "tag", "at": "Troy.", "name": "TROY", "coordinates": TROY, "color": "red", "side": "up"},
          sfx("Troy.", "whoosh_2", 0.6),
          {"type": "endframe", "at": 23.4, "box": [0.50, 0.10, 0.86, 0.46], "header": "UP NEXT",
           "sub": "Troy"}])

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
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats) / 60:.1f} min; pilot: segment 4 "
      f"(scene 3, {beats[3]['duration_sec']:.1f} s); placeholders: " +
      ", ".join(str(b["beat_id"]) for b in beats if b.get("_placeholder")))
