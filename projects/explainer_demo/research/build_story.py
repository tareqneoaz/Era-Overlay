"""Explainer-style demo (workflow Gate 0; owner direction 11 Dec 2026: "use best practice from this", with two
map-explainer Shorts). Three scenes of the finished Six-Day War film redrawn in the clean, word-cued look, over the
owner's OWN recorded lines from that film (only read, never changed): the cold open, 07:45 the air strike, 07:50
into Sinai. Same sourced data as the film (projects/six_day_war_1967/research/FACTS.md); only the look changes.

    python projects/explainer_demo/research/build_story.py
    python engine/explainer.py words explainer_demo          # word timings from the owner's recording
    python projects/explainer_demo/research/render_demo.py
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = os.path.join(PROJ, "..", "six_day_war_1967")

film = json.load(open(os.path.join(SRC, "story.json"), encoding="utf-8"))
areas = json.load(open(os.path.join(SRC, "research", "osm", "areas.json"), encoding="utf-8"))
meta = copy.deepcopy(film["meta"])
for k in ("hook", "opening", "closing", "youtube", "hook_vo", "hook_sec"):
    meta.pop(k, None)
meta.update({"title": "Explainer look demo (Six-Day War scenes)", "hud": "clean", "captions": True,
             "timeline_bar": False})

# Places, all from the film's FACTS.md coordinate table
BIR_GIFGAFA = [33.1542, 30.4072]
RAFAH = [34.2586, 31.2725]
KHAN_YUNIS = [34.3031, 31.3444]
UM_KATEF = [34.2558, 30.8389]
SEA_ROUTE = [33.75, 31.80]           # on the film's jet route over the Mediterranean (nominal, as in the film)


def area(name):
    return areas[name]


def centre(name):
    xs, ys = zip(*areas[name])
    return [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2]


# --- 0. Cold open: the film's own hook line, now as the first scene (no counter card; the number lands on the word)
hook = {
    "datetime": "1967-06-11", "clock_main": "5–10 June 1967", "clock_note": "Six days",
    "camera_bbox": [31.2, 28.0, 37.6, 33.7], "beat_id": 1, "hide_losses": True, "mood": "calm",
    "narration_text": film["meta"]["hook"]["narration"],
    "vo_file": film["meta"]["hook_vo"], "duration_sec": 1.6 + 21.0 + 0.9,
    "factions": [], "corps": [], "vectors": [], "markers": [], "callouts": [],
    "cues": [
        {"type": "number", "at": "seventy thousand", "count_to": 70000, "count_sec": 1.4,
         "fmt": "about {:,.0f} km²", "sub": "taken in six days", "pos": [0.5, 0.62], "until": "Sinai"},
        {"type": "fill", "at": "Sinai", "area": area("sinai"), "color": "blue", "label": "Sinai",
         "label_at": [33.75, 29.6], "alpha_fill": 0.5},
        {"type": "fill", "at": "Gaza", "area": area("gaza"), "color": "blue", "alpha_fill": 0.7},
        {"type": "fill", "at": "West Bank", "area": area("west_bank"), "color": "blue", "label": "West Bank",
         "label_at": [35.3, 32.72], "alpha_fill": 0.6},
        {"type": "fill", "at": "East Jerusalem", "area": area("east_jerusalem"), "color": "gold", "alpha_fill": 0.9},
        {"type": "tag", "at": "East Jerusalem", "name": "East Jerusalem", "coordinates": [35.235, 31.78],
         "color": "gold", "side": "left"},
        {"type": "fill", "at": "Golan", "area": area("golan"), "color": "blue", "label": "Golan Heights",
         "label_at": [36.45, 33.05], "alpha_fill": 0.6},
    ],
}

# --- 1. 07:45 the air strike (film beat 3): same route, symbols, locate sequence; the words drive what appears
strike = copy.deepcopy(film["beats"][3])
strike.update({"beat_id": 2, "clock_cut": True, "callouts": [], "stamp": None})
strike["vectors"][0]["cue"] = "flew"
strike["cues"] = [
    {"type": "number", "at": "All but twelve", "text": "ALL BUT 12", "sub": "of nearly 200 jets went in",
     "pos": [0.5, 0.64], "until": "Mediterranean"},
    {"type": "note", "at": "under", "text": "low, under the radar", "coordinates": SEA_ROUTE, "offset": [-40, 150],
     "until": "Among"},
    {"type": "ring", "at": "airfields", "coordinates": BIR_GIFGAFA, "r": 46},
    {"type": "tag", "at": "Bir Gifgafa", "name": "Bir Gifgafa air base", "coordinates": BIR_GIFGAFA, "side": "down"},
]

# --- 2. 07:50 into Sinai (film beat 4): each division's name and arrow arrive when the narrator names it
sinai = copy.deepcopy(film["beats"][4])
sinai.update({"beat_id": 3, "callouts": []})
for v, word in zip(sinai["vectors"], ("attacked", "advanced", "moved on")):
    v["cue"] = word
    v["grow"] = 1.8
sinai["cues"] = [
    {"type": "fill", "at": "Gaza", "area": area("gaza"), "color": "red", "alpha_fill": 0.55, "until": "In the north"},
    {"type": "fill", "at": "Sinai", "area": area("sinai"), "color": "gold", "alpha_fill": 0.3, "until": "In the north"},
    {"type": "label", "at": "Tal's", "corps": "tal"},
    {"type": "tag", "at": "Rafah", "name": "Rafah", "coordinates": RAFAH, "side": "left"},
    {"type": "tag", "at": "Khan Yunis", "name": "Khan Yunis", "coordinates": KHAN_YUNIS, "side": "up"},
    {"type": "label", "at": "Yoffe's", "corps": "yoffe"},
    {"type": "label", "at": "Sharon's", "corps": "sharon"},
    {"type": "ring", "at": "fortified", "coordinates": UM_KATEF, "r": 40},
    {"type": "tag", "at": "Um Katef", "name": "Um Katef", "coordinates": UM_KATEF, "side": "down"},
]

story = {"meta": meta, "settlements": film.get("settlements", []), "beats": [hook, strike, sinai]}
for b in story["beats"]:
    b.pop("tts_input", None)
with open(os.path.join(PROJ, "story.json"), "w", encoding="utf-8") as f:
    json.dump(story, f, indent=1, ensure_ascii=False)
print(f"wrote {os.path.join(PROJ, 'story.json')} ({len(story['beats'])} scenes, "
      f"{sum(b['duration_sec'] for b in story['beats']):.1f} s)")
