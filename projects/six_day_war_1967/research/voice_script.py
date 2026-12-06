#!/usr/bin/env python3
"""Writes the narration for the owner's-voice recording (Gemini TTS / Google AI Studio) from story.json.

Outputs in research/voice/:
  style.txt        - the Style text (how to speak: emotions live here, never in the script)
  full_script.txt  - every spoken word, hook first, scenes in order, separated by <long pause>
  scenes.json      - {"hook": text, "01": text, ...}: what each cut file must contain (for the transcript check)

The script text is narration_text exactly as written (on-screen spelling), so the transcript check compares
like with like. Cue tags are limited to the model's angle-bracket tags (CLAUDE.md, "Owner's own voiceover").
Run after build_story.py:  .venv\\Scripts\\python.exe projects/six_day_war_1967/research/voice_script.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
OUT = os.path.join(HERE, "voice")

STYLE = (
    "A calm, grounded documentary narrator with a warm, low voice, telling the story of a six-day war in June 1967 "
    "on three fronts. A natural documentary pace of about 145 words per minute, clear diction, no theatrical "
    "flourishes. Even-handed and neutral throughout: never triumphant, never taking a side. Quiet and measured in the "
    "crisis scenes; taut and slightly faster as the air strike and the tank battles begin; grave and slower where "
    "soldiers and sailors die; steady and sober through the retreat and the ceasefire; reflective at the end. Quotes "
    "are spoken plainly, as a narrator reading someone's words, never acted. Numbers and ranges are spoken plainly "
    "and carefully. End the final scene slowly, leaving silence after the last line."
)

# Extra breathing room after scenes that carry deaths or a turning point (cue tags only, no words)
HEAVY = {4, 10, 14, 18, 22, 26, 28, 29}

# Tone of each scene, given to the voice model as a leading [square-bracket] tag. Tags in square brackets are
# direction, never spoken (tested Nov 2026: a "Say in ...:" prefix or a separate text part gets read aloud).
VOICE_TAG = "calm, warm documentary narrator"
TONE = {
    "hook": "grave, measured",
    1: "calm, quietly tense", 2: "tense, measured", 3: "steady, sober", 4: "taut, building", 5: "taut, steady",
    6: "steady, sober", 7: "tense", 8: "steady, sober", 9: "tense, urgent", 10: "grave, tense", 11: "steady",
    12: "quiet, grave", 13: "grave, sober", 14: "hushed, then solemn", 15: "steady, calm", 16: "steady, sober",
    17: "tense", 18: "grave, careful", 19: "steady, sober", 20: "tense, measured", 21: "taut, building",
    22: "grave, slow", 23: "quiet, sombre", 24: "tense, then quiet", 25: "steady", 26: "quiet, solemn",
    27: "calm, reflective", 28: "slow, grave, sorrowful", 29: "slow, reflective, grave",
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
