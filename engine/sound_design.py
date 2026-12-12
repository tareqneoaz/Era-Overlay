#!/usr/bin/env python3
"""
Era Overlay sound design: the whole film's soundtrack, mixed like a documentary.

  Voice     narration stem cleaned and shaped with an FFmpeg broadcast chain: high-pass, warmth cut,
            presence lift, de-esser, compressor, limiter.
  Music     the code-made score follows the story: calm or battle bed per beat, an intensity curve
            (quiet under the cold-open counter, a swell on the title, lifted on "climax" beats, softer but
            never silent on quote beats; owner rule 6 Dec 2026: the music never breaks), and three-band ducking: the voice's band (300 Hz-4 kHz) is carved
            deepest, so the words stay clear while the low end and air keep the music full.
  Space     every effect is panned toward where its action sits on screen; ambience is wide and decorrelated.
  Accents   a rising sweep into the title and into climax beats; deep impacts on the title reveal, at the end
            of the cold-open counter and when a battle marker lands; soft ticks while the counter runs.
  Punchy    (default, meta.sound_style; "classic" turns it off) a trailer boom on every scene change, a sweep
            then a short dip (to about half, never silence) before the boom on climax beats and the title reveal, a clock-tick
            pulse with low drums on battle beats, music that builds through battle beats, louder whooshes.
  Master    peak-safe sum here; build_full_video.py applies glue compression and two-pass loudness
            normalisation (-14 LUFS, true peak -1 dB) when muxing.
"""
import math
import os
import subprocess

import numpy as np
from scipy.signal import butter, sosfiltfilt

from engine.sfx_synth import (SR, GUNFIRE_CUES, CUE_GAIN, music_loop, load_wav, save_wav, _place, _decode,
                              _moving_average, _duck_envelope)

VOICE_CHAIN = ("highpass=f=85,lowpass=f=15000,"
               "equalizer=f=220:t=q:w=1.0:g=-2.5,"          # less boxiness
               "equalizer=f=3400:t=q:w=1.3:g=2.5,"          # presence / intelligibility
               "equalizer=f=11000:t=h:w=0.8:g=1.5,"         # a little air
               "deesser=i=0.35:m=0.5:f=0.5,"
               "acompressor=threshold=-21dB:ratio=3:attack=6:release=110:makeup=2.5:knee=4,"
               "alimiter=limit=0.9:attack=3:release=40")


# ---------------------------------------------------------------- accents (synthesised, no files needed)
def _env(n, attack, release):
    a = np.minimum(1.0, np.arange(n) / max(1, int(attack * SR)))
    r = np.exp(-np.arange(n) / max(1, release * SR))
    return a * r


def impact(seconds=3.0, depth=1.0):
    """A deep cinematic hit: falling sub tone, a short noise transient and a long dark tail."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    f = 62 * np.exp(-t * 1.4) + 30
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.004, 0.9)
    noise = np.random.default_rng(7).normal(0, 1, n)
    sos = butter(2, [60, 1800], btype="band", fs=SR, output="sos")
    crack = sosfiltfilt(sos, noise) * _env(n, 0.001, 0.12) * 0.6
    sos_t = butter(2, 400, btype="low", fs=SR, output="sos")
    tail = sosfiltfilt(sos_t, noise) * _env(n, 0.05, 1.3) * 0.25
    x = (sub + crack + tail) * depth
    x /= np.max(np.abs(x)) + 1e-9
    return np.stack([x, np.roll(x, int(0.011 * SR))], axis=1)


def riser(seconds=3.0):
    """Noise that climbs through four bands with a rising tone, ending abruptly (lands on the next event)."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    frac = t / seconds
    noise = np.random.default_rng(11).normal(0, 1, n)
    x = np.zeros(n)
    for k, (lo, hi) in enumerate([(250, 800), (600, 1900), (1400, 4500), (3000, 9500)]):
        band = sosfiltfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), noise)
        x += band * np.clip(1 - np.abs(frac * 3 - k), 0, 1)
    tone = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2.2 * frac)) / SR) * 0.3
    x = (x / (np.max(np.abs(x)) + 1e-9) + tone) * frac ** 2.2
    x /= np.max(np.abs(x)) + 1e-9
    return np.stack([x, np.roll(x, int(0.007 * SR))], axis=1)


