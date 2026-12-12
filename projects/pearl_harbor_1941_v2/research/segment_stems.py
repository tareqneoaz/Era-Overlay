"""Mix every segment's sound again as stems for the film join (no picture work).

Each segment is mixed exactly as engine/segment_render.py does (same score part, same story), but the score keeps
running across the segment's edges (it fades in only at the film's start) and runs 1.5 s past the end, and the
score and everything else are saved as audio/segment_<tag>_music.npy and _rest.npy. research/rough_cut.py then
crossfades the score across each join, so the music never dips between segments (owner rule, 6 Dec 2026).
Run: python projects/pearl_harbor_1941_v2/research/segment_stems.py
"""
import copy
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import build_full_video as B                                      # noqa: E402
from engine.segment_render import _range                          # noqa: E402
from engine.sound_design import build_soundtrack                  # noqa: E402
from engine.timeline import LEAD_IN                               # noqa: E402

SLUG = "pearl_harbor_1941_v2"
PROJ = os.path.join("projects", SLUG)
MUSIC = os.path.join(PROJ, "audio", "music")
# the score part each segment was rendered with (research/music.json; segment 4 = the pilot's approved score)
SEGMENTS = [("0-2", "sample_0.mp3"), ("3-11", "sample_1.mp3"), ("12-17", "sample_2.mp3"),
            ("18-26", "segment4_score.mp3"), ("27-30", "sample_4.mp3"), ("31-35", "sample_5.mp3"),
            ("36-40", "sample_6.mp3"), ("41-47", "segment8_score.mp3")]


def travels(p, q):
    wa, wb = p[2] - p[0], q[2] - q[0]
    return abs(wa - wb) / max(wa, wb) > 0.10 or max(abs(p[0] - q[0]), abs(p[2] - q[2])) / max(wa, wb) > 0.10


def main(only=None):
    with open(os.path.join(PROJ, "story.json"), encoding="utf-8") as f:
        story = json.load(f)
    B.generate_all_sfx(SLUG)
    B.prepare_story(story)
    for tag, score in SEGMENTS:
        if only and tag not in only:
            continue
        idx = _range(tag, len(story["beats"]))
        sub = copy.deepcopy(story)
        sub["beats"] = [sub["beats"][i] for i in idx]
        sub["meta"]["music"] = dict(sub["meta"].get("music") or {}, path=os.path.join(MUSIC, score))
        moving = {k for k, i in enumerate(idx)
                  if travels(B.previous_state(story, i)["camera_bbox"], story["beats"][i]["camera_bbox"])}
        wav = os.path.join(PROJ, "audio", f"segment_{tag}_open.wav")
        build_soundtrack(SLUG, sub, wav, moving_beats=moving, vo_offset=LEAD_IN if story.get("_timeline") else 0.0,
                         music_edges=(idx[0] == 0, False), tail_sec=1.5,
                         stems=os.path.join(PROJ, "audio", f"segment_{tag}"))
        print(f"[Stems] segment {tag} ({score})", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
