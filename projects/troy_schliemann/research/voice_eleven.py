"""ElevenLabs narration for Troy (owner, 20 Dec 2026: "Approve script", DIRECTIONS #94; voice as Thermopylae, #92).

Voice: Era Overlay Narrator (hiLfcLqLLeZsKhHlK9n6, the channel's designed "Fireside" voice), model eleven_v4,
the Thermopylae settings. Text: the approved script rows (research/write_script.py), one request per row with its
tone tag (acted, not spoken), stitched with previous_text/next_text so the voice flows; the model's edge silence is
trimmed and each row's planned pause is placed exactly (2.2 s between segments).

Usage:
  python3 research/voice_eleven.py film               the whole film -> audio/test/film_eleven_narrator.wav
  python3 research/voice_eleven.py redo N [N ...]     regenerate rows N (1-based over the film) at the owner's request
  python3 research/voice_eleven.py check              ElevenLabs speech-to-text of the film: word differences, pace
Generated files go to audio/test/, never audio/import/ (the voice lock and the build use only approved takes).
"""
import difflib
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
sys.path.insert(0, str(HERE))
from write_script import SEGMENTS, spoken  # noqa: E402

API = "https://api.elevenlabs.io/v1"
KEY = "proxy-injected"   # the session proxy adds the owner's key
MODEL = "eleven_v4"
VOICE = "hiLfcLqLLeZsKhHlK9n6"
SETTINGS = {"stability": 0.45, "similarity_boost": 0.8, "speed": 0.94}
SEGMENT_GAP = 2.2
# Short reveal lines ran at ~3.3 words/s with their script tone tag (the rush the owner heard at Thermopylae 4:13,
# DIRECTIONS #76); this direction, which fixed it there, is used for them instead. Words never change.
SLOW = "[very slowly, letting each word land]"
PASSAGE_TAG = {
    "This is the hill Schliemann would cut open.": "[serious, slowly]",
    "It was pulled down.": SLOW,
    "He had dug too deep.": SLOW,
    "Part of those great walls still stands, at the edge of the hill.": "[quietly, slowly]",
    "The bay that once reached this hill is fields now.": "[reflective, slowly]",
}
OUT = PROJ / "audio" / "test"
ROWS = OUT / "rows"
FILM = OUT / "film_eleven_narrator.wav"


def plan():
    """[(segment, text for the model, spoken words, gap after)] over the whole film."""
    rows = []
    for si, (_n, _name, _m, seg_rows) in enumerate(SEGMENTS):
        for ri, (narr, tone, _a, _d, _s, pause, _c) in enumerate(seg_rows):
            text = re.sub(r"\s*<(short pause|breath)>\s*", " ", narr).strip()
            last = ri == len(seg_rows) - 1
            gap = (SEGMENT_GAP if si < len(SEGMENTS) - 1 else 0.0) if last else pause
            rows.append((si + 1, f"{PASSAGE_TAG.get(text, tone)} {text}", spoken(narr), gap))
    return rows


def tts(text, out, prev=None, nxt=None):
    body = {"text": text, "model_id": MODEL, "voice_settings": SETTINGS}
    if prev:
        body["previous_text"] = prev
    if nxt:
        body["next_text"] = nxt
    req = urllib.request.Request(f"{API}/text-to-speech/{VOICE}?output_format=mp3_44100_192",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "xi-api-key": KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            out.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        if prev or nxt:
            return tts(text, out)
        raise SystemExit(f"ElevenLabs refused ({e.code}): {e.read()[:300]!r}")
    return out


def trim(src, dst):
    f = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,"
         "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", f, "-ar", "44100", "-ac", "1", str(dst)],
                   check=True)
    return dst


def make_row(k, rows):
    _seg, text, _w, _g = rows[k]
    prev = rows[k - 1][2] if k > 0 else None
    nxt = rows[k + 1][2] if k + 1 < len(rows) else None
    mp3 = tts(text, ROWS / f"row_{k + 1:02d}.mp3", prev, nxt)
    return trim(mp3, ROWS / f"row_{k + 1:02d}.wav")


