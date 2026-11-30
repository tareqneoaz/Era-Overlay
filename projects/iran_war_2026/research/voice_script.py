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

# Tone of each scene, given to the voice model as a leading [square-bracket] tag. Tags in square brackets are
# direction, never spoken (tested Nov 2026: a "Say in ...:" prefix or a separate text part gets read aloud).
VOICE_TAG = "calm, warm documentary narrator"
TONE = {
    "hook": "grave, measured",
    1: "calm, informative", 2: "calm, quietly foreboding", 3: "tense, then grave", 4: "tense, urgent",
    5: "grave, quiet, sorrowful", 6: "urgent, tense", 7: "grave", 8: "tense", 9: "grave, quiet", 10: "tense",
    11: "tense", 12: "urgent", 13: "sober", 14: "steady", 15: "tense", 16: "grave", 17: "tense, building",
    18: "steady", 19: "tense", 20: "tense", 21: "steady", 22: "grave, quiet", 23: "tense", 24: "steady",
    25: "grave, ominous", 26: "softer, relieved, then grave", 27: "grave", 28: "tense", 29: "calm",
    30: "tense", 31: "softer, hopeful", 32: "flat, sober", 33: "grave", 34: "tense", 35: "sober",
    36: "slow, reflective",
}


def tagged(key, text):
    return f"[{VOICE_TAG}, {TONE[key]}] {text}"


def main():
    with open(os.path.join(PROJ, "story.json"), encoding="utf-8") as f:
        story = json.load(f)
    os.makedirs(OUT, exist_ok=True)
    scenes = {"hook": story["meta"]["hook"]["narration"]}
    tagged_scenes = {"hook": tagged("hook", scenes["hook"])}
    parts = [tagged_scenes["hook"]]
    for b in story["beats"]:
        key = f"{b['beat_id']:02d}"
        scenes[key] = b["narration_text"]
        tagged_scenes[key] = tagged(b["beat_id"], b["narration_text"])
        parts.append(("<breath> " if b.get("tts_pause_before") else "") + tagged_scenes[key]
                     + (" <short pause>" if b["beat_id"] in HEAVY else ""))
    with open(os.path.join(OUT, "scenes_tagged.json"), "w", encoding="utf-8") as f:
        json.dump(tagged_scenes, f, indent=2, ensure_ascii=False)
    with open(os.path.join(OUT, "style.txt"), "w", encoding="utf-8") as f:
        f.write(STYLE + "\n")
    with open(os.path.join(OUT, "full_script.txt"), "w", encoding="utf-8") as f:
        f.write("\n<long pause>\n".join(parts) + "\n")
    # Fallback without the [tone] tags, for a recording where the tags get read aloud
    import re
    with open(os.path.join(OUT, "full_script_plain.txt"), "w", encoding="utf-8") as f:
        f.write(re.sub(r"\[[^\]]*\] ", "", "\n<long pause>\n".join(parts)) + "\n")
    with open(os.path.join(OUT, "scenes.json"), "w", encoding="utf-8") as f:
        json.dump(scenes, f, indent=2, ensure_ascii=False)
    words = sum(len(t.split()) for t in scenes.values())
    print(f"[Voice] {len(scenes)} parts, {words} words (about {words / 140:.1f} min at a documentary pace) -> {OUT}")


if __name__ == "__main__":
    main()
