"""ElevenLabs narration for Thermopylae (owner, 18 Dec 2026: "You have ElevenLabs, choose best fit voice and
generate voice yourself"; DIRECTIONS #71).

Turns the TTS-optimised voice script (research/voice_script.py, written for AI Studio) into Eleven v4 text:
- each passage's tone becomes a short v4 audio tag in square brackets (acted, not spoken; tested 18 Dec 2026);
- <long pause> -> [pause] (about 1.3-1.6 s in the test), two long pauses -> [long pause];
- <short pause> and <breath> are left to the punctuation (full stops, commas, "...").
The spoken words are checked against the approved script before anything is sent.

Usage:
  python3 research/voice_eleven.py audition            hook (segment 1) in each candidate voice -> audio/test/audition/
  python3 research/voice_eleven.py test                segments 1-2 in the chosen voice -> audio/test/test_eleven.wav
  python3 research/voice_eleven.py film                the whole film (only after the owner approves the script)
Each passage (between long pauses) is its own request, stitched with previous_text/next_text so the voice flows;
the model's edge silence is trimmed and the planned pauses are placed exactly (GAP).
  python3 research/voice_eleven.py check <file.mp3>    ElevenLabs speech-to-text: word differences, pace, pauses
Generated files go to audio/test/, never audio/import/ (the voice lock and the build use only approved takes).
"""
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
from voice_script import VOICE, check as check_words, spoken_words  # noqa: E402

API = "https://api.elevenlabs.io/v1"
KEY = "proxy-injected"   # the session proxy adds the owner's key
MODEL = "eleven_v4"
CANDIDATES = {           # ElevenLabs premade voices (the key cannot list the library: no voices_read permission)
    "george": "JBFqnCBsd6RMkjVDRZzb",   # warm British storyteller
    "brian": "nPczCjzI2devNBz1zQrb",    # deep, resonant American narrator
    "daniel": "onwK4e9ZLuTAKqWW03F9",   # British broadcaster
    "bill": "pqHfZKP75CvOlQylNhV4",     # older American, documentary
    "narrator": "hiLfcLqLLeZsKhHlK9n6", # "Era Overlay Narrator": the channel's own designed voice (Voice Design,
                                        # "fireside" description, take 2; research/voice_design.py), saved 18 Dec 2026
}
CHOSEN = "narrator"      # owner, 18 Dec 2026: "Save Fireside" (DIRECTIONS #74). George (chosen after the audition,
                         # audio/test/audition/report.json, #72) was a standard voice every ElevenLabs user has
SETTINGS = {"stability": 0.45, "similarity_boost": 0.8, "speed": 0.94}

TONE = {
    "[quiet, close, slightly ominous, slow]": "[quietly]",
    "[matter-of-fact, gentle]": "[matter-of-fact]",
    "[softer, wondering, slow, as if looking out over the land]": "[softly]",
    "[a real question, curious, unhurried]": "[curious]",
    "[clear, confident, a little brisker]": "[confident]",
    "[thoughtful, open, investigating]": "[thoughtful]",
    "[brisker, purposeful, a hint of intrigue]": "[intrigued]",
    "[lifted, quietly excited, a discovery]": "[excited]",
    "[slower, weighty, letting it land]": "[serious]",
    "[intimate, a small reveal]": "[softly]",
    "[plain, curious]": "[curious]",
    "[simple, visual]": "[calm]",
    "[honest, calm, conversational, not defensive]": "[calm]",
    "[firm, conclusive, slower on the last line]": "[firmly]",
    "[steady, gathering momentum]": "[serious]",
    "[measured, clear with the numbers]": "[matter-of-fact]",
    "[tighter, more urgent]": "[tense]",
    "[faster, harder, driving]": "[urgent]",
    "[low, tense, a turn]": "[tense]",
    "[quiet, plain]": "[quietly]",
    "[slow, low, grave, the hinge of the story]": "[somber]",
    "[grave, plain, no drama]": "[somber]",
    "[quieter, factual, a hint of wonder]": "[thoughtful]",
    "[very slow, hushed]": "[hushed]",
    "[clear, confident, beginning to reveal the answer]": "[confident]",
    "[explaining simply, as to a friend]": "[warmly]",
    "[a little wry, offering evidence]": "[wry]",
    "[precise, careful]": "[matter-of-fact]",
    "[slower, fascinated, almost tender]": "[fascinated]",
    "[weighty, a quiet revelation]": "[serious]",
    "[building, storytelling]": "[storytelling]",
    "[each date on its own breath, rising, the climax]": "[building]",
    "[settling, reflective]": "[reflective]",
    "[quiet, intimate]": "[quietly]",
    "[slow, painting a picture]": "[thoughtful]",
    "[solemn, plain, reading an inscription, never acted]": "[solemn]",
    "[thoughtful, firm]": "[firmly]",
    "[warm, slow, reflective, closing]": "[warmly]",
    "[a step lighter, inviting]": "[warmly]",
}


