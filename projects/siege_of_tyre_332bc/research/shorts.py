#!/usr/bin/env python3
"""The owner's three vertical Shorts for "Siege of Tyre: How an Island Became Mainland" (owner: "use my Shorts";
publishing pack, "Three Shorts"; recorded by the owner: audio/import/short_1.wav ... short_3.wav, voice lock).

  1  "This City Used to Be an Island"           the island, the road, today's wide neck (scenes 1 and 7)
  2  "The Fire Ship That Stopped Alexander"     the cutaway, the tow, the impact, the towers burning (scene 4)
  3  "The Hidden Sand Under Alexander's Road"   the sand bank under the water, the road following it (scene 7)

Each Short is the film's own scenes redrawn for the phone (engine/shorts.py: same chart, galleys, fire, tags), timed
to the owner's Short recording: every anchor pairs a phrase of the Short with the same moment of the film (its word
timings, audio/words/beat_XXX.json), and the picture between two anchors in the same scene runs at the speed that
lands the second anchor on its word (0.5-2.5x), so the film's word cues fall on the Short's words. A change of scene
is a cut. Captions are the Short's script (publishing pack), timed from the recording with offline faster-whisper.
Sound: the owner's recording over the film's own score part for those scenes (one pass, seam crossfaded), a few
library effects at their words, -14 LUFS.

Run: python projects/siege_of_tyre_332bc/research/shorts.py [1,2,3]   (vertical frames in shorts/_frames are reused:
delete that folder after any change to the story, FOCUS or the engine)
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from engine import shorts as SH                       # noqa: E402
from engine.timeline import LEAD_IN                   # noqa: E402

SLUG = "siege_of_tyre_332bc"
PROJ = os.path.join("projects", SLUG)
OUT = os.path.join(PROJ, "shorts")
FRAMES = os.path.join(OUT, "_frames")
MUSIC = os.path.join(PROJ, "audio", "music")
FILM_TITLE = "Siege of Tyre: How an Island Became Mainland"          # the owner's title, exactly

# Vertical view per scene: centre (x, y) and width in the film's 1920x1080 frame; CUE_FOCUS for word camera moves.
FOCUS = {0: (1150, 540, 820), 3: (1000, 520, 760), 6: (1150, 540, 900)}
CUE_FOCUS = {(6, 0): (1150, 540, 820), (3, 0): (1000, 520, 760), (3, 1): (1150, 540, 900)}

SHORTS = {
    1: {"title": "This City Used to Be an Island #shorts", "kicker": "TYRE · 332 BC", "headline": "IT WAS AN ISLAND",
        "accent": ["ISLAND"], "score": ("sample_0.mp3", 0.0),
        "text": "This city used to be an island. In 332 BC, a strip of sea kept Alexander the Great outside its walls. "
                "So he built a road across it, about sixty metres wide. But look at the land today. It is far wider "
                "than anything his army built. The sea did the rest. The road blocked the drifting sand, so it piled "
                "up on both sides. Year after year, the thin road grew fat.",
        # (Short phrase, film scene, film phrase)
        "anchors": [("This city", 0, "This was"), ("island", 0, "island"), ("In", 0, "and in"),
                    ("strip", 0, "strip"), ("walls", 0, "walls"), ("So", 0, "So he"), ("wide", 0, "wide"),
                    ("But look", 0, "Now look"), ("today", 0, "today#2"),
                    ("It is far", 6, "Then the road"), ("drifting", 6, "drift"), ("both sides", 6, "both sides"),
                    ("Year", 6, "Year"), ("fat", 6, "fat")],
        "sfx": [("island", "sea_surf_shore", 0.35), ("built", "stone_work", 0.4), ("Year", "whoosh_2", 0.3)]},
    2: {"title": "The Fire Ship That Stopped Alexander #shorts", "kicker": "TYRE · 332 BC",
        "headline": "A FLOATING FIRE", "accent": ["FIRE"], "score": ("sample_3.mp3", 0.0),
        "text": "Alexander's towers were working. So the people of Tyre built a floating fire. They took an old horse "
                "transport and packed it with dry twigs, pitch and brimstone. They hung cauldrons of things that burn "
                "from its masts. They weighed down the back, so the front rose high, and waited for the wind. "
                "Warships towed it in, set it alight and drove it onto his road. The crew swam away. The towers burned.",
        "anchors": [("Alexanders towers", 3, "The Tyrians study"), ("so the people", 3, "and they find"),
                    ("They took", 3, "They take"), ("packed", 3, "pack"), ("They hung", 3, "From its"),
                    ("They weighed", 3, "Then they weigh"), ("waited", 3, "They wait"), ("Warships", 3, "Warships"),
                    ("set", 3, "set"), ("drove", 3, "drive"), ("The crew", 3, "The crew"),
                    ("The towers burned", 3, "Flames climb")],
        "sfx": [("alight", "fire_large", 0.55), ("drove", "splash_heavy", 0.5), ("swam", "splash_heavy", 0.3),
                ("The towers burned", "tower_creak", 0.45)]},
    3: {"title": "The Hidden Sand Under Alexander's Road #shorts", "kicker": "TYRE · 332 BC",
        "headline": "THE HIDDEN SAND", "accent": ["SAND"], "score": ("sample_0.mp3", 0.0),
        "text": "How do you build a road across the sea? Alexander had help hidden under the water. The island of Tyre "
                "broke the force of the waves. In the calm water behind it, sand slowly settled. By his time, a bank "
                "of sand reached out under the surface, only a metre or two down. Much of his road could follow it. "
                "The sea had started the job long before he arrived.",
        "anchors": [("How do", 6, "And now the sea"), ("Alexander had", 6, "Long before"), ("The island", 6, "this island"),
                    ("waves", 6, "waves"), ("In the calm", 6, "in the calm"), ("settled", 6, "settled"),
                    ("By his", 6, "By his"), ("only", 6, "only"), ("Much", 6, "Much"), ("follow", 6, "follow"),
                    ("The sea had", 6, "That is a")],
        "sfx": [("waves", "sea_surf_shore", 0.4), ("follow", "stone_work", 0.35)]},
}
RATE = (0.5, 2.5)


def _key(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def find(words, phrase):
    """Start time of `phrase` in [(start, end, word)]: exact tokens, the last one may be a prefix; 'phrase#2' = the
    second occurrence."""
    phrase, _, nth = phrase.partition("#")
    toks = [_key(t) for t in phrase.split()]
    keys = [_key(w[2]) for w in words]
    hits = [i for i in range(len(keys) - len(toks) + 1)
            if keys[i:i + len(toks) - 1] == toks[:-1] and keys[i + len(toks) - 1].startswith(toks[-1])]
    if not hits:
        raise SystemExit(f"[Shorts] '{phrase}' not found")
    return words[hits[int(nth or 1) - 1]][0]


def film_words(i):
    return [tuple(w) for w in json.load(open(os.path.join(PROJ, "audio", "words", f"beat_{i + 1:03d}.json"),
                                             encoding="utf-8"))["words"]]


_MODEL = []


def whisper_words(path):
    from faster_whisper import WhisperModel
    if not _MODEL:
        _MODEL.append(WhisperModel("base.en", device="cpu", compute_type="int8"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = _MODEL[0].transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, beam_size=5)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]


def script_words(text, heard):
    """The script's words (on-screen spelling) timed from the recording; unmatched words spread between neighbours."""
    disp = text.split()
    sm = difflib.SequenceMatcher(a=[_key(w) for w in disp], b=[_key(w) for _, _, w in heard], autojunk=False)
    times = [None] * len(disp)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            times[a + k] = heard[b + k][:2]
    end = heard[-1][1]
    i = 0
    while i < len(disp):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(disp) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i > 0 else heard[0][0]
        t1 = times[j][0] if j < len(disp) else end
        step = max(0.05, (t1 - t0) / (j - i))
        for k in range(i, j):
            times[k] = (t0 + step * (k - i), t0 + step * (k - i + 1))
        i = j
    return [(a, b, d) for (a, b), d in zip(times, disp)]


