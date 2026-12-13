#!/usr/bin/env python3
"""Checks the owner's recordings word by word against the recording sheet (research/RECORDING.md) and cuts them
for the build's own-voice mode (story meta "voice": "import"). Siege of Tyre: two takes.

  split_voice.py                      the film (audio/import/full.wav -> 01.wav ... 07.wav), report only
  split_voice.py --take shorts        the owner's three Shorts (shorts.wav -> short_1.wav ... short_3.wav)
  ... --apply                         also writes the pieces (silence trimmed by the build)
Nothing is edited: each piece is a plain slice of the owner's take, cut in the silence between scenes.

Transcript: offline faster-whisper base.en with word timings (as research/transcribe.py on the PC).
Numbers Whisper writes as digits ("3636", "7th") are turned into words before comparing.
"""
import argparse
import difflib
import json
import os
import re
import subprocess

import numpy as np
from num2words import num2words

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
IMPORT = os.path.join(PROJ, "audio", "import")
SR = 24000


def norm_words(text):
    """Lower-case words, numbers spelled out, so 'the 7th of April 2026' == 'the seventh of April, 2026'."""
    out = []
    for tok in re.findall(r"[A-Za-z0-9'’]+(?:[.,]\d+)?", text.replace("-", " ").replace("–", " ")):
        t = tok.lower().replace("’", "'").replace(",", "")
        m = re.fullmatch(r"(\d+)(st|nd|rd|th)", t)
        if m:
            t = num2words(int(m.group(1)), to="ordinal")
        elif re.fullmatch(r"(19|20)\d\d", t):
            t = num2words(int(t), to="year")
        elif t.isdigit():
            t = num2words(int(t))
        out += re.findall(r"[a-z']+", t.replace("-", " ").replace(" and ", " "))
    return [w for w in out if w not in ("and",)]


def transcribe(wav):
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "base.en"), device="cpu", compute_type="int8")
    segs, _ = model.transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, beam_size=5)
    return [(w.word, w.start, w.end) for s in segs for w in s.words]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--words", help="cached transcript JSON [{w,s,e}] (skips Whisper)")
    ap.add_argument("--take", default="full", choices=["full", "shorts"])
    a = ap.parse_args()
    scenes = json.load(open(os.path.join(HERE, "voice", "scenes.json" if a.take == "full" else "shorts_scenes.json"),
                            encoding="utf-8"))
    wav = os.path.join(IMPORT, f"{a.take}.wav")
    cache = os.path.join(HERE, "voice", f"transcript_{a.take}.json")
    if a.words or os.path.exists(cache):
        heard = [(x["w"], x["s"], x["e"]) for x in json.load(open(a.words or cache))]
    else:
        heard = transcribe(wav)
        json.dump([{"w": w, "s": round(s, 3), "e": round(e, 3)} for w, s, e in heard], open(cache, "w"), indent=0)
        with open(os.path.join(HERE, "voice", "transcript_words.json"), "w", encoding="utf-8") as f:
            json.dump([{"w": w, "s": round(st, 3), "e": round(en, 3)} for w, st, en in heard], f)

    # Script words, each tagged with its scene; heard words, each with its time
    ref, ref_scene = [], []
    for k, t in scenes.items():
        for w in norm_words(t):
            ref.append(w), ref_scene.append(k)
    hyp, hyp_t = [], []
    for w, s, e in heard:
        for n in norm_words(w):
            hyp.append(n), hyp_t.append((s, e))

    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    ref_to_hyp = {}
    problems = {k: [] for k in scenes}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for d in range(i2 - i1):
                ref_to_hyp[i1 + d] = j1 + d
        else:
            k = ref_scene[min(i1, len(ref) - 1)]
            problems[k].append(f'{op}: script "{" ".join(ref[i1:i2])}" / heard "{" ".join(hyp[j1:j2])}"')

    # Each scene runs from its first to its last matched word
    keys = list(scenes)
    spans = {}
    for k in keys:
        idx = [ref_to_hyp[i] for i, s in enumerate(ref_scene) if s == k and i in ref_to_hyp]
        spans[k] = (hyp_t[idx[0]][0], hyp_t[idx[-1]][1]) if idx else None
    total = sum(len(norm_words(t)) for t in scenes.values())
    print(f"[Voice check] script {total} words, heard {len(hyp)}, matching {sum(b.size for b in sm.get_matching_blocks())}")
    bad = [k for k in keys if problems[k]]
    for k in keys:
        s = spans[k]
        flag = "  <-- CHECK" if problems[k] else ""
        print(f"  {k:5s} {('%.2f-%.2f s' % s) if s else 'NOT FOUND':>16s}{flag}")
        for p in problems[k]:
            print("        ", p)
    print(f"[Voice check] scenes with differences: {', '.join(bad) if bad else 'none'}")

    if a.apply:
        import wave
        with wave.open(wav) as w:
            sr, pcm = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16)
        # Cut points: the middle of the longest silence between two scenes (Whisper's word timings can be a few
        # hundred milliseconds early or late, so a plain midpoint can clip a first or last word)
        hop = sr // 100
        rms = np.sqrt(np.convolve(pcm.astype(np.float32) ** 2, np.ones(hop) / hop, mode="same"))[::hop]
        quiet = rms < 300

        def cut_between(t0, t1):
            i0, i1 = int(max(0, t0 - 0.4) * 100), int(min(len(quiet) - 1, (t1 + 0.4) * 100))
            best, run, start = (None, 0), 0, i0
            for i in range(i0, i1 + 1):
                if quiet[i]:
                    run += 1
                    if run > best[1]:
                        best = (i - run + 1, run)
                else:
                    run = 0
            return (best[0] + best[1] / 2) / 100 if best[0] is not None else (t0 + t1) / 2

        found = [k for k in keys if spans[k]]
        cuts = [0.0] + [cut_between(spans[a][1], spans[b][0]) for a, b in zip(found, found[1:])] + [len(pcm) / sr]
        for k, s, e in zip(found, cuts, cuts[1:]):
            with wave.open(os.path.join(IMPORT, f"{k}.wav"), "wb") as o:
                o.setnchannels(1), o.setsampwidth(2), o.setframerate(sr)
                o.writeframes(pcm[int(s * sr):int(e * sr)].tobytes())
        print(f"[Voice check] wrote {len(found)} files to {IMPORT}")


if __name__ == "__main__":
    main()