def eleven_text(voice):
    t = voice
    for k, v in TONE.items():
        t = t.replace(k, v)
    left = re.findall(r"\[[^\]]*,[^\]]*\]", t)
    assert not left, f"tone tags without a v4 tag: {left}"
    t = re.sub(r"<long pause>\s*<long pause>", "[long pause]", t)
    t = t.replace("<long pause>", "[pause]")
    t = re.sub(r"\s*<(short pause|breath)>\s*", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# Direction for single passages whose take came out wrong with the passage's tone tag (words never change).
PASSAGE_TAG = {
    # owner, 18 Dec 2026: "Redo line at 4:13" (DIRECTIONS #76). With [confident] four takes all ran at ~240 wpm;
    # this tag gives ~187 wpm, the pace of the film's other short reveal lines.
    "The land came out to meet it.": "[very slowly, letting each word land]",
}

GAP = {"short": 0.45, "long": 1.1, "double": 1.9, "segment": 2.2}   # seconds of silence placed between passages


def VOICE_ID():
    assert CHOSEN, "choose a voice after the audition"
    return CANDIDATES[CHOSEN]


def chunks(n):
    """Split the first n segments at every long pause; each passage keeps the tone tag in force."""
    plan = []
    for i, v in enumerate(VOICE[:n]):
        parts = re.split(r"(<long pause>(?:\s*<long pause>)?)", v)
        tone = None
        for j in range(0, len(parts), 2):
            body = parts[j].strip()
            if not body:
                continue
            m = re.match(r"(\[[^\]]+\])", body)
            if m:
                tone = m.group(1)
            elif tone:
                body = f"{tone} {body}"
            sep = parts[j + 1] if j + 1 < len(parts) else ""
            gap = GAP["double"] if sep.count("long") == 2 else GAP["long"] if sep else GAP["segment"]
            words = re.sub(r"^\[[^\]]+\]\s*", "", eleven_text(body))
            text = f"{PASSAGE_TAG[words]} {words}" if words in PASSAGE_TAG else eleven_text(body)
            plan.append([text, gap])
    plan[-1][1] = 0.0
    return [tuple(p) for p in plan]


def trim(src, dst):
    """Cut the model's own silence at both ends (keep 40 ms), so the planned gaps are exact."""
    f = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,"
         "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", f, "-ar", "44100", "-ac", "1",
                    str(dst)], check=True)
    return dst


def assemble(files, out):
    work = out.parent / f"_{out.stem}"
    lst = work / "list.txt"
    lines = []
    for k, (wav, gap) in enumerate(files):
        lines.append(f"file '{wav.name}'")
        if gap:
            g = work / f"gap_{int(gap * 100)}.wav"
            if not g.exists():
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                                "-t", str(gap), str(g)], check=True)
            lines.append(f"file '{g.name}'")
    lst.write_text("\n".join(lines) + "\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a",
                    "pcm_s16le", str(out)], check=True)


def segments_text():
    check_words()                       # the AI Studio text matches the script
    out = [eleven_text(v) for v in VOICE]
    for v, e in zip(VOICE, out):        # and the v4 text says the same words
        assert spoken_words(v) == spoken_words(e)
    return out


