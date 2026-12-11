"""Renders the explainer-look demo (workflow Gate 0) through the film engine's own frame and clip workers, and a
before/after cut: the same three scenes as published in the Six-Day War film, then redrawn in the new look.

Sound: the owner's OWN recorded lines from the film (read only, never changed or regenerated), the approved effects
library where things happen (jets, tanks), a soft pop on each word-cued element and light wind. No music: a score is
approved per film (workflow Gate 3a).

    python projects/explainer_demo/research/render_demo.py [--workers 4] [--fps 30]
Output: projects/explainer_demo/explainer_demo.mp4 (new look) and explainer_before_after.mp4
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
from engine import explainer                                    # noqa: E402

SLUG = "explainer_demo"
SR = 44100
LIB = os.path.join(ROOT, "assets", "sfx")
FILM = os.path.join("projects", "six_day_war_1967")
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
    lib = lambda e: _load(os.path.join(LIB, f"{e}.mp3"))
    for b, s, e in zip(beats, starts[:-1], starts[1:]):
        _place(voice, _load(b["vo_file"]), s + b["_narr_start"], 1.0)          # the owner's own line, untouched
        for cue, at, g, pan in explainer.sound_events(b):
            if 0 <= at < e - s:
                _place(fx, _load(os.path.join(tmp, f"{cue}.wav")), s + at, g * 0.5, pan * 0.6)
        if s > 0:
            _place(fx, _load(os.path.join(tmp, "whoosh_1.wav")), s - 0.3, 0.35)
    # what the scenes show: the jets going out low (from the word "flew"), the tanks crossing (from "tanks")
    jet_at = starts[1] + beats[1]["vectors"][0]["_at"]
    for k in range(3):
        _place(fx, lib("jet_flyby"), jet_at + 3.2 * k, 0.32, -0.3 + 0.3 * k)
    _place(fx, lib("tank_column"), starts[2] + beats[2]["_narr_start"] + 1.6, 0.3, 0.3)
    wind = lib("wind_open")
    t = 0.0
    while t < starts[-1]:
        _place(fx, wind, t, 0.12)
        t += len(wind) / SR - 1.0
    # effects sit under the voice: duck them while the owner speaks
    env = np.abs(voice).mean(axis=1)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    duck = 1.0 - 0.55 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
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
    plans = [B.beat_plan(SLUG, i, a.fps) for i in range(3)]
    story = plans[0]["story"]
    tasks = [(SLUG, i, a.fps, -1, 0) for i in range(3)]
    for i, p in enumerate(plans):
        tasks += [(SLUG, i, a.fps, k, min(k + B.CHUNK_FRAMES, p["n_draw"])) for k in range(0, p["n_draw"], B.CHUNK_FRAMES)]
    print(f"[Demo] drawing {sum(p['n_draw'] for p in plans)} frames with {a.workers} workers", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(B.render_frames_chunk, tasks))
        clips = list(pool.map(B.encode_beat_clip, [(SLUG, i, a.fps) for i in range(3)]))
    lst = os.path.join(clips_dir, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in clips)
    silent = os.path.join(clips_dir, "after_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    wav = os.path.join(clips_dir, "after.wav")
    soundtrack(story, wav)
    after = os.path.join(proj, "explainer_demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", after],
                   check=True)
    # Before: the same scenes exactly as published (cold open 0-22.4 s, the air strike and Sinai 91.2-133.5 s)
    master = os.path.join(FILM, "output_master.mp4")
    parts = []
    for k, (ss, dur) in enumerate(((0.0, 22.37), (91.17, 42.33))):
        out = os.path.join(clips_dir, f"before_{k}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", master, "-vf",
                        "scale=1920:1080,fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a",
                        "192k", "-ar", str(SR), "-ac", "2", out], check=True)
        parts.append(out)
    t1, t2 = os.path.join(clips_dir, "t_before.mp4"), os.path.join(clips_dir, "t_after.mp4")
    title_card("Before", "as published · Six-Day War film", t1)
    title_card("After", "explainer look · same voice · same facts", t2)
    seq = [t1] + parts + [t2, after]
    lst2 = os.path.join(clips_dir, "ba.txt")
    with open(lst2, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in seq)
    ba = os.path.join(proj, "explainer_before_after.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst2, "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), ba], check=True)
    print(f"[Demo] {after}\n[Demo] {ba}", flush=True)


if __name__ == "__main__":
    main()
