#!/usr/bin/env python3
"""
Procedural Copyright-Free Sound for Era Overlay: effects, ambience, music bed and the final film mix.
Everything is synthesized from mathematical waveforms with NumPy & SciPy (0 copyright risk):
  effects   cannon_salvo, musket_volley, bell_toll, marching_drums, winter_wind, whoosh
  ambience  quiet wind for every film, distant battle rumble under beats that have gunfire cues
  music     slow minor-key string pad with soft timpani, looped seamlessly to the film's length
  mix       narration on top; music, ambience and effects automatically dip while the narrator speaks
"""
import os
import wave
import argparse
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SAMPLE_RATE = 44100
SR = SAMPLE_RATE
RNG = np.random.default_rng(1815)   # fixed seed: the same film always gets the same sound

GUNFIRE_CUES = {"cannon_salvo", "musket_volley", "distant_artillery"}


# ---------------------------------------------------------------- helpers

def save_wav(filename, data):
    """Writes mono or stereo float audio as 16-bit WAV, peak-normalised."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    data = np.asarray(data, dtype=np.float64)
    scaled = np.int16(data / (np.max(np.abs(data)) + 1e-9) * 30000)
    with wave.open(filename, "w") as wf:
        wf.setnchannels(1 if scaled.ndim == 1 else scaled.shape[1])
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(scaled.tobytes())


def load_wav(filename):
    with wave.open(filename, "r") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
        ch = wf.getnchannels()
    return raw.reshape(-1, ch) if ch > 1 else raw


def _t(seconds):
    return np.arange(int(SR * seconds)) / SR


def _filt(x, kind, freq, order=2):
    sos = butter(order, freq, btype=kind, fs=SR, output="sos")
    return sosfilt(sos, x)


def _reverb(x, seconds=2.2, mix=0.35, tone=4000):
    """Stereo hall reverb from two decaying-noise impulse responses."""
    n = int(SR * seconds)
    decay = np.exp(-np.arange(n) / SR * 6.9 / seconds)
    out = []
    for _ in range(2):
        ir = _filt(RNG.normal(0, 1, n), "low", tone) * decay
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
        wet = np.concatenate([fftconvolve(x, ir), [0.0]])[:len(x) + n]
        dry = np.concatenate([x, np.zeros(n)])
        out.append((1 - mix) * dry + mix * wet)
    return np.stack(out, axis=1)


def _place(track, clip, start_s, gain=1.0):
    """Adds a mono or stereo clip into a stereo track at start_s seconds."""
    if clip.ndim == 1:
        clip = np.stack([clip, clip], axis=1)
    i0 = int(start_s * SR)
    if i0 >= len(track):
        return
    n = min(len(clip), len(track) - i0)
    track[i0:i0 + n] += clip[:n] * gain


# ---------------------------------------------------------------- effects

def synth_cannon(path):
    """A battery firing: four distant booms, staggered, with a long rolling echo."""
    sig = np.zeros(int(SR * 3.2))
    for delay, level in [(0.0, 1.0), (0.38, 0.8), (0.95, 0.9), (1.55, 0.6)]:
        t = _t(1.6)
        thump = np.sin(2 * np.pi * (34 + 40 * np.exp(-t * 9)) * t) * np.exp(-t * 3.5)
        blast = _filt(RNG.normal(0, 1, len(t)), "low", 380) * np.exp(-t * 5.0)
        crack = _filt(RNG.normal(0, 1, len(t)), "band", [600, 2400]) * np.exp(-t * 40.0) * 0.4
        boom = (0.9 * thump + 1.4 * blast + crack) * level
        i = int(delay * SR)
        sig[i:i + len(boom)] += boom[:len(sig) - i]
    save_wav(path, _reverb(sig, 3.0, 0.45, tone=1800))


def synth_musket_volley(path):
    """A ripple of musket fire along a battalion line, with echo."""
    sig = np.zeros(int(SR * 2.0))
    for _ in range(46):
        start = abs(RNG.normal(0.25, 0.18))
        n = int(SR * 0.09)
        tt = np.arange(n) / SR
        crack = _filt(RNG.normal(0, 1, n), "band", [700, 4200]) * np.exp(-tt * 120)
        body = _filt(RNG.normal(0, 1, n), "low", 600) * np.exp(-tt * 30) * 1.6
        i = int(start * SR)
        if i + n < len(sig):
            sig[i:i + n] += (crack + body) * RNG.uniform(0.4, 1.0)
    save_wav(path, _reverb(sig, 2.2, 0.35, tone=3500))


def synth_bell_toll(path):
    """A church bell: inharmonic partials with long, staggered decays."""
    t = _t(5.0)
    f = 196.0
    partials = [(0.5, 0.5, 0.6), (1.0, 1.0, 0.9), (1.183, 0.6, 1.3), (1.506, 0.5, 1.6),
                (2.0, 0.45, 2.0), (2.514, 0.3, 2.6), (2.662, 0.25, 3.0), (3.011, 0.2, 3.5)]
    sig = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in partials)
    sig += _filt(RNG.normal(0, 1, len(t)), "band", [1500, 5000]) * np.exp(-t * 60) * 0.3   # clapper strike
    save_wav(path, _reverb(sig, 3.0, 0.3))


def synth_marching_drums(path):
    """Field drums: a steady left-right march with a short roll every bar."""
    bpm, bars = 112, 2
    beat = 60.0 / bpm
    sig = np.zeros(int(SR * beat * 4 * bars + SR))

    def hit(at, level):
        n = int(SR * 0.18)
        tt = np.arange(n) / SR
        snare = _filt(RNG.normal(0, 1, n), "band", [900, 6000]) * np.exp(-tt * 28)
        shell = np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 30) * 0.6
        i = int(at * SR)
        sig[i:i + n] += (snare + shell) * level

    for bar in range(bars):
        t0 = bar * 4 * beat
        for k in range(3):
            hit(t0 + k * beat, 1.0 if k == 0 else 0.7)
        for r in range(6):                        # roll on the 4th beat
            hit(t0 + 3 * beat + r * beat / 6, 0.45)
    save_wav(path, _reverb(sig, 1.6, 0.25))


def synth_winter_wind(path, seconds=12.0):
    """Gusting wind: filtered noise whose brightness and loudness drift slowly."""
    t = _t(seconds)
    noise = np.cumsum(RNG.normal(0, 1, len(t)))           # brown noise
    noise = _filt(noise - np.convolve(noise, np.ones(4000) / 4000, mode="same"), "band", [120, 1400])
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t + 1.3) * np.sin(2 * np.pi * 0.047 * t)
    hiss = _filt(RNG.normal(0, 1, len(t)), "band", [1800, 4200]) * 0.06 * gust
    sig = noise / (np.max(np.abs(noise)) + 1e-9) * gust + hiss
    fade = np.minimum(1, np.minimum(t, seconds - t) / 1.5)
    save_wav(path, sig * fade)


def synth_distant_artillery(path):
    """Artillery heard from far off: dull, low thuds rolling across the field, long tail, no sharp crack."""
    sig = np.zeros(int(SR * 5.0))
    for delay, level in [(0.0, 0.9), (0.7, 0.6), (1.6, 1.0), (2.3, 0.5), (3.1, 0.7)]:
        t = _t(2.0)
        thud = np.sin(2 * np.pi * (30 + 25 * np.exp(-t * 6)) * t) * np.exp(-t * 2.5)
        body = _filt(RNG.normal(0, 1, len(t)), "low", 180) * np.exp(-t * 3.0)
        i = int(delay * SR)
        sig[i:i + len(t)] += (thud + 1.3 * body)[:len(sig) - i] * level
    save_wav(path, _reverb(_filt(sig, "low", 400), 3.5, 0.55, tone=700))


def synth_cavalry_charge(path):
    """Massed cavalry: galloping hoofbeats rising to a charge, with sabre clashes over the top."""
    seconds = 4.5
    sig = np.zeros(int(SR * seconds))
    for horse in range(14):                            # many horses, each galloping slightly out of step
        stride = RNG.uniform(0.36, 0.44)
        t0 = RNG.uniform(0, stride)
        while t0 < seconds - 0.2:
            for off in (0.0, 0.07, 0.15):              # three-beat gallop
                n = int(SR * 0.06)
                tt = np.arange(n) / SR
                hit = (_filt(RNG.normal(0, 1, n), "band", [80, 700]) * np.exp(-tt * 70)
                       + np.sin(2 * np.pi * 95 * tt) * np.exp(-tt * 55) * 0.6)
                i = int((t0 + off) * SR)
                if i + n < len(sig):
                    sig[i:i + n] += hit * RNG.uniform(0.3, 0.7) * min(1.0, 0.3 + t0 / 2.5)
            t0 += stride
    for at in RNG.uniform(2.2, seconds - 0.4, 5):     # sabres clash as the charge strikes home
        tt = _t(0.6)
        ring = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in [(2350, 9), (3720, 12), (5110, 16)])
        i = int(at * SR)
        sig[i:i + len(tt)] += ring[:len(sig) - i] * RNG.uniform(0.15, 0.3)
    fade = np.minimum(1, np.minimum(_t(seconds), seconds - _t(seconds)) / 0.4)
    save_wav(path, _reverb(sig * fade, 1.8, 0.3, tone=3000))


def synth_whoosh(path, variant=0):
    """Soft camera-move whoosh: band-passed noise sweeping up then down (three variants, so moves don't repeat)."""
    t = _t((1.3, 1.6, 1.1)[variant % 3])
    noise = RNG.normal(0, 1, len(t))
    out = np.zeros_like(noise)
    low, span = ((350, 1600), (250, 1100), (450, 1900))[variant % 3]
    centres = low + span * np.sin(np.pi * t / t[-1]) ** 2
    hop = 1024
    for i in range(0, len(t), hop):                    # stepped filter sweep
        c = centres[i]
        seg = _filt(noise[max(0, i - 4096):i + hop], "band", [c * 0.6, c * 1.5])
        out[i:i + hop] = seg[-len(out[i:i + hop]):]
    env = np.sin(np.pi * t / t[-1]) ** 2
    save_wav(path, _reverb(out * env, 1.2, 0.3))


def synth_battle_rumble(path, seconds=14.0):
    """Distant battle: low rolling rumble with far-off guns, for looping under fighting beats."""
    t = _t(seconds)
    rumble = _filt(np.cumsum(RNG.normal(0, 1, len(t))), "band", [30, 160])
    rumble /= np.max(np.abs(rumble)) + 1e-9
    for at in np.sort(RNG.uniform(0.5, seconds - 2.0, 9)):
        tt = _t(1.8)
        boom = _filt(RNG.normal(0, 1, len(tt)), "low", 220) * np.exp(-tt * 3.0)
        i = int(at * SR)
        rumble[i:i + len(tt)] += boom * RNG.uniform(0.6, 1.4)
    fade = np.minimum(1, np.minimum(t, seconds - t) / 1.0)
    save_wav(path, _reverb(rumble * fade, 2.5, 0.4, tone=900))


SFX_LIBRARY = {
    "cannon_salvo": synth_cannon,
    "musket_volley": synth_musket_volley,
    "bell_toll": synth_bell_toll,
    "marching_drums": synth_marching_drums,
    "winter_wind": synth_winter_wind,
    "whoosh": synth_whoosh,
    "whoosh_2": lambda p: synth_whoosh(p, 1),
    "whoosh_3": lambda p: synth_whoosh(p, 2),
    "battle_rumble": synth_battle_rumble,
    "distant_artillery": synth_distant_artillery,
    "cavalry_charge": synth_cavalry_charge,
}
# How loud each cue sits in the effects layer (relative), so no single sound spikes over the others
CUE_GAIN = {"cannon_salvo": 0.8, "distant_artillery": 1.0, "musket_volley": 0.75, "cavalry_charge": 1.0,
            "bell_toll": 0.6, "marching_drums": 0.55, "winter_wind": 0.8}
# library effects (assets/sfx, all levelled to about -16 LUFS) default to 1.0; ambiences sit lower
CUE_GAIN.update({"harbour_morning": 0.6, "wind_open": 0.6, "fire_large": 0.7, "warship_underway": 0.7,
                 "crowd_cheer_distant": 0.6, "morse_radio": 0.6})


def generate_all_sfx(project_slug):
    sfx_dir = os.path.join("projects", project_slug, "audio", "sfx")
    for name, fn in SFX_LIBRARY.items():
        fn(os.path.join(sfx_dir, f"{name}.wav"))
    print(f"[SFX] Synthesized procedural WAV sound effects in {sfx_dir}")
    from engine import sfx_library                      # realistic effects (Gate 0 library) replace synthesised ones
    sfx_library.install(sfx_dir)
    from engine import explainer                        # soft pop / low hit for word-cued elements
    explainer.make_ui_sfx(sfx_dir)


# ---------------------------------------------------------------- music

NOTE = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def _hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] - 9) / 12 + (octave - 4))