def tts(voice_id, text, out, prev=None, nxt=None):
    body = {"text": text, "model_id": MODEL, "voice_settings": SETTINGS}
    if prev:
        body["previous_text"] = prev
    if nxt:
        body["next_text"] = nxt
    req = urllib.request.Request(f"{API}/text-to-speech/{voice_id}?output_format=mp3_44100_192",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "xi-api-key": KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            out.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        if prev or nxt:                 # stitching may not be offered for this model: plain request instead
            return tts(voice_id, text, out)
        raise SystemExit(f"ElevenLabs refused ({e.code}): {e.read()[:300]!r}")
    return out


def stt(path):
    cmd = ["curl", "-s", "-X", "POST", f"{API}/speech-to-text", "-H", f"xi-api-key: {KEY}",
           "-F", "model_id=scribe_v1", "-F", f"file=@{path}", "-F", "timestamps_granularity=word"]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)


def norm(w):
    w = w.lower().replace("’", "'")
    return {"480": "four eighty", "1830": "eighteen thirty", "1876": "eighteen seventy-six"}.get(
        re.sub(r"[^a-z0-9']", "", w), re.sub(r"[^a-z0-9']", "", w))


def report(path, script_words):
    d = stt(path)
    words = [w for w in d.get("words", []) if w.get("type") == "word"]
    heard = " ".join(norm(w["text"]) for w in words).replace("-", " ").split()
    want = " ".join(script_words).replace("-", " ").split()
    import difflib
    diffs = [(op, " ".join(want[a:b]), " ".join(heard[c:e]))
             for op, a, b, c, e in difflib.SequenceMatcher(a=want, b=heard, autojunk=False).get_opcodes()
             if op != "equal"]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(path)], capture_output=True, text=True).stdout)
    gaps = [(round(words[i]["end"], 2), round(words[i + 1]["start"] - words[i]["end"], 2))
            for i in range(len(words) - 1) if words[i + 1]["start"] - words[i]["end"] > 0.6]
    speech = sum(w["end"] - w["start"] for w in words)
    return {"file": str(path.relative_to(PROJ)), "seconds": round(dur, 1), "words": len(want),
            "wpm_overall": round(len(want) / dur * 60), "wpm_speaking": round(len(want) / speech * 60),
            "pauses_over_0.6s": len(gaps), "longest_pause": max((g for _, g in gaps), default=0),
            "differences": diffs, "transcript": d.get("text", "")}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "test"
    seg = segments_text()
    out = PROJ / "audio" / "test"
    if cmd == "audition":
        (out / "audition").mkdir(parents=True, exist_ok=True)
        res = {}
        for name, vid in CANDIDATES.items():
            p = tts(vid, seg[0], out / "audition" / f"hook_{name}.mp3")
            res[name] = report(p, spoken_words(seg[0]))
            print(name, {k: v for k, v in res[name].items() if k != "transcript"})
        (out / "audition" / "report.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    elif cmd in ("test", "film"):
        n = 2 if cmd == "test" else len(VOICE)
        name = ("test_eleven" if cmd == "test" else "film_eleven") + ("" if CHOSEN == "george" else f"_{CHOSEN}")
        work = out / f"_{name}"
        work.mkdir(parents=True, exist_ok=True)
        plan = chunks(n)                 # (text, silence after) per passage
        files = []
        for k, (text, gap) in enumerate(plan):
            prev = plan[k - 1][0] if k else None
            nxt = plan[k + 1][0] if k + 1 < len(plan) else None
            raw = work / f"c{k:03d}.mp3"
            if not raw.exists():
                tts(VOICE_ID(), text, raw, prev=prev, nxt=nxt)
            files.append((trim(raw, work / f"t{k:03d}.wav"), gap))
        assemble(files, out / f"{name}.wav")
        r = report(out / f"{name}.wav", spoken_words(" ".join(seg[:n])))
        (out / f"{name}_report.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
        print({k: v for k, v in r.items() if k != "transcript"})
    elif cmd == "check":
        print(json.dumps(report(Path(sys.argv[2]).resolve(), spoken_words(" ".join(seg))), indent=1))


if __name__ == "__main__":
    main()
