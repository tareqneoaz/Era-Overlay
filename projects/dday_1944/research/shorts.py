#!/usr/bin/env python3
"""Three native vertical Shorts for "D-Day, Hour by Hour" (engine/shorts.py; CLAUDE.md "Shorts").

  hook    the cold open redrawn for the phone, into Omaha at H-hour: everything goes wrong, Dog Green is cut to
          pieces; ends on a cliffhanger
  moment  Colonel Taylor's words on Omaha ("two kinds of people are staying on this beach") and the payoff: small
          groups climb the bluffs
  loop    the whole day in about 35 s, new narration lines in the film's voice (Charon); the last line runs into
          the first and the last picture is the fleet at sea the night before, so it repeats without a seam

Captions: word timings come from offline faster-whisper on the owner's own recordings, aligned onto the script's
spelling. Hook and moment use the film's own mastered sound.
Loop lines are recorded with research/gemini_tts.py loop (voice Charon) into audio/shorts/loop_XX.wav.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/dday_1944/research/shorts.py [hook,moment,loop]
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

SLUG = "dday_1944"
PROJ = os.path.join("projects", SLUG)
OUT = os.path.join(PROJ, "shorts")
FRAMES = os.path.join(PROJ, "shorts", "_frames")
FILM_TITLE = "D-Day, Hour by Hour"

# Vertical view per beat (0-based beat index = scene number - 1): centre (x, y) and width in the 1920x1080 frame
FOCUS = {   # centres measured from the beats' unit, stamp and arrow positions (camera_bbox -> 1920x1080 pixels)
    2: (1000, 600, 900),      # 5 June, 22:30: the fleet sails (Portsmouth to the bay)
    3: (800, 560, 900),       # 00:16 Pegasus Bridge (937, 677) and the 716th (506, 347)
    5: (1000, 560, 900),      # 01:00 the 101st (1052, 801) and the 6th Parachute Regt behind Utah
    11: (800, 560, 1000),     # 06:30 Utah: 4th Division (1047, 350), the 82nd (484, 344), the 101st inland
    12: (1045, 590, 800),     # 06:30 Omaha: the 1st & 29th (1129, 481), the 352nd (960, 706)
    13: (1045, 590, 800),     # 06:45 Dog Green
    17: (1020, 420, 900),     # 07:45 Juno (775, 255), the British 3rd (1267, 488)
    18: (1045, 590, 800),     # 08:15 Taylor on Omaha, portrait at (1129, 424)
    19: (1070, 620, 800),     # 09:00 up the bluffs
    25: (1020, 480, 1000),    # 16:30 the 21st Panzer counter-attack (748-1289 across)
    28: (960, 620, 1640),     # midnight: five beachheads (278-1549 across, plus the Sword grid east of its centre)
}

SHORTS = {
    "hook": {"kicker": "6 JUNE 1944 · 06:30", "headline": "OMAHA BEACH", "accent": ["OMAHA"],
             "beats": [(12, None), (13, None)], "cold_open": True,
             "title": "Omaha Beach, the First Minutes, on a Map #shorts"},
    "moment": {"kicker": "OMAHA · 08:15", "headline": "TWO KINDS OF PEOPLE", "accent": ["TWO"],
               "beats": [(18, None), (19, None)], "cold_open": False,
               "title": "\"Two Kinds of People Are Staying on This Beach\" #shorts"},
}

# Loop: one picture per line; the last picture is the moment just before the first line's (seamless repeat)
LOOP = {
    "kicker": "6 JUNE 1944", "headline": "D-DAY IN 40 SECONDS", "accent": ["40"],
    "title": "D-Day in 40 Seconds, on a Map #shorts",
    "lines": [
        (3, "Sixteen minutes after midnight, British gliders landed beside a bridge in Normandy."),
        (5, "Then American paratroopers jumped into the dark, scattered by cloud and flak."),
        (11, "At half past six, the first Americans landed at Utah."),
        (12, "At Omaha, the bombs had missed, and most of the swimming tanks sank."),
        (17, "The British and Canadians came ashore at Gold, Juno and Sword."),
        (25, "In the late afternoon, German tanks drove for the sea."),
        (28, "By midnight, all five beachheads were held."),
        (2, "It all began the night before."),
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
    for k, (bi, text) in enumerate(LOOP["lines"], 1):
        wav = os.path.join(PROJ, "audio", "shorts", f"loop_{k:02d}.wav")
        if not os.path.exists(wav):
            raise SystemExit(f"[Shorts] Missing loop line {k}: record it first (research/gemini_tts.py loop)")
        lines.append({"mp3": wav, "beat": bi, "text": text})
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
                  "  Description: The full film, hour by hour on a satellite map, is linked above. "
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