# D minor: i - VI - III - VII - i - iv - V - i, each chord voiced low to high
PROGRESSION = [
    [("D", 2), ("D", 3), ("A", 3), ("F", 4), ("A", 4)],
    [("Bb", 1), ("Bb", 2), ("F", 3), ("D", 4), ("F", 4)],
    [("F", 2), ("F", 3), ("C", 4), ("A", 4), ("C", 5)],
    [("C", 2), ("C", 3), ("G", 3), ("E", 4), ("G", 4)],
    [("D", 2), ("D", 3), ("A", 3), ("F", 4), ("D", 5)],
    [("G", 1), ("G", 2), ("D", 3), ("Bb", 3), ("G", 4)],
    [("A", 1), ("A", 2), ("E", 3), ("C#", 4), ("A", 4)],
    [("D", 2), ("D", 3), ("A", 3), ("F", 4), ("A", 4)],
]


# Lead melody: two half-bar notes per chord (None = hold the previous note through the chord)
MELODY = [
    [("A", 4), ("F", 4)], [("D", 5), ("C", 5)], [("C", 5), ("A", 4)], [("G", 4), ("E", 4)],
    [("F", 4), ("A", 4)], [("Bb", 4), ("G", 4)], [("E", 4), ("C#", 5)], [("D", 5), None],
]
# Low-string pulse accents across one bar of eighth notes
PULSE_ACCENTS = [1.0, 0.5, 0.7, 0.5, 0.9, 0.5, 0.7, 0.55]


