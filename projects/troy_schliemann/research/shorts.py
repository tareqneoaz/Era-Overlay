#!/usr/bin/env python3
"""Two native vertical Shorts for "The Businessman Who Dug Through the Ruins of Troy" (owner, 20 Dec 2026:
"Approve upload text, make both Shorts", DIRECTIONS #102; workflow Gate 5; engine/shorts.py; CLAUDE.md "Shorts").

  hook    the film's own opening (scene 0, 0:00-0:40) redrawn for the phone: Schliemann's "pulled down ... to dig
          still deeper", the businessman, "how does the man who made Troy famous end up destroying so much of it?",
          ending on "at the very bottom" and the film's title: the cliffhanger the film answers
  moment  the nine cities (scene 5, from "The city Schliemann called Homer's Troy..."): Troy II far down, Troy VI
          and VIIa higher in the hill, Dörpfeld's walls, and "He had dug too deep."

No loop Short: it would need new narration lines, which are made only when the owner asks for them.

Both play the film's scenes straight through with the film's own mastered sound; captions come from the take's own
word timings (audio/words/beat_XXX.json), with spoken dates and layers shown as on screen ("eleven eighty BC" ->
"1180 BC", "Troy Six" -> "Troy VI").

Run:  python projects/troy_schliemann/research/shorts.py [hook,moment]
      SHORTS_TEST="hook:5,20,38;moment:3,30" ... draws only those seconds as PNG checks (shorts/test_<name>_<sec>.png)
Drawn vertical frames in shorts/_frames are reused: delete that folder after any change to the story, FOCUS or
the engine.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
from engine import shorts as SH                       # noqa: E402
from engine.sfx_synth import SR                       # noqa: E402
from engine.timeline import LEAD_IN, prepare_story    # noqa: E402

SLUG = "troy_schliemann"
PROJ = os.path.join("projects", SLUG)
OUT = os.path.join(PROJ, "shorts")
FRAMES = os.path.join(OUT, "_frames")
FILM_TITLE = "The Businessman Who Dug Through the Ruins of Troy"   # the owner's title, exactly
SEGMENTS = ["0-0", "1-1", "2-2", "3-3", "4-4", "5-5", "6-6"]

# Both Shorts play inside the section through the hill (a card drawn for the phone frame by engine/mound.py); the
# map behind it is only seen dimmed, so the vertical views are simply centred.
FOCUS = {0: (960, 540, 900), 5: (960, 540, 900)}
CUE_FOCUS = {}

SHORTS = {
    "hook": {"kicker": "TROY · 1872", "headline": "DIGGING THROUGH TROY", "accent": ["TROY"],
             "beat": 0, "start": 0.0, "end": None,
             "title": "The Businessman Who Dug Through Troy #shorts",
             "desc": "How did the man who made Troy famous end up destroying so much of it?"},
    "moment": {"kicker": "TROY · NINE CITIES", "headline": "DUG TOO DEEP", "accent": ["DEEP"],
               "beat": 5, "start": ("city", -0.5), "end": None,
               "title": "Schliemann Dug Too Deep at Troy #shorts",
               "desc": "Nine cities, one on top of another: Schliemann's Troy was the second from the bottom, about a "
                       "thousand years older than the age the stories of the Trojan War describe."},
}

# spoken dates and layers -> as written on screen (the voice is unchanged)
NUMBERS = [(("eighteen", "seventy-two"), "1872"), (("eighteen", "eighty-two"), "1882"),
           (("three", "thousand"), "3000"), (("thirteen", "hundred"), "1300"), (("eleven", "eighty"), "1180"),
           (("troy", "six"), "Troy VI"), (("troy", "six's"), "Troy VI"), (("troy", "two"), "Troy II"),
           (("seven", "a"), "VIIa")]


def film_words(i):
    """The take's words for scene i (seconds from the voice's start), spoken dates joined into numbers."""
    raw = [tuple(w) for w in json.load(open(os.path.join(PROJ, "audio", "words", f"beat_{i:03d}.json")))["words"]]
    out, k = [], 0
    while k < len(raw):
        for pair, num in NUMBERS:
            if k + 1 < len(raw) and tuple(re.sub(r"[^a-z\-']", "", raw[k + j][2].lower()).rstrip("'") for j in (0, 1)) == pair:
                tail = re.sub(r"^[A-Za-z\-]+", "", raw[k + 1][2])           # keep the punctuation ("thirty." -> ".")
                head = raw[k][2][:1]
                out.append((raw[k][0], raw[k + 1][1], num + tail))
                k += 2
                break
        else:
            out.append(raw[k])
            k += 1
    return out


def _dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]))


def beat_starts():
    """Each scene's start on the master film's clock: the film is the segments joined end to end."""
    t, out = 0.0, []
    for tag in SEGMENTS:
        out.append(t)
        t += _dur(os.path.join(PROJ, "previews", f"segment_{tag}.mp4"))
    return out


def _at(bi, start):
    """A point in scene bi in seconds: a number, or (first word of a phrase, offset) on the take's timings."""
    if not isinstance(start, (list, tuple)):
        return float(start)
    word, off = start
    w = next(a for a, b, t in film_words(bi) if t.lower().startswith(word.lower()))
    return LEAD_IN + w + off