def boom(seconds=2.6):
    """Trailer boom ("braam"): a sub that falls from about 58 to 33 Hz, a dark low-brass body and a soft crack.
    Most of its energy sits below the voice, so it is felt more than heard."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    f = 33 + 25 * np.exp(-t * 3.0)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.003, 0.8)
    body = sum(np.sin(2 * np.pi * 55 * h * (1 + 0.004 * (h % 3 - 1)) * t) / h for h in range(1, 9))
    body = sosfiltfilt(butter(2, 520, btype="low", fs=SR, output="sos"), body) * _env(n, 0.012, 0.55) * 0.55
    noise = np.random.default_rng(21).normal(0, 1, n)
    crack = sosfiltfilt(butter(2, [90, 1400], btype="band", fs=SR, output="sos"), noise) * _env(n, 0.001, 0.07) * 0.5
    x = sub + body + crack
    x /= np.max(np.abs(x)) + 1e-9
    return np.stack([x, np.roll(x, int(0.013 * SR))], axis=1)


def thump():
    """A short low drum hit for the rhythmic pulse."""
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(48 + 55 * np.exp(-t * 28)) / SR) * _env(n, 0.002, 0.09)
    return x / (np.max(np.abs(x)) + 1e-9)


def pulse_track(total, beats, moods, starts):
    """A clock-like rhythmic pulse that never lets the film go flat: soft ticks on every half beat (96 bpm),
    low drum hits on battle beats (every beat on climaxes), rising through each beat; silent under quote
    and aftermath beats."""
    out = np.zeros((total, 2))
    tk, th = tick(), thump()
    step = 60.0 / 96 / 2
    for b, m, s, e in zip(beats, moods, starts[:-1], starts[1:]):
        if b.get("troop_opacity") is not None or float(b.get("tts_pause_before", 0.0)) > 0:
            continue
        lv = 1.3 if b.get("climax") else (1.0 if m == "battle" else 0.55)
        k, x = 0, s
        while x < e - 0.2:
            grow = lv * (0.7 + 0.3 * (x - s) / max(0.1, e - s))
            on_beat = k % 2 == 0
            _place(out, _pan(tk, 0.35 if k % 4 < 2 else -0.35), x, (0.55 if on_beat else 0.3) * grow)
            if m == "battle" and on_beat and (b.get("climax") or k % 4 == 0):
                _place(out, th, x, 0.9 * grow)
            k, x = k + 1, x + step
    return out


def _dip(total, at_list, length=0.45, floor=0.55):
    """Gain curve that leans back just before each hit and snaps back on it, so the hit lands. Owner rule
    (6 Dec 2026): the music must never break, so it only dips to about half (it used to drop to near
    silence, a trailer "suck-out" that read as a gap in the sound)."""
    g = np.ones(total)
    n = int(length * SR)
    ramp = int(0.15 * SR)
    for at in at_list:
        i1 = int(at * SR)
        i0 = max(0, i1 - n)
        if i1 <= 0 or i0 >= total:
            continue
        seg = np.full(i1 - i0, floor)
        r = min(ramp, len(seg))
        seg[:r] = np.linspace(1.0, floor, r)
        g[i0:min(i1, total)] = np.minimum(g[i0:min(i1, total)], seg[:min(i1, total) - i0])
    return g


def tick():
    n = int(0.035 * SR)
    noise = np.random.default_rng(3).normal(0, 1, n)
    sos = butter(2, [2500, 7000], btype="band", fs=SR, output="sos")
    x = sosfiltfilt(sos, noise) * _env(n, 0.0005, 0.006)
    return x / (np.max(np.abs(x)) + 1e-9)


def _pan(clip, pan):
    """Constant-power pan of a mono/stereo clip (-1 left .. +1 right)."""
    if clip.ndim == 1:
        clip = np.stack([clip, clip], axis=1)
    a = (pan + 1) * math.pi / 4
    return clip * np.array([math.cos(a), math.sin(a)]) * math.sqrt(2)


def _action_pan(beat):
    """Where the beat's action sits across the screen (-0.8 .. 0.8): its first marker, arrow tip or caption."""
    pts = [m["coordinates"] for m in beat.get("markers", []) if not m.get("small")]
    pts += [v["coordinates"][-1] for v in beat.get("vectors", []) if v.get("coordinates")]
    pts += [c["coordinates"] for c in beat.get("callouts", [])]
    cam = beat.get("camera_bbox")
    if not pts or not cam:
        return 0.0
    cx, w = (cam[0] + cam[2]) / 2, (cam[2] - cam[0]) / 2
    return float(np.clip((pts[0][0] - cx) / max(1e-9, w) * 0.8, -0.8, 0.8))