def _saw(freq, t, n_harm, tilt, vib=None):
    """Band-limited sawtooth-like tone; tilt > 1 darkens, < 1 brightens."""
    phase = 2 * np.pi * freq * (np.cumsum(vib) / SR if vib is not None else t)
    out = np.zeros_like(t)
    for k in range(1, n_harm + 1):
        if k * freq < SR / 2.2:
            out += np.sin(k * phase) / k ** tilt
    return out


def _string_note(freq, seconds, detune):
    """Bowed-string section tone: brighter additive harmonics, slow swell, gentle vibrato, detuned pair."""
    t = _t(seconds)
    vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.0 * t + freq)
    tone = np.zeros_like(t)
    for d in (1 - detune, 1 + detune):
        phase = 2 * np.pi * freq * d * np.cumsum(vib) / SR
        for k in range(1, 11):
            tone += np.sin(k * phase) / k * np.exp(-k * freq / 5000.0)
    attack, release = 1.2, 1.6
    env = np.minimum(1, t / attack) * np.minimum(1, np.maximum(0, (seconds - t) / release))
    return tone * env


def _lead_note(freq, seconds):
    """Expressive solo line (horn/cello-like): quick swell, vibrato that blooms after the attack."""
    t = _t(seconds)
    depth = 0.0045 * np.clip((t - 0.35) / 0.5, 0, 1)
    vib = 1 + depth * np.sin(2 * np.pi * 5.4 * t)
    tone = _saw(freq, t, 12, 1.25, vib)
    env = np.minimum(1, t / 0.2) * np.minimum(1, np.maximum(0, (seconds - t) / 0.55)) * (0.85 + 0.15 * np.exp(-t * 2))
    return tone * env