def plan(story, name):
    spec = SHORTS[name]
    bi = spec["beat"]
    b = story["beats"][bi]
    dur = float(b["duration_sec"])
    t0 = _at(bi, spec["start"])
    t1 = dur if spec["end"] is None else _at(bi, spec["end"])
    s0 = beat_starts()[bi] + t0
    master = SH.master_audio(os.path.join(PROJ, "output_master.mp4"))
    audio = master[int(s0 * SR):int((s0 + t1 - t0) * SR)].copy()
    if t0 > 0:                                         # a soft start inside the film's sound
        n = int(0.35 * SR)
        audio[:n] *= np.linspace(0, 1, n)[:, None]
    n = int(0.5 * SR)                                  # and a soft end
    audio[-n:] *= np.linspace(1, 0, n)[:, None]
    off = LEAD_IN - t0
    words = [(off + a, off + e, d) for a, e, d in film_words(bi) if off + e > 0]
    picks = [(bi, t0 + k / SH.V_FPS) for k in range(int(round((t1 - t0) * SH.V_FPS)))]
    return spec, audio, words, picks


def vertical_edits(story_v):
    """Changes for the phone frame only (the film is unchanged): none so far."""
    return story_v


def build(name, story, story_v):
    os.makedirs(OUT, exist_ok=True)
    spec, audio, words, picks = plan(story, name)
    test = os.environ.get("SHORTS_TEST", "")
    if test:
        secs = [float(s) for n, s_ in [p.split(":") for p in test.split(";")] if n == name for s in s_.split(",")]
        if not secs:
            return spec, 0.0
        picks = [picks[min(len(picks) - 1, int(s * SH.V_FPS))] for s in secs]
    jobs = SH.frame_jobs(story_v, picks)
    SH.render_vertical_frames(SLUG, story_v, jobs, FRAMES, workers=int(os.environ.get("SHORTS_WORKERS", "2")))
    head = SH.header_png(spec["kicker"], spec["headline"], spec.get("accent", ()))
    end = SH.header_png(spec["kicker"], "FULL FILM LINKED BELOW", ("FULL",))
    if test:
        grad = SH._gradients()
        for s, job in zip(secs, jobs):
            fr = SH.vertical_frame(FRAMES, job)
            cap = None
            cur = [w for w in words if w[0] <= s]
            if cur:
                ch = next((c for c in SH.chunks(words) if c[0][0] <= s <= c[-1][1] + 0.3), None)
                if ch:
                    act = max(i for i, w in enumerate(ch) if w[0] <= s)
                    cap = SH.caption_png(ch, act)
            SH.compose_vertical(fr, head, cap, grad).save(os.path.join(OUT, f"test_{name}_{s:g}.png"))
        return spec, 0.0
    out = os.path.join(OUT, f"short_{name}.mp4")
    total = SH.render_vertical(out, lambda k: SH.vertical_frame(FRAMES, jobs[k]), len(jobs), words, audio, head,
                               end_header=end, tmp_dir=os.path.join(OUT, "_tmp"))
    print(f"[Shorts] {out}  {total:.1f} s")
    return spec, total


def upload_text(results):
    lines = ["ERA OVERLAY (@EraOverlay) - SHORTS UPLOAD: TROY", "=" * 60, "",
             "Drafts for the owner (workflow Gate 5). Link each to the full film with YouTube's \"Related video\" field.",
             ""]
    for name, (spec, total) in results.items():
        lines += [f"short_{name}.mp4  ({total:.0f} s)", f"  Title: {spec['title']}",
                  f"  Related video: {FILM_TITLE} (the full film)",
                  "  Description: " + spec.get("desc", "") + " The full map story is in the film linked above. The section through the hill is a diagram, not to scale; "
                  "contains modified Copernicus Sentinel data 2025. The narration is a synthetic voice designed for "
                  "this channel.",
                  "  AI use: No (as for the full film: code-drawn map, no real person shown or voiced, no realistic "
                  "generated scene; the score is background music).", ""]
    with open(os.path.join(OUT, "shorts_upload.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    which = (sys.argv[1] if len(sys.argv) > 1 else "hook,moment").split(",")
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    prepare_story(story)
    land = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    story_v = vertical_edits(SH.vertical_story(land, FOCUS, cue_focus=CUE_FOCUS))
    results = {name: build(name, story, story_v) for name in which}
    if os.environ.get("SHORTS_TEST"):
        return
    old = os.path.join(OUT, "_results.json")
    prev = json.load(open(old)) if os.path.exists(old) else {}
    prev.update({k: [v[0], v[1]] for k, v in results.items()})
    json.dump(prev, open(old, "w"))
    upload_text({k: (v[0], v[1]) for k, v in prev.items()})


if __name__ == "__main__":
    main()