# ---------------------------------------------------------------- living battle bed
def battle_bed(seconds, intensity=1.0, seed=0):
    """A battle heard across the field, built from many small events so it never loops: scattered musket
    crackle and rolling volleys (each shot its own pitch, distance and side), distant cannon booms rolling
    across the hills, and a low continuous roar. `intensity` 0..1.5 scales how busy it is."""
    n = int(seconds * SR)
    out = np.zeros((n, 2))
    if n <= 0 or intensity <= 0:
        return out
    rng = np.random.default_rng(seed)
    # one musket shot: sharp crack + short noisy body, then the filtered "distance" tail
    shot_len = int(0.35 * SR)
    noise = rng.normal(0, 1, (8, shot_len))
    shots = []
    for k in range(8):
        lo, hi = rng.uniform(500, 900), rng.uniform(2500, 5000)
        body = sosfiltfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), noise[k])
        env = np.exp(-np.arange(shot_len) / (rng.uniform(0.02, 0.05) * SR))
        tail = sosfiltfilt(butter(2, 700, btype="low", fs=SR, output="sos"), noise[k]) * np.exp(-np.arange(shot_len) / (0.12 * SR)) * 0.5
        x = body * env + tail
        shots.append(x / (np.max(np.abs(x)) + 1e-9))
    def add(clip, t0, gain, pan):
        i0 = int(t0 * SR)
        if i0 >= n:
            return
        m = min(len(clip), n - i0)
        a = (pan + 1) * math.pi / 4
        out[i0:i0 + m, 0] += clip[:m] * gain * math.cos(a)
        out[i0:i0 + m, 1] += clip[:m] * gain * math.sin(a)
    # scattered skirmish fire
    t = 0.0
    while t < seconds:
        t += rng.exponential(1.0 / (5.0 * intensity))
        add(shots[rng.integers(8)], t, rng.uniform(0.15, 0.55), rng.uniform(-0.9, 0.9))
    # rolling volleys: a line of men firing within half a second
    t = rng.uniform(0.5, 3.0)
    while t < seconds:
        pan0 = rng.uniform(-0.7, 0.7)
        for j in range(int(rng.integers(12, 30))):
            add(shots[rng.integers(8)], t + rng.uniform(0, 0.6), rng.uniform(0.35, 0.8), pan0 + rng.uniform(-0.15, 0.15))
        t += rng.uniform(2.5, 6.0) / intensity
    # distant cannon: low boom rolling off the hills
    boom_len = int(2.5 * SR)
    bn = rng.normal(0, 1, boom_len)
    boom = sosfiltfilt(butter(2, [30, 260], btype="band", fs=SR, output="sos"), bn)
    boom *= np.exp(-np.arange(boom_len) / (0.55 * SR)) * np.minimum(1, np.arange(boom_len) / (0.01 * SR))
    boom /= np.max(np.abs(boom)) + 1e-9
    t = rng.uniform(0.5, 2.5)
    while t < seconds:
        add(boom, t, rng.uniform(0.6, 1.0), rng.uniform(-0.8, 0.8))
        add(boom * 0.35, t + rng.uniform(0.4, 0.9), 1.0, rng.uniform(-0.8, 0.8))     # echo off the ridges
        t += rng.uniform(2.0, 6.0) / intensity
    # low roar of a large battle
    roar = sosfiltfilt(butter(2, [40, 400], btype="band", fs=SR, output="sos"), rng.normal(0, 1, (2, n)), axis=1).T
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / SR / 7.0 + rng.uniform(0, 6))
    out += roar / (np.max(np.abs(roar)) + 1e-9) * 0.35 * swell[:, None]
    return out / (np.max(np.abs(out)) + 1e-9)

