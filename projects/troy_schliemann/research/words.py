"""Word times for the locked narration (audio/import, read only): audio/words/beat_XXX.json in the explainer's
format (engine/explainer.py: script words with the times they were heard at). Heard words come from ElevenLabs
speech-to-text (scribe_v1, word timestamps) instead of offline faster-whisper, which this cloud session lacks;
the alignment onto the script's spelling is the engine's own (explainer.align).

    python projects/troy_schliemann/research/words.py [beat ...]
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(PROJ)))
from engine.explainer import align  # noqa: E402

FILES = ["hook.wav"] + [f"{k:02d}.wav" for k in range(1, 7)]


def script_blocks():
    txt = open(os.path.join(HERE, "narration_draft.txt"), encoding="utf-8").read()
    blocks = [b for b in txt.split("\n\n") if b.strip() and not b.lstrip().startswith("#")]
    return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)).strip() for b in blocks]


def heard(path):
    out = subprocess.run(["curl", "-s", "-X", "POST", "https://api.elevenlabs.io/v1/speech-to-text",
                          "-H", "xi-api-key: proxy-injected", "-F", "model_id=scribe_v1",
                          "-F", f"file=@{path}", "-F", "timestamps_granularity=word"],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    return [(w["start"], w["end"], w["text"].strip()) for w in d["words"] if w.get("type") == "word"]


def main():
    blocks = script_blocks()
    assert len(blocks) == len(FILES), (len(blocks), len(FILES))
    os.makedirs(os.path.join(PROJ, "audio", "words"), exist_ok=True)
    only = {int(a) for a in sys.argv[1:]}          # e.g. "1": only beat_001 (after one segment's line was redone)
    for k, (name, text) in enumerate(zip(FILES, blocks)):
        if only and k not in only:
            continue
        src = os.path.join(PROJ, "audio", "import", name)
        h = heard(src)
        words = align(text, h)
        rel = os.path.relpath(src, os.path.dirname(os.path.dirname(PROJ)))
        json.dump({"source": rel, "script": text, "words": words, "heard": [list(x) for x in h]},
                  open(os.path.join(PROJ, "audio", "words", f"beat_{k:03d}.json"), "w", encoding="utf-8"), indent=1)
        print(f"beat {k}: {len(words)} words, {len(h)} heard, last word ends {words[-1][1]:.1f} s")


if __name__ == "__main__":
    main()
