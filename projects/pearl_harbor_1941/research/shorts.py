#!/usr/bin/env python3
"""Three native vertical Shorts for "Pearl Harbor 1941: Why Japan Struck, and Why the Gamble Failed"
(engine/shorts.py; CLAUDE.md "Shorts").

  hook    the cold open (2,403 Americans killed) redrawn for the phone, into 7:02 a.m.: the Opana radar sees a
          large formation, then 7:48: the air attack begins (cliffhanger)
  moment  what Japan missed: the three carriers were not in harbor, and the fuel, shipyard and submarine base
          survived
  loop    the whole story in about 40 s, new narration lines in the film's voice (Charon); the last line runs into
          the first and the last picture is southern Indochina, the moment before the oil embargo, so it repeats
          without a seam

Captions: word timings come from offline faster-whisper on the owner's own recordings, aligned onto the script's
spelling. Hook and moment use the film's own mastered sound.
Loop lines are recorded with research/gemini_tts.py loop (voice Charon) into audio/shorts/loop_XX.wav.
No attack routes are drawn here either (owner's brief): places, damage markers and photographs only.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/pearl_harbor_1941/research/shorts.py [hook,moment,loop]
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
from engine import shorts as SH                       # noqa: E402
from engine import titles as T                        # noqa: E402
from engine.sfx_synth import SR                       # noqa: E402
from engine.timeline import LEAD_IN, prepare_story    # noqa: E402

SLUG = "pearl_harbor_1941"
PROJ = os.path.join("projects", SLUG)
OUT = os.path.join(PROJ, "shorts")
FRAMES = os.path.join(PROJ, "shorts", "_frames")
FILM_TITLE = "Pearl Harbor 1941: Why Japan Struck, and Why the Gamble Failed"

# Vertical view per beat (0-based beat index = scene number - 1): centre (x, y) and width in the 1920x1080 frame,
# measured on the Lock 3 previews (previews/beat_NN.png = beat NN-1)
FOCUS = {
    4: (860, 440, 900),       # Indochina: the highlight (620-1080 across), both callouts
    5: (900, 440, 1000),      # the embargo: Japan and the Dutch East Indies
    8: (1000, 500, 1200),     # the plan: the Pacific targets
    14: (960, 520, 1000),     # 7:02 Opana radar on Oahu's north shore
    17: (960, 540, 1000),     # 7:48 Oahu: the airfields and the harbour hit
    20: (960, 540, 900),      # Battleship Row: the Arizona stamp
    30: (620, 580, 1000),     # not in harbor: Midway, Lexington, Enterprise, Pearl Harbor (170-1000 across)
    32: (960, 540, 900),      # the tank farms, Navy Yard and submarine base
    35: (960, 540, 900),      # six of eight: the harbour
    46: (980, 480, 1100),     # the gamble: Tokyo to Pearl Harbor; wider runs off the NASA tile (-27.6..67.6 N)
}

SHORTS = {
    "hook": {"kicker": "7 DECEMBER 1941 · 7:02 A.M.", "headline": "THE MISSED WARNING", "accent": ["MISSED"],
             "beats": [(14, None), (17, None)], "cold_open": True,
             "title": "7:02 a.m.: The Radar Warning Before Pearl Harbor #shorts"},
    "moment": {"kicker": "PEARL HARBOR · 7 DECEMBER 1941", "headline": "WHAT JAPAN MISSED", "accent": ["MISSED"],
               "beats": [(30, None), (32, None)], "cold_open": False,
               "title": "The Carriers and Fuel Japan Missed at Pearl Harbor #shorts"},
}

# Loop: one picture per line; the last picture is the moment just before the first line's (seamless repeat).
# "settled": the picture is the end of the scene, after the camera has landed and any chapter title has gone
LOOP = {
    "kicker": "1941 · THE PACIFIC", "headline": "PEARL HARBOR IN 40 SECONDS", "accent": ["40"],
    "title": "Pearl Harbor in 40 Seconds, on a Map #shorts",
    "lines": [
        (5, "In the summer of 1941, America cut off Japan's oil."),
        (8, "Japan planned to seize Southeast Asia's resources, and to cripple the fleet that could stop it."),
        (14, "At 7:02 on a Sunday morning, a radar on Oahu saw a large formation coming."),
        (17, "At 7:48, the first wave struck."),
        (20, "The Arizona exploded. 1,177 of her crew were killed."),
        (30, "But America's carriers were not in the harbor.", "settled"),
        (32, "The fuel and the shipyard survived."),
        (35, "Six of the eight battleships came back.", "settled"),
        (46, "The gamble had bought Japan time, not victory."),
        (4, "It had begun when Japan marched into southern Indochina."),
    ],
}


# ------------------------------------------------------------------ captions from the owner's recordings
_MODEL = []


def whisper_words(path):
    """[(start, end, word)] of a recording, offline faster-whisper base.en (as research/transcribe.py)."""
    from faster_whisper import WhisperModel
    if not _MODEL:
        _MODEL.append(WhisperModel("base.en", device="cpu", compute_type="int8"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = _MODEL[0].transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, beam_size=5)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]


def _key(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def script_words(text, path):
    """The script's own words (on-screen spelling) timed from the recording: words Whisper heard identically take
    its timing, the rest (names, numbers) are spread evenly between their matched neighbours."""
    heard = whisper_words(path)
    disp = text.split()
    sm = difflib.SequenceMatcher(a=[_key(w) for w in disp], b=[_key(w) for _, _, w in heard], autojunk=False)
    times = [None] * len(disp)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            times[a + k] = heard[b + k][:2]
    end = heard[-1][1] if heard else 1.0
    i = 0
    while i < len(disp):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(disp) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i > 0 else (heard[0][0] if heard else 0.0)
        t1 = times[j][0] if j < len(disp) else end
        step = max(0.05, (t1 - t0) / (j - i))
        for k in range(i, j):
            times[k] = (t0 + step * (k - i), t0 + step * (k - i + 1))
        i = j
    return [(a, b, d) for (a, b), d in zip(times, disp)]


# ------------------------------------------------------------------ film timing
def load_story():
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    prepare_story(story)
    return story


def beat_starts(story):
    """Start of each beat on the master film's clock (after the cold open and the opening title)."""
    t = (float(story["meta"].get("hook_sec", 0.0)) if story["meta"].get("hook") else 0.0) + \
        (T.INTRO_SEC if story["meta"].get("opening") else 0.0)
    out = []
    for b in story["beats"]:
        out.append(t)
        t += float(b.get("duration_sec", 5.0))
    return out


