#!/usr/bin/env python3
"""Two native vertical Shorts for "Battle of Thermopylae on the Map: Where Did the Sea Go?" (owner, 19 Dec 2026:
"Make both Shorts"; workflow Gate 5, drafts for the owner; engine/shorts.py; CLAUDE.md "Shorts").

  hook    the film's own opening (scene 1, 0:00-0:41) redrawn for the phone: Herodotus's drowned Persians, today's
          fields at Kolonos Hill, the 4.3 km line to today's sea, "Where did the sea go?", the cores, ending on
          "geologists have drilled down to it" and the film's title: the cliffhanger the film answers
  moment  the coast walking away (scene 5, from "Even so, a narrow strip..."): the strip that survived two thousand
          years, the Sperchios branch of the early 1800s, the four dated coasts 480 BC, 1830, 1876 and today, and
          "THE PLAIN IS ABOUT 200 YEARS OLD"

No loop Short: it would need new narration lines, which are made only when the owner asks for them.

Both play the film's scenes straight through with the film's own mastered sound (score, effects and the locked
narration; no cut inside the score); captions come from the take's own word timings (audio/words/beat_XXX.json),
with spoken dates shown as numbers ("four eighty BC" -> "480 BC"). Every scene is a living explainer scene, so the
vertical frames are drawn one by one (engine/shorts.frame_jobs).

Run:  python projects/thermopylae_480bc/research/shorts.py [hook,moment]
      SHORTS_TEST=hook:5,20,38 ... draws only those seconds as PNG checks (shorts/test_<name>_<sec>.png)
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

SLUG = "thermopylae_480bc"
PROJ = os.path.join("projects", SLUG)
OUT = os.path.join(PROJ, "shorts")
FRAMES = os.path.join(OUT, "_frames")
FILM_TITLE = "Battle of Thermopylae on the Map: Where Did the Sea Go?"   # the owner's title, exactly
SEGMENTS = ["0-0", "1-1", "2-2", "3-3", "4-4", "5-5", "6-6"]

# Vertical view per scene: centre (x, y) and width in the film's 1920x1080 frame; CUE_FOCUS for word camera moves
# {(beat, k): (x, y, w)} in the frame of the k-th cue's view.
FOCUS = {0: (960, 540, 900), 4: (960, 540, 1000)}
CUE_FOCUS = {
    (0, 0): (960, 540, 900),     # "Thermopylae.": Kolonos Hill close
    (0, 1): (960, 560, 980),     # "nearest": Kolonos to today's sea, the 4.3 km line runs up the phone
    (4, 5): (900, 560, 1000),    # "Even so": the strip along the mountain foot
    (4, 6): (960, 540, 1000),    # "Then, early": the Sperchios branch
    (4, 7): (860, 560, 1150),    # "Here it is": the four dated coasts, cliff to today's sea
}

SHORTS = {
    "hook": {"kicker": "THERMOPYLAE · 480 BC", "headline": "WHERE DID THE SEA GO?", "accent": ["SEA"],
             "beat": 0, "start": 0.0, "end": None,
             "title": "Thermopylae: Where Did the Sea Go? #shorts"},
    "moment": {"kicker": "THERMOPYLAE · 480 BC TO TODAY", "headline": "THE SEA WAS HERE", "accent": ["SEA"],
               "beat": 4, "start": ("Even", -0.35), "end": None,
               "title": "The Plain at Thermopylae Is Only About 200 Years Old #shorts"},
}

# spoken dates -> numbers on screen (the voice is unchanged)
NUMBERS = [(("four", "eighty"), "480"), (("eighteen", "thirty"), "1830"), (("eighteen", "seventy-six"), "1876"),
           (("eighteen", "hundreds"), "1800s")]


def film_words(i):
    """The take's words for scene i (seconds from the voice's start), spoken dates joined into numbers."""
    raw = [tuple(w) for w in json.load(open(os.path.join(PROJ, "audio", "words", f"beat_{i:03d}.json")))["words"]]
    out, k = [], 0
    while k < len(raw):
        for pair, num in NUMBERS:
            if k + 1 < len(raw) and tuple(re.sub(r"[^a-z\-]", "", raw[k + j][2].lower()) for j in (0, 1)) == pair:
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
    """Changes for the phone frame only (the film is unchanged): the hook's headline asks "Where did the sea go?",
    so the same question as a title over the map is left out; the moment opens without the fading diagram."""
    b = story_v["beats"][0]
    b["cues"] = [c for c in b["cues"] if not (c.get("type") == "title" and c.get("text") == "Where did the sea go?")]
    # the moment starts on "Even so", where the film's spring-rock card is still fading out: a Short must not open
    # on half a diagram, so the card stays in the film only
    b = story_v["beats"][4]
    b["cues"] = [c for c in b["cues"] if not (c.get("type") == "diagram" and c.get("kind") == "travertine")]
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
    lines = ["ERA OVERLAY (@EraOverlay) - SHORTS UPLOAD: THERMOPYLAE", "=" * 60, "",
             "Drafts for the owner (workflow Gate 5). Link each to the full film with YouTube's \"Related video\" field.",
             ""]
    for name, (spec, total) in results.items():
        lines += [f"short_{name}.mp4  ({total:.0f} s)", f"  Title: {spec['title']}",
                  f"  Related video: {FILM_TITLE} (the full film)",
                  "  Description: Where was the sea at Thermopylae in 480 BC, and where did it go? The full map story "
                  "is in the film linked above. The 480 BC, 1830 and 1876 coasts are approximate reconstructions "
                  "after Kraft et al. (1987); contains modified Copernicus Sentinel data 2025; rivers (c) "
                  "OpenStreetMap contributors. The narration is a synthetic voice designed for this channel.",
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
