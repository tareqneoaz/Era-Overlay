"""A one-of-a-kind channel narrator, made with ElevenLabs Voice Design (owner, 18 Dec 2026: "Design a unique voice";
DIRECTIONS #73). Replaces George (a standard voice every ElevenLabs user has) once the owner picks a design.

Needs the API key's permissions "Voice Generation" (design) and "Voices: write" (save the chosen design).

  python3 research/voice_design.py previews    3 descriptions x 3 previews -> audio/test/design/*.mp3 + report.json
  python3 research/voice_design.py save <id>   save one preview (generated_voice_id) as the voice "Era Overlay Narrator"
  python3 research/voice_design.py hook <voice_id> [name]   the Thermopylae hook in Eleven v4 with that voice,
                                               the same pipeline as the George test (research/voice_eleven.py)
"""
import base64
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
sys.path.insert(0, str(HERE))
import voice_eleven as ve  # noqa: E402

API = "https://api.elevenlabs.io/v1"
OUT = PROJ / "audio" / "test" / "design"

# The preview text: the hook as spoken (100-1000 characters), no tags.
TEXT = ("In four eighty BC, Persian soldiers were driven into the sea at Thermopylae. Many drowned. That's what the "
        "ancient historian Herodotus tells us. But look at Thermopylae today. Fields. Open land. The nearest sea is "
        "more than four kilometres away. So where was the sea, when this battle was fought?")

DESIGNS = {
    "fireside": "A warm, low British male documentary narrator in his fifties, rich and slightly gravelly, unhurried "
                "and intimate, like a storyteller by a fire. Clear diction, natural pauses. Studio-quality close-mic "
                "recording.",
    "museum": "A deep, calm male narrator with a soft southern English accent, mid-forties, measured and thoughtful, "
              "the voice of a museum documentary. Smooth, resonant chest voice, gentle warmth, never theatrical. "
              "Studio-quality recording.",
    "historian": "A mature British male historian, around sixty, warm and curious, with quiet gravitas and a sense of "
                 "wonder, speaking slowly and clearly as if explaining a map to one friend. Close-mic studio "
                 "recording, no reverb.",
}


def post(path, body):
    req = urllib.request.Request(f"{API}{path}", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "xi-api-key": ve.KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs refused {path} ({e.code}): {e.read()[:300]!r}")


def previews():
    OUT.mkdir(parents=True, exist_ok=True)
    rep = {}
    for name, desc in DESIGNS.items():
        d = post("/text-to-voice/design", {"voice_description": desc, "text": TEXT})
        for k, p in enumerate(d.get("previews", [])):
            f = OUT / f"{name}_{k + 1}.mp3"
            f.write_bytes(base64.b64decode(p["audio_base_64"]))
            r = ve.report(f, ve.spoken_words(TEXT))
            r["generated_voice_id"] = p["generated_voice_id"]
            r["description"] = desc
            rep[f.stem] = r
            print(f.stem, {k2: v for k2, v in r.items() if k2 not in ("transcript", "description")})
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


def save(generated_voice_id, desc):
    d = post("/text-to-voice", {"voice_name": "Era Overlay Narrator", "voice_description": desc,
                                "generated_voice_id": generated_voice_id})
    print("saved voice_id", d.get("voice_id"))
    return d.get("voice_id")


def hook(voice_id, name):
    OUT.mkdir(parents=True, exist_ok=True)
    seg = ve.segments_text()
    f = ve.tts(voice_id, seg[0], OUT / f"hook_v4_{name}.mp3")
    print(name, {k: v for k, v in ve.report(f, ve.spoken_words(seg[0])).items() if k != "transcript"})


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "previews"
    if cmd == "previews":
        previews()
    elif cmd == "save":
        rep = json.loads((OUT / "report.json").read_text())
        desc = next((r["description"] for r in rep.values() if r["generated_voice_id"] == sys.argv[2]), "")
        save(sys.argv[2], desc)
    elif cmd == "hook":
        hook(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "design")