def picks_for(bi, t0, dur):
    return [(bi, t0 + k / SH.V_FPS) for k in range(int(round(dur * SH.V_FPS)))]


def header_pair(spec):
    head = SH.header_png(spec["kicker"], spec["headline"], spec.get("accent", ()))
    end = SH.header_png(spec["kicker"], "FULL FILM LINKED BELOW", ("FULL",))
    return head, end


# ------------------------------------------------------------------ builders
def plan_hook_or_moment(story, name):
    spec = SHORTS[name]
    starts = beat_starts(story)
    master = SH.master_audio(os.path.join(PROJ, "output_master.mp4"))
    pieces, words, picks, t = [], [], [], 0.0
    cold = None
    if spec["cold_open"]:
        hook_sec = float(story["meta"]["hook_sec"])
        pieces.append(master[:int(hook_sec * SR)])
        words += [(a + 0.6, b + 0.6, d) for a, b, d in script_words(story["meta"]["hook"]["narration"],
                                                                      story["meta"]["hook_vo"])]
        cold = hook_sec
        t = hook_sec
    for bi, cut in spec["beats"]:
        b = story["beats"][bi]
        dur = float(b["duration_sec"]) if cut is None else cut
        s0 = starts[bi]
        pieces.append(master[int(s0 * SR):int((s0 + dur) * SR)])
        off = t + LEAD_IN + float(b.get("tts_pause_before", 0.0))
        words += [(off + a, off + e, d) for a, e, d in script_words(b["narration_text"], b["vo_file"])]
        picks += picks_for(bi, 0.0, dur)
        t += dur
    return spec, SH.join(pieces), words, picks, cold


