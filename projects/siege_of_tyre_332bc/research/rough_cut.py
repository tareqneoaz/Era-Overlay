#!/usr/bin/env python3
"""Gate 4 rough cut for the Siege of Tyre (332 BC): the seven full-quality segments joined in order, then the end card.

The segments are drawn and mixed one by one (engine/segment_render.py, each with its own part of the score and the
owner's narration, -14 LUFS). Joining them:
  * pictures are joined frame-exact (same size, 60 fps, H.264), sound re-encoded once;
  * the sound is laid again from each segment's stems (research/segment_stems.py): voice and effects end to end with
    20 ms edges, the score crossfaded over 1.5 s at every join and into the end card's note, so the music never
    dips between segments (each segment's own mix fades its score at its edges; joined plainly, that left a
    one-second dip at every join);
  * the end card (owner's script: "NEXT: THERMOPYLAE; end screen"; publishing pack: "hold the final map about 15
    seconds after the last line. Add Subscribe and the playlist, then swap in Thermopylae once it is live") is the
    last scene's Thermopylae map, dimmed, with NEXT: THERMOPYLAE, one framed panel over the gulf for YouTube's
    playlist (later video) element and a marked place for the Subscribe element, pushing in slowly, over the score's
    end-card section (audio/music/sample_7.mp3, matched to the level the film ends on);
  * one final two-pass loudness pass over the whole film (-14 LUFS, aimed at -1.5 dBTP so the AAC encode stays under -1 dBTP), the picture copied untouched.

    python projects/siege_of_tyre_332bc/research/rough_cut.py [--endcard-only | --sound-only]
Output: projects/siege_of_tyre_332bc/output_master.mp4 (+ previews/endcard.mp4, previews/endcard.png)
"""
import copy
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

SEGMENTS = ["0-0", "1-1", "2-2", "3-3", "4-4", "5-5", "6-6"]
END_SEC = 16.0
FPS = 60
UP_NEXT = (1220, 340, 1820, 678)           # the framed panel (16:9) over the Malian Gulf, x0 y0 x1 y1 at 1080p
SUBSCRIBE = (520, 500, 92)                  # centre x, y and radius of the Subscribe element's place, over land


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


def end_map():
    """The last scene's map (Thermopylae today, the line from the pass to today's shore) with no captions."""
    from engine.renderer import load_palette, render_beat_frame
    from engine.timeline import prepare_story, state_at
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    st = copy.deepcopy(story)
    st["meta"]["captions"] = False
    b = st["beats"][-1]
    b["cues"] = [c for c in b["cues"] if c.get("type") == "measure" or c.get("name") == "THERMOPYLAE"]
    prepare_story(st)
    from engine import explainer
    explainer.resolve(st, PROJ)
    s = state_at(st, len(st["beats"]) - 1, st["beats"][-2], 1.0, 1.0, since=float(b["duration_sec"]) + 5.0)
    out = os.path.join(PROJ, "previews", "_endcard_map.png")
    render_beat_frame(st, s, load_palette(), out, gis_dir=os.path.join(PROJ, "gis"))
    return Image.open(out).convert("RGB")


def font(paths, size):
    win = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for p in paths:
        p = p if os.path.isabs(p) else os.path.join(win, p)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def end_card():
    img = end_map().resize((1920, 1080), Image.LANCZOS)
    img = Image.blend(Image.new("RGB", img.size, (4, 6, 10)), img, 0.45)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = UP_NEXT
    shade = Image.new("L", img.size, 0)
    ImageDraw.Draw(shade).rounded_rectangle((x0 - 18, y0 - 18, x1 + 18, y1 + 18), 22, fill=150)
    img = Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img, shade.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x1, y1), 14, fill=(10, 14, 20), outline=(235, 231, 220), width=3)
    sans = font(["seguisb.ttf", "segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"], 34)
    serif = font(["GARA.TTF", "garamond.ttf", "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Italic.otf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"], 40)
    big = font(["GARA.TTF", "garamond.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"], 56)
    d.text(((x0 + x1) / 2, y0 - 40), "NEXT: THERMOPYLAE", font=big, fill=(245, 243, 238), anchor="ms",
           stroke_width=3, stroke_fill=(10, 14, 20))
    cx, cy, r = SUBSCRIBE
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(235, 231, 220), width=3)
    d.text((cx, cy + r + 44), "SUBSCRIBE", font=sans, fill=(235, 231, 220), anchor="ms", stroke_width=2,
           stroke_fill=(10, 14, 20))
    d.text((960, 1000), "History mapped on its real clock, layer by layer.", font=serif, fill=(235, 231, 220),
           anchor="ms")
    path = os.path.join(PROJ, "previews", "endcard.png")
    img.save(path)
    return path