def _pulse_note(freq, seconds):
    """Short, bowed low-string eighth note for the driving ostinato."""
    t = _t(seconds)
    env = np.minimum(1, t / 0.008) * np.exp(-t * 7.5)
    return _saw(freq, t, 14, 1.0) * env


def _snare(level):
    n = int(SR * 0.2)
    tt = np.arange(n) / SR
    return (_filt(RNG.normal(0, 1, n), "band", [900, 6000]) * np.exp(-tt * 26)
            + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 30) * 0.5) * level


def music_loop(chord_seconds=5.0, mood="battle"):
    """One seamless pass through the progression as stereo float audio (reverb tail wrapped to the start).
    Layers: string pad, lead melody, low-string eighth-note pulse (from chord 2), timpani on every chord
    change, and soft military snare in the second half so the music builds and then breathes."""
    overlap = 1.6
    n_chord = int(chord_seconds * SR)
    total = n_chord * len(PROGRESSION) + int(overlap * SR)
    pad, lead, pulse, perc = (np.zeros(total) for _ in range(4))
    bar = chord_seconds / 2.0
    eighth = bar / 8.0
    for ci, chord in enumerate(PROGRESSION):
        i0 = ci * n_chord
        for vi, (name, octave) in enumerate(chord):
            note = _string_note(_hz(name, octave), chord_seconds + overlap, 0.0018 + 0.0007 * vi)
            pad[i0:i0 + len(note)] += note * (1.2 if vi == 0 else 0.75)

        first, second = MELODY[ci]
        slots = [(first, 0.0, chord_seconds if second is None else bar)]
        if second is not None:
            slots.append((second, bar, bar))
        for (name, octave), start, dur in slots:
            note = _lead_note(_hz(name, octave), dur + 0.35)
            j = i0 + int(start * SR)
            lead[j:j + len(note)] += note[:total - j]

        if ci >= 1:
            root = _hz(chord[0][0], 2)
            for k in range(16):
                note = _pulse_note(root if k % 8 != 6 else root * 1.5, eighth * 0.95)
                j = i0 + int(k * eighth * SR)
                pulse[j:j + len(note)] += note * PULSE_ACCENTS[k % 8]

        tt = _t(2.0)
        timp = np.sin(2 * np.pi * _hz(chord[0][0], 2) * tt) * np.exp(-tt * 2.2)
        timp += _filt(RNG.normal(0, 1, len(tt)), "low", 300) * np.exp(-tt * 8) * 0.4
        perc[i0:i0 + len(tt)] += timp * 0.9
        if ci >= 4:
            for k, lvl in enumerate([0.5, 0.22, 0.35, 0.22] * 2):
                hit = _snare(lvl)
                j = i0 + int(k * (bar / 4) * SR)
                perc[j:j + len(hit)] += hit
            if ci == 7:
                for r in range(8):                                  # roll back into the top of the loop
                    hit = _snare(0.18 + 0.04 * r)
                    j = i0 + int((chord_seconds - bar / 2 + r * bar / 16) * SR)
                    perc[j:j + len(hit)] += hit[:total - j]

    norm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
    if mood == "battle":
        loop = 0.55 * norm(pad) + 0.85 * norm(lead) + 0.45 * norm(pulse) + 0.6 * norm(perc)
    else:
        # Calm: strings and melody only, with a soft timpani swell on each chord (no pulse, no snare)
        timp_only = np.zeros(total)
        for ci, chord in enumerate(PROGRESSION):
            tt = _t(2.0)
            i0 = ci * n_chord
            timp_only[i0:i0 + len(tt)] += np.sin(2 * np.pi * _hz(chord[0][0], 2) * tt) * np.exp(-tt * 1.8)
        loop = 0.7 * norm(pad) + 0.85 * norm(lead) + 0.25 * norm(timp_only)
    loop = _filt(loop, "low", 9000)
    wet = _reverb(loop, 3.0, 0.36, tone=5000)
    body_len = n_chord * len(PROGRESSION)
    body = wet[:body_len].copy()
    tail = wet[body_len:]
    body[:len(tail)] += tail                              # wrap tail so the loop repeats without a seam
    return body / (np.max(np.abs(body)) + 1e-9)


