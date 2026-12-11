"""Renders the hybrid-look demo (workflow Gate 0) through the film engine's own frame and clip workers, and a
before/after cut: the same five Pearl Harbor attack scenes as published, then redrawn in the hybrid look
(living motion + explainer cues, all on the owner's spoken words).

Sound: the owner's OWN recorded lines from the film (read only, never changed or regenerated); every aircraft,
bomb, torpedo, flak burst, fire and ship's fate heard on its frame from the approved effects library
(engine/motion_fx.sound_events); a soft pop or hit on each word-cued label or number; a whoosh on each scene
change and light wind. No music: a score is approved per film (workflow Gate 3a).

    python projects/hybrid_demo/research/render_demo.py [--workers 4] [--fps 30]
Output: projects/hybrid_demo/hybrid_demo.mp4 (new look) and hybrid_before_after.mp4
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
from engine import explainer, motion_fx                         # noqa: E402
from engine.timeline import LEAD_IN                             # noqa: E402

SLUG = "hybrid_demo"
SR = 44100
LIB = os.path.join(ROOT, "assets", "sfx")
FILM = os.path.join("projects", "pearl_harbor_1941")
FONT = "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Regular.otf"


def _load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def _place(buf, clip, at, gain, pan=0.0):
    i0 = int(at * SR)
    if i0 >= len(buf) or i0 < 0:
        return
    n = min(len(clip), len(buf) - i0)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i0:i0 + n, 0] += clip[:n, 0] * gain * l * 1.41
    buf[i0:i0 + n, 1] += clip[:n, 1] * gain * r * 1.41


def soundtrack(story, out_wav):
    beats = story["beats"]
    starts = np.concatenate([[0.0], np.cumsum([float(b["duration_sec"]) for b in beats])])
    voice = np.zeros((int(starts[-1] * SR) + SR, 2))
    fx = np.zeros_like(voice)
    tmp = os.path.join("projects", SLUG, "clips", "sfx")
    explainer.make_ui_sfx(tmp)
    from engine.sfx_synth import synth_whoosh
    for k in (1, 2):
        synth_whoosh(os.path.join(tmp, f"whoosh_{k}.wav"), k)
    cache = {}

    def lib(e):
        if e not in cache:
            cache[e] = _load(os.path.join(LIB, f"{e}.mp3"))
        return cache[e]
    for i, (b, s, e) in enumerate(zip(beats, starts[:-1], starts[1:])):
        _place(voice, _load(b["vo_file"]), s + b["_narr_start"], 1.0)          # the owner's own line, untouched
        for cue, at, g, pan in motion_fx.sound_events(b, LEAD_IN):            # the same timings as the pictures
            if 0 <= at < e - s:
                _place(fx, lib(cue), s + at, g * 0.55, pan * 0.7)
        for cue, at, g, pan in explainer.sound_events(b):
            if 0 <= at < e - s:
                _place(fx, _load(os.path.join(tmp, f"{cue}.wav")), s + at, g * 0.5, pan * 0.6)
        if any(f.get("persist") for x in beats[:i] for f in x.get("fires", [])):
            _place(fx, lib("fire_large"), s + 0.5, 0.18)                       # the fires that stay keep burning
        if s > 0:
            _place(fx, _load(os.path.join(tmp, "whoosh_1.wav")), s - 0.3, 0.35)
    wind = lib("wind_open")
    t = 0.0
    while t < starts[-1]:
        _place(fx, wind, t, 0.10)
        t += len(wind) / SR - 1.0
    # effects sit under the voice: duck them while the owner speaks
    env = np.abs(voice).mean(axis=1)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    duck = 1.0 - 0.5 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    mix = voice + fx * duck[:, None]
    mix /= max(1.0, np.max(np.abs(mix)) / 0.95)
    with wave.open(out_wav, "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())


def title_card(text, sub, out, sec=2.4):
    vf = (f"drawtext=fontfile={FONT}:text='{text}':fontsize=96:fontcolor=white:x=(w-tw)/2:y=h/2-110,"
          f"drawtext=fontfile={FONT}:text='{sub}':fontsize=40:fontcolor=0xF2C14E:x=(w-tw)/2:y=h/2+30,"
          f"fade=in:st=0:d=0.3,fade=out:st={sec - 0.3}:d=0.3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x0B1016:s=1920x1080:r=30:d={sec}",
                    "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo", "-t", str(sec), "-vf", vf,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    proj = os.path.join("projects", SLUG)
    clips_dir = os.path.join(proj, "clips")
    os.makedirs(clips_dir, exist_ok=True)
    N = len(json.load(open(os.path.join(proj, "story.json"), encoding="utf-8"))["beats"])
    plans = [B.beat_plan(SLUG, i, a.fps) for i in range(N)]
    story = plans[0]["story"]
    tasks = [(SLUG, i, a.fps, -1, 0) for i in range(N)]
    for i, p in enumerate(plans):
        tasks += [(SLUG, i, a.fps, k, min(k + B.CHUNK_FRAMES, p["n_draw"])) for k in range(0, p["n_draw"], B.CHUNK_FRAMES)]
    print(f"[Demo] drawing {sum(p['n_draw'] for p in plans)} frames with {a.workers} workers", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(B.render_frames_chunk, tasks))
        clips = list(pool.map(B.encode_beat_clip, [(SLUG, i, a.fps) for i in range(N)]))
    lst = os.path.join(clips_dir, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in clips)
    silent = os.path.join(clips_dir, "after_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    wav = os.path.join(clips_dir, "after.wav")
    soundtrack(story, wav)
    after = os.path.join(proj, "hybrid_demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", after],
                   check=True)
    # Before: the same five scenes exactly as published (film beats 18-22, 4:15.7-5:25.5 of output_master.mp4)
    master = os.path.join(FILM, "output_master.mp4")
    parts = []
    for k, (ss, dur) in enumerate(((255.68, 69.8),)):
        out = os.path.join(clips_dir, f"before_{k}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", master, "-vf",
                        "scale=1920:1080,fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a",
                        "192k", "-ar", str(SR), "-ac", "2", out], check=True)
        parts.append(out)
    t1, t2 = os.path.join(clips_dir, "t_before.mp4"), os.path.join(clips_dir, "t_after.mp4")
    title_card("Before", "as published · Pearl Harbor film", t1)
    title_card("After", "hybrid look · motion + word cues · same voice", t2)
    seq = [t1] + parts + [t2, after]
    lst2 = os.path.join(clips_dir, "ba.txt")
    with open(lst2, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in seq)
    ba = os.path.join(proj, "hybrid_before_after.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst2, "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), ba], check=True)
    print(f"[Demo] {after}\n[Demo] {ba}", flush=True)


if __name__ == "__main__":
    main()
