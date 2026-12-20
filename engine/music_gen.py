"""A score per film from ElevenLabs Music (owner decision, 11 Dec 2026: "use ElevenLabs Music for the score").

The film's cue sheet, `projects/<slug>/research/music.json`, is written at Gate 1 from the treatment (one section
per chapter: its own instruments, tempo and intensity) and timed from the owner's recording:

    {"global": ["cinematic documentary underscore", "..."], "avoid": ["vocals", "piano solo", "..."],
     "sections": [{"name": "Opening", "beats": "intro", "styles": ["..."]},
                  {"name": "The warnings", "beats": [0, 8], "styles": ["sparse low strings", "ticking pulse"]},
                  ...
                  {"name": "Closing", "beats": "outro", "styles": ["..."]}]}

"beats": [first, last] (story beat indices, inclusive; lengths from each beat's duration_sec, which the build sets
from the narration), "intro" (cold open + opening titles), "outro" (closing titles) or ["intro", first, last]
(a film that opens straight into its scenes: the opening and those beats as one section).

Before the film has a story.json (Gate 3a comes before any animation), the beats are timed from the owner's
recording in audio/import (hook.wav, 01.wav, ...) with the build's own spacing (LEAD_IN before each line, 0.5 s
after it); the full score is generated again from the real story once the scenes exist.

    python engine/music_gen.py --project <slug> --sample 1 --run-on 14   # Gate 3a: one section and the start of
                                                                          # the next, under the owner's voice
    python engine/music_gen.py --project <slug> --sample 1 --run-on 14 --run-in 12   # a segment's part (Gate 3c):
                                                                          # starts inside the previous section, as in
                                                                          # the score, so it never opens quietly
    python engine/music_gen.py --project <slug>                 # the whole score, after the sample is approved

A short run-in (6-12 s) can make the model repeat that first section's length with seconds of digital silence
between repeats (Troy segment 6, 20 Dec 2026: gaps every 14 s with a 12 s run-in, every 7 s with 6 s); always check
a part with silencedetect, and if it drops out, make it without --run-in.

Every sample is also laid under the owner's own lines for that section (read only, ducked, -14 LUFS):
audio/music/sample_<n>_with_voice.mp3 is what the owner judges at Gate 3a.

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
TAIL = 8.0                        # hidden seconds after a sample's run-on: the model ends every request with a
                                  # fade, so that ending is generated past the cut (Tyre sample 1 died 7 s early)
LINK = "runs straight into the next section with no pause, no fade and no ending"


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
            pre = intro_sec if b[0] == "intro" else 0.0
            b = b[1:] if b[0] == "intro" else b
            sec = pre + sum(float(beats[i].get("duration_sec", 5.0)) for i in range(b[0], b[1] + 1))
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


def _clip_sec(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "csv=p=0", path]))


HOOK_LEAD = 1.5     # music alone before the first line when the film opens straight on the narration


def _story_from_recording(proj):
    """A timing-only story from the owner's recording, for the Gate 3a sample before story.json exists. Each beat
    is spaced as the build spaces it (build_full_video.py: LEAD_IN + line + 0.5 s); the opening is HOOK_LEAD +
    hook.wav + 1.0 s. Returns (story, intro_sec, voice) where voice lists (file, start second) for every line."""
    from engine.timeline import LEAD_IN
    imp = os.path.join(proj, "audio", "import")
    beats, voice, t = [], [], 0.0
    hook = os.path.join(imp, "hook.wav")
    intro = 0.0
    if os.path.exists(hook):
        voice.append((hook, HOOK_LEAD))
        intro = HOOK_LEAD + _clip_sec(hook) + 1.0
    t = intro
    k = 1
    while os.path.exists(os.path.join(imp, f"{k:02d}.wav")):
        f = os.path.join(imp, f"{k:02d}.wav")
        d = round(max(4.5, LEAD_IN + _clip_sec(f) + 0.5), 2)
        voice.append((f, t + LEAD_IN))
        beats.append({"beat_id": k, "duration_sec": d})
        t += d
        k += 1
    if not beats:
        raise SystemExit("[Music] no story.json and no recording in audio/import to time the score from.")
    return {"meta": {}, "beats": beats}, intro, voice


def _voice_from_story(proj, story, intro_sec):
    from engine.timeline import LEAD_IN
    imp = os.path.join(proj, "audio", "import")
    out, t = [], intro_sec
    for b in story["beats"]:
        f = os.path.join(imp, f"{int(b.get('beat_id', 0)):02d}.wav")
        lead = (LEAD_IN if "datetime" in b else 0.0) + float(b.get("tts_pause_before", 0.0))
        if os.path.exists(f):
            out.append((f, t + lead))
        t += float(b.get("duration_sec", 5.0))
    return out


def _section_window(sections, durations, k):
    t0 = sum(durations[:k])
    return t0, t0 + durations[k]


def voice_mix(music, voice, t0, t1, out):
    """The sample under the owner's own lines (files only read): voice placed at its film time, the music ducked
    under it (sidechain), the whole normalised to -14 LUFS. Nothing in audio/import is written."""
    lines = [(f, at - t0) for f, at in voice if t0 - 0.5 <= at < t1]
    if not lines:
        return None
    inputs = ["-i", music] + sum((["-i", f] for f, _ in lines), [])
    chain = "".join(f"[{j + 1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(max(0, at) * 1000)}:all=1[v{j}];"
                    for j, (_, at) in enumerate(lines))
    chain += "".join(f"[v{j}]" for j in range(len(lines))) + f"amix=inputs={len(lines)}:normalize=0,apad[vo];"
    chain += "[vo]asplit=2[vo1][vo2];"
    chain += "[0:a]aresample=44100,volume=0.55[mu];[mu][vo1]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
    chain += f"[md][vo2]amix=inputs=2:normalize=0:duration=first,atrim=0:{t1 - t0:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", chain, "-map", "[o]",
                    "-ar", "44100", "-ac", "2", "-b:a", "192k", out], check=True)
    return out


def make_score(slug, sample=None, intro_sec=None, outro_sec=None, run_on=0.0, run_in=0.0):
    proj = os.path.join(ROOT, "projects", slug)
    story_path = os.path.join(proj, "story.json")
    voice = None
    if os.path.exists(story_path):
        story = json.load(open(story_path, encoding="utf-8"))
    else:
        if sample is None:
            raise SystemExit("[Music] the whole score is timed from the film's story.json; build the story first.")
        story, rec_intro, voice = _story_from_recording(proj)
        intro_sec = rec_intro if intro_sec is None else intro_sec
        outro_sec = 0.0 if outro_sec is None else outro_sec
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
    run_on = float(run_on or 0.0) if sample is not None and sample + 1 < len(sheet["sections"]) else 0.0
    if run_on:
        # A sample carries on into the next section, as it will in the score (one request holds several sections),
        # so it is judged with its hand-off and not with an ending of its own.
        nxt = sheet["sections"][sample + 1]
        reqs[-1].append({"section_name": nxt["name"] + " (start)", "positive_local_styles": nxt["styles"],
                         "negative_local_styles": nxt.get("avoid", []), "duration_ms": int(run_on * 1000),
                         "lines": []})
    run_in = float(run_in or 0.0) if sample is not None and sample > 0 else 0.0
    if run_in:
        # ...and starts inside the previous section, as it will in the score: a request's first section otherwise
        # opens like the start of a piece (quiet and sparse); the run-in is cut off again after joining
        prv = sheet["sections"][sample - 1]
        reqs[0].insert(0, {"section_name": prv["name"] + " (end)", "positive_local_styles": prv["styles"],
                           "negative_local_styles": prv.get("avoid", []), "duration_ms": int(run_in * 1000),
                           "lines": []})
    if run_on:
        reqs[-1][-1]["duration_ms"] += int(TAIL * 1000)
    for r in reqs:
        # the model treats a section boundary as a place to stop (Tyre sample 1: 2 s of near silence at the
        # hand-off), so every section but a request's last is told to run on
        for sec in r[:-1]:
            if LINK not in sec["positive_local_styles"]:
                sec["positive_local_styles"] = list(sec["positive_local_styles"]) + [LINK]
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
    total = sum(durations[sample:sample + 1] if sample is not None else durations) + run_on
    out = os.path.join(music_dir, f"{tag}.mp3")
    if run_in:
        full = os.path.join(music_dir, f"{tag}_with_run_in.mp3")
        _join(parts, full, total + run_in)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{run_in:.3f}", "-i", full, "-af", "afade=t=in:d=0.4",
                        "-c:a", "libmp3lame", "-b:a", "320k", out], check=True)
    else:
        _join(parts, out, total)
    sheet.setdefault("generated", []).append({"when": datetime.date.today().isoformat(), "what": tag,
                                              "file": os.path.relpath(out, ROOT), "requests": log,
                                              "source": "ElevenLabs Music (music_v1), paid plan"})
    json.dump(sheet, open(sheet_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"[Music] {out}")
    if sample is not None:
        if voice is None:
            voice = _voice_from_story(proj, story, intro_sec)
        t0, t1 = _section_window(sheet["sections"], durations, sample)
        t1 += run_on
        mixed = voice_mix(out, voice, t0, t1, os.path.join(music_dir, f"{tag}_with_voice.mp3"))
        if mixed:
            print(f"[Music] under the owner's voice: {mixed}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--sample", type=int, help="generate only this section of the cue sheet (Gate 3a sample)")
    ap.add_argument("--intro", type=float)
    ap.add_argument("--outro", type=float)
    ap.add_argument("--run-on", type=float, default=0.0,
                    help="with --sample: seconds of the next section to carry on into (judge the hand-off, no ending)")
    ap.add_argument("--run-in", type=float, default=0.0,
                    help="with --sample: seconds of the previous section to start inside (no quiet opening); cut off "
                         "again, so the file starts where the section starts")
    a = ap.parse_args()
    make_score(a.project, a.sample, a.intro, a.outro, a.run_on, a.run_in)
