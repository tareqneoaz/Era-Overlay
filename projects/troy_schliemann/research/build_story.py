"""The Businessman Who Dug Through the Ruins of Troy. Writes story.json.

Built segment by segment through the workflow's gates (brand/PRODUCTION_WORKFLOW.md):
  * approved: title (#88), ledger (#89), thumbnails (#90, #91), spine with Hook A (#92), script revision 2 (#94),
    the locked narration (#95), the music sample (#96)
  * segment 6, "Too deep": the Gate 3b pilot (designed here from research/script.md): the section through the hill,
    the film's visual identity (owner's audit, #93)
  * segments 1-5 and 7: placeholders (camera and map state only) until Gate 3c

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
    "unit_legend": False, "master_bbox": AEGEAN, "minimap_bbox": AEGEAN,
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
        "Commons). Wide views use Natural Earth (public domain) with modern borders."),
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


# ------------------------------------------------------------------ segments 1-5 (placeholders; Gate 3c)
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
segment2 = placeholder(1, "A hill on a plain that was a bay", camera_bbox=PLAIN, clock_main="TODAY", mood="calm")
segment3 = placeholder(2, "The businessman's dig", camera_bbox=TROYV, clock_main="1872", mood="calm")
segment4 = placeholder(3, "Through the ruins", camera_bbox=TROYV, clock_main="1872", mood="calm")
segment5 = placeholder(4, "Why the bottom?", camera_bbox=TROYV, clock_main="1873", mood="calm")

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

# ------------------------------------------------------------------ segment 7 (placeholder; Gate 3c)
segment7 = placeholder(6, "What is left", camera_bbox=TROYV, clock_main="TODAY", mood="calm", hold_after=15.0)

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
