"""
Vertical Shorts (1080x1920) cut from a finished film: the film's own picture, a headline band, word-timed captions.

Layout (phone safe zones): kicker + headline at the top (clear of the search bar), the film picture in a
1080x1080 box (a crop of the 16:9 frame, sharp, never stretched), captions just below it and above YouTube's
title area, nothing important under the right-hand button column. The background is the same picture,
blurred and dark. Text uses the thumbnail type system (Bahnschrift Bold Condensed, black stroke).

Audio: either the film's mastered soundtrack for each segment (hook and moment Shorts), or new narration lines
in the film's voice mixed with the film's music bed and effects (loop Shorts, where the last line runs into the
first and the music is cut to an exact number of passes, so the Short repeats without a seam). Both are
normalised to -14 LUFS / -1 dBTP.

A project describes its Shorts in research/shorts.py (see projects/missionary_ridge_1863/research/shorts.py).
"""
import asyncio
import json
import math
import os
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine.sfx_synth import SR, load_wav, music_loop, PROGRESSION

FPS = 30
CW, CH = 1080, 1920
BOX_Y, BOX = 330, 1080                 # the picture box
CAP_Y = 1440                           # caption baseline area (above the Shorts title / channel row)
CAP_CX = 520                           # a little left of centre, clear of the right-hand buttons
FONT = r"C:\Windows\Fonts\bahnschrift.ttf"
WHITE, YELLOW, GOLD = (255, 255, 255), (255, 210, 63), (233, 196, 122)
VOICE = "en-US-AndrewNeural"
RATE = "-4%"


FONT_FALLBACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"   # where Bahnschrift (Windows) is missing


def bahn(size, style="Bold Condensed"):
    if not os.path.exists(FONT):       # Linux build machines: the thumbnail face; text is fitted to width anyway
        return ImageFont.truetype(FONT_FALLBACK if os.path.exists(FONT_FALLBACK) else "DejaVuSans-Bold.ttf", size)
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(style)
    return f


# ---------------------------------------------------------------- narration timing
async def _tts(text, out_mp3=None):
    import edge_tts
    c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
    words, audio = [], b""
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    if out_mp3:
        with open(out_mp3, "wb") as f:
            f.write(audio)
    return words


def tts_words(text, out_mp3=None, cache_dir=None):
    """Word timings (start, end, word) of a line in the film's voice; writes the audio when out_mp3 is given.
    Timings are cached on disk (the free TTS service sometimes returns nothing, so it is retried with pauses)."""
    import hashlib
    import time
    cache_dir = cache_dir or os.path.join(os.path.dirname(out_mp3) if out_mp3 else ".", "_tts_cache")
    os.makedirs(cache_dir, exist_ok=True)
    key = hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode("utf-8")).hexdigest()[:16]
    cj = os.path.join(cache_dir, key + ".json")
    if os.path.exists(cj) and (out_mp3 is None or os.path.exists(out_mp3)):
        return [tuple(x) for x in json.load(open(cj, encoding="utf-8"))]
    for attempt in range(8):
        try:
            w = asyncio.run(asyncio.wait_for(_tts(text, out_mp3), timeout=60))
            if w:
                json.dump(w, open(cj, "w", encoding="utf-8"))
                return w
        except Exception as e:
            print(f"[Shorts] TTS retry {attempt + 1} ({e})")
        time.sleep(3 + 3 * attempt)
    raise RuntimeError("no narration timing from the TTS service")


def _norm(x):
    return re.sub(r"[^a-z0-9]", "", x.lower())


def display_words(spoken_words, display_text, spoken_text=None):
    """Puts the on-screen spelling (and punctuation) on the spoken word timings. The spoken text (with respelled
    names such as "Will-ick") matches the display text word for word; the TTS timings may split or join words,
    so they are merged onto the spoken words by their letters."""
    disp = display_text.split()
    spoken = (spoken_text or display_text).split()
    if len(disp) == len(spoken_words):
        return [(a, b, d) for (a, b, _), d in zip(spoken_words, disp)]
    if len(spoken) != len(disp):
        return spoken_words
    # letter-level alignment: each TTS timing covers its letters evenly; a display word takes the time of its letters
    times = []
    for a, b, w in spoken_words:
        n = len(_norm(w))
        for k in range(n):
            times.append((a + (b - a) * k / n, a + (b - a) * (k + 1) / n))
    out, c = [], 0
    for tok, d in zip(spoken, disp):
        n = len(_norm(tok))
        if n == 0 or c + n > len(times):
            return spoken_words if c + n > len(times) else out
        out.append((times[c][0], times[c + n - 1][1], d))
        c += n
    return out


