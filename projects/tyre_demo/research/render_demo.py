"""Renders the Siege of Tyre Gate 0 demo through the film engine's own frame and clip workers.
Sound: only the effects library (the new siege effects and the approved sea set), placed on the seconds the
pictures use (each scene's `sfx`), a soft whoosh on scene changes. No narration (the owner's voice belongs to the
film) and no music (the score is approved at Gate 3a).

    python projects/tyre_demo/research/render_demo.py [--workers 4] [--fps 30]
    python projects/tyre_demo/research/render_demo.py --test 2:5.5,4:3.0      # single frames (scene:second)
Output: projects/tyre_demo/tyre_demo.mp4
"""
import argparse
import json
import os
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import build_full_video as B                                    # noqa: E402

SLUG = "tyre_demo"
SR = 44100
LIB = os.path.join(ROOT, "assets", "sfx")


def _load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def _place(buf, clip, at, gain, fade_out=0.0):
    i0 = int(at * SR)
    if i0 >= len(buf) or i0 < 0:
        return
    n = min(len(clip), len(buf) - i0)
    c = clip[:n].copy()
    if fade_out > 0:                                   # a clip cut at the scene's end fades instead of stopping
        k = min(n, int(fade_out * SR))
        c[n - k:] *= np.linspace(1, 0, k)[:, None]
    buf[i0:i0 + n] += c * gain


def soundtrack(story, out_wav):
    beats = story["beats"]
    starts = np.concatenate([[0.0], np.cumsum([float(b["duration_sec"]) for b in beats])])
    mix = np.zeros((int(starts[-1] * SR) + SR, 2))
    from engine.sfx_synth import synth_whoosh
    tmp = os.path.join("projects", SLUG, "clips", "sfx")
    os.makedirs(tmp, exist_ok=True)
    synth_whoosh(os.path.join(tmp, "whoosh_1.wav"), 1)
    cache = {}
    for b, s in zip(beats, starts[:-1]):
        for eid, at, g in b.get("sfx", []):
            if eid not in cache:
                cache[eid] = _load(os.path.join(LIB, f"{eid}.mp3"))
            _place(mix, cache[eid], s + at, g * 0.55, fade_out=0.6)
        if s > 0:
            _place(mix, _load(os.path.join(tmp, "whoosh_1.wav")), s - 0.3, 0.3)
    wind = _load(os.path.join(LIB, "wind_open.mp3"))
    t = 0.0
    while t < starts[-1]:                              # a low bed of wind so nothing ever drops to silence
        _place(mix, wind, t, 0.07)
        t += len(wind) / SR - 1.0
    mix = mix[:int(starts[-1] * SR)]
    k = int(0.8 * SR)
    mix[-k:] *= np.linspace(1, 0, k)[:, None]
    mix /= max(1.0, np.max(np.abs(mix)) / 0.95)
    with wave.open(out_wav, "w") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())


def test_frames(spec, fps):
    out = []
    for item in spec.split(","):
        bi, sec = item.split(":")
        i, k = int(bi) - 1, int(round(float(sec) * fps))
        p = B.beat_plan(SLUG, i, fps)
        B.render_frames_chunk((SLUG, i, fps, k, k + 1))
        src = os.path.join(p["frames_dir"], f"f_{k:04d}.png")
        dst = os.path.join("projects", SLUG, "previews", f"scene{i + 1}_{float(sec):04.1f}s.png")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.replace(src, dst)
        out.append(dst)
    print("\n".join(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--test")
    ap.add_argument("--beats", help="redraw only these scenes (1-based, comma list); reuse the other clips")
    a = ap.parse_args()
    if a.test:
        return test_frames(a.test, a.fps)
    proj = os.path.join("projects", SLUG)
    clips_dir = os.path.join(proj, "clips")
    os.makedirs(clips_dir, exist_ok=True)
    N = len(json.load(open(os.path.join(proj, "story.json"), encoding="utf-8"))["beats"])
    plans = [B.beat_plan(SLUG, i, a.fps) for i in range(N)]
    story = plans[0]["story"]
    redo = [int(x) - 1 for x in a.beats.split(",")] if a.beats else list(range(N))
    tasks = [(SLUG, i, a.fps, -1, 0) for i in redo]
    for i, p in enumerate(plans):
        if i not in redo:
            continue
        tasks += [(SLUG, i, a.fps, k, min(k + B.CHUNK_FRAMES, p["n_draw"])) for k in range(0, p["n_draw"], B.CHUNK_FRAMES)]
    print(f"[Demo] drawing {sum(plans[i]['n_draw'] for i in redo)} frames with {a.workers} workers", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(B.render_frames_chunk, tasks))
        done = dict(zip(redo, pool.map(B.encode_beat_clip, [(SLUG, i, a.fps) for i in redo])))
    clips = [done.get(i, os.path.join(clips_dir, f"clip_{i + 1:03d}.mp4")) for i in range(N)]
    lst = os.path.join(clips_dir, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in clips)
    silent = os.path.join(clips_dir, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    wav = os.path.join(clips_dir, "fx.wav")
    soundtrack(story, wav)
    out = os.path.join(proj, "tyre_demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(a.fps),
                    "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", out], check=True)
    print(f"[Demo] {out}", flush=True)


if __name__ == "__main__":
    main()
