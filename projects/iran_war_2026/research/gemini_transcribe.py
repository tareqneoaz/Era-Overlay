#!/usr/bin/env python3
"""Verbatim transcript of a narration WAV with Gemini (used for the word-by-word check when faster-whisper's model
cannot be downloaded). Usage: gemini_transcribe.py file.wav [more.wav ...]  -> prints and writes file.txt"""
import base64, json, os, sys, urllib.request
MODELS = ["gemini-3.8-flash", "gemini-2.5-flash", "gemini-3.5-flash"]
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
PROMPT = ("Transcribe this narration verbatim, exactly as spoken, including any words that are not part of a script. "
          "Write numbers as words, as spoken. Output only the transcript text, nothing else.")
for f in sys.argv[1:]:
    body = {"contents": [{"parts": [{"text": PROMPT},
                                    {"inlineData": {"mimeType": "audio/wav",
                                                    "data": base64.b64encode(open(f, "rb").read()).decode()}}]}],
            "generationConfig": {"temperature": 0}}
    headers = {"Content-Type": "application/json"}
    if os.environ.get("GEMINI_API_KEY"):
        headers["x-goog-api-key"] = os.environ["GEMINI_API_KEY"]
    import time, urllib.error
    d = None
    for attempt in range(6):
        model = MODELS[attempt % len(MODELS)]
        req = urllib.request.Request(URL.format(model), data=json.dumps(body).encode(), headers=headers)
        try:
            d = json.load(urllib.request.urlopen(req, timeout=600)); break
        except urllib.error.HTTPError as e:
            print(f"[Transcribe] {model}: HTTP {e.code}, trying again"); time.sleep(10)
    if d is None:
        raise SystemExit("[Transcribe] the service did not answer")
    t = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]).strip()
    open(os.path.splitext(f)[0] + ".txt", "w", encoding="utf-8").write(t + "\n")
    print("==", os.path.basename(f), "\n", t, "\n")