# ---------------------------------------------------------------- voice
def _process_voice(voice, tmp_dir):
    """Runs the narration stem through the broadcast chain (FFmpeg); returns the processed stem."""
    raw, done = os.path.join(tmp_dir, "voice_raw.wav"), os.path.join(tmp_dir, "voice_processed.wav")
    save_wav(raw, voice)
    try:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", VOICE_CHAIN, "-ar", str(SR), "-ac", "1", done],
                       check=True)
        out = load_wav(done)
        out = out[:len(voice)] if len(out) >= len(voice) else np.pad(out, (0, len(voice) - len(out)))
        return out / (np.max(np.abs(out)) + 1e-9) * 0.89
    except Exception as e:
        print(f"[Audio] Voice chain skipped ({e})")
        return voice


def _bands(x):
    """Splits a stereo signal into low (<300 Hz), mid (300 Hz-4 kHz) and high (>4 kHz) bands."""
    lo = sosfiltfilt(butter(4, 300, btype="low", fs=SR, output="sos"), x, axis=0)
    hi = sosfiltfilt(butter(4, 4000, btype="high", fs=SR, output="sos"), x, axis=0)
    return lo, x - lo - hi, hi


# ---------------------------------------------------------------- the mix

def approved_music(meta, total_sec=None):
    """The film's score, as the owner approved it (owner rule, 11 Dec 2026: "same boring piano background music").
    story meta "music" = {"source": "file", "path": "projects/<slug>/audio/music/score.wav", "owner_words": "..."}
    for the film's own approved score, or {"source": "builtin", "owner_words": "..."} only when the owner chose
    the old built-in score for this film. Returns ("file", stereo array) or ("builtin", None); stops otherwise."""
    m = meta.get("music") or {}
    if not m.get("owner_words"):
        raise SystemExit("[Music] This film's music has not been approved by the owner. Play the owner a sample "
                         "first (brand/PRODUCTION_WORKFLOW.md, Gate 3a), then record the approval in story meta "
                         "\"music\" with the owner's words.")
    if m.get("source") == "builtin":
        return "builtin", None
    if m.get("source") == "file" and m.get("path") and os.path.exists(m["path"]):
        score = _decode(m["path"])
        if score.ndim == 1:
            score = np.stack([score, score], axis=1)
        return "file", score
    raise SystemExit(f"[Music] The approved score file is missing: {m.get('path')}")