def plan_picks(spec, heard, total):
    """[(scene, second in scene)] per output frame, from the anchors."""
    anchors = []
    for sp, bi, fp in spec["anchors"]:
        anchors.append((find(heard, sp), bi, LEAD_IN + find(film_words(bi), fp)))
    anchors[0] = (0.0, anchors[0][1], anchors[0][2] - anchors[0][0])          # the Short starts on the first frame
    picks, n = [], int(round(total * SH.V_FPS))
    for k in range(n):
        t = k / SH.V_FPS
        j = max(i for i, a in enumerate(anchors) if a[0] <= t)
        ts, bi, tf = anchors[j]
        rate = 1.0
        if j + 1 < len(anchors) and anchors[j + 1][1] == bi:
            rate = float(np.clip((anchors[j + 1][2] - tf) / max(1e-3, anchors[j + 1][0] - ts), *RATE))
        picks.append((bi, max(0.0, tf + (t - ts) * rate)))
    return picks, anchors


def build(k, story_v):
    spec = SHORTS[k]
    wav = os.path.join(PROJ, "audio", "import", f"short_{k}.wav")
    heard = whisper_words(wav)
    words = script_words(spec["text"], heard)
    os.makedirs(os.path.join(OUT, "_tmp"), exist_ok=True)
    sfx = [(name, find(heard, at), gain) for at, name, gain in spec["sfx"]]
    score, frm = spec["score"]
    audio, _, total = SH.loop_mix([{"mp3": wav}], 0.9, os.path.join(PROJ, "audio", "sfx"), os.path.join(OUT, "_tmp"),
                                  sfx=sfx, score=os.path.join(MUSIC, score), score_from=frm)
    picks, anchors = plan_picks(spec, heard, total)
    print(f"[Shorts] {k}: {total:.1f} s; anchors " + ", ".join(f"{a[0]:.1f}->s{a[1] + 1}@{a[2]:.1f}" for a in anchors))
    if os.environ.get("SHORTS_PLAN"):
        return spec, total
    jobs = SH.frame_jobs(story_v, picks)
    SH.render_vertical_frames(SLUG, story_v, jobs, FRAMES, workers=int(os.environ.get("SHORTS_WORKERS", "3")))
    head = SH.header_png(spec["kicker"], spec["headline"], spec.get("accent", ()))
    end = SH.header_png(spec["kicker"], "FULL FILM LINKED BELOW", ("FULL",))
    out = os.path.join(OUT, f"short_{k}.mp4")
    total = SH.render_vertical(out, lambda f: SH.vertical_frame(FRAMES, jobs[f]), len(jobs), words, audio, head,
                               end_header=end, tmp_dir=os.path.join(OUT, "_tmp"))
    print(f"[Shorts] {out}  {total:.1f} s")
    return spec, total