def _mfcc(audio_path, sr=16000):
    """MFCCs (12 coefficients, 10 ms hop) with per-utterance mean removal: what was said, less who said it."""
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", audio_path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    win, hop, nfft, nmel = 400, 160, 512, 26
    n = 1 + max(0, (len(x) - win) // hop)
    frames = np.lib.stride_tricks.as_strided(x, (n, win), (x.strides[0] * hop, x.strides[0])) * np.hamming(win)
    pw = np.abs(np.fft.rfft(frames, nfft)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700.0)
    edges = 700 * (10 ** (np.linspace(mel(60), mel(7600), nmel + 2) / 2595) - 1)
    bins = np.floor((nfft + 1) * edges / sr).astype(int)
    fb = np.zeros((nmel, nfft // 2 + 1))
    for m in range(1, nmel + 1):
        a, b, c = bins[m - 1], bins[m], bins[m + 1]
        fb[m - 1, a:b] = (np.arange(a, b) - a) / max(1, b - a)
        fb[m - 1, b:c] = (c - np.arange(b, c)) / max(1, c - b)
    lm = np.log(pw @ fb.T + 1e-8)
    k = np.arange(nmel)
    dct = np.cos(np.pi / nmel * (k[None, :] + 0.5) * np.arange(1, 13)[:, None])
    c = lm @ dct.T
    energy = lm.max(axis=1)
    return (c - c.mean(axis=0)) / (c.std(axis=0) + 1e-6), energy


def _dtw_map(ref_audio, rec_audio):
    """Time map from the reference recording to the owner's recording by dynamic time warping of their MFCCs
    (slopes between 1/2 and 2, so a row only needs the two rows before it). Returns (ref_seconds, rec_seconds)."""
    import numpy as np
    A, _ = _mfcc(ref_audio)
    B, _ = _mfcc(rec_audio)
    an = A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-6)
    bn = B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-6)
    cost = 1.0 - an @ bn.T
    N, M = cost.shape
    INF = 1e9
    D = np.full((N, M), INF, dtype=np.float32)
    move = np.zeros((N, M), dtype=np.int8)
    D[0, 0] = cost[0, 0]
    for i in range(1, N):
        cands = [np.full(M, INF, dtype=np.float32) for _ in range(3)]
        cands[0][1:] = D[i - 1, :-1]                       # diagonal step
        cands[1][2:] = D[i - 1, :-2]                       # recording faster here (two of its frames per one)
        if i >= 2:
            cands[2][1:] = D[i - 2, :-1]                   # recording slower here
        stack = np.stack(cands)
        k = stack.argmin(axis=0)
        D[i] = cost[i] + stack[k, np.arange(M)]
        move[i] = k
    j = int(np.argmin(D[N - 1, max(0, M // 2):]) + max(0, M // 2))
    i, path = N - 1, []
    while i > 0 and j > 0:
        path.append((i, j))
        k = move[i, j]
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j - 2) if k == 1 else (i - 2, j - 1)
    path.append((max(i, 0), max(j, 0)))
    path = np.array(path[::-1], dtype=np.float32) * 0.01
    return path[:, 0], path[:, 1]


def fit_by_dtw(words, ref_audio, rec_audio):
    """Word timings measured on `ref_audio` (the free TTS voice) moved onto `rec_audio` (the owner's recording)."""
    import numpy as np
    rs, cs = _dtw_map(ref_audio, rec_audio)
    m = lambda t: float(np.interp(t, rs, cs))
    return [(m(a), m(b), w) for a, b, w in words]


def owner_words(text, rec_audio):
    """Word timings of `text` on the owner's own recording: TTS reference timings, fitted by DTW."""
    import hashlib
    cache = os.path.join("projects", "_tts_cache")
    os.makedirs(cache, exist_ok=True)
    ref_mp3 = os.path.join(cache, "ref_" + hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode("utf-8")).hexdigest()[:16] + ".mp3")
    w = tts_words(text, out_mp3=ref_mp3, cache_dir=cache + "_ref")
    return fit_by_dtw(w, ref_mp3, rec_audio)


def beat_words(story, i, master_start):
    """Word timings of beat i's narration on the master film's clock (fitted onto the owner's own recording when
    the film uses imported narration, story meta "voice": "import")."""
    b = story["beats"][i]
    w = tts_words(b.get("tts_input") or b["narration_text"], cache_dir=os.path.join("projects", "_tts_cache"))
    if story["meta"].get("voice") == "import" and b.get("vo_file") and os.path.exists(b["vo_file"]):
        w = owner_words(b.get("tts_input") or b["narration_text"], b["vo_file"])
    from engine.timeline import LEAD_IN
    t0 = master_start + LEAD_IN + float(b.get("tts_pause_before", 0.0))
    return [(t0 + a, t0 + e, d) for a, e, d in display_words(w, b["narration_text"], b.get("tts_input"))]


def hook_words(story, start=0.6):
    meta = story["meta"]
    text = meta["hook"]["narration"]
    spoken = text
    for k, v in (meta.get("pronunciations") or {}).items():
        spoken = spoken.replace(k, v)
    w = tts_words(spoken, cache_dir=os.path.join("projects", "_tts_cache"))
    if meta.get("voice") == "import" and meta.get("hook_vo") and os.path.exists(meta["hook_vo"]):
        w = owner_words(spoken, meta["hook_vo"])
    return [(start + a, start + e, d) for a, e, d in display_words(w, text, spoken)]


def chunks(words, max_chars=20, max_words=4):
    """Groups words into short caption chunks, breaking after punctuation."""
    out, cur = [], []
    for w in words:
        trial = " ".join(x[2] for x in cur + [w])
        ends = re.search(r"[.,;:?!]$", w[2]) is not None
        soft = ends and len(trial) <= max_chars + 7 and len(cur) < max_words + 1   # keep a clause end with its words
        if cur and (len(trial) > max_chars or len(cur) >= max_words) and not soft:
            out.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.,;:?!]$", w[2]):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- drawing
def _stroked(d, xy, text, font, fill, stroke=8):
    d.text(xy, text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def header_png(kicker, headline, accent_words=()):
    img = Image.new("RGBA", (CW, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fk = bahn(40, "Bold SemiCondensed")
    w = d.textlength(kicker, font=fk) + 4 * len(kicker)
    x = (CW - w) / 2
    for ch in kicker:                                   # tracked kicker in gold
        d.text((x, 138), ch, font=fk, fill=GOLD)
        x += d.textlength(ch, font=fk) + 4
    size = 118
    while d.textlength(headline, font=bahn(size)) > 960:
        size -= 4
    fh = bahn(size)
    x = (CW - d.textlength(headline, font=fh)) / 2
    for i, word in enumerate(headline.split(" ")):
        col = YELLOW if word.strip(".?!,").upper() in accent_words else WHITE
        _stroked(d, (x, 188), word, fh, col, 9)
        x += d.textlength(word + " ", font=fh)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), (0, 6), img.getchannel("A").point(lambda v: int(v * 0.6)))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    out.alpha_composite(img)
    return out


def caption_png(chunk, active):
    """One caption chunk with the word being spoken in yellow."""
    img = Image.new("RGBA", (CW, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    words = [w[2].upper() for w in chunk]
    size = 86
    while d.textlength(" ".join(words), font=bahn(size)) > 860 and size > 50:
        size -= 4
    f = bahn(size)
    x = CAP_CX - d.textlength(" ".join(words), font=f) / 2
    for i, w in enumerate(words):
        _stroked(d, (x, 30), w, f, YELLOW if i == active else WHITE, 9)
        x += d.textlength(w + " ", font=f)
    return img


# ---------------------------------------------------------------- picture
def _fit(crop):
    x0, y0, x1, y1 = crop
    w, h = x1 - x0, y1 - y0
    s = min(BOX / w, BOX / h)
    return int(round(w * s / 2) * 2), int(round(h * s / 2) * 2)


def segment_frames(master, t0, dur, crop):
    """Yields RGB frames (numpy) of master[t0 : t0+dur], cropped and scaled into the picture box."""
    x0, y0, x1, y1 = crop
    fw, fh = _fit(crop)
    n = int(round(dur * FPS))
    cmd = ["ffmpeg", "-v", "quiet", "-ss", f"{t0:.3f}", "-i", master, "-t", f"{dur + 0.2:.3f}",
           "-vf", f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0},fps={FPS},scale={fw}:{fh}:flags=lanczos",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = fw * fh * 3
    last = None
    for _ in range(n):
        buf = p.stdout.read(size)
        if len(buf) == size:
            last = np.frombuffer(buf, np.uint8).reshape(fh, fw, 3)
        yield last
    p.stdout.close()
    p.wait()


def compose(frame, header, caption):
    fg = Image.fromarray(frame)
    # background: the same picture, cover-scaled, blurred and dark
    fw, fh = fg.size
    tw = min(fw, int(fh * CW / CH))
    bg = fg.crop(((fw - tw) // 2, 0, (fw - tw) // 2 + tw, fh)).resize((54, 96), Image.BILINEAR)
    bg = bg.filter(ImageFilter.GaussianBlur(3)).resize((CW, CH), Image.BILINEAR)
    bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.38).astype(np.uint8)).convert("RGBA")
    bg.paste(fg, ((CW - fw) // 2, BOX_Y + (BOX - fh) // 2))
    bg.alpha_composite(header, (0, 0))
    if caption is not None:
        bg.alpha_composite(caption, (0, CAP_Y))
    return bg.convert("RGB")


# ---------------------------------------------------------------- audio
def master_audio(master):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", master, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def join(pieces, fade=0.06):
    """Concatenates stereo pieces with short equal-power crossfades at the cuts."""
    n = int(fade * SR)
    out = pieces[0].copy()
    for p in pieces[1:]:
        p = p.copy()
        r = np.linspace(0, 1, n)[:, None]
        out[-n:] = out[-n:] * np.cos(r * np.pi / 2) + p[:n] * np.sin(r * np.pi / 2)
        out = np.concatenate([out, p[n:]])
    return out


def loudnorm(in_wav, out_wav):
    """Two-pass linear loudness normalisation to -14 LUFS, limited so the encoded file stays under -1 dBTP."""
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", in_wav, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", meas, re.S).group(0))
    af = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
          f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
          ",alimiter=limit=0.79:attack=1:release=50:level=false")   # -2 dBFS: room for the AAC overshoot (~0.9 dB)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", in_wav, "-af", af, "-ar", str(SR), out_wav], check=True)


def save_stereo(path, x):
    import wave
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def _decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def _decode_stereo(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def loop_mix(lines, gap, sfx_dir, tmp_dir, sfx=(), score=None, score_from=0.0, seam=1.5):
    """New narration lines one after another (line k starts at its offset) over a music bed cut to exactly one
    pass of the progression, so the end runs straight back into the start. Returns (stereo audio, offsets).
    score = path of one of the film's owner-approved score files (a film scored segment by segment, Pearl Harbor
    v2), read from score_from seconds; a score file is cut to the loop's length and its next `seam` seconds are
    crossfaded into its start, so the music runs on without a jump when the Short repeats."""
    from engine.sound_design import _process_voice
    from engine import voice_lock          # the loop's lines must be the owner's takes (owner rule, 11 Dec 2026)
    voice_lock.check_loop_lines(os.path.dirname(os.path.dirname(os.path.abspath(sfx_dir))), [l["mp3"] for l in lines])
    clips = [_decode(l["mp3"]) for l in lines]
    lens = [len(c) / SR for c in clips]
    total = sum(lens) + gap * len(lines)
    offsets = list(np.cumsum([0.0] + [l + gap for l in lens[:-1]]))
    n = int(round(total * SR))
    voice = np.zeros(n)
    for c, o in zip(clips, offsets):
        i0 = int(o * SR)
        voice[i0:i0 + len(c)] += c[:n - i0]
    voice = _process_voice(voice / (np.max(np.abs(voice)) + 1e-9) * 0.89, tmp_dir)
    from engine.sound_design import approved_music
    proj = os.path.dirname(os.path.dirname(os.path.abspath(sfx_dir)))
    if score:
        kind, sc = "file", _decode_stereo(score)[int(score_from * SR):]
    else:
        with open(os.path.join(proj, "story.json"), encoding="utf-8") as f:
            kind, sc = approved_music(json.load(f).get("meta", {}))
    if kind == "file":
        m = int(seam * SR)
        bed = sc[:n + m] if len(sc) >= n + m else np.pad(sc, ((0, n + m - len(sc)), (0, 0)), mode="wrap")
        r = np.linspace(0, 1, m)[:, None] * np.pi / 2
        head = bed[:n].copy()
        head[:m] = bed[:m] * np.sin(r) + bed[n:n + m] * np.cos(r)     # the end runs on into the start
        bed = head
    else:
        bed = music_loop(chord_seconds=total / len(PROGRESSION), mood="battle")
        bed = bed[:n] if len(bed) >= n else np.pad(bed, ((0, n - len(bed)), (0, 0)), mode="wrap")
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.55 * np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
    mix = voice[:, None] * 0.95 + bed * 0.30 * duck[:, None]
    for name, at, gain in sfx:
        p = os.path.join(sfx_dir, f"{name}.wav")
        if os.path.exists(p):
            c = load_wav(p)
            c = np.stack([c, c], 1) if c.ndim == 1 else c
            i0 = int(at * SR)
            k = min(len(c), n - i0)
            if k > 0:
                mix[i0:i0 + k] += c[:k] * gain
    return mix, offsets, total


# ---------------------------------------------------------------- render
def render(out_mp4, segments, words, audio, header, end_header=None, end_sec=2.6, tmp_dir="."):
    """segments: [{t0, dur, crop}] on the master clock, played back to back; words: [(start, end, text)] on the
    Short's own clock; audio: stereo float array for the whole Short."""
    os.makedirs(tmp_dir, exist_ok=True)
    total = sum(s["dur"] for s in segments)
    wav_raw, wav = os.path.join(tmp_dir, "_mix.wav"), os.path.join(tmp_dir, "_mix_norm.wav")
    n = int(round(total * SR))
    audio = audio[:n] if len(audio) >= n else np.pad(audio, ((0, n - len(audio)), (0, 0)))
    save_stereo(wav_raw, audio / (np.max(np.abs(audio)) + 1e-9) * 0.9)
    loudnorm(wav_raw, wav)
    cks = chunks(words)
    cache = {}

    def caption_at(t):
        for ci, ck in enumerate(cks):
            s, e = ck[0][0], ck[-1][1]
            nxt = cks[ci + 1][0][0] if ci + 1 < len(cks) else e + 0.6
            if s - 0.05 <= t < min(nxt, e + 0.6):
                act = max([i for i, w in enumerate(ck) if w[0] <= t + 0.03] or [0])
                key = (ci, act)
                if key not in cache:
                    cache[key] = caption_png(ck, act)
                return cache[key]
        return None

    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{CW}x{CH}",
                            "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                            out_mp4], stdin=subprocess.PIPE)
    t = 0.0
    k = 0
    for seg in segments:
        for fr in segment_frames(seg["master"], seg["t0"], seg["dur"], seg["crop"]):
            tt = k / FPS
            hdr = end_header if (end_header is not None and tt >= total - end_sec) else header
            enc.stdin.write(compose(fr, hdr, caption_at(tt)).tobytes())
            k += 1
        t += seg["dur"]
    enc.stdin.close()
    enc.wait()
    return total


# ================================================================ native vertical Shorts
# The map is drawn by the film's own renderer straight into a 1080x1920 frame (renderer.set_frame), so the
# battlefield fills the phone screen: same troops, arrows, terrain, stamps and portrait cards, with a compact
# clock card under the headline and no minimap, loss box or bottom card (the Short's captions carry the words).
VW, VH = 1080, 1920
RW, RH = 864, 1536    # the map is drawn at 80% and scaled up: every figure, label and card 25% larger on a phone
V_FPS = 30
LAND = 1920 / 1080


def _vbox(bbox, cx, cy, w):
    """The vertical view centred at (cx, cy) and w px wide in the 1920x1080 frame that shows bbox."""
    from engine.geo import fit_aspect
    land = fit_aspect(bbox, LAND)
    lw, lh = land[2] - land[0], land[3] - land[1]
    lon = land[0] + cx / 1920 * lw
    lat = land[3] - cy / 1080 * lh
    half_w = w / 1920 * lw / 2
    k = math.cos(math.radians(lat))
    half_h = half_w * k / (VW / VH)
    return [lon - half_w, lat - half_h, lon + half_w, lat + half_h]


def vertical_story(story, focus, default_w=0.55, cue_focus=None):
    """A copy of the story whose camera boxes are vertical views. focus = {beat: (cx_px, cy_px, w_px)} in the
    film's 1920x1080 frame: the vertical view is centred there and about w_px of the film's width wide.
    Word-timed camera moves (beat camera_cues) get vertical views too: cue_focus = {(beat, k): (cx, cy, w)} in
    the frame of the k-th cue's view, else that view's centre at the beat's width share (hybrid look, Dec 2026)."""
    import copy
    sv = copy.deepcopy(story)
    for i, b in enumerate(sv["beats"]):
        cx, cy, w = focus.get(i, (960, 540, default_w * 1920))
        for k, cc in enumerate(b.get("camera_cues", [])):
            cc["bbox"] = _vbox(cc["bbox"], *(cue_focus or {}).get((i, k), (960, 540, w)))
        b["camera_bbox"] = _vbox(b["camera_bbox"], cx, cy, w)
    return sv


def _beat_timing(story, i, prev):
    """(duration, move, draw) seconds of beat i, as the film's build plans it (build_full_video.beat_plan): the
    camera move, then either a held picture (draw == move) or, for living motion and word cues, every frame drawn
    to the beat's end with the camera settled early (draw == duration). story must be prepared (prepare_story)."""
    import build_full_video as B
    from engine.motion_fx import is_live
    b = story["beats"][i]
    duration = float(b.get("duration_sec", 5.0))
    if not B.beat_changes(prev, b):
        move = 0.0
    elif story.get("_timeline"):
        move = max(1.5, duration * 0.85)
    else:
        move = min(3.5, max(1.5, duration * 0.30))
    draw = duration if is_live(story, i) else move
    if draw == duration and move > 0:
        move = min(move, float(b.get("move_sec", min(4.0, max(2.5, 0.3 * duration)))))
    return duration, move, draw


_PREP = {}


def _prepared(story):
    """The story as the renderer sees it (prepare_story on a copy, once): timing must match the drawing workers."""
    if story.get("_timeline") is not None or story.get("_prepared"):
        return story
    key = id(story)
    if key not in _PREP:
        import copy
        from engine.timeline import prepare_story
        st = copy.deepcopy(story)
        prepare_story(st)
        _PREP[key] = st
    return _PREP[key]


def frame_jobs(story, picks):
    """picks: [(beat, t_in_beat)] per output frame -> what to draw: ("move", beat, i) or ("hold", beat, zoom).
    A beat with living motion or word cues is drawn on every frame ("move" all the way): a held picture would
    freeze its aircraft, fires and cues."""
    import build_full_video as B
    story = _prepared(story)
    out, cache = [], {}
    for bi, t in picks:
        if bi not in cache:
            cache[bi] = _beat_timing(story, bi, B.previous_state(story, bi))
        duration, move, draw = cache[bi]
        n_draw = int(round(draw * V_FPS))
        if t < draw and n_draw > 0:
            out.append(("move", bi, min(n_draw - 1, int(t * V_FPS))))
        else:
            hold = max(1e-6, duration - move)
            u = min(1.0, max(0.0, (t - move) / hold))
            out.append(("hold", bi, 1.0 + (B.HOLD_DRIFT - 1.0) * u * u * (3 - 2 * u)))
    return out


_V = {}


def _v_init(project_slug, story_path, frames_dir):
    """Worker setup: vertical frame size, the vertical story and its base map (loaded once per process)."""
    from engine import renderer as R
    from engine.timeline import prepare_story
    from engine.basemap import prepare_satellite_tiles
    R.set_frame(RW, RH)
    story = json.load(open(story_path, encoding="utf-8"))
    prepare_story(story)
    from engine import explainer                    # word cues -> seconds (audio/words/beat_XXX.json)
    explainer.resolve(story, os.path.join("projects", project_slug))
    gis = os.path.join("projects", project_slug, "gis")
    prepare_satellite_tiles(gis, story["meta"].get("satellite_grade", "dark"))
    base_png = os.path.join(gis, "base_mosaic_v.png")
    _V.update(story=story, palette=R.load_palette(), gis=gis, frames=frames_dir,
              base=R.load_base_mosaic(base_png) if os.path.exists(base_png) else None)


def _v_state(story, bi, prev, x, n_move, n_draw=0):
    import build_full_video as B
    from engine.geo import scale_bbox
    from engine.timeline import state_at, LEAD_IN
    smooth = lambda v: v * v * (3.0 - 2.0 * v)
    t = min(1.0, x / n_move)
    since = x / V_FPS
    clock = smooth(min(1.0, since / LEAD_IN)) if story.get("_timeline") else t
    st = state_at(story, bi, prev, smooth(t), clock, since=since)
    if n_draw > n_move and x > n_move:
        # drawn to the end: the camera keeps pushing in slowly after it has arrived, as in the film
        u = (x - n_move) / float(max(1, n_draw - n_move))
        st["camera_bbox"] = scale_bbox(st["camera_bbox"], 1.0 / (1.0 + (B.HOLD_DRIFT - 1.0) * smooth(u)))
    return st, t


def _v_draw(job):
    import build_full_video as B
    from engine import renderer as R
    from engine.timeline import state_at
    kind, bi, x = job
    story = _V["story"]
    prev = B.previous_state(story, bi)
    duration, move, draw = _beat_timing(story, bi, prev)
    n_move = max(1, int(round(move * V_FPS)))
    n_draw = int(round(draw * V_FPS))
    os.makedirs(_V["frames"], exist_ok=True)
    if kind == "move":
        out = os.path.join(_V["frames"], f"b{bi:02d}_m{x:04d}.png")
        if os.path.exists(out):
            return
        if x > 0 and _V.get("last") != (bi, x - 1):
            # warm the label memory on the previous frame so labels hold still across workers' chunks
            st, t = _v_state(story, bi, prev, x - 1, n_move, n_draw)
            R.render_beat_frame(story, st, _V["palette"], out + ".warm.png", progress=t, gis_dir=_V["gis"], base=_V["base"])
            os.remove(out + ".warm.png")
        st, t = _v_state(story, bi, prev, x, n_move, n_draw)
        R.render_beat_frame(story, st, _V["palette"], out, progress=t, gis_dir=_V["gis"], base=_V["base"])
        _V["last"] = (bi, x)
    else:
        out = os.path.join(_V["frames"], f"b{bi:02d}_hold_map.png")
        if os.path.exists(out):
            return
        R.render_beat_frame(story, state_at(story, bi, prev, 1.0, 1.0), _V["palette"], out, progress=1.0,
                            gis_dir=_V["gis"], hud_png=out.replace("_map.png", "_hud.png"), base=_V["base"])
        _V["last"] = None


def render_vertical_frames(project_slug, story_v, jobs, frames_dir, workers=3):
    """Draws every vertical map frame the Shorts need (in parallel), plus each held beat's map and HUD layers."""
    from concurrent.futures import ProcessPoolExecutor
    import build_full_video as B
    from engine import renderer as R
    from engine.geo import fit_aspect, scale_bbox
    from engine.timeline import prepare_story
    from engine.basemap import prepare_satellite_tiles
    os.makedirs(frames_dir, exist_ok=True)
    story_path = os.path.join(frames_dir, "story_vertical.json")
    json.dump(story_v, open(story_path, "w", encoding="utf-8"))
    # the vertical base map, drawn once at the scale of the closest vertical view
    R.set_frame(RW, RH)
    st = json.load(open(story_path, encoding="utf-8"))
    prepare_story(st)
    beats = sorted({j[1] for j in jobs})
    views = []
    for i in beats:
        b = st["beats"][i]
        views += [fit_aspect(b["camera_bbox"]), fit_aspect(scale_bbox(b["camera_bbox"], 1.0 / B.HOLD_DRIFT)),
                  fit_aspect(B.previous_state(st, i)["camera_bbox"])]
        views += [fit_aspect(c["bbox"]) for c in b.get("camera_cues", [])]
    gis = os.path.join("projects", project_slug, "gis")
    prepare_satellite_tiles(gis, st["meta"].get("satellite_grade", "dark"))
    if st["meta"].get("base_mosaic", True):
        R.build_base_mosaic(st, R.load_palette(), gis, os.path.join(gis, "base_mosaic_v.png"), views)
    else:
        # films spanning a sea and single bridges (meta.base_mosaic false; D-Day, Dec 2026) draw the map per frame,
        # as the film does: one mosaic cannot cover the locate pull-outs and stay sharp on the close-ups
        for f in ("base_mosaic_v.png", "base_mosaic_v.png.json"):
            if os.path.exists(os.path.join(gis, f)):
                os.remove(os.path.join(gis, f))
    todo, seen = [], set()
    for kind, bi, x in jobs:
        key = (kind, bi, x if kind == "move" else 0)
        if key not in seen:
            seen.add(key)
            todo.append(key)
    todo.sort(key=lambda j: (j[1], j[0], j[2]))      # in order within a beat: label memory follows the motion
    print(f"[Shorts] Drawing {len(todo)} vertical map frames with {workers} workers...")
    with ProcessPoolExecutor(max_workers=workers, initializer=_v_init,
                             initargs=(project_slug, story_path, frames_dir)) as pool:
        list(pool.map(_v_draw, todo, chunksize=15))


_HOLD = {}


def vertical_frame(frames_dir, job):
    kind, bi, x = job
    if kind == "move":
        return Image.open(os.path.join(frames_dir, f"b{bi:02d}_m{x:04d}.png")).convert("RGB").resize((VW, VH), Image.LANCZOS)
    key = os.path.join(frames_dir, f"b{bi:02d}_hold")
    if key not in _HOLD:
        _HOLD.clear()
        _HOLD[key] = (Image.open(key + "_map.png").convert("RGB"), Image.open(key + "_hud.png").convert("RGBA"))
    base, hud = _HOLD[key]
    z = x
    cx, cy = RW / 2.0, RH / 2.0
    fr = base.transform((RW, RH), Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)),
                        resample=Image.BICUBIC).convert("RGBA")
    fr.alpha_composite(hud)
    return fr.convert("RGB").resize((VW, VH), Image.LANCZOS)


def _gradients():
    """Dark fades behind the headline (top) and the captions (bottom); the map shows through everywhere else."""
    g = np.zeros((VH, VW, 4), np.uint8)
    y = np.arange(VH, dtype=np.float32)[:, None] * np.ones((1, VW), np.float32)
    top = np.clip(1 - y / 560.0, 0, 1) ** 1.3 * 0.82
    bot = np.clip((y - 1300) / 620.0, 0, 1) ** 1.2 * 0.85
    g[..., 3] = (np.maximum(top, bot) * 255).astype(np.uint8)
    return Image.fromarray(g, "RGBA")


def compose_vertical(frame, header, caption, grad):
    fr = frame.convert("RGBA")
    fr.alpha_composite(grad)
    fr.alpha_composite(header, (0, 0))
    if caption is not None:
        fr.alpha_composite(caption, (0, CAP_Y))
    return fr.convert("RGB")


def render_vertical(out_mp4, frame_fn, n_frames, words, audio, header, end_header=None, end_sec=2.6, tmp_dir="."):
    """frame_fn(k) -> the k-th 1080x1920 picture (RGB). Captions, headline and fades are laid on top."""
    os.makedirs(tmp_dir, exist_ok=True)
    total = n_frames / V_FPS
    wav_raw, wav = os.path.join(tmp_dir, "_mix.wav"), os.path.join(tmp_dir, "_mix_norm.wav")
    n = int(round(total * SR))
    audio = audio[:n] if len(audio) >= n else np.pad(audio, ((0, n - len(audio)), (0, 0)))
    save_stereo(wav_raw, audio / (np.max(np.abs(audio)) + 1e-9) * 0.9)
    loudnorm(wav_raw, wav)
    cks = chunks(words)
    cache = {}
    grad = _gradients()

    def caption_at(t):
        for ci, ck in enumerate(cks):
            s, e = ck[0][0], ck[-1][1]
            nxt = cks[ci + 1][0][0] if ci + 1 < len(cks) else e + 0.6
            if s - 0.05 <= t < min(nxt, e + 0.6):
                act = max([i for i, w in enumerate(ck) if w[0] <= t + 0.03] or [0])
                if (ci, act) not in cache:
                    cache[(ci, act)] = caption_png(ck, act)
                return cache[(ci, act)]
        return None

    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}",
                            "-r", str(V_FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                            out_mp4], stdin=subprocess.PIPE)
    for k in range(n_frames):
        t = k / V_FPS
        hdr = end_header if (end_header is not None and t >= total - end_sec) else header
        enc.stdin.write(compose_vertical(frame_fn(k), hdr, caption_at(t), grad).tobytes())
    enc.stdin.close()
    enc.wait()
    return total


def cold_open_frames(backdrop, hook, dur, fps=V_FPS):
    """The film's cold open redrawn for a phone: the battlefield dark and soft behind a counter rolling up to the
    sourced number, its label, and the red closing line (same timing as engine/titles.render_hook)."""
    import textwrap
    from engine import titles as T
    serif_b = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\GARABD.TTF", s)
    serif_i = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\GARAIT.TTF", s)
    target = int(hook.get("count_to", 0))
    c0, c1 = T.HOOK_COUNT_FROM, dur - T.HOOK_TAIL
    soft = backdrop.filter(ImageFilter.GaussianBlur(8))
    soft = Image.blend(soft, soft.convert("L").convert("RGB"), 0.35)
    lab = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lab)
    for j, ln in enumerate(textwrap.wrap(hook.get("count_label", ""), 30)):
        d.text((VW / 2, 1090 + j * 72), ln, font=serif_i(58), fill=(226, 218, 198), anchor="mm")
    line = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
    dl, f_line = ImageDraw.Draw(line), serif_b(78)
    rows = [""]                                    # wrapped to the frame (D-Day's line ran off both sides)
    for w in hook.get("line", "").split():
        trial = (rows[-1] + " " + w).strip()
        if rows[-1] and dl.textlength(trial, font=f_line) > VW * 0.84:
            rows.append(w)
        else:
            rows[-1] = trial
    for j, ln in enumerate(rows):
        dl.text((VW / 2, 1270 + j * 88), ln, font=f_line, fill=(232, 92, 84), anchor="mm")
    ramp = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))
    frames = []
    n = int(round(dur * fps))
    for k in range(n):
        t = k / fps
        z = 1.0 + 0.10 * (k / max(1, n - 1))
        cx, cy = VW / 2, VH / 2
        fr = soft.transform((VW, VH), Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)),
                            resample=Image.BILINEAR)
        dark = max(1.0 - 0.55 * ramp(t, 0.0, 0.8), ramp(t, dur - 0.35, dur))
        fr = Image.fromarray((np.asarray(fr).astype(np.float32) * (1 - dark * 0.95)).astype(np.uint8)).convert("RGBA")
        for layer, (a0, a1) in ((lab, (c0 + 0.2, c0 + 0.9)), (line, (c1 + 0.2, c1 + 0.9))):
            a = ramp(t, a0, a1) * (1 - ramp(t, dur - 0.35, dur))
            if a > 0:
                l2 = layer.copy()
                l2.putalpha(l2.getchannel("A").point(lambda v: int(v * a)))
                fr.alpha_composite(l2)
        if t >= c0 - 0.2:
            shown = int(round(target * (1 - (1 - min(1.0, (t - c0) / max(0.1, c1 - c0))) ** 3))) if t >= c0 else 0
            shown = target if t >= c1 else shown
            a = ramp(t, c0 - 0.2, c0 + 0.3) * (1 - ramp(t, dur - 0.35, dur))
            txt = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
            dd = ImageDraw.Draw(txt)
            dd.text((VW / 2, 900), f"{shown:,}", font=serif_b(250), fill=(247, 241, 223, int(255 * a)), anchor="mm")
            if t >= c1:
                wl = 190 * ramp(t, c1, c1 + 0.4)
                dd.line((VW / 2 - wl, 1010, VW / 2 + wl, 1010), fill=(200, 62, 59, int(255 * a)), width=5)
            fr.alpha_composite(txt)
        frames.append(fr.convert("RGB"))
    return frames