def end_clip(still, last_seg):
    """16 s: crossfade from the film's last frame onto the card, a slow push-in, the score's last note."""
    out = os.path.join(PROJ, "previews", "endcard.mp4")
    last = os.path.join(PROJ, "previews", "_last_frame.png")
    run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.05", "-i", last_seg, "-frames:v", "1", "-update", "1", last])
    note = os.path.join(PROJ, "audio", "music", "sample_7.mp3")
    gain = rms_db(last_seg, duration(last_seg) - 2.0, 2.0) - rms_db(note, 0.0, 2.0)
    gain = min(0.0, gain)                                         # never louder than the film's last seconds
    n = int(END_SEC * FPS)
    vf = (f"[1:v]scale=1920:1080,zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:"
          f"s=1920x1080:fps={FPS},format=yuv420p[card];"
          f"[0:v]scale=1920:1080,format=yuv420p[last];[last][card]xfade=transition=fade:duration=1.2:offset=0,"
          f"fade=t=out:st={END_SEC - 1.5}:d=1.5[v]")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{END_SEC}", "-i", last,
         "-loop", "1", "-framerate", str(FPS), "-t", f"{END_SEC}", "-i", still, "-i", note,
         "-filter_complex", vf + f";[2:a]volume={gain:.2f}dB,apad,atrim=0:{END_SEC},afade=t=in:d=0.02,"
                            f"aformat=sample_rates=48000:channel_layouts=stereo[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{END_SEC}", "-r", str(FPS), "-c:v", "libx264", "-crf", "18",
         "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out])
    return out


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


def join_stems(segs, card, video):
    """The film's sound from the segment stems (research/segment_stems.py): each segment's mix level-matched,
    everything but the score laid end to end with 20 ms edges, the score crossfaded over XFADE s at every join and
    into the end card's last note, so the music never dips at a join (owner rule, 6 Dec 2026: "should not have a
    sound break"); then one glue compressor and two-pass loudness over the whole film, muxed onto `video`'s
    picture (copied untouched)."""
    from engine.sfx_synth import SR
    from engine.sound_design import MASTER_CHAIN, PEAK_GUARD
    durs = [duration(p) for p in segs]
    starts = np.concatenate([[0.0], np.cumsum(durs)])
    total = int((starts[-1] + END_SEC) * SR)
    film = np.zeros((total + SR, 2))
    x, edge = int(XFADE * SR), int(0.02 * SR)
    u = np.linspace(0, 1, x)[:, None]
    for k, (tag, d) in enumerate(zip(SEGMENTS, durs)):
        mus = np.load(os.path.join(PROJ, "audio", f"segment_{tag}_music.npy")).astype(np.float64)
        rest = np.load(os.path.join(PROJ, "audio", f"segment_{tag}_rest.npy")).astype(np.float64)
        n = int(round(d * SR))
        g = 10 ** ((-16.0 - _loudness((mus + rest)[:n], SR)) / 20)      # each segment at the same loudness
        r = rest[:n].copy()
        r[:edge] *= np.linspace(0, 1, edge)[:, None]
        r[-edge:] *= np.linspace(1, 0, edge)[:, None]
        m = mus[:n + x].copy()
        if k > 0:
            m[:x] *= np.sin(u * np.pi / 2)                               # in while the last segment's score fades
        m[n:n + x] *= np.cos(u[:len(m) - n] * np.pi / 2)                 # runs on past the join, fading out
        i0 = int(round(starts[k] * SR))
        film[i0:i0 + n] += r * g
        film[i0:i0 + len(m)] += m * g
    note = _decode(card, SR)[: int(END_SEC * SR)]
    i0 = int(round(starts[-1] * SR))
    tail = film[i0 - 2 * SR:i0]
    gain = min(1.0, np.sqrt((tail ** 2).mean() / max(1e-12, (note[:2 * SR] ** 2).mean())))   # never louder
    note = note * gain
    note[:x] *= np.sin(u * np.pi / 2)
    film[i0:i0 + len(note)] += note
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
          f":linear=true" + PEAK_GUARD + ",alimiter=limit=0.79:attack=1:release=50:level=false")   # -2 dBFS: room for the AAC overshoot (~0.9 dB measured)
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
        fps = probe(s, "stream=r_frame_rate")
        size = probe(s, "stream=width,height")
        print(f"[Rough cut] {os.path.basename(s)}: {duration(s):.2f} s, {size}, {fps}")
    card = end_clip(end_card(), segs[-1])
    if "--endcard-only" in sys.argv:
        print(f"[Rough cut] {card}")
        return
    master = os.path.join(PROJ, "output_master.mp4")
    if "--sound-only" not in sys.argv:
        join(segs + [card])                     # the picture joined frame-exact (and a first, plain sound)
    keep = os.path.join(PROJ, "previews", "_picture.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", master, "-map", "0:v", "-c", "copy", keep])
    out = join_stems(segs, card, keep)          # the film's sound with the score crossfaded at every join
    os.remove(keep)
    print(f"[Rough cut] {out}: {duration(out):.1f} s")


if __name__ == "__main__":
    main()
