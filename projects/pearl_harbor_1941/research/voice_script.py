#!/usr/bin/env python3
"""Writes the owner's AI Studio recording script (gemini-3.8-flash-tts, voice Charon) from narration.py.

Outputs in research/voice/:
  style.txt        - the Style field (all tone direction lives here)
  full_script.txt  - the text box: hook first, then every scene, separated by <long pause>
  scenes.json      - {"hook": text, "01": text, ...}: what each cut file must contain (transcript check)

No square-bracket tone tags in the text box this time: on the Six-Day War the model sometimes read them aloud,
so the direction stays in the Style field, as CLAUDE.md asks, and the text box holds only spoken words and
angle-bracket pause tags.
Run:  .venv\\Scripts\\python.exe projects/pearl_harbor_1941/research/voice_script.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from narration import HOOK, SCENES, HEAVY  # noqa: E402

OUT = os.path.join(HERE, "voice")

STYLE = (
    "A calm, grounded documentary narrator with a warm, low voice, explaining why Japan attacked Pearl Harbor on "
    "7 December 1941 and why the gamble failed. A natural documentary pace of about 145 words per minute, clear "
    "diction, no theatrical flourishes. Even-handed throughout: never triumphant, never taking a side. Grave and "
    "measured in the opening; thoughtful and explanatory through the causes, the oil embargo and the strategy; "
    "quietly tense through the warnings and the radar report; slower and grave where ships are lost and sailors and "
    "civilians die; plain and careful with every number; steady and quietly hopeful through the salvage; reflective "
    "and slow at the end. Questions are asked plainly, not dramatically. "
    "End the final scene slowly, leaving silence after the last line."
)


def main():
    os.makedirs(OUT, exist_ok=True)
    scenes = {"hook": HOOK}
    parts = [HOOK + " <short pause>"]
    for k, (key, text) in enumerate(SCENES, start=1):
        scenes[f"{k:02d}"] = text
        parts.append(text + (" <short pause>" if key in HEAVY else ""))
    with open(os.path.join(OUT, "style.txt"), "w", encoding="utf-8") as f:
        f.write(STYLE + "\n")
    with open(os.path.join(OUT, "full_script.txt"), "w", encoding="utf-8") as f:
        f.write("\n<long pause>\n".join(parts) + "\n")
    with open(os.path.join(OUT, "scenes.json"), "w", encoding="utf-8") as f:
        json.dump(scenes, f, ensure_ascii=False, indent=1)
    words = sum(len(t.split()) for t in scenes.values())
    print(f"{len(scenes)} parts, {words} words, about {words / 145:.1f} min at 145 wpm")


if __name__ == "__main__":
    main()
