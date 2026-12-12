#!/usr/bin/env python3
"""Three native vertical Shorts for "Pearl Harbor 1941: Why Japan Struck — and Why the Gamble Failed"
(hybrid look; engine/shorts.py; CLAUDE.md "Shorts"; workflow Gate 5, drafts for the owner).

  hook    the film's own opening, redrawn for the phone: Battleship Row burning in motion, the airfields, 2,403
          killed, then the three questions ("Why? What for? How did it fail?"): the cliffhanger the film answers
  moment  what Japan missed: the three carriers were not in the harbor, why that mattered, and the shipyard, the
          submarine base and the fuel tanks that survived (scenes 31-33, played straight through, so the score never
          jumps)
  loop    the whole story in about 47 s, in the owner's own recorded loop lines (audio/import/loop_01..10.wav,
          voice lock); the last line ("It had begun when Japan marched into southern Indochina") plays the
          Indochina scene up to the very frame where the first line's picture starts, and the score's next seconds
          are crossfaded into its start, so the Short repeats without a seam

Every scene is a living hybrid scene, so the vertical frames are drawn one by one to the end of each scene
(aircraft, fires, sinking ships and word cues keep moving; engine/shorts.frame_jobs). Captions: hook and moment use
the word timings of the owner's take (audio/words/beat_XXX.json, the film's own); the loop lines are timed with
offline faster-whisper and shown in the script's spelling. Hook and moment use the film's mastered sound; the loop
runs over the owner-approved segment 2 score (the embargo and the plan, where the loop begins).

Run from the studio folder:  .venv\\Scripts\\python.exe projects/pearl_harbor_1941_v2/research/shorts.py [hook,moment,loop]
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
from engine.sfx_synth import SR                       # noqa: E402
from engine.timeline import LEAD_IN, prepare_story    # noqa: E402

SLUG = "pearl_harbor_1941_v2"
PROJ = os.path.join("projects", SLUG)
OUT = os.path.join(PROJ, "shorts")
FRAMES = os.path.join(PROJ, "shorts", "_frames")
FILM_TITLE = "Pearl Harbor 1941: Why Japan Struck — and Why the Gamble Failed"   # the owner's title, exactly
LOOP_SCORE = os.path.join(PROJ, "audio", "music", "sample_1.mp3")              # segment 2 score (approved)

# Vertical view per scene (story beat index): centre (x, y) and width in the film's 1920x1080 frame.
# CUE_FOCUS: the same for a word-timed camera move, {(beat, k): ...} in the frame of the k-th cue's view.
FOCUS = {
    0: (960, 560, 980),       # Battleship Row from low: the burning row fills the phone
    1: (960, 560, 980),       # same view, the questions over it
    5: (620, 560, 900),       # southern Indochina (the tag), Japan's move south
    9: (330, 640, 900),       # the plan: Southeast Asia's resources (the camera crosses to Pearl Harbor, below)
    15: (1180, 470, 1000),    # Opana radar on the north shore, the blip to the north
    18: (960, 540, 960),      # the first wave over Oahu
    21: (960, 560, 900),      # Battleship Row: the Arizona
    31: (560, 560, 1050),     # Pearl Harbor, Enterprise and Lexington (approximate positions) to the west
    32: (560, 560, 1050),     # Enterprise and Lexington (Saratoga's tag and ring left out, below)
    33: (960, 540, 900),      # the shipyard, submarine base and tank farms
    36: (960, 560, 900),      # six of eight: the ledger
    47: (420, 520, 900),      # the gamble: Japan (the ring on "time")
}
CUE_FOCUS = {
    (0, 0): (980, 540, 1000),   # "Aircraft": the island and its airfields
    (5, 0): (900, 560, 1100),   # "United": the region, Japan to the Dutch East Indies
    (31, 1): (1600, 500, 1050),  # "Saratoga" (second time): the camera crosses to San Diego
}


def vertical_edits(story_v, story_land):
    """Changes for the narrow phone frame only (the film is unchanged).
    Scene 9: Southeast Asia and Pearl Harbor do not fit one phone frame, so the camera crosses to Pearl Harbor
    on "military" (where the film rings it). Scenes 31-32: San Diego is far east of the other carriers, so
    Saratoga's tag and ring are left out where it would be off screen; in scene 31 its second tag lands when
    the camera crosses to San Diego on "Saratoga"."""
    b9 = story_v["beats"][9]
    b9["camera_cues"] = [{"at": "military", "bbox": SH._vbox(story_land["beats"][9]["camera_bbox"], 1434, 560, 900),
                          "sec": 1.4}]
    for i, drop in ((31, lambda c: c.get("type") == "tag" and c.get("at") == "Saratoga"),
                    (32, lambda c: "Saratoga" in c.get("name", "") or c.get("coordinates") == [242.835, 32.7157])):
        story_v["beats"][i]["cues"] = [c for c in story_v["beats"][i]["cues"] if not drop(c)]
    return story_v

SHORTS = {
    "hook": {"kicker": "7 DECEMBER 1941 · PEARL HARBOR", "headline": "WHY DID JAPAN STRIKE?", "accent": ["WHY"],
             "beats": [0, 1], "skip": 0.6,
             "title": "Pearl Harbor: Why Did Japan Strike? #shorts"},
    "moment": {"kicker": "PEARL HARBOR · 7 DECEMBER 1941", "headline": "WHAT JAPAN MISSED", "accent": ["MISSED"],
               "beats": [31, 32, 33], "skip": 0.0,
               "title": "What Japan Missed at Pearl Harbor #shorts"},
}

# Loop: (line, beat, where): the picture is beat `beat` from `start` seconds, or ending at `end` seconds
LOOP = {
    "kicker": "1941 · THE PACIFIC", "headline": "PEARL HARBOR IN 47 SECONDS", "accent": ["47"],
    "title": "Pearl Harbor in 47 Seconds, on a Map #shorts",
    "lines": [
        (1, "In the summer of 1941, America cut off Japan's oil.", 5, {"end": 13.5}),
        (2, "Japan planned to seize Southeast Asia's resources, and to cripple the fleet that could stop it.",
         9, {"end": 13.6}),
        (3, "At 7:02 on a Sunday morning, a radar on Oahu saw a large formation coming.", 15, {"start": 3.0}),
        (4, "At 7:48, the first wave struck.", 18, {"start": 1.2}),
        (5, "The Arizona exploded. 1,177 of her crew were killed.", 21, {"start": 3.0}),
        (6, "But America's carriers were not in the harbor.", 31, {"end": 13.8}),
        (7, "The fuel and the shipyard survived.", 33, {"end": 11.0}),
        (8, "Six of the eight battleships came back.", 36, {"start": 5.6}),
        (9, "The gamble had bought Japan time, not victory.", 47, {"start": 1.0}),
        (10, "It had begun when Japan marched into southern Indochina.", 5, {"before": 1}),
    ],
}


# ------------------------------------------------------------------ captions
def film_words(i):
    """The owner's words for scene i, from the film's own word timings (seconds from the voice's start); numbers
    the transcript split ("2" ",403") are shown whole."""
    out = []
    for a, b, w in json.load(open(os.path.join(PROJ, "audio", "words", f"beat_{i:03d}.json"), encoding="utf-8"))["words"]:
        if out and w[:1] in ",." and w[1:2].isdigit() and out[-1][2][-1:].isdigit():
            out[-1] = (out[-1][0], b, out[-1][2] + w)
        else:
            out.append((a, b, w))
    return out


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
    """The script's own words (on-screen spelling) timed from the recording: words heard identically take their
    timing, the rest (names, numbers) are spread evenly between their matched neighbours."""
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


def _dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]))


def beat_starts(story):
    """Start of each scene on the master film's clock. The film opens in motion (no title or cold open) and is
    joined from segments, so the starts are the rendered scene clips' lengths added up (as research/upload_text.py)."""
    t, out = 0.0, []
    for i in range(len(story["beats"])):
        out.append(t)
        t += _dur(os.path.join(PROJ, "clips", f"clip_{i:03d}.mp4"))
    return out


def voice_at(b):
    return LEAD_IN + float(b.get("tts_pause_before", 0.0))


def picks_for(bi, t0, dur):
    return [(bi, t0 + k / SH.V_FPS) for k in range(int(round(dur * SH.V_FPS)))]


def header_pair(spec):
    head = SH.header_png(spec["kicker"], spec["headline"], spec.get("accent", ()))
    end = SH.header_png(spec["kicker"], "FULL FILM LINKED BELOW", ("FULL",))
    return head, end


# ------------------------------------------------------------------ builders
def plan_hook_or_moment(story, name):
    """Consecutive scenes played straight through with the film's own mastered sound (no cut inside the score)."""
    spec = SHORTS[name]
    starts = beat_starts(story)
    master = SH.master_audio(os.path.join(PROJ, "output_master.mp4"))
    skip = float(spec.get("skip", 0.0))
    first, last = spec["beats"][0], spec["beats"][-1]
    s0 = starts[first] + skip
    s1 = starts[last] + float(story["beats"][last]["duration_sec"])
    audio = master[int(s0 * SR):int(s1 * SR)].copy()
    n = int(0.4 * SR)                                  # a soft start where the Short begins inside the film's sound
    audio[:n] *= np.linspace(0, 1, n)[:, None] if skip > 0 else 1.0
    words, picks, t = [], [], -skip
    for bi in spec["beats"]:
        b = story["beats"][bi]
        dur = float(b["duration_sec"])
        off = t + voice_at(b)
        words += [(off + a, off + e, d) for a, e, d in film_words(bi)]
        t0 = skip if bi == first else 0.0
        picks += picks_for(bi, t0, dur - t0)
        t += dur
    words = [w for w in words if w[1] > 0]
    return spec, audio, words, picks


def plan_loop(story):
    lines = []
    for k, text, bi, where in LOOP["lines"]:
        wav = os.path.join(PROJ, "audio", "import", f"loop_{k:02d}.wav")
        if not os.path.exists(wav):
            raise SystemExit(f"[Shorts] Missing loop line {k}: the owner records it (research/RECORDING.md)")
        lines.append({"mp3": wav, "beat": bi, "text": text, "where": where})
    gap = 0.35
    os.makedirs(os.path.join(OUT, "_tmp"), exist_ok=True)
    audio, offsets, total = SH.loop_mix(lines, gap, os.path.join(PROJ, "audio", "sfx"), os.path.join(OUT, "_tmp"),
                                        score=LOOP_SCORE, score_from=4.0)
    words = []
    for ln, off in zip(lines, offsets):
        words += [(off + a, off + e, d) for a, e, d in script_words(ln["text"], ln["mp3"])]
    ends = list(offsets[1:]) + [total]
    spans = [e - s for s, e in zip(offsets, ends)]
    starts = []
    for ln, d in zip(lines, spans):
        w = ln["where"]
        dur = float(story["beats"][ln["beat"]]["duration_sec"])
        if "start" in w:
            t0 = w["start"]
        elif "end" in w:
            t0 = w["end"] - d
        else:
            t0 = None                                  # "before": ends on the frame where that line's picture starts
        starts.append(None if t0 is None else max(0.0, min(dur - d, t0)))
    for j, ln in enumerate(lines):
        if starts[j] is None:
            k = ln["where"]["before"] - 1
            starts[j] = max(0.0, starts[k] - spans[j])
            assert lines[k]["beat"] == ln["beat"]
    picks = []
    for ln, t0, d in zip(lines, starts, spans):
        picks += picks_for(ln["beat"], t0, d)
    return LOOP, audio, words, picks, total


def build(name, story, story_v):
    os.makedirs(OUT, exist_ok=True)
    if name == "loop":
        spec, audio, words, picks, _ = plan_loop(story)
    else:
        spec, audio, words, picks = plan_hook_or_moment(story, name)
    jobs = SH.frame_jobs(story_v, picks)
    SH.render_vertical_frames(SLUG, story_v, jobs, FRAMES, workers=int(os.environ.get("SHORTS_WORKERS", "3")))
    head, end = header_pair(spec)
    frame_fn = lambda k: SH.vertical_frame(FRAMES, jobs[k])
    out = os.path.join(OUT, f"short_{name}.mp4")
    total = SH.render_vertical(out, frame_fn, len(jobs), words, audio, head, end_header=None if name == "loop" else end,
                               tmp_dir=os.path.join(OUT, "_tmp"))
    print(f"[Shorts] {out}  {total:.1f} s")
    return spec, total


def upload_text(results):
    lines = ["ERA OVERLAY (@EraOverlay) — SHORTS UPLOAD", "=" * 60, "",
             "Approved by the owner, 12 Dec 2026 (workflow Gate 5). Each Short links to the full film with YouTube's",
             "\"Related video\" field.", ""]
    for name, (spec, total) in results.items():
        lines += [f"short_{name}.mp4  ({total:.0f} s)", f"  Title: {spec['title']}",
                  f"  Related video: {FILM_TITLE} (the full film)",
                  "  Description: Why Japan struck Pearl Harbor, and why the gamble failed: the full film is linked "
                  "above. Sources and method notes (aircraft paths and counts are illustrative) are in the full "
                  "film's description.",
                  "  AI use: No (none of YouTube's four cases applies, as for the full film: no real person, no "
                  "altered real footage, an animated map, background music). The full film's description says the "
                  "narration is a synthetic voice.", ""]
    with open(os.path.join(OUT, "shorts_upload.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    which = (sys.argv[1] if len(sys.argv) > 1 else "hook,moment,loop").split(",")
    story = load_story()
    from engine import explainer                       # word cues -> seconds (camera cues need them for timing)
    explainer.resolve(story, PROJ)
    land = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    story_v = vertical_edits(SH.vertical_story(land, FOCUS, cue_focus=CUE_FOCUS), land)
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
