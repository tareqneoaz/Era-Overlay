"""The Businessman Who Dug Through the Ruins of Troy. Writes story.json.

Built segment by segment through the workflow's gates (brand/PRODUCTION_WORKFLOW.md):
  * approved: title (#88), ledger (#89), thumbnails (#90, #91), spine with Hook A (#92), script revision 2 (#94),
    the locked narration (#95), the music sample (#96)
  * segment 6, "Too deep": the Gate 3b pilot (designed here from research/script.md): the section through the hill,
    the film's visual identity (owner's audit, #93)
  * segments 1-5 and 7: designed at Gate 3c (segment 1 approved #98; the rest under the waiver #99)

One scene per segment: scene 0 is the opening (audio/import/hook.wav), scenes 1-6 are 01.wav-06.wav (read only);
every element arrives on its spoken word (word times: research/words.py, audio/words/).
The map: today's Copernicus Sentinel-2 photo is the ground everywhere; the bay of about 2500 BC (Troy I-II; after
Kayan 2023 Fig. 17, research/kayan_bay.py, approx.) can be painted over it as a teal wash with a soft edge.
The section is a diagram: layer thicknesses, the trench's shape and the wall inset are illustrative (meta.loss_note).

    python projects/troy_schliemann/research/build_story.py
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

SLUG = "troy_schliemann"

# ------------------------------------------------------------------ places (FACTS.md coordinate table)
TROY = [26.23852, 39.95744]           # Pleiades 550595, Ilium/Troia (representative point)
# views (lon0, lat0, lon1, lat1); 1920x1080 frame (true aspect at 39.96 N: lat span = lon span x 0.766 / 1.78)
TROAD = [26.05, 39.855, 26.40, 40.075]         # the plain, the old bay and the Dardanelles' mouth
PLAIN = [26.12, 39.905, 26.33, 40.0255]        # Troy and the plain to the coast
TROYV = [26.215, 39.9473, 26.262, 39.9676]     # the hill, as close as the 10 m photo allows
AEGEAN = [21.2, 36.8, 30.2, 42.2]

# Troy's layers, bottom to top: names and dates from the ledger (T15, T16); thicknesses are illustrative and add up
# to about 17 m, the depth of Schliemann's trench (T07); the colours only tell the bands apart
LAYERS = [{"name": "I", "h": 1.5, "color": "#72604A"}, {"name": "II", "h": 2.0, "color": "#8E5C44"},
          {"name": "III", "h": 1.5, "color": "#846A52"}, {"name": "IV", "h": 1.5, "color": "#907658"},
          {"name": "V", "h": 1.5, "color": "#9C8260"}, {"name": "VI", "h": 3.0, "color": "#B89A70"},
          {"name": "VII", "h": 2.0, "color": "#AE9474"}, {"name": "VIII", "h": 1.5, "color": "#BCA684"},
          {"name": "IX", "h": 2.5, "color": "#CDBB98"}]
RED, GOLD = "#E0483F", "#F2C14E"

meta = {
    "title": "The Businessman Who Dug Through the Ruins of Troy",     # the owner's title (#88), exactly
    "map_style": "chart", "base_mosaic": False, "hud": "clean", "captions": True, "timeline_bar": False,
    "unit_legend": False, "master_bbox": [24.2, 34.6, 45.6, 43.9], "minimap_bbox": [24.2, 34.6, 45.6, 43.9],
    "map_credit": ("contains modified Copernicus Sentinel data 2025 · Copernicus DEM · bay of about 2500 BC after "
                   "Kayan 2023 (approx.) · Natural Earth"),
    "open_in_motion": {"zoom": 1.06},
    "voice": "import", "sound_style": "punchy", "fx_gain": 0.55,
    "palette": {"faction_primary_navy": "#4D8DFF", "faction_secondary_crimson": "#F0473E"},
    "music": {"source": "file", "path": f"projects/{SLUG}/audio/music/score.mp3",
              "owner_words": "Approve music sample (Gate 3a, 20 Dec 2026, DIRECTIONS #96)",
              "cue_sheet": f"projects/{SLUG}/research/music.json"},
    "chart": {"states": "shore_states.npz", "stages": ["bc2500", "today"], "today": "chart_today.npz",
              "lines": "shore_lines.json", "photo_base": True, "band_m": 400,
              "wide_deg": 0.9, "fade_deg": 0.6, "pad_cells": 300},
    "loss_note": (
        "The section through the hill is a diagram, not to scale: the nine cities' order and dates follow the "
        "published sequence (Troy I about 3000 BC to Troy IX, Roman Ilion, to about AD 500), but the thickness of "
        "each layer, the shape of Schliemann's trench and the Troy VI wall inset are illustrative. Dates are "
        "approximate and differ slightly between sources. The bay of about 2500 BC is an approximate reconstruction "
        "after Kayan (2023), traced by us from his palaeogeographic map; today's ground is Copernicus Sentinel-2 "
        "imagery (contains modified Copernicus Sentinel data 2025) with the Copernicus DEM GLO-30 (c) DLR/Airbus. "
        "Wilhelm Dörpfeld's photograph: unknown photographer, from a 1910 newspaper, public domain (Wikimedia "
        "Commons). Heinrich Schliemann's photograph: Ed. Schultze, Hofphotograph, Heidelberg, from his "
        "Selbstbiographie (1892), public domain (Wikimedia Commons), cropped. The workers, the dig's progress and the "
        "terrace plan are drawn as a diagram: the figures stand for the workforce, not its number; the volumes and "
        "measures shown are those Schliemann and Laurent reported. The burnt layer is shown on Troy II, where "
        "Schliemann placed it; layer depths are not to scale. The trench line in plan, the Troy VI wall line and the "
        "lower town's outline are approximate, drawn from the published site plans; the lower town's shape is "
        "illustrative. Pınarbaşı village and the Ballı Dağ mound are placed from OpenStreetMap (c) OpenStreetMap "
        "contributors, ODbL. Wide views use Natural Earth (public domain) with modern borders."),
}


def sfx(at, eid, gain=0.7):
    return {"type": "sfx", "at": at, "sfx": eid, "sfx_gain": gain}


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


# ------------------------------------------------------------------ segment 1: Dug too deep (hook; Gate 3c)
# Script rows 0:00-0:34. Opens in motion inside the section (thumbnail A), close on a building left standing on a
# pillar of earth in the cut: his own words of 23 May 1872 (T08d; Schliemann 1875, p. 133). On "standing" the
# building glows; on "trench" the camera pulls back to the whole cut; the question by about 0:15; HEINRICH
# SCHLIEMANN, MERCHANT on "businessman" (T01); on "carried away" the building falls and dust rises (T10); on "very
# bottom" the camera drops down the cut to the rock (T08g); the title rises over the veiled section (#88).
TRENCH = {"x": 0.64, "top_w": 0.36, "floor_w": 0.16, "label": "SCHLIEMANN'S TRENCH"}
HOOK_SECTION = {
    "type": "diagram", "kind": "mound_section", "at": -1.6, "layers": LAYERS, "split": {"VII": ["VIIa", "VIIb"]},
    "trench": dict(TRENCH, label=None), "prebuilt": True,
    "steps": {"standing": "standing", "back": "trench.", "merchant": "businessman", "carried": "carried",
              "ask": "So how", "bottom": "very bottom", "veil": 34.3},
    "pillar": {"x": 0.42, "w": 0.08, "top": 0.42, "glow": "standing", "crumble": "carried"},
    "camera": [{"z": 2.3, "focus": [0.62, 0.56]},
               {"step": "back", "z": 1.0, "focus": [0.5, 0.5], "dur": 2.0},
               {"step": "bottom", "z": 2.1, "focus": [0.63, 0.08], "dur": 1.8}],
    "chips": [{"step": "merchant", "text": "HEINRICH SCHLIEMANN, MERCHANT", "pos": [0.80, 0.52], "until": "ask"}],
    "veil": {"step": "veil", "level": 0.62},
    "note": "Diagram, not to scale"}
segment1 = scene(
    0, camera_bbox=TROYV, chart={"shore": 1, "wash": 0}, clock_main="1872", clock_note="Troy (Hisarlık), Türkiye",
    mood="calm", hero=False, hold_after=4.6,   # no big date: the film opens inside the section, the chip says 1872
    cues=[{"type": "fade_up", "sec": 1.2},
          {"type": "dim", "at": -1.6, "level": 0.55, "under_text": True},
          HOOK_SECTION,
          sfx(0.0, "stone_work", 0.25),
          sfx(0.0, "wind_open", 0.35),
          # his own words, in full, held from the first frame to the end of the next sentence (about 13 s), gone before the
          # question rises in the same place
          {"type": "title", "at": -1.6, "text": "\u201cTo my regret, however, it must in any case be pulled down,\nto "
           "allow us to dig still deeper.\u201d", "size": 50, "sub": "Heinrich Schliemann, 23 May 1872",
           "pos": [0.5, 0.75], "until": "trench."},
          # the question, on screen by about 0:15 and held until it has been spoken
          {"type": "title", "at": "archaeologist.", "text": "How did he destroy so much of Troy?", "size": 60,
           "pos": [0.5, 0.85], "until": "He was looking"},
          sfx("carried", "wall_collapse", 0.35),
          # the title over the veiled section
          {"type": "title", "at": 34.5, "text": "The Businessman Who Dug Through the Ruins of Troy", "size": 74,
           "pos": [0.5, 0.50], "sfx": "ui_hit", "sfx_gain": 0.8}])
# ------------------------------------------------------------------ segment 2: A hill on a plain that was a bay
# Script rows 0:45-1:53. Locate: Türkiye's border draws on (modern borders), down to the plain on today's Sentinel-2
# photo; the strait named. 1868: Pınarbaşı, the hill most travellers took for Troy (OSM: Ballı Dağ mound above the
# village, about 10 km SSE of Hisarlik; the narration says "about ten kilometres", changed from [W] Troy's "about
# five" at the owner's yes, #100; no distance is lettered on screen); it greys out on "disappointed" (T03). Calvert (T02) and the mound (T05);
# the bay of about 2500 BC comes back and drains to today's coast (Kayan 2023, T21-T23); today's sea 4.45 km north
# (T24, re-measured); the hill Schliemann would cut open, the trench's line once across it (D02, approx.).
BALLI = [26.28976, 39.87575]          # OSM node 11201398669, Ballı Dağ Höyüğü (the Pınarbaşı hill)
NEAREST_SEA = [26.2369, 39.9977]      # today's nearest coast, Sentinel-2 mask (T24, 4.45 km)
STRAIT = [26.32, 40.045]              # on the water of the Dardanelles' mouth
BAY_TAG = [26.212, 39.972]            # water about 2500 BC, fields today (shore_states.npz)
TURKEYW = [24.2, 34.6, 45.6, 43.9]    # the whole country, modern borders
SOUTHV = [26.098, 39.850, 26.400, 39.980]      # Hisarlik and the Pınarbaşı hill together
TRENCH_PLAN = [[26.23852, 39.95830], [26.23852, 39.95660]]   # its line north-south across the hill (approx.)


def chart_cue(at, dur, **to):
    return {"type": "chart", "at": at, "dur": dur, "to": to}


segment2 = scene(
    1, camera_bbox=TURKEYW, chart={"shore": 1, "wash": 0}, clock_main="TODAY", clock_note="Troy (Hisarlık), Türkiye",
    mood="calm", hold_after=1.6,
    highlight=[{"country": "Turkey", "start": 0.4, "end": 3.0}],   # gone before the dive to the plain
    camera_cues=[{"at": "north-west", "bbox": TROAD, "sec": 3.4},
                 {"at": "eighteen sixty-eight", "bbox": SOUTHV, "sec": 2.4},
                 {"at": "The mound", "bbox": TROYV, "sec": 2.2},
                 {"at": "But why", "bbox": PLAIN, "sec": 2.4},
                 {"at": "This is the hill", "bbox": TROYV, "sec": 2.2}],
    hero_steps=[{"at": "eighteen sixty-eight", "main": "1868", "sub": "the plain of Troy", "until": "at"}],
    cues=[{"type": "tag", "at": "Troy", "name": "TÜRKİYE (MODERN BORDERS)", "coordinates": [34.5, 39.2],
           "color": "slate", "side": "right", "until": "near"},
          {"type": "tag", "at": "plain", "name": "HISARLIK (TROY) · 39.96 N, 26.24 E", "coordinates": TROY,
           "color": "red", "side": "down", "until": "eighteen sixty-eight"},
          {"type": "tag", "at": "Dardanelles.", "name": "DARDANELLES", "coordinates": STRAIT, "color": "blue",
           "side": "up", "until": "eighteen sixty-eight"},
          sfx("Dardanelles.", "wind_open", 0.5),
          # 1868: Pınarbaşı, then the disappointment
          {"type": "tag", "at": "most travellers", "name": "HISARLIK", "coordinates": TROY, "color": "slate",
           "side": "down", "until": "A local man"},
          {"type": "line", "at": "another hill", "line": [TROY, BALLI], "color": "#F5F3EE", "width": 3.0,
           "dashed": True, "draw_sec": 1.4, "until": "disappointed."},
          {"type": "tag", "at": "Pınarbaşı.", "name": "PINARBAŞI", "coordinates": BALLI, "color": "red",
           "side": "up", "until": "disappointed."},
          {"type": "tag", "at": "disappointed.", "name": "PINARBAŞI", "coordinates": BALLI, "color": "slate",
           "side": "up", "until": "The mound"},
          # Calvert: the low mound called Hisarlik
          {"type": "ring", "at": "low mound", "coordinates": TROY, "r": 30, "color": "gold", "until": "The mound"},
          {"type": "tag", "at": "Frank", "name": "FRANK CALVERT, DUG HERE 1865", "coordinates": TROY,
           "color": "gold", "side": "down", "until": "The mound"},
          {"type": "line", "at": "talked", "line": [BALLI, TROY], "color": "#F2C14E", "width": 4.0,
           "draw_sec": 1.2, "until": "The mound"},
          # the mound itself (T05)
          {"type": "measure", "at": "two hundred", "from": [26.23735, 39.95744], "to": [26.23969, 39.95744],
           "color": "gold", "draw_sec": 1.0, "label": "~200 m", "until": "But why"},
          {"type": "note", "at": "thirty metres", "text": "rises ~31 m above the plain", "coordinates": TROY,
           "offset": [170, 120], "size": 38, "until": "But why"},
          # four kilometres from today's sea; the bay comes back, then the river fills it
          {"type": "measure", "at": "four kilometres", "from": TROY, "to": NEAREST_SEA, "color": "red",
           "draw_sec": 1.2, "label": "~4 km TO THE SEA TODAY", "until": "Because"},
          chart_cue("Because", 3.0, shore=0, wash=1),
          sfx("Because", "sea_surf_shore", 0.35),
          {"type": "tag", "at": "Drill cores", "name": "BAY, ABOUT 3000-2500 BC (AFTER KAYAN, APPROX.)",
           "coordinates": BAY_TAG, "color": "blue", "side": "left", "until": "moved away."},
          {"type": "tag", "at": "early Troy", "name": "TROY", "coordinates": TROY, "color": "red", "side": "right",
           "until": "This is the hill"},
          chart_cue("moved away.", 3.2, shore=1, wash=0),
          # the hill he would cut open: the trench's line flickers once across it
          {"type": "line", "at": "would cut", "line": TRENCH_PLAN, "color": "#E0483F", "width": 9.0,
           "draw_sec": 0.6},
          {"type": "tag", "at": "would cut", "name": "HISARLIK", "coordinates": TROY, "color": "red", "side": "down"}])

# ------------------------------------------------------------------ segment 3: The businessman's dig
# Script rows 1:53-3:04, told in the section (the 10 m photo shows the whole mound as about 20 pixels, too small for
# a plan of the dig): Schliemann's portrait (public domain); a first trench in 1870, the real dig in 1871 (T04); April
# 1872, the railway men (T08, T08j); his first plan, the terrace 79 m wide and 14 m down (T08a, dashed: a plan); the
# 78,545 m3 estimate and the ~8,500 m3 moved in 17 days by ~120 men (T08, T08b, T08h); his list of July 1872 (T08i).
TERRACE = {"x": 0.60, "w": 0.78, "depth": 0.82, "w_label": "79 m WIDE", "d_label": "14 m DOWN"}
SECTION3 = {
    "type": "diagram", "kind": "mound_section", "at": "Schliemann", "layers": LAYERS,
    "split": {"VII": ["VIIa", "VIIb"]}, "prebuilt": True,
    "trench": dict(TRENCH, label=None, f0=0.0,
                   dig=[{"step": "first", "f": 0.14, "dur": 1.4}, {"step": "real", "f": 0.30, "dur": 1.6}]),
    "steps": {"first": "first trench", "real": "real digging", "railway": "Railway men.", "laurent": "Adolphe", "foremen": "two foremen.",
              "plan": "His first plan", "terrace": "vast terrace,", "w": "seventy-nine", "d": "fourteen",
              "est": "Seventy-eight", "gone": "About eight", "moved": "moved by", "summer": "By the summer"},
    "portrait": {"img": f"projects/{SLUG}/research/photos/schliemann_pd.jpg", "name": "HEINRICH SCHLIEMANN",
                 "role": "merchant, 1822-1890", "credit": "photo Ed. Schultze, Heidelberg (public domain)",
                 "until": "railway"},
    "chips": [{"step": "laurent", "text": "ADOLPHE LAURENT\nENGINEER, LENT FOR A MONTH", "pos": [0.755, 0.70],
               "until": "plan"},
              {"step": "foremen", "text": "+ 2 FOREMEN\nPIRAEUS-ATHENS RAILWAY", "pos": [0.755, 0.55],
               "until": "plan"},
              {"step": "plan", "text": "HIS FIRST PLAN, APRIL 1872", "pos": [0.755, 0.80], "color": "#8A6A1E",
               "until": "est"}],
    "terrace": dict(TERRACE, step="terrace", w_step="w", d_step="d",
                    progress=[{"step": "gone", "p": 0.11, "dur": 3.0}]),
    "workers": {"step": "moved", "n": 9, "until": "summer"},
    "counters": [{"step": "est", "to": 78545, "dur": 2.2, "fmt": "{:,.0f} m\u00b3",
                  "sub": "to remove (Laurent, April 1872)", "pos": [0.755, 0.66], "until": "summer"},
                 {"step": "gone", "to": 8500, "dur": 2.4, "round": 100, "fmt": "~{:,.0f} m\u00b3",
                  "sub": "moved in 17 days by ~120 men\nworking 5 a.m. to 6 p.m.", "pos": [0.755, 0.40],
                  "until": "summer"}],
    "ledger": {"step": "summer", "title": "HIS LIST, JULY 1872", "pos": [0.755, 0.86], "each": 0.5,
               "rows": ["battering rams, chains, windlasses", "24 large iron levers", "108 spades, 103 pickaxes",
                        "88 wheelbarrows, 10 man-carts", "6 horse carts", "MORE THAN 400 FRANCS A DAY"]},
    "note": "Diagram, not to scale"}
segment3 = scene(
    2, camera_bbox=TROYV, chart={"shore": 1, "wash": 0}, clock_main="1858", mood="calm", hero=False, hold_after=1.6,
    hero_steps=[{"at": "eighteen seventy", "main": "1870", "chip_only": True},
                {"at": "seventy-one", "main": "1871", "chip_only": True},
                {"at": "April", "main": "APRIL 1872", "chip_only": True},
                {"at": "Seventeen", "main": "17 APRIL 1872", "chip_only": True},
                {"at": "By the summer", "main": "JULY 1872", "chip_only": True}],
    cues=[{"type": "dim", "at": "Schliemann", "level": 0.55, "under_text": True},
          SECTION3,
          sfx("first trench", "stone_work", 0.35),
          sfx("real digging", "stone_work", 0.45),
          sfx("moved by", "stone_work", 0.5)])

# ------------------------------------------------------------------ segment 4: Through the ruins
# Script rows 3:04-4:16. The cut deepens; the building "standing as it were in mid air" is pulled down (T08d); June
# 1872: a wall of earth buries two men, both cut out alive (T08c); the new plan: one trench, 98 ft (~30 m) across the
# top, down to the rock (T08c, T06), ~17 m deep (T07), against the terrace plan (79 m, T08a); "more than 130,000 cubic
# yards of debris" (1 March 1873, T08e; ~100,000 m3); what was inside the cut shows as ghosts and fades (T10); 1878-79
# and 1882, deeper still (T09).
SECTION4 = {
    "type": "diagram", "kind": "mound_section", "at": -1.6, "layers": LAYERS, "split": {"VII": ["VIIa", "VIIb"]},
    "prebuilt": True, "cut_in": True,
    "trench": dict(TRENCH, label=None, f0=0.30,
                   dig=[{"step": "way", "f": 0.50, "dur": 1.8}, {"step": "uncover", "f": 0.72, "dur": 1.8},
                        {"step": "carried", "f": 0.86, "dur": 2.4}, {"step": "y1878", "f": 0.93, "dur": 1.4},
                        {"step": "y1882", "f": 1.0, "dur": 1.4}]),
    "steps": {"t0": -1.6, "way": "things", "uncover": "uncovered", "building": "very ancient", "standing": "standing,",
              "down": "pulled down.", "june": "June,", "slip": "gave way", "lived": "Both men lived.",
              "plan": "changed the plan.", "terrace": "Not the whole", "trench": "ninety-eight", "carried": "carried down",
              "deep": "rock,", "march": "By March", "count": "About a hundred", "ghost": "To anyone",
              "never": "never recorded.", "back": "And he came back.", "y1878": "seventy-eight",
              "y1882": "eighty-two"},
    "terrace": dict(TERRACE, step="t0", faint="t0", progress=[{"step": "t0", "p": 0.11, "dur": 0.01}]),
    "pillar": {"x": 0.42, "w": 0.08, "top": 0.42, "appear": "building", "glow": "standing", "crumble": "down",
               "gone": "june"},
    "slip": {"show": "june", "step": "slip", "back": "lived", "side": "right", "until": "plan"},
    "chips": [{"step": "terrace", "text": "TERRACE PLAN: 79 m WIDE", "pos": [0.755, 0.76], "color": "#8A6A1E",
               "until": "march"},
              {"step": "trench", "text": "ONE TRENCH: 98 FT (~30 m)\nACROSS THE TOP", "pos": [0.755, 0.62],
               "until": "march"},
              {"step": "deep", "text": "~17 m DEEP, DOWN TO THE ROCK", "pos": [0.755, 0.48], "until": "march"}],
    "counters": [{"step": "count", "to": 100000, "dur": 2.0, "round": 1000, "fmt": "~{:,.0f} m\u00b3",
                  "sub": "of the hill removed\nby March 1873", "pos": [0.755, 0.56], "until": "back"}],
    "ghost": {"step": "ghost", "until": "never"},
    "note": "Diagram, not to scale"}
segment4 = scene(
    3, camera_bbox=TROYV, chart={"shore": 1, "wash": 0}, clock_main="MAY 1872", mood="battle", hero=False,
    hold_after=1.6,
    hero_steps=[{"at": "June,", "main": "JUNE 1872", "chip_only": True},
                {"at": "March", "main": "MARCH 1873", "chip_only": True},
                {"at": "seventy-eight", "main": "1878-79", "chip_only": True},
                {"at": "eighty-two", "main": "1882", "chip_only": True}],
    cues=[{"type": "dim", "at": -1.6, "level": 0.55, "under_text": True},
          SECTION4,
          sfx("things", "stone_work", 0.45),
          {"type": "title", "at": "standing,", "text": "\u201cstanding as it were in mid air\u201d", "size": 50,
           "sub": "Heinrich Schliemann, 23 May 1872", "pos": [0.5, 0.86], "until": "June,"},
          sfx("pulled down.", "wall_collapse", 0.5),
          sfx("gave way", "wall_collapse", 0.7),
          sfx("carried down", "stone_work", 0.5),
          {"type": "title", "at": "pulled down#2", "text": "\u201cmore than 130,000 cubic yards of debris\u201d",
           "size": 50, "sub": "Heinrich Schliemann, 1 March 1873", "pos": [0.5, 0.86], "until": "Debris,"},
          sfx("seventy-eight", "stone_work", 0.45),
          sfx("eighty-two", "stone_work", 0.5)])

# ------------------------------------------------------------------ segment 5: Why the bottom?
# Script rows 4:16-5:22. His aim, "the primary soil" (5 Apr 1872, T08g); the Greek and Roman city on top (T16); the
# burnt slag at about 9 m he took for the burning of Troy (T08f: his reading; lit on the band he meant, Troy II, the
# section not to scale); "I could swear ..." (18 Jun 1872, T08g); old walls and a gate, his "Tower of Ilion" (T06);
# Priam's Treasure, 1873, in the Troy II level (T14, findspot approx.); Sophia was in Athens (T14).
SECTION5 = {
    "type": "diagram", "kind": "mound_section", "at": -1.6, "layers": LAYERS, "split": {"VII": ["VIIa", "VIIb"]},
    "prebuilt": True, "cut_in": True, "trench": dict(TRENCH, label=None),
    "steps": {"t0": -1.6, "top": "Greek", "aim": "down near", "burnt": "burnt slag.", "walls": "old walls",
              "tower": "Tower", "treasure": "hoard", "sophia": "She was not"},
    "terrace": dict(TERRACE, step="t0", faint="t0", progress=[{"step": "t0", "p": 0.11, "dur": 0.01}]),
    "callouts": [{"step": "top", "band": "IX", "title": "GREEK AND ROMAN ILION", "sub": "the city on top",
                  "until": "burnt"},
                 {"step": "burnt", "band": "II", "title": "BURNT LAYER, ~9 m DOWN", "color": "#F08A4B",
                  "sub": "his reading: the burning of Troy", "until": "walls"},
                 {"step": "tower", "band": "II", "title": "TROY II", "color": RED,
                  "sub": "his \"Tower of Ilion\": walls and a gate"}],
    "arrow": {"step": "aim", "label": "HIS AIM: THE BOTTOM", "until": "burnt"},
    "light": [{"step": "burnt", "band": "II", "color": "#E8602C", "mark": "scorch", "until": "walls"},
              {"step": "walls", "band": "II", "color": RED, "mark": "walls"}],
    "markers": [{"step": "treasure", "band": "II", "x": 0.10}],
    "chips": [{"step": "treasure", "text": "PRIAM'S TREASURE, 1873\nIN TROY II (FINDSPOT APPROX.)", "pos": [0.755, 0.50],
               "color": "#8A6A1E"},
              {"step": "sophia", "text": "SOPHIA WAS IN ATHENS", "pos": [0.755, 0.64], "color": "#4A5563"}],
    "note": "Diagram, not to scale"}
segment5 = scene(
    4, camera_bbox=TROYV, chart={"shore": 1, "wash": 0}, clock_main="1872", mood="calm", hero=False, hold_after=1.8,
    hero_steps=[{"at": "June", "main": "JUNE 1872", "chip_only": True},
                {"at": "eighteen seventy-three", "main": "1873", "chip_only": True}],
    cues=[{"type": "dim", "at": -1.6, "level": 0.55, "under_text": True},
          SECTION5,
          {"type": "title", "at": "Why dig", "text": "\u201cIt is above all things necessary for me to reach the "
           "primary soil\u201d", "size": 44, "sub": "Heinrich Schliemann, 5 April 1872", "pos": [0.5, 0.875],
           "until": "About nine"},
          sfx("burnt slag.", "fire_large", 0.25),
          {"type": "title", "at": "I could swear", "text": "\u201cI could swear that \u2026 I am among the ruins of "
           "the Homeric Troy\u201d", "size": 44, "sub": "Heinrich Schliemann, 18 June 1872", "pos": [0.5, 0.875],
           "until": "Every find"},
          sfx("hoard", "ui_hit", 0.5)])

# ------------------------------------------------------------------ segment 6: Too deep (Gate 3b pilot)
# Script rows 4:45-5:59. Dörpfeld joins (1882, T11-T12; photograph, public domain) and reads the hill layer by layer:
# the section's bands draw one by one, then name themselves I-IX (T15, T16). Troy II lights red, Schliemann's
# "Homer's Troy" (T17); a bracket up to Troy VI: about 1,000 years. The overlay moment: Troy VI lights gold with a
# crack (about 1300 BC, earthquake likely, T18a), Troy VIIa above it with scorch marks (about 1180 BC, signs of
# attack, T18a), everything else dims; the Troy VI wall (sloping limestone, over 9 m high, T19); the trench's red
# edge glows where it passes the gold bands (T12a: "overlooked"); DUG TOO DEEP (the thumbnail's words, #90).
SECTION = {
    "type": "diagram", "kind": "mound_section", "at": "architect", "layers": LAYERS, "split": {"VII": ["VIIa", "VIIb"]},
    "trench": TRENCH,
    "steps": {"bands": "layer by", "names": "Nine cities", "oldest": "oldest", "youngest": "youngest",
              "two": "second", "bracket": "thousand years", "six": "Troy Six", "sevena": "Seven A",
              "wall": "sloping", "eyes": "Schliemann's eyes", "glow": "overlooked", "deep": "dug too deep"},
    "portrait": {"img": f"projects/{SLUG}/research/photos/doerpfeld_1910.jpg", "name": "WILHELM DÖRPFELD",
                 "role": "architect, at Troy from 1882", "credit": "public domain (1910)", "until": "names"},
    "callouts": [{"step": "oldest", "band": "I", "title": "TROY I", "sub": "from about 3000 BC", "until": "two"},
                 {"step": "youngest", "band": "IX", "title": "TROY IX", "sub": "Roman Ilion, to about AD 500",
                  "until": "two"},
                 {"step": "two", "band": "II", "title": "TROY II  ~2500-2300 BC", "sub": "Schliemann's \"Homer's Troy\"",
                  "color": RED},
                 {"step": "six", "band": "VI", "title": "TROY VI  ~1300 BC", "sub": "collapse: earthquake likely",
                  "color": GOLD, "dy": -34},
                 {"step": "sevena", "band": "VIIa", "title": "TROY VIIa  ~1180 BC",
                  "sub": "signs of attack: scorch marks", "color": GOLD, "dy": 46}],
    "bracket": {"step": "bracket", "from": "II", "to": "VI", "label": "~1,000 YEARS", "until": "six"},
    "light": [{"step": "two", "band": "II", "color": RED},
              {"step": "six", "band": "VI", "color": GOLD, "mark": "crack", "dim_others": True},
              {"step": "sevena", "band": "VIIa", "color": GOLD, "mark": "scorch", "dim_others": True}],
    "wall": {"step": "wall", "label": "TROY VI WALL\nover 9 m high", "until": "eyes"},
    "glow": {"step": "glow", "bands": ["VI", "VIIa"]},
    "headline": {"step": "deep", "text": "DUG TOO DEEP"},
    "note": "Diagram, not to scale"}
segment6 = scene(
    5, camera_bbox=TROYV, chart={"shore": 1, "wash": 0}, clock_main="1882", clock_note="Troy (Hisarlık), Türkiye",
    mood="calm", hero_until="architect", hold_after=2.4,
    cues=[{"type": "dim", "at": "architect", "level": 0.55, "under_text": True},
          SECTION])


# ------------------------------------------------------------------ segment 7: What is left
# Script rows 6:34-7:35. Back on today's photo of the hill: 1890; the later digs tick (Dörpfeld 1893-94, T12; Blegen
# 1932-38, [W] Troy; Korfmann 1988-2005, T20; since 2014, the Çanakkale team); the lower town south of the citadel
# (T20: about 20-30 ha with the citadel; shape and extent approximate); the trench's line across the hill, ~17 m deep
# (T07); part of the Troy VI wall at the hill's edge (T19; line approximate); a last flash of the old bay (T21, T24);
# the closing line, a slow pull back over the plain, the "Up next" frame for YouTube's end screen.
import math as _m
LOWER_TOWN = [[26.2390 + 0.00352 * _m.cos(a), 39.9536 + 0.00226 * _m.sin(a)]
              for a in [2 * _m.pi * k / 48 for k in range(48)]]          # ~600 x 500 m, about 23 ha (approx.)
WALL_VI = [[26.23852 + 0.00118 * _m.cos(_m.radians(b)), 39.95744 + 0.00088 * _m.sin(_m.radians(b))]
           for b in range(-30, -150, -6)]                                 # an arc along the east and south edge
FINALV = [26.05, 39.888, 26.40, 40.039]        # the plain to the sea, inside the photo
segment7 = scene(
    6, camera_bbox=TROYV, chart={"shore": 1, "wash": 0}, clock_main="1890", mood="calm", hero_until="since.",
    hold_after=18.0,
    camera_cues=[{"at": "Later teams", "bbox": [26.2155, 39.9405, 26.2625, 39.9608], "sec": 2.6},
                 {"at": "But every", "bbox": TROYV, "sec": 2.2},
                 {"at": "The bay", "bbox": PLAIN, "sec": 2.6},
                 {"at": "Schliemann found", "bbox": FINALV, "sec": 6.0}],
    hero_steps=[{"at": 5.0, "main": "1893-94", "sub": "Dörpfeld", "until": 5.7},
                {"at": 5.7, "main": "1932-38", "sub": "Blegen", "until": 6.4},
                {"at": 6.4, "main": "1988-2005", "sub": "Korfmann", "until": 7.1},
                {"at": 7.1, "main": "SINCE 2014", "sub": "excavations continue", "until": "Later teams"},
                {"at": "But every", "main": "TODAY", "chip_only": True}],
    cues=[{"type": "fill", "at": "lower town", "area": LOWER_TOWN, "color": "gold", "alpha": 0.22,
           "until": "But every"},
          {"type": "tag", "at": "lower town", "name": "LOWER TOWN (APPROX.)", "coordinates": [26.2390, 39.9525],
           "color": "gold", "side": "down", "until": "But every"},
          {"type": "tag", "at": "citadel,", "name": "CITADEL", "coordinates": TROY, "color": "slate", "side": "up",
           "until": "But every"},
          {"type": "line", "at": "his trench.", "line": TRENCH_PLAN, "color": "#E0483F", "width": 6.0,
           "draw_sec": 1.0, "until": "The bay"},
          {"type": "note", "at": "seventeen", "text": "about 17 m deep", "coordinates": TRENCH_PLAN[0],
           "offset": [170, 90], "size": 38, "until": "Part of"},
          {"type": "line", "at": "Part of", "line": WALL_VI, "color": "#F2C14E", "width": 5.0, "draw_sec": 1.6,
           "until": "The bay"},
          {"type": "tag", "at": "edge", "name": "TROY VI WALL (APPROX.)", "coordinates": WALL_VI[len(WALL_VI) // 2],
           "color": "gold", "side": "down", "until": "The bay"},
          chart_cue("The bay", 2.0, shore=0, wash=1),
          sfx("The bay", "sea_surf_shore", 0.3),
          chart_cue("fields now.", 2.6, shore=1, wash=0),
          {"type": "tag", "at": "Schliemann found", "name": "TROY", "coordinates": TROY, "color": "red",
           "side": "up"},
          {"type": "endframe", "at": 39.8, "box": [0.08, 0.10, 0.44, 0.46], "header": "UP NEXT"}])   # over the Aegean

# ------------------------------------------------------------------ the film
beats = [segment1, segment2, segment3, segment4, segment5, segment6, segment7]
for b in beats:
    b.setdefault("clock_note", "Troy, Türkiye")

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
print(f"[Story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats) / 60:.1f} min; pilot: segment 6 "
      f"(scene 5, {beats[5]['duration_sec']:.1f} s); placeholders: " +
      ", ".join(str(b["beat_id"]) for b in beats if b.get("_placeholder")))