# ---------------------------------------------------------------- final mix

def _decode(path):
    """Decodes any audio file to mono float at SR using ffmpeg."""
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).astype(np.float64)


def _moving_average(x, n):
    """Centred moving average over n samples via a running sum (fast for any n)."""
    c = np.concatenate([[0.0], np.cumsum(x)])
    half = n // 2
    idx = np.arange(len(x))
    lo, hi = np.clip(idx - half, 0, len(x)), np.clip(idx + n - half, 0, len(x))
    return (c[hi] - c[lo]) / n


def _duck_envelope(voice, depth):
    """1.0 where there is no speech, down to 1-depth while the narrator talks (fast attack, slow release)."""
    hop = int(SR * 0.01)
    frames = len(voice) // hop + 1
    padded = np.concatenate([np.abs(voice), np.zeros(frames * hop - len(voice))])
    level = padded.reshape(frames, hop).max(axis=1)
    speaking = (level > 0.02).astype(float)
    env = np.zeros(frames)
    for i in range(1, frames):
        coeff = 0.35 if speaking[i] > env[i - 1] else 0.012  # ~30 ms attack, ~0.8 s release (no pumping between words)
        env[i] = env[i - 1] + (speaking[i] - env[i - 1]) * coeff
    env = np.repeat(env, hop)[:len(voice)]
    return 1.0 - depth * env


