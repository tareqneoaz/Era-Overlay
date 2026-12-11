#!/usr/bin/env python3
"""Records narration with Gemini text-to-speech (the owner's Google AI Studio key).

The key is never in this file: in the cloud session the network proxy adds the `x-goog-api-key` header; on the PC,
set GEMINI_API_KEY in the environment.

  gemini_tts.py sample  --voices Charon,Gacrux,Algenib      -> research/voice/samples/sample_<voice>.wav
  gemini_tts.py scene   --voice Charon --part 05            -> audio/import/05.wav (one scene, for re-records)
  gemini_tts.py full    --voice Charon                      -> audio/import/full.wav (the whole script, one take)
  gemini_tts.py loop    --voice Charon                      -> audio/shorts/loop_XX.wav (the Shorts loop lines)

Words and [tone] tags come from research/voice/scenes_tagged.json and full_script.txt (run voice_script.py first).
Output: 24 kHz mono 16-bit WAV, what the model returns.
"""
import argparse
import base64
import json
import os
import time
import urllib.error
import urllib.request
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
VOICE = os.path.join(HERE, "voice")
MODEL = "gemini-3.8-flash-tts"
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def synth(text, voice, out_wav, model=MODEL):
    import sys as _sys
    _sys.path.insert(0, os.path.dirname(os.path.dirname(PROJ)))
    from engine import voice_lock     # owner rule, 11 Dec 2026: no narration generated unasked
    voice_lock.require_generation(PROJ, "gemini", [os.path.splitext(os.path.basename(out_wav))[0]])
    # Direction rides in the text as leading [square-bracket] tone tags (voice_script.py): a "Say in ...:" prefix,
    # a separate text part or a system instruction is read aloud or refused by the TTS model
    body = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    headers = {"Content-Type": "application/json"}
    if os.environ.get("GEMINI_API_KEY"):
        headers["x-goog-api-key"] = os.environ["GEMINI_API_KEY"]
    req = urllib.request.Request(URL.format(model=model), data=json.dumps(body).encode(), headers=headers)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            if e.code in (429, 500, 503) and attempt < 3:
                print(f"[TTS] {e.code}, retrying in {20 * (attempt + 1)} s: {msg[:120]}")
                time.sleep(20 * (attempt + 1))
                continue
            raise SystemExit(f"[TTS] HTTP {e.code}: {msg}")
    parts = data["candidates"][0]["content"]["parts"]
    pcm = b"".join(base64.b64decode(p["inlineData"]["data"]) for p in parts if "inlineData" in p)
    os.makedirs(os.path.dirname(out_wav), exist_ok=True)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(pcm)
    print(f"[TTS] {voice}: {len(pcm) / 48000:.1f} s -> {out_wav}")
    return out_wav


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sample", "scene", "full", "loop"])
    ap.add_argument("--voices", default="Charon,Gacrux,Algenib")
    ap.add_argument("--voice", default="Charon")
    ap.add_argument("--part", default="01")
    ap.add_argument("--model", default=MODEL)
    a = ap.parse_args()
    sp = os.path.join(VOICE, "scenes_tagged.json")       # not needed for the loop lines
    scenes = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    if a.mode == "sample":
        text = scenes["hook"] + " <long pause> " + scenes["03"]
        for v in a.voices.split(","):
            synth(text, v.strip(), os.path.join(VOICE, "samples", f"sample_{v.strip()}.wav"), a.model)
    elif a.mode == "scene":
        synth(scenes[a.part], a.voice, os.path.join(PROJ, "audio", "import", f"{a.part}.wav"), a.model)
    elif a.mode == "loop":
        # The Shorts loop lines (research/shorts.py LOOP), one take each, in the film's tone
        import importlib.util
        spec = importlib.util.spec_from_file_location("film_shorts", os.path.join(HERE, "shorts.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for k, (_, line, *_opt) in enumerate(mod.LOOP["lines"], 1):
            out = os.path.join(PROJ, "audio", "shorts", f"loop_{k:02d}.wav")
            if not os.path.exists(out):
                synth("[calm, warm documentary narrator, grave, measured, brisk] " + line, a.voice, out, a.model)
    else:
        text = open(os.path.join(VOICE, "full_script.txt"), encoding="utf-8").read()
        synth(text, a.voice, os.path.join(PROJ, "audio", "import", "full.wav"), a.model)


if __name__ == "__main__":
    main()
