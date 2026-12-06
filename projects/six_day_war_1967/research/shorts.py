#!/usr/bin/env python3
"""Three native vertical Shorts for "The Six-Day War, Day by Day" (engine/shorts.py; CLAUDE.md "Shorts").

  hook    the cold open (about 70,000 km² in six days) redrawn for the phone, into 07:45 on 5 June: the jets go
          out low over the sea, then the tanks cross into Sinai; ends on the opening moves (cliffhanger)
  moment  Dayan to Elazar on 9 June ("Can you attack? Then attack.") and the payoff: the 8th Armored and Golani
          Brigades go up the Golan escarpment
  loop    the whole war in about 40 s, new narration lines in the film's voice (Charon); the last line runs into
          the first and the last picture is the 4 June overview, the moment before the first strike, so it repeats
          without a seam

Captions: word timings come from offline faster-whisper on the owner's own recordings, aligned onto the script's
spelling. Hook and moment use the film's own mastered sound.
Loop lines are recorded with research/gemini_tts.py loop (voice Charon) into audio/shorts/loop_XX.wav.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/six_day_war_1967/research/shorts.py [hook,moment,loop]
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

SLUG = "six_day_war_1967"
PROJ = os.path.join("projects", SLUG)
OUT = os.path.join(PROJ, "shorts")
FRAMES = os.path.join(PROJ, "shorts", "_frames")
FILM_TITLE = "The Six-Day War, Day by Day"

# Vertical view per beat (0-based beat index = scene number - 1): centre (x, y) and width in the 1920x1080 frame
FOCUS = {   # centres measured on the Lock 3 previews (previews/preview_beat_NN.png = beat NN-1)
    2: (1060, 480, 1000),     # 4 June: the five front blocks (580-1330 across)
    3: (1200, 420, 900),      # 07:45 the jets from Tel Aviv (1460, 110) out over the sea to Bir Gifgafa (975, 690)
    4: (1150, 500, 1000),     # 07:50 Tal at Rafah (1100, 300), Yoffe (1270, 590), Sharon (1260, 760)
    9: (1000, 420, 1000),     # 06:30 Ammunition Hill (893, 347), the Jordanian block (1150, 340)
    12: (900, 480, 1100),     # the retreat order: four Egyptian blocks and their arrows (330-1390 across)
    13: (1050, 500, 900),     # 7 June the Old City (952, 606), the paratroopers' arrow
    18: (900, 330, 900),      # 8 June the Suez Canal: Tal, Yoffe, Sharon at the canal (700-1200 across)
    19: (900, 520, 900),      # 9 June Dayan's call: the Golan brigades (750-1000 across)
    20: (870, 420, 1000),     # up the escarpment: Golani (470, 436), the 8th Armored arrow, Syrians (980, 515)
    25: (1000, 560, 1000),    # 18:30 ceasefire: the Golan highlight (800-1100 across)
}

SHORTS = {
    "hook": {"kicker": "5 JUNE 1967 · 07:45", "headline": "THE FIRST STRIKE", "accent": ["FIRST"],
             "beats": [(3, None), (4, None)], "cold_open": True,
             "title": "07:45, 5 June 1967: How the Six-Day War Began #shorts"},
    "moment": {"kicker": "GOLAN HEIGHTS · 9 JUNE", "headline": "THEN ATTACK", "accent": ["ATTACK"],
               "beats": [(19, None), (20, None)], "cold_open": False,
               "title": "\"Can You Attack? Then Attack.\" The Golan, 9 June 1967 #shorts"},
}

# Loop: one picture per line; the last picture is the moment just before the first line's (seamless repeat).
# "settled": the line follows a long camera jump between fronts, so its picture is the end of the scene, after the
# camera has landed (in motion it would show open sea or the previous front)
LOOP = {
    "kicker": "5-10 JUNE 1967", "headline": "SIX DAYS IN 40 SECONDS", "accent": ["40"],
    "title": "The Six-Day War in 40 Seconds, on a Map #shorts",
    "lines": [
        (3, "At a quarter to eight on the fifth of June, Israel's jets struck Egypt's airfields."),
        (4, "Minutes later, its tanks crossed into Gaza and Sinai."),
        (9, "In Jerusalem, paratroopers fought for Ammunition Hill.", "settled"),
        (12, "Egypt's commander ordered every unit in Sinai to retreat.", "settled"),
        (13, "On the third day, Israeli troops entered the Old City.", "settled"),
        (18, "On the fourth, they reached the Suez Canal.", "settled"),
        (20, "On the fifth, they climbed the Golan Heights."),
        (25, "On the sixth evening, the ceasefire took hold."),
        (2, "The day before, Israel's cabinet had decided to go to war."),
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
                  "  Description: The full film, day by day on a satellite map, is linked above. "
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