def build_soundtrack(project_slug, story, out_wav, moving_beats=(), vo_offset=0.0, intro_sec=0.0, outro_sec=0.0):
    """Mixes the whole film's audio: narration per beat (starting `vo_offset` s into the beat, after any
    clock lead-in), music bed, ambience, beat effects, move whooshes. `intro_sec`/`outro_sec` add a calm
    title opening and closing around the beats (music only, a bell under the title and the closing line)."""
    sfx_dir = os.path.join("projects", project_slug, "audio", "sfx")
    beats = story["beats"]
    starts = intro_sec + np.concatenate([[0.0], np.cumsum([float(b.get("duration_sec", 5.0)) for b in beats])])
    end = starts[-1] + outro_sec
    total = int(end * SR) + SR
    voice = np.zeros(total)
    for b, s in zip(beats, starts):
        vo = b.get("vo_file", "")
        if vo and os.path.exists(vo):
            clip = _decode(vo)
            i0 = int((s + vo_offset + float(b.get("tts_pause_before", 0.0))) * SR)
            voice[i0:i0 + len(clip)] += clip[:total - i0]
    if np.max(np.abs(voice)) > 0:
        voice *= 0.89 / np.max(np.abs(voice))

    # Music bed follows each beat's mood ("calm" or "battle"; default: battle when the beat has gunfire cues).
    # Both versions share one tempo and progression, so they crossfade over 1.5 s without a seam.
    moods = [b.get("mood") or ("battle" if GUNFIRE_CUES & set(b.get("sfx_cues", [])) else "calm") for b in beats]
    t = np.arange(total) / SR
    beds = {}
    for m in set(moods):
        loop = music_loop(mood=m)
        beds[m] = np.tile(loop, (int(np.ceil(total / len(loop))), 1))[:total]
    weight = {m: np.zeros(total) for m in beds}
    for m, s, e in zip(moods, starts[:-1], starts[1:]):
        weight[m][int(s * SR):int(e * SR)] = 1.0
    weight.setdefault("calm", np.zeros(total))
    if "calm" not in beds:
        loop = music_loop(mood="calm")
        beds["calm"] = np.tile(loop, (int(np.ceil(total / len(loop))), 1))[:total]
    weight["calm"][:int(starts[0] * SR)] = 1.0
    weight["calm"][int(starts[-1] * SR):] = 1.0
    music = sum(beds[m] * _moving_average(weight[m], int(1.5 * SR))[:, None] for m in beds)
    music *= np.minimum(1, t / 1.5)[:, None] * np.clip((end - t) / 3.5, 0, 1)[:, None]

    # Ambience: quiet wind throughout; distant battle rumble under beats with gunfire cues
    amb = np.zeros((total, 2))
    wind = load_wav(os.path.join(sfx_dir, "winter_wind.wav"))
    for s in np.arange(0, end, len(wind) / SR * 0.85):
        _place(amb, wind, s, 0.5)
    rumble = load_wav(os.path.join(sfx_dir, "battle_rumble.wav"))
    for b, s, e in zip(beats, starts[:-1], starts[1:]):
        if GUNFIRE_CUES & set(b.get("sfx_cues", [])):
            seg = np.zeros((int((e - s) * SR), 2))
            for k in np.arange(0, e - s, len(rumble) / SR * 0.8):
                _place(seg, rumble, k)
            n = len(seg)
            ramp = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.8 * SR))[:, None]
            _place(amb, seg * ramp, s, 1.0)

    # Beat effects: each cue enters a little into the beat, at its own time and level (no identical stinger at
    # every scene change); a soft whoosh, rotating between three variants, only on real camera moves
    fx = np.zeros((total, 2))
    vary = np.random.default_rng(63)
    whooshes = ["whoosh", "whoosh_2", "whoosh_3"]
    for i, (b, s) in enumerate(zip(beats, starts)):
        for k, cue in enumerate(b.get("sfx_cues", [])):
            p = os.path.join(sfx_dir, f"{cue}.wav")
            if os.path.exists(p):
                at = s + 0.6 + 1.4 * k + vary.uniform(0.0, 0.8)
                _place(fx, load_wav(p), at, CUE_GAIN.get(cue, 0.8) * vary.uniform(0.8, 1.05))
        if i in moving_beats:
            w = os.path.join(sfx_dir, f"{whooshes[i % 3]}.wav")
            if os.path.exists(w):
                _place(fx, load_wav(w), max(0.0, s - 0.1), 0.18 * vary.uniform(0.8, 1.1))
    # Title cards: a single bell under the film title and under the closing line
    bell = os.path.join(sfx_dir, "bell_toll.wav")
    if os.path.exists(bell):
        if intro_sec:
            _place(fx, load_wav(bell), 1.0, 0.7)
        if outro_sec:
            _place(fx, load_wav(bell), starts[-1] + 1.5, 0.6)
    # Mild bed: under the narrator the music sits about 26 dB and the effects about 20 dB below the voice
    duck_fx = _duck_envelope(voice, 0.3)[:, None]

    mix = (np.stack([voice, voice], axis=1)
           + music * 0.20 * _duck_envelope(voice, 0.75)[:, None]
           + amb * 0.05 * duck_fx
           + fx * 0.14 * duck_fx)
    mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
    save_wav(out_wav, mix)
    print(f"[Audio] Mixed narration, music bed, ambience and effects into {out_wav}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--sfx", action="store_true")
    args = parser.parse_args()
    if args.sfx:
        generate_all_sfx(args.project)