def plan_loop(story):
    lines = []
    for k, (bi, text, *opt) in enumerate(LOOP["lines"], 1):
        wav = os.path.join(PROJ, "audio", "shorts", f"loop_{k:02d}.wav")
        if not os.path.exists(wav):
            raise SystemExit(f"[Shorts] Missing loop line {k}: record it first (research/gemini_tts.py loop)")
        lines.append({"mp3": wav, "beat": bi, "text": text, "settled": "settled" in opt})
    gap = 0.35
    os.makedirs(os.path.join(OUT, "_tmp"), exist_ok=True)
    audio, offsets, total = SH.loop_mix(lines, gap, os.path.join(PROJ, "audio", "sfx"), os.path.join(OUT, "_tmp"))
    words, picks = [], []
    for ln, off in zip(lines, offsets):
        words += [(off + a, off + e, d) for a, e, d in script_words(ln["text"], ln["mp3"])]
    ends = list(offsets[1:]) + [total]
    for ln, s, e in zip(lines, offsets, ends):
        b = story["beats"][ln["beat"]]
        t0 = min(LEAD_IN, max(0.0, float(b["duration_sec"]) - (e - s)))   # in motion, after the clock arrives
        if ln["settled"]:
            t0 = max(0.0, float(b["duration_sec"]) - (e - s) - 0.2)          # the end of the scene, camera landed
        picks += picks_for(ln["beat"], t0, e - s)
    return LOOP, audio, words, picks, total


def build(name, story, story_v):
    os.makedirs(OUT, exist_ok=True)
    if name == "loop":
        spec, audio, words, picks, _ = plan_loop(story)
        cold = None
    else:
        spec, audio, words, picks, cold = plan_hook_or_moment(story, name)
    jobs = SH.frame_jobs(story_v, picks)
    SH.render_vertical_frames(SLUG, story_v, jobs, FRAMES, workers=int(os.environ.get("SHORTS_WORKERS", "3")))
    head, end = header_pair(spec)
    cold_frames = []
    if cold:
        first = SH.vertical_frame(FRAMES, jobs[0])
        cold_frames = SH.cold_open_frames(first, story["meta"]["hook"], cold)
    n = len(cold_frames) + len(jobs)
    frame_fn = lambda k: cold_frames[k] if k < len(cold_frames) else SH.vertical_frame(FRAMES, jobs[k - len(cold_frames)])
    out = os.path.join(OUT, f"short_{name}.mp4")
    total = SH.render_vertical(out, frame_fn, n, words, audio, head, end_header=None if name == "loop" else end,
                               tmp_dir=os.path.join(OUT, "_tmp"))
    print(f"[Shorts] {out}  {total:.1f} s")
    return spec, total


def upload_text(results):
    lines = ["ERA OVERLAY (@EraOverlay) — SHORTS UPLOAD", "=" * 60, ""]
    for name, (spec, total) in results.items():
        lines += [f"short_{name}.mp4  ({total:.0f} s)", f"  Title: {spec['title']}",
                  f"  Related video: {FILM_TITLE} (the full film)",
                  "  Description: The full film, on a satellite map with archival photographs, is linked above. "
                  "Sources and method notes are in the full film's description.",
                  "  Altered or synthetic content: Yes (synthetic narrator voice).", ""]
    with open(os.path.join(OUT, "shorts_upload.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    which = (sys.argv[1] if len(sys.argv) > 1 else "hook,moment,loop").split(",")
    story = load_story()
    story_v = SH.vertical_story(json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8")), FOCUS)
    results = {}
    for name in which:
        results[name] = build(name, story, story_v)
    old = os.path.join(OUT, "_results.json")
    prev = json.load(open(old)) if os.path.exists(old) else {}
    prev.update({k: [v[0], v[1]] for k, v in results.items()})
    json.dump(prev, open(old, "w"))
    upload_text({k: (v[0], v[1]) for k, v in prev.items()})


if __name__ == "__main__":
    main()
