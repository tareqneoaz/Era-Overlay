"""Cuts the owner's pickups take (audio/import/pickups.wav, recorded from research/RECORDING.md) into scene and loop
files at the silences between the lines. Samples are copied unchanged: no trimming inside speech, no fades, no
processing. The cut point is the quietest 10 ms inside each gap between one line's last word and the next line's
first word (word times from the offline transcript).

    python projects/pearl_harbor_1941_v2/research/split_pickups.py          # report only
    python projects/pearl_harbor_1941_v2/research/split_pickups.py --apply  # write the files
"""
import json
import os
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
PROJ = os.path.join(ROOT, "projects", "pearl_harbor_1941_v2")
SRC = os.path.join(PROJ, "audio", "import", "pickups.wav")
# (output file, first words of the line as in RECORDING.md)
PARTS = [("07.wav", "Japan had perhaps"), ("32.wav", "Their survival mattered"),
         ("loop_01.wav", "In the summer"), ("loop_02.wav", "Japan planned to"), ("loop_03.wav", "At 7:02 on"),
         ("loop_04.wav", "At 7:48, the"), ("loop_05.wav", "The Arizona exploded"), ("loop_06.wav", "But America's carriers"),
         ("loop_07.wav", "The fuel and"), ("loop_08.wav", "Six of the"), ("loop_09.wav", "The gamble had"),
         ("loop_10.wav", "It had begun")]


def norm(t):
    return "".join(ch for ch in t.lower() if ch.isalnum())


def main(apply):
    from engine.explainer import transcribe
    words = transcribe(SRC)
    with wave.open(SRC) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    a = np.frombuffer(raw, np.int16).reshape(-1, ch)
    toks = [norm(t) for _, _, t in words]
    starts = []
    i = 0
    for name, first in PARTS:
        key = [norm(x) for x in first.replace("7:02", "702").replace("7:48", "748").split()]
        while i < len(toks) and toks[i:i + len(key)] != key:
            i += 1
        if i >= len(toks):
            raise SystemExit(f"[Split] line not found: {name} ({first!r})")
        starts.append(i)
        i += len(key)
    cuts = [0]
    for k in starts[1:]:
        g0, g1 = int(words[k - 1][1] * sr), int(words[k][0] * sr)
        win = int(0.01 * sr)
        if g1 - g0 <= win:
            raise SystemExit(f"[Split] no silence before word {k} ({words[k][2]})")
        env = np.abs(a[g0:g1, 0].astype(float))
        rms = np.convolve(env, np.ones(win) / win, mode="valid")
        cuts.append(g0 + int(np.argmin(rms)) + win // 2)
    cuts.append(len(a))
    for (name, _), s0, s1, k in zip(PARTS, cuts[:-1], cuts[1:], starts):
        print(f"{name:12s} {s0 / sr:6.2f}-{s1 / sr:6.2f} s  starts '{words[k][2]}'")
        if apply:
            with wave.open(os.path.join(PROJ, "audio", "import", name), "w") as o:
                o.setnchannels(ch)
                o.setsampwidth(sw)
                o.setframerate(sr)
                o.writeframes(a[s0:s1].tobytes())


if __name__ == "__main__":
    main("--apply" in sys.argv)
