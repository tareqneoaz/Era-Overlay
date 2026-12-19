"""Voice text for Troy in ElevenLabs v4 form, built from the script rows (research/write_script.py), so the spoken
words are always exactly the script's words.

- Each row opens with its tone tag in square brackets (acted, never spoken).
- A row followed by a pause of 0.8 s or more ends with [pause]; <short pause> and <breath> are left to the
  punctuation (Thermopylae's tested method, research/voice_eleven.py there).
Writes research/voice/eleven_text.txt (one block per segment). Nothing is sent to ElevenLabs here: the narration
is generated only after the owner approves the script.
Run: python3 research/voice_script.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from write_script import SEGMENTS, spoken  # noqa: E402


def segment_text(rows):
    out = []
    for narr, tone, _m, _d, _s, pause, _c in rows:
        t = re.sub(r"\s*<(short pause|breath)>\s*", " ", narr).strip()
        out.append(f"{tone} {t}" + (" [pause]" if pause >= 0.8 else ""))
    return " ".join(out)


def check():
    for _n, _t, _m, rows in SEGMENTS:
        a = spoken(" ".join(r[0] for r in rows)).split()
        b = re.sub(r"\[[^\]]+\]", " ", segment_text(rows)).split()
        assert a == b, "voice text drifted from the script"


if __name__ == "__main__":
    check()
    (HERE / "voice").mkdir(exist_ok=True)
    blocks = [f"# Segment {n}: {name}\n{segment_text(rows)}" for n, name, _m, rows in SEGMENTS]
    (HERE / "voice" / "eleven_text.txt").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    print("voice text matches the script;", sum(len(b.split()) for b in blocks), "tokens written")
