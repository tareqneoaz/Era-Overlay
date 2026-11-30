#!/usr/bin/env python3
"""Writes the narration for the owner's-voice recording (Gemini TTS / Google AI Studio) from story.json.

Outputs in research/voice/:
  style.txt        - the Style text (how to speak: emotions live here, never in the script)
  full_script.txt  - every spoken word, hook first, scenes in order, separated by <long pause>
  scenes.json      - {"hook": text, "01": text, ...}: what each cut file must contain (for the transcript check)

The script text is narration_text exactly as written (on-screen spelling), so the transcript check compares
like with like. Cue tags are limited to the model's angle-bracket tags (CLAUDE.md, "Owner's own voiceover").
Run after build_story.py:  .venv\\Scripts\\python.exe projects/iran_war_2026/research/voice_script.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
OUT = os.path.join(HERE, "voice")

STYLE = (
    "A calm, grounded documentary narrator with a warm, low voice, telling the story of a war that is still going on. "
    "A natural documentary pace of about 150 words per minute, clear diction, no theatrical flourishes. Let the weight of each moment come through quietly: "
    "grave and slower where people die, especially children; taut and slightly faster during strikes and attacks; "
    "softer and relieved at each ceasefire, then flat and sober when it breaks. Numbers are spoken plainly and "
    "carefully. Never sound triumphant about any side. End the final scene slowly, leaving silence after the last line."
)

# Extra breathing room after scenes that carry deaths or a turning point (cue tags only, no words)
HEAVY = {3, 5, 26, 27, 32, 36}


def main():
    with open(os.path.join(PROJ, "story.json"), encoding="utf-8") as f:
        story = json.load(f)
    os.makedirs(OUT, exist_ok=True)
    scenes = {"hook": story["meta"]["hook"]["narration"]}
    parts = [scenes["hook"]]
    for b in story["beats"]:
        key = f"{b['beat_id']:02d}"
        scenes[key] = b["narration_text"]
        parts.append(("<breath> " if b.get("tts_pause_before") else "") + b["narration_text"]
                     + (" <short pause>" if b["beat_id"] in HEAVY else ""))
    with open(os.path.join(OUT, "style.txt"), "w", encoding="utf-8") as f:
        f.write(STYLE + "\n")
    with open(os.path.join(OUT, "full_script.txt"), "w", encoding="utf-8") as f:
        f.write("\n<long pause>\n".join(parts) + "\n")
    with open(os.path.join(OUT, "scenes.json"), "w", encoding="utf-8") as f:
        json.dump(scenes, f, indent=2, ensure_ascii=False)
    words = sum(len(t.split()) for t in scenes.values())
    print(f"[Voice] {len(scenes)} parts, {words} words (about {words / 140:.1f} min at a documentary pace) -> {OUT}")


if __name__ == "__main__":
    main()