def upload_text(results):
    lines = ["ERA OVERLAY (@EraOverlay) — SHORTS UPLOAD", "=" * 60, "",
             "The owner's three Shorts (publishing pack), in the owner's own recorded voice. Link each to the full film",
             "with YouTube's \"Related video\" field (needs advanced feature access).", ""]
    for k, (spec, total) in sorted(results.items()):
        lines += [f"short_{k}.mp4  ({total:.0f} s)", f"  Title: {spec['title']}",
                  f"  Related video: {FILM_TITLE} (the full film)",
                  "  Description: The full story of the siege, and how the sea finished Alexander's road, is in the "
                  "full film linked above. The 332 BC coastline is an approximate reconstruction; map data © "
                  "OpenStreetMap contributors; contains modified Copernicus Sentinel data 2026.",
                  "  AI use: No (as for the full film: code-drawn maps, no real person shown or voiced, no realistic "
                  "generated scene; the score is background music).", ""]
    with open(os.path.join(OUT, "shorts_upload.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    which = [int(v) for v in (sys.argv[1] if len(sys.argv) > 1 else "1,2,3").split(",")]
    land = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    # the last scene opens on the army marching away ("on toward Egypt"); Short 3 starts there on its own
    # question ("How do you build a road across the sea?"), so the phone version leaves that arrow out
    land["beats"][6]["vectors"] = [v for v in land["beats"][6].get("vectors", []) if v.get("label") != "on toward Egypt"]
    story_v = SH.vertical_story(land, FOCUS, cue_focus=CUE_FOCUS)
    results = {}
    for k in which:
        results[k] = build(k, story_v)
    old = os.path.join(OUT, "_results.json")
    prev = {int(a): b for a, b in json.load(open(old)).items()} if os.path.exists(old) else {}
    prev.update({k: [v[0], v[1]] for k, v in results.items()})
    json.dump(prev, open(old, "w"))
    upload_text({k: (v[0], v[1]) for k, v in prev.items()})


if __name__ == "__main__":
    main()