def build_soundtrack(project_slug, story, out_wav, moving_beats=(), vo_offset=0.0, intro_sec=0.0, outro_sec=0.0,
                     hook=None, title_sec=0.0, style=None, music_edges=(True, True), tail_sec=0.0, stems=None):
    """`intro_sec` covers everything before beat 1 (cold-open hook + title); `hook` = {"vo", "start", "sec",
    "count_from", "count_to"} (seconds) when the film opens with a cold open; `title_sec` = title card length.
    Segments of a film joined later (engine/segment_render.py --stems): `music_edges` = (fade in, fade out) of the
    score at this mix's start and end (a segment keeps its score running across a join), `tail_sec` = seconds of
    score after the end for the crossfade, `stems` = path prefix: the score and everything else are also saved,
    at the mix's exact scale, as <stems>_music.npy and <stems>_rest.npy (float32, SR, stereo)."""
    # "punchy" (default; meta.sound_style "classic" gives the older, quieter mix): trailer booms on every scene change, a short silence before the big hits,
    # a clock-like rhythmic pulse, music that builds through battle beats and louder camera whooshes
    punch = (style or story.get("meta", {}).get("sound_style", "punchy")) == "punchy"
    sfx_dir = os.path.join("projects", project_slug, "audio", "sfx")
    tmp_dir = os.path.join("projects", project_slug, "audio")
    from engine import explainer                        # word cues -> seconds, for their sounds
    explainer.resolve(story, os.path.join("projects", project_slug))
    beats = story["beats"]
    starts = intro_sec + np.concatenate([[0.0], np.cumsum([float(b.get("duration_sec", 5.0)) for b in beats])])
    end = starts[-1] + outro_sec
    total = int(end * SR) + SR + int(tail_sec * SR)
    t = np.arange(total) / SR
    hook_sec = float(hook["sec"]) if hook else 0.0
    title_at = hook_sec                       # title card starts right after the cold open

    # ---- voice stem
    voice = np.zeros(total)
    if hook and hook.get("vo") and os.path.exists(hook["vo"]):
        clip = _decode(hook["vo"])
        i0 = int(hook.get("start", 0.6) * SR)
        voice[i0:i0 + len(clip)] += clip[:total - i0]
    for b, s in zip(beats, starts):
        vo = b.get("vo_file", "")
        if vo and os.path.exists(vo):
            clip = _decode(vo)
            i0 = int((s + vo_offset + float(b.get("tts_pause_before", 0.0))) * SR)
            voice[i0:i0 + len(clip)] += clip[:total - i0]
    if np.max(np.abs(voice)) > 0:
        voice = _process_voice(voice / np.max(np.abs(voice)) * 0.89, tmp_dir)

    # ---- music: mood beds + intensity curve
    moods = [b.get("mood") or ("battle" if GUNFIRE_CUES & set(b.get("sfx_cues", [])) else "calm") for b in beats]
    beds = {m: None for m in set(moods) | {"calm"}}
    kind, score = approved_music(story.get("meta", {}))
    for m in beds:
        loop = score if kind == "file" else music_loop(mood=m)     # the built-in score only when the owner chose it
        beds[m] = np.tile(loop, (int(np.ceil(total / len(loop))), 1))[:total]
    weight = {m: np.zeros(total) for m in beds}
    level = np.zeros(total)
    weight["calm"][:int(starts[0] * SR)] = 1.0
    weight["calm"][int(starts[-1] * SR):] = 1.0
    level[:int(starts[0] * SR)] = 1.05                                  # title swell
    if hook:
        level[:int(hook_sec * SR)] = 0.35                               # tense, low under the cold open
    level[int(starts[-1] * SR):] = 0.95                                 # closing
    for b, m, s, e in zip(beats, moods, starts[:-1], starts[1:]):
        i0, i1 = int(s * SR), int(e * SR)
        weight[m][i0:i1] = 1.0
        lv = 0.75 if m == "calm" else 1.0
        if b.get("climax"):
            lv = 1.25
        if float(b.get("tts_pause_before", 0.0)) > 0:
            lv = 0.6                                                    # quotes: softer, never silent (owner, 6 Dec 2026)
        level[i0:i1] = lv
        if punch and m == "battle":
            level[i0:i1] = lv * np.linspace(0.85, 1.15, i1 - i0)            # the music builds through the beat
        elif punch:
            level[i0:i1] = lv * np.linspace(0.9, 1.08, i1 - i0)             # calm beats swell gently too: always moving
    smooth = int(1.5 * SR)
    music = sum(beds[m] * _moving_average(weight[m], smooth)[:, None] for m in beds)
    music *= _moving_average(level, int(2.0 * SR))[:, None]
    music *= ((np.minimum(1, t / 1.0) if music_edges[0] else np.ones_like(t))
              * (np.clip((end - t) / 3.5, 0, 1) if music_edges[1] else 1.0))[:, None]
    low, mid, high = _bands(music)
    music = (low * _duck_envelope(voice, 0.55)[:, None] + mid * _duck_envelope(voice, 0.86)[:, None]
             + high * _duck_envelope(voice, 0.6)[:, None])

    # ---- ambience: wide wind; distant battle rumble under gunfire beats
    amb = np.zeros((total, 2))
    wind = load_wav(os.path.join(sfx_dir, "winter_wind.wav"))
    for k, s in enumerate(np.arange(0, end, len(wind) / SR * 0.85)):
        _place(amb, _pan(wind if wind.ndim == 1 else wind.mean(axis=1), -0.6 if k % 2 else 0.6), s, 0.35)
    rumble = load_wav(os.path.join(sfx_dir, "battle_rumble.wav"))
    for b, s, e in zip(beats, starts[:-1], starts[1:]):
        if GUNFIRE_CUES & set(b.get("sfx_cues", [])):
            seg = np.zeros((int((e - s) * SR), 2))
            for k in np.arange(0, e - s, len(rumble) / SR * 0.8):
                _place(seg, rumble, k)
            n = len(seg)
            ramp = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.8 * SR))[:, None]
            _place(amb, seg * ramp, s, 1.0)
    # living battle bed: busier on climaxes, a faint distant crackle under calm beats of a fighting day
    bed = np.zeros((total, 2))
    for i, (b, m, s, e) in enumerate(zip(beats, moods, starts[:-1], starts[1:])):
        level = 1.4 if b.get("climax") else (1.0 if m == "battle" else 0.0)
        if b.get("troop_opacity") is not None or b.get("tts_pause_before"):
            level = 0.0                          # aftermath and quotes stay quiet
        if level <= 0:
            continue
        seg = battle_bed(e - s + 1.0, level, seed=i)
        k = len(seg)
        ramp = np.minimum(1, np.minimum(np.arange(k), k - np.arange(k)) / (1.0 * SR))[:, None]
        _place(bed, seg * ramp * (0.85 if level > 1 else 0.65), max(0.0, s - 0.5), 1.0)

    # ---- effects, panned to the action
    fx = np.zeros((total, 2))
    vary = np.random.default_rng(63)
    whooshes = ["whoosh", "whoosh_2", "whoosh_3"]
    hit, rise = impact(), riser()
    bm = boom() if punch else None
    dips = []                                  # moments the music and ambience lean back just before a hit
    for i, (b, s) in enumerate(zip(beats, starts)):
        pan = _action_pan(b)
        dur = float(b.get("duration_sec", 5.0))
        # living motion (engine/motion_fx.py): each aircraft, bomb, torpedo, gun and ship's fate is heard on the
        # frame where it happens, panned to where it is on screen
        from engine.motion_fx import sound_events
        from engine.timeline import LEAD_IN
        for cue, at, g, p_x in sound_events(b, LEAD_IN):
            p = os.path.join(sfx_dir, f"{cue}.wav")
            if os.path.exists(p) and 0 <= at < dur:
                clip = load_wav(p)
                _place(fx, _pan(clip if clip.ndim == 1 else clip.mean(axis=1), p_x * 0.8), s + at,
                       g * vary.uniform(0.85, 1.05))
        from engine import explainer                    # a soft pop or hit on each word-cued element
        for cue, at, g, p_x in explainer.sound_events(b):
            p = os.path.join(sfx_dir, f"{cue}.wav")
            if os.path.exists(p) and 0 <= at < dur:
                clip = load_wav(p)
                _place(fx, _pan(clip if clip.ndim == 1 else clip.mean(axis=1), p_x * 0.6), s + at, g)
        for k, cue in enumerate(b.get("sfx_cues", [])):
            p = os.path.join(sfx_dir, f"{cue}.wav")
            if os.path.exists(p):
                at = s + 0.6 + 1.4 * k + vary.uniform(0.0, 0.8)
                clip = load_wav(p)
                _place(fx, _pan(clip if clip.ndim == 1 else clip.mean(axis=1), pan * vary.uniform(0.7, 1.0)), at,
                       CUE_GAIN.get(cue, 0.8) * vary.uniform(0.8, 1.05))
        if i in moving_beats:
            w = os.path.join(sfx_dir, f"{whooshes[i % 3]}.wav")
            if os.path.exists(w):
                _place(fx, load_wav(w), max(0.0, s - 0.1), (0.32 if punch else 0.18) * vary.uniform(0.8, 1.1))
        if any(not m.get("small") and m.get("alpha", 1.0) > 0 for m in b.get("markers", [])):
            _place(fx, _pan(hit.mean(axis=1), pan), s + 0.6 * 0.85 * dur, 0.32)    # the marker lands
        if punch:
            if b.get("climax"):
                _place(fx, rise, max(0.0, s - 0.45 - len(rise) / SR), 0.5)        # sweep, dip, boom
                dips.append(s)
                _place(fx, bm, s, 1.4)
            elif i > 0 and not float(b.get("tts_pause_before", 0.0)):
                _place(fx, _pan(bm.mean(axis=1), pan * 0.5), s, 0.95)             # a boom on every scene change
        elif b.get("climax"):
            _place(fx, rise, max(0.0, s - len(rise) / SR), 0.45)                  # sweep into the climax
            _place(fx, hit, s, 0.55)

    # cold open: ticks while the counter runs, a hit when it stops, a sweep into the title, a hit on the reveal
    if hook:
        c0, c1 = float(hook.get("count_from", 1.0)), float(hook.get("count_to", hook_sec - 2.4))
        tk = tick()
        x = c0
        while x < c1:
            frac = (x - c0) / max(0.1, c1 - c0)
            _place(fx, _pan(tk, vary.uniform(-0.3, 0.3)), x, 0.22 * (1 - 0.5 * frac))
            x += 0.045 + 0.30 * frac ** 2                                         # slows as the count settles
        _place(fx, hit, c1, 0.7)
        if punch:
            _place(fx, bm, c1, 0.8)
        _place(fx, rise, max(0.0, title_at - len(rise) / SR + 0.05 - (0.45 if punch else 0.0)), 0.5)
    if starts[0] > 0:
        _place(fx, hit, title_at + 1.1, 0.85)                                     # title text reveal
        if punch:
            _place(fx, bm, title_at + 1.1, 0.9)
            dips.append(title_at + 1.1)
    bell = os.path.join(sfx_dir, "bell_toll.wav")
    if os.path.exists(bell) and outro_sec:
        _place(fx, load_wav(bell), starts[-1] + 1.5, 0.6)

    # ---- sum: voice on top; key effects about 6-8 dB under speech (owner rule, 11 Dec 2026: "the sound effect should
    # be realistic and loud enough to hear properly"; they sat ~14 dB under before); meta "fx_gain" tunes it per film
    # after the owner hears the segment previews; battle bed lifts in the gaps.
    # While the narrator speaks, effects dip further so every word stays clear (owner rule, 12 Dec 2026: "during
    # voiceover if sound effect happend keep the sound effects volume bit lower so that voiceover can listen
    # clearly"): meta "fx_duck" (default 0.55, about -7 dB under speech; it was 0.3, about -3 dB); in the pauses the
    # effects play at their full level
    duck_fx = _duck_envelope(voice, float(story.get("meta", {}).get("fx_duck", 0.55)))[:, None]
    duck_bed = _duck_envelope(voice, 0.5)[:, None]
    pulse = np.zeros((total, 2))
    if punch:
        pulse = pulse_track(total, beats, moods, starts)
        g = _dip(total, dips)[:, None]
        music, amb, bed, pulse = music * g, amb * g, bed * g, pulse * g
    mix = (np.stack([voice, voice], axis=1)
           + pulse * 0.18 * duck_bed
           + music * (0.25 if punch else 0.22)
           + amb * 0.09 * duck_fx
           + bed * 0.20 * duck_bed
           + fx * float(story.get("meta", {}).get("fx_gain", 0.55)) * duck_fx)
    norm = max(1.0, np.max(np.abs(mix)) / 0.97)
    mix /= norm
    save_wav(out_wav, mix)
    if stems:
        mus = music * (0.25 if punch else 0.22) / norm
        np.save(stems + "_music.npy", mus.astype(np.float32))
        np.save(stems + "_rest.npy", (mix - mus).astype(np.float32))
    print(f"[Audio] Sound design: processed narration, dynamic score, panned effects and accents -> {out_wav}")


MASTER_CHAIN = "acompressor=threshold=-18dB:ratio=2:attack=20:release=250:makeup=1.5:knee=6"


# A last true-peak guard after loudness normalisation: loudnorm alone, followed by AAC encoding, let peaks reach
# +0.3 to +0.8 dBTP (the first Pearl Harbor master, the v2 pilot); this limiter keeps the encoded file under -1 dBTP
PEAK_GUARD = ",alimiter=limit=0.84:attack=1:release=50:level=false"


def master_loudness(in_audio):
    """First pass of two-pass loudness normalisation: measures the mix after the glue compressor and returns
    the filter string that brings it to -14 LUFS / -1 dBTP linearly (no pumping)."""
    import json
    import re
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", in_audio, "-af",
                          MASTER_CHAIN + ",loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", out, re.S)
    if not m:
        return MASTER_CHAIN + ",loudnorm=I=-14:TP=-1.0:LRA=11" + PEAK_GUARD
    j = json.loads(m.group(0))
    return (MASTER_CHAIN + f",loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
            f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
            + PEAK_GUARD)
