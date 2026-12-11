"""Renders the motion library demo reel (workflow Gate 0) through the film engine's own frame and clip workers,
then lays the effects library under it: every aircraft, bomb, torpedo, gun and ship's fate is heard where it
happens (engine/motion_fx.sound_events), over light ambience. No narration and no music (neither is approved for
a demo). Output: projects/motion_demo/motion_demo_reel.mp4

    python projects/motion_demo/research/render_reel.py [--workers 4] [--fps 24]
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import build_full_video as B                                    # noqa: E402
from engine.motion_fx import sound_events                       # noqa: E402
from engine.timeline import LEAD_IN                             # noqa: E402

SLUG = "motion_demo"
SR = 44100
LIB = os.path.join(ROOT, "assets", "sfx")


def _load(eid):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, f"{eid}.mp3"), "-f", "f32le", "-ac", "2",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def _place(buf, clip, at, gain, pan=0.0):
    i0 = int(at * SR)
    if i0 >= len(buf) or i0 < 0:
        return
    n = min(len(clip), len(buf) - i0)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i0:i0 + n, 0] += clip[:n, 0] * gain * l * 1.41
    buf[i0:i0 + n, 1] += clip[:n, 1] * gain * r * 1.41


def _bed(buf, eid, s, e, gain):
    """A looping ambience between s and e seconds, faded in and out."""
    clip = _load(eid)
    t = s
    while t < e:
        seg = clip[:int(min(len(clip) / SR, e - t) * SR)].copy()
        k = len(seg)
        ramp = np.ones(k)
        f = min(k // 4, int(0.8 * SR))
        if f:
            ramp[:f] = np.linspace(0, 1, f)
            ramp[-f:] = np.linspace(1, 0, f)
        _place(buf, seg * ramp[:, None], t, gain)
        t += len(clip) / SR - 0.8


def soundtrack(story, out_wav):
    beats = story["beats"]
    starts = np.concatenate([[0.0], np.cumsum([float(b["duration_sec"]) for b in beats])])
    buf = np.zeros((int(starts[-1] * SR) + SR, 2))
    cache = {}
    for b, s, e in zip(beats, starts[:-1], starts[1:]):
        for cue, at, g, pan in sound_events(b, LEAD_IN):
            if 0 <= at < e - s:
                cache.setdefault(cue, _load(cue))
                _place(buf, cache[cue], s + at, g * 0.9, pan * 0.8)
    _bed(buf, "wind_open", 0, starts[1], 0.25)
    _bed(buf, "harbour_morning", starts[1], starts[5], 0.22)
    _place(buf, _load("air_raid_siren"), starts[1] + 0.5, 0.35)
    _bed(buf, "fire_large", starts[3] + 3.0, starts[-1], 0.28)           # the fires keep burning to the end
    _bed(buf, "wind_open", starts[6], starts[-1], 0.2)
    buf /= max(1.0, np.max(np.abs(buf)) / 0.95)
    import wave
    with wave.open(out_wav, "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--fps", type=int, default=24)
    a = ap.parse_args()
    proj = os.path.join("projects", SLUG)
    story = json.load(open(os.path.join(proj, "story.json"), encoding="utf-8"))
    n = len(story["beats"])
    plans = [B.beat_plan(SLUG, i, a.fps) for i in range(n)]
    tasks = [(SLUG, i, a.fps, -1, 0) for i in range(n)]
    for i, p in enumerate(plans):
        tasks += [(SLUG, i, a.fps, k, min(k + B.CHUNK_FRAMES, p["n_draw"])) for k in range(0, p["n_draw"], B.CHUNK_FRAMES)]
    print(f"[Reel] drawing {sum(p['n_draw'] for p in plans)} frames with {a.workers} workers", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(B.render_frames_chunk, tasks))
        clips = list(pool.map(B.encode_beat_clip, [(SLUG, i, a.fps) for i in range(n)]))
    lst = os.path.join(proj, "clips", "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in clips)
    silent = os.path.join(proj, "clips", "reel_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent],
                   check=True)
    wav = os.path.join(proj, "clips", "reel_fx.wav")
    soundtrack(story, wav)
    out = os.path.join(proj, "motion_demo_reel.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "44100", "-shortest", out], check=True)
    print(f"[Reel] {out}", flush=True)


if __name__ == "__main__":
    main()
