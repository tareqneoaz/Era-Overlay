#!/usr/bin/env python3
"""Rough cut for Troy (The Businessman Who Dug Through the Ruins of Troy): the seven full-quality segments joined in
order (segment 1 approved, DIRECTIONS #98; the rest under the owner's waiver of 20 Dec 2026, #99: "No need to ask
approval for other segments. Proceed as per your plan").

The segments are drawn and mixed one by one (engine/segment_render.py, each with its own part of the score and the
owner's narration). Joining them (the method of the Siege of Tyre rough cut):
  * pictures joined frame-exact (same size, 60 fps, H.264);
  * the sound laid again from each segment's stems (segment_render.py --sound-only --stems): voice and effects end
    to end with 20 ms edges, the score crossfaded over 1.5 s at every join, so the music never dips at a join;
  * the end screen is the last segment's own (Troy pin and the "Up next" frame over the Aegean, about 19 s), no extra card;
  * one glue compressor and two-pass loudness over the whole film (-14 LUFS), the picture copied untouched.

    python projects/troy_schliemann/research/rough_cut.py [--sound-only]
Output: projects/troy_schliemann/output_master.mp4
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

SEGMENTS = ["0-0", "1-1", "2-2", "3-3", "4-4", "5-5", "6-6"]
FPS = 60


def run(cmd):
    subprocess.run(cmd, check=True)


def probe(path, entry):
    return subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0" if "frame" in entry else "a:0",
                                    "-show_entries", entry, "-of", "csv=p=0", path]).decode().strip()


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "csv=p=0", path]))


def rms_db(path, start, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", path, "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def join(parts):
    """Frame-exact picture join, sound re-encoded with 20 ms fades at each join, then two-pass loudness."""
    joined = os.path.join(PROJ, "previews", "_joined.mp4")
    ins, flt = [], []
    for k, p in enumerate(parts):
        ins += ["-i", p]
        d = duration(p)
        flt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.02,"
                   f"afade=t=out:st={d - 0.02:.3f}:d=0.02[a{k}]")
    flt.append("".join(f"[{k}:v][a{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=1[v][a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[v]", "-map", "[a]",
         "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "pcm_s16le", joined.replace(".mp4", ".mkv")])
    joined = joined.replace(".mp4", ".mkv")
    m = subprocess.run(["ffmpeg", "-v", "info", "-i", joined, "-map", "0:a", "-af",
                        "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = os.path.join(PROJ, "output_master.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af", ln,
         "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out])
    os.remove(joined)
    return out


XFADE = 1.5                                 # seconds the score of one segment crossfades into the next


def _loudness(x, sr):
    """Integrated loudness (LUFS) of a float stereo array."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-",
                          "-af", "ebur128", "-f", "null", "-"], input=np.ascontiguousarray(x, np.float32).tobytes(),
                         capture_output=True).stderr.decode()
    return float(out[out.rindex("I:"):].split()[1])


def _decode(path, sr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a", "-ac", "2", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def join_stems(segs, video):
    """The film's sound from the segment stems: each segment's mix level-matched, everything but the score laid end
    to end with 20 ms edges, the score crossfaded over XFADE s at every join (owner rule, 6 Dec 2026: "should not
    have a sound break"); then one glue compressor and two-pass loudness over the whole film, muxed onto `video`'s
    picture (copied untouched)."""
    from engine.sfx_synth import SR
    from engine.sound_design import MASTER_CHAIN, PEAK_GUARD
    durs = [duration(p) for p in segs]
    starts = np.concatenate([[0.0], np.cumsum(durs)])
    total = int(starts[-1] * SR)
    film = np.zeros((total + 3 * SR, 2))
    x, edge = int(XFADE * SR), int(0.02 * SR)
    u = np.linspace(0, 1, x)[:, None]
    for k, (tag, d) in enumerate(zip(SEGMENTS, durs)):
        mus = np.load(os.path.join(PROJ, "audio", f"segment_{tag}_music.npy")).astype(np.float64)
        rest = np.load(os.path.join(PROJ, "audio", f"segment_{tag}_rest.npy")).astype(np.float64)
        n = min(int(round(d * SR)), len(rest))
        g = 10 ** ((-16.0 - _loudness((mus[:n] + rest[:n]), SR)) / 20)    # each segment at the same loudness
        r = rest[:n].copy()
        r[:edge] *= np.linspace(0, 1, edge)[:, None]
        r[-edge:] *= np.linspace(1, 0, edge)[:, None]
        last = k == len(SEGMENTS) - 1
        m = mus[:n if last else n + x].copy()
        if k > 0:
            m[:x] *= np.sin(u * np.pi / 2)                               # in while the last segment's score fades
        if not last:
            m[n:n + x] *= np.cos(u[:len(m) - n] * np.pi / 2)             # runs on past the join, fading out
        else:
            m[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None]
        i0 = int(round(starts[k] * SR))
        film[i0:i0 + n] += r * g
        film[i0:i0 + len(m)] += m * g
    film = film[:total]
    film /= max(1.0, np.max(np.abs(film)) / 0.97)
    wav = os.path.join(PROJ, "previews", "_film_sound.wav")
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((film * 32767).astype(np.int16).tobytes())
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af",
                        MASTER_CHAIN + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (MASTER_CHAIN + f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
          f":linear=true" + PEAK_GUARD + ",alimiter=limit=0.79:attack=1:release=50:level=false")
    out = os.path.join(PROJ, "output_master.mp4")
    tmp = os.path.join(PROJ, "previews", "_master_new.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", ln, "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", tmp])
    os.replace(tmp, out)
    os.remove(wav)
    return out


def main():
    segs = [os.path.join(PROJ, "previews", f"segment_{t}.mp4") for t in SEGMENTS]
    missing = [s for s in segs if not os.path.exists(s)]
    if missing:
        sys.exit(f"[Rough cut] missing segments: {missing}")
    for s in segs:
        print(f"[Rough cut] {os.path.basename(s)}: {duration(s):.2f} s, {probe(s, 'stream=width,height')}, "
              f"{probe(s, 'stream=r_frame_rate')}")
    master = os.path.join(PROJ, "output_master.mp4")
    if "--sound-only" not in sys.argv:
        join(segs)                              # the picture joined frame-exact (and a first, plain sound)
    keep = os.path.join(PROJ, "previews", "_picture.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", master, "-map", "0:v", "-c", "copy", keep])
    out = join_stems(segs, keep)                # the film's sound with the score crossfaded at every join
    os.remove(keep)
    print(f"[Rough cut] {out}: {duration(out):.1f} s")


if __name__ == "__main__":
    main()
