"""Siege of Tyre Gate 0 extension demo (workflow Gate 0): the new pieces drawn by the film engine on the drawn sea
chart, with the new siege effects, no narration and no music (a score is approved per film at Gate 3a).
  scene 1  today's photo fades to the chart, the sea floods back, Tyre's walls rise (shoreline time-slider)
  scene 2  the road creeps out from the shore, stones hauled from the old town, the hidden sand bank appears
  scene 3  galleys under oar attack the road head, two towers go up
  scene 4  the fire-ship cutaway card, then the burning ship towed onto the works; the towers char
  scene 5  allied squadrons row in (white), Tyre's ships block the harbour mouths (red)
  scene 6  ships at the south wall, the wall comes down (breach)
  scene 7  sand drifts and piles against the road, the road fattens, the coast morphs to today, the photo returns
The 332 BC coast is PROVISIONAL (research/shorelines.py in the Tyre project) until the owner sends the papers.

    python projects/tyre_demo/research/build_story.py
    python projects/tyre_demo/research/render_demo.py
Map data: projects/tyre_demo/gis is a link to projects/siege_of_tyre_332bc/gis.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from engine.chart import end_state, DEFAULT          # noqa: E402

ISLAND = [35.1958, 33.2716]
MAINLAND = [35.2185, 33.2745]
ROAD_MID = [35.2055, 33.2713]
HEAD = [35.2014, 33.2712]
N_HARB = [35.1978, 33.2772]
S_HARB = [35.1962, 33.2655]
BREACH = [35.1965, 33.2671]
WIDE = [35.170, 33.250, 35.228, 33.290]
CLOSE = [35.186, 33.257, 35.220, 33.285]
HEADV = [35.193, 33.262, 35.215, 33.281]
SOUTHV = [35.181, 33.255, 35.210, 33.279]
TYRE, ALLY = "primary", "secondary"

meta = {
    "title": "Siege of Tyre: Gate 0 demo", "map_style": "chart", "base_mosaic": False, "hud": "clean",
    "captions": False, "timeline_bar": False, "unit_legend": False, "master_bbox": WIDE, "minimap_bbox": WIDE,
    "palette": {"faction_primary_navy": "#C83E3B", "faction_secondary_crimson": "#F5F3EE"},
    "chart": {"states": "shore_states.npz", "stages": ["bc332", "bc332_road", "today"], "today": "chart_today.npz",
              "lines": "shore_lines.json", "island_box": [35.189, 33.2655, 35.2018, 33.2775], "breach": BREACH,
              "drift": [[[35.150, 33.302], [35.178, 33.290], [35.196, 33.281], [35.2045, 33.2728]],
                        [[35.162, 33.250], [35.183, 33.258], [35.198, 33.265], [35.2045, 33.2698]]],
              "haul": [[35.2175, 33.2735], [35.2125, 33.2716]]},
    "loss_note": "Demonstration only. The 332 BC coastline, sand bank and causeway line are provisional "
                 "reconstructions; ships show the kind of vessel, not numbers or exact routes. Today's coast: "
                 "contains modified Copernicus Sentinel data 2026.",
}


def chart_cue(at, dur, **to):
    return {"type": "chart", "at": at, "dur": dur, "to": to}


def galley(path, at, sec, faction, scale=1.0, **kw):
    return dict({"type": "galley", "coordinates": path[0], "path": path, "path_at": at, "path_sec": sec,
                 "faction": faction, "scale": scale}, **kw)


beats = [
    dict(beat_id=1, duration_sec=4.5, camera_bbox=WIDE, chart={"shore": 2, "photo": 1}, clock="TODAY",
         cues=[], sfx=[("sea_surf_shore", 0.0, 0.9), ("gulls_coast", 1.0, 0.7)]),
    dict(beat_id=3, duration_sec=8.0, camera_bbox=WIDE, clock="332 BC",
         cues=[chart_cue(0.4, 1.6, photo=0), chart_cue(1.6, 3.2, shore=0), chart_cue(4.4, 1.4, island=1, walls=1),
               {"type": "tag", "at": 5.2, "name": "TYRE", "coordinates": ISLAND, "color": "red", "side": "up"},
               {"type": "tag", "at": 5.8, "name": "MAINLAND", "coordinates": MAINLAND, "color": "slate", "side": "up"}],
         sfx=[("sea_surf_shore", 0.5, 0.8)]),
    dict(beat_id=3, duration_sec=10.0, camera_bbox=CLOSE,
         cues=[chart_cue(0.6, 1.0, haul=1), chart_cue(0.8, 7.5, road=0.6), chart_cue(4.8, 2.4, bank=1),
               {"type": "note", "at": 5.4, "text": "sand bank, 1–2 m down", "coordinates": [35.2050, 33.2735],
                "offset": [-40, 150], "size": 38}],
         sfx=[("stone_work", 0.4, 1.0), ("splash_heavy", 2.2, 0.8), ("stone_work", 4.6, 0.9),
              ("splash_heavy", 6.8, 0.8), ("sea_surf_shore", 0.0, 0.35)]),
    dict(beat_id=4, duration_sec=9.0, camera_bbox=HEADV,
         cues=[chart_cue(0.3, 2.5, road=0.8, haul=0), chart_cue(3.8, 1.6, towers=1)],
         icons=[galley([[35.1975, 33.2790], [35.2000, 33.2760], [35.2030, 33.2728]], 1.0, 4.0, TYRE),
                galley([[35.1955, 33.2800], [35.1990, 33.2775], [35.2020, 33.2737]], 1.6, 4.0, TYRE),
                galley([[35.1990, 33.2650], [35.2010, 33.2675], [35.2035, 33.2700]], 2.2, 4.0, TYRE)],
         sfx=[("oars_rowing", 0.8, 0.9), ("arrow_volley", 4.6, 0.9), ("tower_creak", 4.0, 0.8),
              ("arrow_volley", 6.6, 0.8), ("stone_work", 0.2, 0.5)]),
    dict(beat_id=5, duration_sec=14.0, camera_bbox=HEADV,
         cues=[{"type": "diagram", "kind": "fireship", "at": 0.3, "until": 6.4, "side": "right"},
               chart_cue(11.0, 2.5, burnt=1)],
         icons=[galley([[35.1945, 33.2795], [35.1985, 33.2765]], 6.6, 3.0, TYRE, scale=0.9),
                dict(galley([[35.1955, 33.2785], [35.1995, 33.2752], [35.2024, 33.2718]], 6.6, 4.2, TYRE),
                     type="fireship", burning_at=7.4, wind=10)],
         fires=[{"coordinates": [35.2012, 33.2716], "size": 1.0, "wind": 20, "smoke": "black", "cue": 10.8,
                 "persist": False}],
         sfx=[("tower_creak", 0.5, 0.6), ("oars_rowing", 6.4, 0.8), ("fire_large", 7.4, 0.8),
              ("fire_large", 10.6, 1.0), ("battle_shouts_distant", 11.0, 0.6), ("splash_heavy", 11.8, 0.6)]),
    dict(beat_id=6, duration_sec=10.0, camera_bbox=WIDE,
         cues=[{"type": "number", "at": 5.5, "count_to": 200, "count_sec": 1.4, "fmt": "more than {:,.0f}",
                "sub": "ships with Alexander", "pos": [0.78, 0.70]}],
         icons=[galley([[35.180, 33.300], [35.186, 33.289], [35.190, 33.282]], 0.5, 5.0, ALLY, scale=0.8),
                galley([[35.172, 33.298], [35.178, 33.287], [35.183, 33.280]], 0.9, 5.0, ALLY, scale=0.8),
                galley([[35.166, 33.293], [35.172, 33.282], [35.178, 33.276]], 1.3, 5.0, ALLY, scale=0.8),
                galley([[35.168, 33.248], [35.176, 33.256], [35.183, 33.262]], 1.0, 5.0, ALLY, scale=0.8),
                galley([[35.160, 33.252], [35.170, 33.260], [35.178, 33.266]], 1.6, 5.0, ALLY, scale=0.8),
                dict(galley([N_HARB, N_HARB], 0, 1, TYRE, scale=0.8), heading=90),
                dict(galley([S_HARB, S_HARB], 0, 1, TYRE, scale=0.8), heading=-90)],
         sfx=[("oars_rowing", 0.4, 0.9), ("oars_rowing", 4.0, 0.7), ("chain_rattle", 7.0, 0.8),
              ("sea_surf_shore", 0.0, 0.4)]),
    dict(beat_id=7, duration_sec=10.0, camera_bbox=SOUTHV,
         cues=[chart_cue(4.6, 1.4, breach=1),
               {"type": "tag", "at": 5.6, "name": "BREACH", "coordinates": BREACH, "color": "red", "side": "down"}],
         icons=[dict(galley([[35.1950, 33.2618], [35.1958, 33.2648]], 0.4, 3.0, ALLY), rowing=True),
                dict(galley([[35.1985, 33.2615], [35.1978, 33.2647]], 0.8, 3.0, ALLY), rowing=True)],
         sfx=[("oars_rowing", 0.2, 0.7), ("battering_ram", 2.6, 1.0), ("wall_collapse", 4.6, 1.1),
              ("melee_ancient", 6.6, 0.9), ("battle_shouts_distant", 6.2, 0.7), ("catapult_release", 1.6, 0.7)]),
    dict(beat_id=8, duration_sec=11.0, camera_bbox=WIDE,
         cues=[chart_cue(0.3, 1.2, drift=1, island=0.5, walls=0, towers=0, haul=0, burnt=0, road=1),
               chart_cue(1.8, 3.4, road_w=2.4), chart_cue(5.0, 5.0, shore=2), chart_cue(9.6, 1.0, drift=0)],
         sfx=[("sea_surf_shore", 0.0, 0.8), ("wind_open", 2.0, 0.4), ("sea_surf_shore", 7.0, 0.7)]),
    dict(beat_id=9, duration_sec=6.0, camera_bbox=WIDE, clock="TODAY",
         cues=[chart_cue(0.0, 2.2, photo=1, island=0),
               {"type": "tag", "at": 2.6, "name": "TYRE TODAY", "coordinates": [35.2040, 33.2720], "color": "slate",
                "side": "up"}],
         sfx=[("gulls_coast", 0.0, 0.8), ("sea_surf_shore", 1.5, 0.6)]),
]
# Every time above is seconds into the scene. The engine times word cues from the end of the clock's lead-in
# (engine/timeline.LEAD_IN), so numeric cue times are stored relative to it; ship paths and fires stay in scene seconds.
from engine.timeline import LEAD_IN                 # noqa: E402
for b in beats:
    b["datetime"] = "1900-01-01"                     # one fixed moment: the clock never runs (labels say 332 BC)
    for c in b.get("cues", []):
        for k in ("at", "until"):
            if isinstance(c.get(k), (int, float)):
                c[k] = round(c[k] - LEAD_IN, 3)
    for f in b.get("fires", []):
        if isinstance(f.get("cue"), (int, float)):
            f["cue"] = round(f["cue"] - LEAD_IN, 3)
last = None
for b in beats:                                      # the big date only when the moment changes, else the chip
    b["clock_main"] = b.pop("clock", last)
    b["clock_note"] = "Tyre, Lebanon" if b["clock_main"] == "TODAY" else "Tyre, an island off the coast"
    if b["clock_main"] == last:
        b["hero"] = False
    last = b["clock_main"]
# each scene starts where the one before ended (the shore, road, towers ...)
state = dict(DEFAULT)
for b in beats:
    start = dict(state)
    start.update(b.get("chart", {}))
    b["chart"] = start
    state = end_state(b)
    b["chart"] = {k: round(float(v), 3) for k, v in start.items()}
for k, b in enumerate(beats, 1):
    b["beat_id"] = k
story = {"meta": meta, "beats": beats, "settlements": [], "corps": []}
os.makedirs(os.path.join(HERE, ".."), exist_ok=True)
with open(os.path.join(HERE, "..", "story.json"), "w", encoding="utf-8") as f:
    json.dump(story, f, indent=1)
print(f"[Demo story] {len(beats)} scenes, {sum(b['duration_sec'] for b in beats):.0f} s")
