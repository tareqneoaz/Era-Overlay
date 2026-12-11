"""A score per film from ElevenLabs Music (owner decision, 11 Dec 2026: "use ElevenLabs Music for the score").

The film's cue sheet, `projects/<slug>/research/music.json`, is written at Gate 1 from the treatment (one section
per chapter: its own instruments, tempo and intensity) and timed from the owner's recording:

    {"global": ["cinematic documentary underscore", "..."], "avoid": ["vocals", "piano solo", "..."],
     "sections": [{"name": "Opening", "beats": "intro", "styles": ["..."]},
                  {"name": "The warnings", "beats": [0, 8], "styles": ["sparse low strings", "ticking pulse"]},
                  ...
                  {"name": "Closing", "beats": "outro", "styles": ["..."]}]}

"beats": [first, last] (story beat indices, inclusive; lengths from each beat's duration_sec, which the build sets
from the narration), "intro" (cold open + opening titles) or "outro" (closing titles).

    python engine/music_gen.py --project <slug> --sample 1      # Gate 3a: one section, played under the owner's voice
    python engine/music_gen.py --project <slug>                 # the whole score, after the sample is approved

Writes projects/<slug>/audio/music/score.mp3 (exactly the film's length) and records every request in music.json.
Needs a paid ElevenLabs plan (the Music API refuses free accounts; paid plans include the commercial licence).
After the owner approves, story meta "music" = {"source": "file", "path": "projects/<slug>/audio/music/score.mp3",
"owner_words": "..."} (engine/sound_design.approved_music).
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
API = "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128"
SECTION_MAX_MS = 120_000          # the API's longest section
REQUEST_MAX_MS = 275_000          # stay under the API's 5-minute limit per request
XFADE = 3.0                       # seconds of crossfade between requests, so the score never breaks


def _durations(story, sections, intro_sec, outro_sec):
    beats = story["beats"]
    out = []
    for s in sections:
        b = s["beats"]
        if b == "intro":
            sec = intro_sec
        elif b == "outro":
            sec = outro_sec
        else:
            sec = sum(float(beats[i].get("duration_sec", 5.0)) for i in range(b[0], b[1] + 1))
        out.append(max(3.0, sec))
    return out


def _requests(sheet, durations, only=None):
    """Splits the cue sheet into API requests: sections over 2 minutes are cut into parts, and parts are grouped
    into requests of at most about 4.6 minutes. Every request but the last runs XFADE seconds longer, so the
    crossfades into the next one cost no time."""
    parts = []
    for k, (s, sec) in enumerate(zip(sheet["sections"], durations)):
        if only is not None and k != only:
            continue
        n = int(sec * 1000 // SECTION_MAX_MS) + 1
        for j in range(n):
            parts.append({"section_name": s["name"] + (f" ({j + 1}/{n})" if n > 1 else ""),
                          "positive_local_styles": s["styles"], "negative_local_styles": s.get("avoid", []),
                          "duration_ms": int(sec * 1000 / n), "lines": []})
    reqs, cur = [], []
    for p in parts:
        if cur and sum(q["duration_ms"] for q in cur) + p["duration_ms"] > REQUEST_MAX_MS:
            reqs.append(cur)
            cur = []
        cur.append(p)
    if cur:
        reqs.append(cur)
    for r in reqs[:-1]:
        r[-1]["duration_ms"] += int(XFADE * 1000)
    return reqs


def _call(plan, out_mp3):
    body = json.dumps({"composition_plan": plan, "model_id": "music_v1",
                       "respect_sections_durations": True}).encode()
    headers = {"Content-Type": "application/json"}
    if os.environ.get("ELEVENLABS_API_KEY"):
        headers["xi-api-key"] = os.environ["ELEVENLABS_API_KEY"]
    req = urllib.request.Request(API, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data, song_id = r.read(), r.headers.get("song-id", "")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:400]
        if "paid_plan_required" in detail:
            raise SystemExit("[Music] ElevenLabs Music needs a paid plan (the API refuses free accounts).")
        raise SystemExit(f"[Music] ElevenLabs refused the request ({e.code}): {detail}")
    with open(out_mp3, "wb") as f:
        f.write(data)
    return song_id


def _join(parts, out, total_sec):
    """Crossfades the requests into one continuous score and fits it to the film's length (owner rule, 6 Dec 2026:
    no sound break)."""
    if len(parts) == 1:
        chain, inputs = "[0:a]anull[m]", ["-i", parts[0]]
    else:
        inputs = sum((["-i", p] for p in parts), [])
        chain, prev = "", "[0:a]"
        for k in range(1, len(parts)):
            tag = f"[x{k}]" if k < len(parts) - 1 else "[m]"
            chain += f"{prev}[{k}:a]acrossfade=d={XFADE}:c1=tri:c2=tri{tag};"
            prev = tag
        chain = chain.rstrip(";")
    chain += f";[m]apad=whole_dur={total_sec:.2f},atrim=0:{total_sec:.2f},afade=t=out:st={max(0, total_sec - 4):.2f}:d=4[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", chain, "-map", "[o]",
                    "-ar", "44100", "-ac", "2", "-b:a", "192k", out], check=True)


def make_score(slug, sample=None, intro_sec=None, outro_sec=None):
    proj = os.path.join(ROOT, "projects", slug)
    story = json.load(open(os.path.join(proj, "story.json"), encoding="utf-8"))
    sheet_path = os.path.join(proj, "research", "music.json")
    sheet = json.load(open(sheet_path, encoding="utf-8"))
    meta = story.get("meta", {})
    if intro_sec is None:
        from engine import titles
        intro_sec = (titles.INTRO_SEC if meta.get("opening") else 0.0) + float(meta.get("hook", {}).get("sec", 0.0)
                                                                              if meta.get("hook") else 0.0)
    if outro_sec is None:
        from engine import titles
        outro_sec = titles.OUTRO_SEC if meta.get("closing") else 0.0
    durations = _durations(story, sheet["sections"], intro_sec, outro_sec)
    reqs = _requests(sheet, durations, only=sample)
    music_dir = os.path.join(proj, "audio", "music")
    os.makedirs(music_dir, exist_ok=True)
    tag = f"sample_{sample}" if sample is not None else "score"
    parts, log = [], []
    for k, sections in enumerate(reqs):
        plan = {"positive_global_styles": sheet["global"], "negative_global_styles": sheet.get("avoid", []),
                "sections": sections}
        part = os.path.join(music_dir, f"{tag}_part{k + 1}.mp3")
        print(f"[Music] request {k + 1}/{len(reqs)}: {', '.join(s['section_name'] for s in sections)} "
              f"({sum(s['duration_ms'] for s in sections) / 1000:.0f} s)")
        song_id = _call(plan, part)
        parts.append(part)
        log.append({"file": os.path.relpath(part, ROOT), "song_id": song_id, "plan": plan})
    total = sum(durations[sample:sample + 1] if sample is not None else durations)
    out = os.path.join(music_dir, f"{tag}.mp3")
    _join(parts, out, total)
    sheet.setdefault("generated", []).append({"when": datetime.date.today().isoformat(), "what": tag,
                                              "file": os.path.relpath(out, ROOT), "requests": log,
                                              "source": "ElevenLabs Music (music_v1), paid plan"})
    json.dump(sheet, open(sheet_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"[Music] {out}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--sample", type=int, help="generate only this section of the cue sheet (Gate 3a sample)")
    ap.add_argument("--intro", type=float)
    ap.add_argument("--outro", type=float)
    a = ap.parse_args()
    make_score(a.project, a.sample, a.intro, a.outro)