def assemble(rows):
    parts = []
    for k, (_s, _t, _w, gap) in enumerate(rows):
        parts.append(f"file '{(ROWS / f'row_{k + 1:02d}.wav').as_posix()}'")
        if gap:
            g = ROWS / f"gap_{int(round(gap * 100))}.wav"
            if not g.exists():
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                                "-t", str(gap), str(g)], check=True)
            parts.append(f"file '{g.as_posix()}'")
    lst = ROWS / "list.txt"
    lst.write_text("\n".join(parts) + "\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le",
                    str(FILM)], check=True)
    return FILM


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
SPELL = {"travelers": "travellers", "kilometers": "kilometres", "meters": "metres", "midair": "mid air",
         "hisarlk": "hisarlik", "vi": "six", "ii": "two", "viia": "seven a", "vi's": "six's"}


def say(n):
    """Spoken English for a number, the way the script writes it (years as pairs)."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if 1100 <= n < 2000 and n % 100 and len(str(n)) == 4:
        return say(n // 100) + " " + say(n % 100)
    if n < 1000:
        return ("a hundred" if n // 100 == 1 else say(n // 100) + " hundred") + \
            ("" if n % 100 == 0 else " and " + say(n % 100))
    if n % 1000 == 0 and n < 1000000:
        return ("a hundred" if n // 1000 == 100 else say(n // 1000)) + " thousand" if n // 1000 != 100 else "a hundred thousand"
    if 1100 <= n < 2000 and n % 100 == 0:
        return say(n // 100) + " hundred"
    return say(n // 1000) + " thousand" + (" " + say(n % 1000) if n % 1000 else "")


def norm_words(text):
    text = text.replace("’", "'").replace("-", " ").lower()
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    out = []
    for w in text.split():
        k = re.sub(r"[^a-z0-9'%]", "", w)
        if k.isdigit():
            k = say(int(k))
        out.extend(SPELL.get(k, k).split())
    return [w for w in out if w]


def check():
    cmd = ["curl", "-s", "-X", "POST", f"{API}/speech-to-text", "-H", f"xi-api-key: {KEY}",
           "-F", "model_id=scribe_v1", "-F", f"file=@{FILM}", "-F", "timestamps_granularity=word"]
    raw = OUT / "film_stt.json"
    if not raw.exists() or raw.stat().st_mtime < FILM.stat().st_mtime:
        raw.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout, encoding="utf-8")
    d = json.loads(raw.read_text(encoding="utf-8"))
    words = [w for w in d.get("words", []) if w.get("type") == "word"]
    heard = norm_words(" ".join(w["text"] for w in words))
    want = norm_words(" ".join(r[2] for r in plan()))
    diffs = [(op, " ".join(want[a:b]), " ".join(heard[c:e]))
             for op, a, b, c, e in difflib.SequenceMatcher(a=want, b=heard, autojunk=False).get_opcodes()
             if op != "equal"]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(FILM)], capture_output=True, text=True).stdout)
    speech = sum(w["end"] - w["start"] for w in words)
    rep = {"seconds": round(dur, 1), "script_words": len(want), "heard_words": len(heard),
           "wpm_overall": round(len(want) / dur * 60), "wpm_speaking": round(len(want) / max(speech, 1) * 60),
           "first_word_s": round(words[0]["start"], 2) if words else None,
           "last_word_s": round(words[-1]["end"], 2) if words else None,
           "differences": diffs, "transcript": d.get("text", "")}
    (OUT / "film_check.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print({k: v for k, v in rep.items() if k != "transcript"})
    return rep


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "film"
    ROWS.mkdir(parents=True, exist_ok=True)
    rows = plan()
    if cmd == "film":
        for k in range(len(rows)):
            make_row(k, rows)
            print(f"row {k + 1}/{len(rows)}", flush=True)
        assemble(rows)
        check()
    elif cmd == "redo":
        for n in sys.argv[2:]:
            make_row(int(n) - 1, rows)
        assemble(rows)
        check()
    elif cmd == "check":
        check()


if __name__ == "__main__":
    main()
