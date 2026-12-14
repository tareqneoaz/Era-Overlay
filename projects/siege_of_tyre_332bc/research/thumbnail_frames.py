"""Clean map frames for the thumbnails (no captions, tags, hero date or chip): the same view of Tyre in 332 BC and
today, drawn by the film's own renderer from the film's own chart states. Story files are only read.
Run: python projects/siege_of_tyre_332bc/research/thumbnail_frames.py [view: lon0,lat0,lon1,lat1]
Writes previews/thumb_then.png and previews/thumb_now.png (1920x1080)."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

VIEW = [35.180, 33.255, 35.226, 33.287]
STATES = {
    "then": dict(shore=0.0, island=1.0, walls=1.0),                       # the island of 332 BC
    "now": dict(shore=2.0, road=1.0, photo=1.0, island=0.0, streets=1.0),  # today: the isthmus, the photo, streets
    "overlay": dict(shore=2.0, photo=1.0),                                 # today's photo, the old strait filled
}


def main(view):
    from engine.renderer import load_palette, render_beat_frame
    from engine.timeline import prepare_story, state_at
    from engine import explainer
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    for name, chart in STATES.items():
        st = copy.deepcopy(story)
        st["meta"]["captions"] = False
        b = st["beats"][-1]
        b["cues"], b["vectors"] = [], []
        if name == "overlay":                  # the strip of sea that is land today (segment 1's fill, same polygon)
            areas = json.load(open(os.path.join(HERE, "areas.json"), encoding="utf-8"))
            b["cues"] = [{"type": "fill", "at": 0.0, "area": areas["strait"], "color": "blue", "alpha_fill": 0.62}]
        b.pop("hero_steps", None)
        b["clock_main"], b["clock_note"] = "", ""
        b["chart"] = dict(chart)
        b["camera_bbox"] = list(view)
        st["beats"][-2]["camera_bbox"] = list(view)
        prepare_story(st)
        explainer.resolve(st, PROJ)
        s = state_at(st, len(st["beats"]) - 1, st["beats"][-2], 1.0, 1.0, since=30.0)
        s["camera_bbox"] = list(view)
        out = os.path.join(PROJ, "previews", f"thumb_{name}.png")
        render_beat_frame(st, s, load_palette(), out, gis_dir=os.path.join(PROJ, "gis"))
        print(out)


if __name__ == "__main__":
    main([float(v) for v in sys.argv[1].split(",")] if len(sys.argv) > 1 else VIEW)
