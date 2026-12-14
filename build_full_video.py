#!/usr/bin/env python3
"""
Era Overlay (@EraOverlay) — One-Click Local PC Master Video Builder (Option 1 Hybrid Workflow)
Usage:
    python build_full_video.py --project example_waterloo_1815
    python build_full_video.py --project example_waterloo_1815 --voice elevenlabs --fps 60
"""
import os
import sys
import json
import math
import wave
import shutil
import time
import asyncio
import argparse
import subprocess
from PIL import Image
from concurrent.futures import ProcessPoolExecutor

# Ensure engine modules can be imported
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from engine.gis_fetcher import fetch_gis_for_project
from engine.renderer import render_beat_frame, load_palette, build_base_mosaic, load_base_mosaic
from engine.sfx_synth import generate_all_sfx
from engine.sound_design import build_soundtrack, master_loudness
from engine.thumbnail_gen import build_thumbnails
from engine.geo import scale_bbox, INTRO_ZOOM, fit_aspect
from engine.timeline import prepare_story, state_at, opening_state, FIGURE_KEYS, LEAD_IN
from engine import titles
from engine import signature as sig


def get_audio_duration(file_path):
    """Returns exact audio duration in seconds using ffprobe."""
    try:
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            file_path
        ]
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL).decode().strip()
        return float(out)
    except Exception:
        return 5.0


async def generate_edge_tts_clip(text, voice_name, out_mp3):
    import edge_tts
    communicate = edge_tts.Communicate(text, voice_name, rate="-4%")
    await communicate.save(out_mp3)


def generate_elevenlabs_clip(text, api_key, voice_id, out_mp3):
    import requests
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.65, "similarity_boost": 0.80}
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    with open(out_mp3, "wb") as f:
        f.write(resp.content)


IMPORT_EXTS = (".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac")


def scene_clip_names(b_id):
    """File names the owner's recording for a scene may have; scene 0 is the opening line (`hook.wav`) when a film
    opens in motion with it instead of a separate cold-open card."""
    return [f"{b_id:02d}", f"{b_id:03d}", f"beat_{b_id:03d}"] + (["hook"] if b_id == 0 else [])


def find_import_clip(import_dir, names):
    """The channel owner's own recording for a scene: `01.wav`, `beat_001.mp3`, `hook.wav`, ... (first match)."""
    if not os.path.isdir(import_dir):
        return None
    files = {os.path.splitext(f)[0].lower(): f for f in os.listdir(import_dir) if f.lower().endswith(IMPORT_EXTS)}
    for n in names:
        if n.lower() in files:
            return os.path.join(import_dir, files[n.lower()])
    return None


def import_clip(src, out_mp3):
    """Converts an imported recording to the film's narration format: mono 44.1 kHz mp3, silence at both ends
    trimmed to a natural 0.1 s (AI Studio clips often start and end with long gaps). Redone when the source changes."""
    stamp = out_mp3 + ".src"
    sig = f"{os.path.abspath(src)}|{os.path.getsize(src)}|{int(os.path.getmtime(src))}"
    if os.path.exists(out_mp3) and os.path.exists(stamp) and open(stamp, encoding="utf-8").read() == sig:
        return
    trim = ("silenceremove=start_periods=1:start_silence=0.1:start_threshold=-45dB,areverse,"
            "silenceremove=start_periods=1:start_silence=0.1:start_threshold=-45dB,areverse")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", trim, "-ac", "1", "-ar", "44100",
                    "-b:a", "192k", out_mp3], check=True)
    with open(stamp, "w", encoding="utf-8") as f:
        f.write(sig)


def synthesize_voiceovers(project_slug, voice_mode="edge"):
    proj_dir = os.path.join("projects", project_slug)
    story_path = os.path.join(proj_dir, "story.json")
    vo_dir = os.path.join(proj_dir, "audio", "vo")
    os.makedirs(vo_dir, exist_ok=True)

    with open(story_path, "r", encoding="utf-8") as f:
        story = json.load(f)

    eleven_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    eleven_voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")  # George / documentary voice

    # What the narrator says (`tts_input`) is separate from the on-screen text (`narration_text`): proper names are
    # respelled phonetically for the voice only, from the story's `meta.pronunciations` table, longest names first
    pronounce = sorted(story.get("meta", {}).get("pronunciations", {}).items(), key=lambda kv: -len(kv[0]))
    import_dir = os.path.join(proj_dir, "audio", "import")
    # Voice lock (owner rule, 11 Dec 2026): the owner's take is never changed, and nothing is generated unasked
    from engine import voice_lock
    voice_lock.snapshot_owner_take(proj_dir)
    voice_lock.check_owner_take(proj_dir)
    if voice_mode in ("edge", "elevenlabs"):
        voice_lock.require_generation(
            proj_dir, voice_mode,
            [f"{b['beat_id']:02d}" for b in story.get("beats", []) if b.get("narration_text", "").strip()]
            + (["hook"] if (story.get("meta", {}).get("hook") or {}).get("narration") else []))
    if voice_mode == "import":
        missing = [b["beat_id"] for b in story.get("beats", []) if b.get("narration_text", "").strip() and not
                   find_import_clip(import_dir, scene_clip_names(b["beat_id"]))]
        if missing:
            raise SystemExit(f"[Voiceover] Your recordings are missing for scenes {missing} in {import_dir} "
                             f"(name them 01.wav, 02.wav, ... to match the scene numbers in the script).")
    for beat in story.get("beats", []):
        b_id = beat["beat_id"]
        display = beat.get("narration_text", "").strip()
        text = display
        for name, spoken in pronounce:
            text = text.replace(name, spoken)
        beat["tts_input"] = text
        out_mp3 = os.path.join(vo_dir, f"beat_{b_id:03d}.mp3")
        if voice_mode == "import" and text:
            # The channel owner's own voiceover (e.g. Google AI Studio), one file per scene; no voice service is used
            import_clip(find_import_clip(import_dir, scene_clip_names(b_id)), out_mp3)
            dur = get_audio_duration(out_mp3)
            lead = (LEAD_IN if "datetime" in beat else 0.0) + float(beat.get("tts_pause_before", 0.0))
            beat["duration_sec"] = round(max(4.5, lead + dur + 0.5 + float(beat.get("hold_after", 0.0))), 2)
            beat["vo_file"] = out_mp3
            print(f"[Voiceover] Scene {b_id}: your recording, {dur:.1f} s")
            continue
        # Re-record when the spoken text changed since the clip was made
        stamp = out_mp3 + ".txt"
        if os.path.exists(out_mp3) and (not os.path.exists(stamp) or open(stamp, encoding="utf-8").read() != text):
            os.remove(out_mp3)

        if voice_mode == "none" or not text:
            # Pure archival / no-narrator mode: hold card for at least 4.8 seconds
            beat["duration_sec"] = max(4.8, float(beat.get("duration_sec", 5.0)))
            continue

        # A clip under 2 KB is a broken leftover from a failed request: make it again
        if os.path.exists(out_mp3) and os.path.getsize(out_mp3) < 2048:
            os.remove(out_mp3)
        # Online voice services occasionally drop a request: retry a few times, pausing longer each time
        for attempt in range(4):
            if os.path.exists(out_mp3):
                break
            try:
                if voice_mode == "elevenlabs" and eleven_key:
                    print(f"[Voiceover] Synthesizing beat {b_id} via ElevenLabs...")
                    generate_elevenlabs_clip(text, eleven_key, eleven_voice_id, out_mp3)
                else:
                    print(f"[Voiceover] Synthesizing beat {b_id} via Microsoft Neural (en-US-AndrewNeural)...")
                    asyncio.run(generate_edge_tts_clip(text, "en-US-AndrewNeural", out_mp3))
                if os.path.getsize(out_mp3) < 2048:
                    raise RuntimeError("empty audio")
            except Exception as e:
                if os.path.exists(out_mp3):
                    os.remove(out_mp3)
                if attempt == 3:
                    raise RuntimeError(f"Narration for beat {b_id} failed after 4 attempts: {e}")
                print(f"[Voiceover] Beat {b_id} attempt {attempt + 1} failed ({e}); retrying...")
                time.sleep(5 * (attempt + 1))

        with open(stamp, "w", encoding="utf-8") as f:
            f.write(text)
        dur = get_audio_duration(out_mp3)
        # Lock beat duration to voiceover length + 0.5s breathing room (minimum 4.5s for readability);
        # timeline films add the lead-in during which the clock runs before the narrator speaks, and a beat
        # may ask for a short silence before its narration ("tts_pause_before", seconds)
        lead = (LEAD_IN if "datetime" in beat else 0.0) + float(beat.get("tts_pause_before", 0.0))
        beat["duration_sec"] = round(max(4.5, lead + dur + 0.5 + float(beat.get("hold_after", 0.0))), 2)
        beat["vo_file"] = out_mp3

    hook = story.get("meta", {}).get("hook")
    if hook and hook.get("narration") and voice_mode != "none":
        text = hook["narration"]
        for name, spoken in pronounce:
            text = text.replace(name, spoken)
        out_mp3 = os.path.join(vo_dir, "hook.mp3")
        stamp = out_mp3 + ".txt"
        if voice_mode == "import":
            src = find_import_clip(import_dir, ["hook", "00", "00_hook"])
            if not src:
                raise SystemExit(f"[Voiceover] Your cold-open recording is missing: save it as hook.wav in {import_dir}")
            import_clip(src, out_mp3)
            with open(stamp, "w", encoding="utf-8") as f:
                f.write(text)
        if os.path.exists(out_mp3) and (not os.path.exists(stamp) or open(stamp, encoding="utf-8").read() != text
                                        or os.path.getsize(out_mp3) < 2048):
            os.remove(out_mp3)
        for attempt in range(4):
            if os.path.exists(out_mp3):
                break
            try:
                print("[Voiceover] Synthesizing the cold-open line...")
                if voice_mode == "elevenlabs" and eleven_key:
                    generate_elevenlabs_clip(text, eleven_key, eleven_voice_id, out_mp3)
                else:
                    asyncio.run(generate_edge_tts_clip(text, "en-US-AndrewNeural", out_mp3))
                if os.path.getsize(out_mp3) < 2048:
                    raise RuntimeError("empty audio")
            except Exception as e:
                if os.path.exists(out_mp3):
                    os.remove(out_mp3)
                if attempt == 3:
                    raise RuntimeError(f"Cold-open narration failed after 4 attempts: {e}")
                time.sleep(5 * (attempt + 1))
        with open(stamp, "w", encoding="utf-8") as f:
            f.write(text)
        story["meta"]["hook_vo"] = out_mp3
        story["meta"]["hook_sec"] = round(titles.hook_length(get_audio_duration(out_mp3)), 2)

    with open(story_path, "w", encoding="utf-8") as f:
        json.dump(story, f, indent=2)
    print("[Voiceover] Beat durations locked to audio timings in story.json.")


def beat_changes(beat_prev, beat_cur):
    """True when anything on the map moves between the two beats (worth animating)."""
    if beat_prev is beat_cur:
        return bool(beat_cur.get("vectors"))
    if beat_prev["camera_bbox"] != beat_cur["camera_bbox"] or beat_cur.get("vectors"):
        return True
    if beat_prev.get("_dt") != beat_cur.get("_dt"):
        return True   # the clock runs
    strip = lambda b: [(c["id"], c["coordinates"], [c.get(k, 0) for k in FIGURE_KEYS]) for c in b.get("corps", [])]
    return strip(beat_prev) != strip(beat_cur) or \
        [f.get("lost_numeric") for f in beat_prev.get("factions", [])] != [f.get("lost_numeric") for f in beat_cur.get("factions", [])]


HOLD_DRIFT = 1.035   # the map slowly zooms in by 3.5% while each beat holds


def previous_state(story, i):
    """Where beat i's motion starts from. Beat 0 starts from a wide establishing shot with no armies yet
    (they fade in); later beats start from the previous beat as it looked at the end of its hold drift."""
    import copy
    if i == 0 and story["meta"].get("open_in_motion"):
        # the film opens already in motion on its first scene (no establishing glide): the same scene, a little
        # wider, so the first seconds push in while the picture fades up (explainer cue "fade_up")
        prev = copy.deepcopy(story["beats"][0])
        prev["camera_bbox"] = scale_bbox(prev["camera_bbox"], float(story["meta"]["open_in_motion"].get("zoom", 1.08))
                                         if isinstance(story["meta"]["open_in_motion"], dict) else 1.08)
        prev["_opening"] = True
        return prev
    if i == 0:
        return opening_state(story, story["meta"].get("intro_zoom", INTRO_ZOOM), scale_bbox)
    prev = copy.deepcopy(story["beats"][i - 1])
    if prev.get("camera_cues"):                  # a scene whose camera moved on a word ends where the last move went
        prev["camera_bbox"] = list(prev["camera_cues"][-1]["bbox"])
    prev["camera_bbox"] = scale_bbox(prev["camera_bbox"], 1.0 / HOLD_DRIFT)
    return prev


def default_workers():
    """CPU cores minus 2, but no more than free memory allows (about 350 MB per drawing worker, measured)."""
    by_cpu = max(2, (os.cpu_count() or 4) - 2)
    try:
        import ctypes

        class MemStatus(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MemStatus()
        m.dwLength = ctypes.sizeof(MemStatus)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        by_mem = max(2, int((m.ullAvailPhys / 2 ** 20 - 600) / 350))
        return min(by_cpu, by_mem)
    except Exception:
        return min(by_cpu, 6)


CHUNK_FRAMES = 40   # frames per parallel render task, so every worker stays busy whatever the beat lengths
_STORY_CACHE = {}


def signature_title_frames(slug, fps, proj_dir):
    """Map-only pictures for the signature titles: the film's first and last views without the HUD, and the
    wide view that holds the whole story (None when the first view already does)."""
    import copy
    out = os.path.join(proj_dir, "clips", "titles")
    os.makedirs(out, exist_ok=True)
    first = beat_plan(slug, 0, fps, with_base=True)
    story = first["story"]
    n = len(story["beats"])
    last = beat_plan(slug, n - 1, fps, with_base=True) if n > 1 else first
    st0 = state_at(story, 0, first["beat_prev"], 0.0, 0.0, since=0.0)
    st1 = state_at(story, n - 1, last["beat_prev"], 1.0, 1.0)
    res = {"story": story, "gis_dir": first["gis_dir"], "first_camera": first["beat_prev"]["camera_bbox"],
           "last_camera": story["beats"][-1]["camera_bbox"], "wide_camera": None, "wide_map": None}
    for key, st, pl, prog in (("first_map", st0, first, 0.0), ("last_map", st1, last, 1.0)):
        png = os.path.join(out, key + ".png")
        render_beat_frame(story, st, pl["palette"], png, progress=prog, gis_dir=pl["gis_dir"],
                          hud_png=os.path.join(out, key + "_hud.png"), base=pl["base"])
        res[key] = Image.open(png).convert("RGB")
    wide = sig.story_camera(story, res["first_camera"], first["gis_dir"])
    if wide:
        wide = [float(v) for v in wide]
        sw = copy.deepcopy(st0)
        sw["camera_bbox"] = wide
        png = os.path.join(out, "wide_map.png")
        render_beat_frame(story, sw, first["palette"], png, progress=0.0, gis_dir=first["gis_dir"],
                          hud_png=os.path.join(out, "wide_hud.png"), base=first["base"])
        res["wide_camera"], res["wide_map"] = list(wide), Image.open(png).convert("RGB")
    return res


def beat_plan(project_slug, beat_idx, fps, with_base=False):
    """Everything a worker needs to draw or encode one beat (story is loaded once per worker process)."""
    proj_dir = os.path.join("projects", project_slug)
    if project_slug not in _STORY_CACHE:
        with open(os.path.join(proj_dir, "story.json"), "r", encoding="utf-8") as f:
            story = json.load(f)
        prepare_story(story)
        from engine import explainer                    # spoken-word cues -> seconds (audio/words/beat_XXX.json)
        explainer.resolve(story, proj_dir)
        gis_dir = os.path.join(proj_dir, "gis")
        base_png = os.path.join(gis_dir, "base_mosaic.png")
        _STORY_CACHE[project_slug] = (story, load_palette(), gis_dir, base_png)
    story, palette, gis_dir, base_png = _STORY_CACHE[project_slug]
    # The base map is only opened by workers that draw frames, not by the encoders
    base = load_base_mosaic(base_png) if with_base and os.path.exists(base_png) else None
    beat_cur = story["beats"][beat_idx]
    beat_prev = previous_state(story, beat_idx)
    duration = float(beat_cur.get("duration_sec", 5.0))
    # Timeline films: the clock runs to this beat's time during the lead-in, then the card and narration start
    # while troops keep moving for most of the beat. Classic films use a short 1.5-3.5 s opening move.
    if not beat_changes(beat_prev, beat_cur):
        move_dur = 0.0
    elif story.get("_timeline"):
        move_dur = max(1.5, duration * 0.85)
    else:
        move_dur = min(3.5, max(1.5, duration * 0.30))
    render_fps = min(fps, 30)
    # living motion (fires, aircraft, guns, sinking ships, tilt; engine/motion_fx.py) keeps moving to the beat's
    # last frame: every frame is drawn, none of the beat is a still drifting image
    from engine.motion_fx import is_live
    draw_dur = duration if is_live(story, beat_idx) else move_dur
    if draw_dur == duration and move_dur > 0:
        # with living action the camera settles early (beat key "move_sec", default 30% of the beat, 2.5-4 s), so
        # the attack plays on a steady view; the frames keep moving to the end, nothing is a frozen drift
        move_dur = min(move_dur, float(beat_cur.get("move_sec", min(4.0, max(2.5, 0.3 * duration)))))
    return dict(story=story, palette=palette, gis_dir=gis_dir, base=base, beat_cur=beat_cur, beat_prev=beat_prev,
                duration=duration, move_dur=move_dur, render_fps=render_fps, n_move=int(round(move_dur * render_fps)),
                draw_dur=draw_dur, n_draw=int(round(draw_dur * render_fps)),
                frames_dir=os.path.join(proj_dir, "temp_frames", f"beat_{beat_idx:03d}"))


def render_frames_chunk(args_tuple):
    """Worker: draws move frames [i0, i1) of one beat as PNGs, or (i0 == -1) the beat's hold map and HUD layers."""
    project_slug, beat_idx, fps, i0, i1 = args_tuple
    p = beat_plan(project_slug, beat_idx, fps, with_base=True)
    os.makedirs(p["frames_dir"], exist_ok=True)
    story = p["story"]
    smooth = lambda x: x * x * (3.0 - 2.0 * x)   # smoothstep: starts and stops gently

    def state(i):
        t = min(1.0, i / float(max(1, p["n_move"])))
        since = i / float(p["render_fps"])
        clock = smooth(min(1.0, since / LEAD_IN)) if story.get("_timeline") else t
        st = state_at(story, beat_idx, p["beat_prev"], smooth(t), clock, since=since)
        if p["n_draw"] > p["n_move"] and i > p["n_move"]:
            # a beat drawn on every frame keeps pushing in slowly after the camera has arrived (the picture is never
            # still), ending exactly where the next beat's move starts from (previous_state, HOLD_DRIFT)
            u = (i - p["n_move"]) / float(max(1, p["n_draw"] - p["n_move"]))
            st["camera_bbox"] = scale_bbox(st["camera_bbox"], 1.0 / (1.0 + (HOLD_DRIFT - 1.0) * smooth(u)))
        return st, t

    if i0 < 0:
        if os.environ.get("ERA_RESUME") == "1" and all(
                os.path.exists(os.path.join(p["frames_dir"], n)) for n in ("hold_map.png", "hold_hud.png")):
            return
        render_beat_frame(story, state_at(story, beat_idx, p["beat_prev"], 1.0, 1.0), p["palette"],
                          os.path.join(p["frames_dir"], "hold_map.png"), progress=1.0, gis_dir=p["gis_dir"],
                          hud_png=os.path.join(p["frames_dir"], "hold_hud.png"), base=p["base"])
        return
    if os.environ.get("ERA_RESUME") == "1":
        # --resume: keep frames a stopped build already finished; restart at the first missing one
        from PIL import Image
        def ok(i):
            f = os.path.join(p["frames_dir"], f"f_{i:04d}.png")
            try:
                with Image.open(f) as im:
                    im.verify()
                return True
            except Exception:
                return False
        while i0 < i1 and ok(i0):
            i0 += 1
        if i0 >= i1:
            return
    if i0 > 0:
        # Warm-up on the previous frame so label positions continue exactly where the last chunk left them
        st, t = state(i0 - 1)
        render_beat_frame(story, st, p["palette"], os.path.join(p["frames_dir"], f"warm_{i0:04d}.png"),
                          progress=t, gis_dir=p["gis_dir"], base=p["base"])
    for i in range(i0, i1):
        st, t = state(i)
        render_beat_frame(story, st, p["palette"], os.path.join(p["frames_dir"], f"f_{i:04d}.png"),
                          progress=t, gis_dir=p["gis_dir"], base=p["base"])


def encode_beat_clip(args_tuple):
    """Worker: streams one beat's frames into a silent MP4 clip: the move frames, then the hold, where the map
    drifts slowly inward while the HUD cards stay perfectly still. The soundtrack is mixed once for the film."""
    project_slug, beat_idx, fps = args_tuple
    p = beat_plan(project_slug, beat_idx, fps)
    frames_dir, duration, move_dur, render_fps = p["frames_dir"], p["duration"], p["move_dur"], p["render_fps"]
    move_pngs = [os.path.join(frames_dir, f"f_{i:04d}.png") for i in range(p["n_draw"])]
    map_png = os.path.join(frames_dir, "hold_map.png")
    hud_png = os.path.join(frames_dir, "hold_hud.png")
    b_id = p["beat_cur"]["beat_id"]
    clips_dir = os.path.join("projects", project_slug, "clips")
    os.makedirs(clips_dir, exist_ok=True)
    final_clip = os.path.join(clips_dir, f"clip_{b_id:03d}.mp4")
    enc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-an",
        final_clip
    ], stdin=subprocess.PIPE)

    total_frames = int(round(duration * fps))
    move_frames = int(round(p["draw_dur"] * fps))
    for k in range(move_frames):
        src = move_pngs[min(len(move_pngs) - 1, int(k * render_fps / fps))]
        enc.stdin.write(Image.open(src).convert("RGB").tobytes())

    base = Image.open(map_png).convert("RGB")
    hud = Image.open(hud_png).convert("RGBA")
    hold_frames = max(0 if p["draw_dur"] >= duration else 1, total_frames - move_frames)
    cx, cy = 960.0, 540.0
    for k in range(hold_frames):
        t = k / float(max(1, hold_frames - 1))
        z = 1.0 + (HOLD_DRIFT - 1.0) * t * t * (3.0 - 2.0 * t)
        frame = base.transform((1920, 1080), Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)),
                               resample=Image.BICUBIC).convert("RGBA")
        frame.alpha_composite(hud)
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError(f"FFmpeg failed while encoding beat {b_id}")

    shutil.rmtree(frames_dir, ignore_errors=True)
    print(f"[Render Worker] Completed Beat {b_id:03d} ({duration:.1f}s)")
    return final_clip


def _fmt_time(sec):
    sec = int(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"


def up_next_side(story, proj_dir):
    """Which side of the end card holds the framed UP NEXT panel (YouTube's end-screen video goes over it)."""
    if story["meta"].get("title_style", "signature") == "classic":
        return "right"
    try:
        cta = sig.closing_side(story, os.path.join(proj_dir, "gis"), story["beats"][-1]["camera_bbox"], HOLD_DRIFT)
    except Exception:
        return "right"
    return "right" if cta == "left" else "left"


def _write_curated_upload_package(proj_dir, story):
    """Upload kit from hand-written metadata in story meta "youtube": titles, description, chapters
    ([beat index, label] pairs, timed from the locked beat durations), tags, hashtags and pinned comment."""
    meta, yt = story["meta"], story["meta"]["youtube"]
    intro = (titles.INTRO_SEC if meta.get("opening") else 0.0) + (float(meta.get("hook_sec", 0)) if meta.get("hook") else 0.0)
    starts, t = [], intro
    for b in story["beats"]:
        starts.append(t)
        t += float(b.get("duration_sec", 5.0))
    lines = [f"0:00 {yt.get('chapter_intro', 'Intro')}"]
    for idx, label in yt.get("chapters", []):
        lines.append(f"{_fmt_time(starts[idx])} {label}")
    if meta.get("closing") and yt.get("chapter_outro"):
        lines.append(f"{_fmt_time(t)} {yt['chapter_outro']}")
    tags = yt.get("tags", [])
    tag_text = ", ".join(tags)
    es = t + titles.END_SCREEN_FROM
    hashtags = " ".join(yt.get("hashtags", []))
    thumbs = [f"thumb_{c}.png" for c in "ABC" if os.path.exists(os.path.join(proj_dir, f"thumb_{c}.png"))]
    thumb_test = yt.get("test") == "thumbnails"          # one title, three thumbnails (youtube.json "test")
    thumb_line = (f"upload {thumbs[0]}, then add " + " and ".join(thumbs[1:]) + ' under "Test & Compare"'
                  + ((" as a THUMBNAIL test, all under title A" if thumb_test else
                      " (title A goes with thumb_A, B with thumb_B, C with thumb_C)") if len(thumbs) > 2 else ""))
    title_head = ("1. TITLE (use A only; this upload tests the three thumbnails. B and C are kept for a later title test)"
                  if thumb_test else '1. TITLE (A is the main title; test all of them together in YouTube "Test & Compare")')
    desc = "\n".join([yt["description_top"], "", "CHAPTERS", *lines, "", yt.get("description_body", ""), "",
                      "HOW THIS FILM IS MADE / NOTES", meta.get("loss_note", ""), "", "SOURCES", *yt.get("sources", []),
                      "", hashtags]).strip()
    txt = f"""====================================================================
ERA OVERLAY (@EraOverlay) — YOUTUBE UPLOAD PACKAGE
====================================================================

{title_head}
""" + "\n".join(f"   {chr(65 + i)}. {ttl}   ({len(ttl)} characters)" for i, ttl in enumerate(yt["titles"])) + f"""

2. DESCRIPTION (copy everything between the lines)
--------------------------------------------------------------------
{desc}
--------------------------------------------------------------------

3. TAGS (paste into the Tags box; {len(tag_text)} of 500 characters)
{tag_text}

4. PINNED COMMENT (post and pin right after publishing)
{yt.get("pinned_comment", "")}

5. YOUTUBE STUDIO SETTINGS
   - Thumbnails: {thumb_line}.
   - Category: {yt.get("category", "Education")}.  Language: English.  Audience: not made for kids.
   - "AI use": answer each of YouTube's four cases: a real person shown or voiced, footage of a real event or
     place altered by AI, a realistic-looking scene generated, AI music as the main focus. For a code-drawn map
     film with the channel's synthetic narrator and a background score, none applies: No. Say Yes if a case
     applies (for example a cloned real voice or AI-generated realistic footage); the description always says
     the narration is a synthetic voice.
   - Video chapters: on (automatic from the timestamps in the description).
   - End screen: start it at {_fmt_time(es)}. Drag the video element (best for viewer) exactly over the framed
     UP NEXT panel on the {up_next_side(story, proj_dir)}, and the Subscribe element just right of the red SUBSCRIBE button.
   - Playlist: {yt.get("playlist", "Battles hour by hour")}.
"""
    out_txt = os.path.join(proj_dir, "youtube_upload.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"[Upload Kit] Wrote {out_txt}")


def write_youtube_upload_package(project_slug):
    proj_dir = os.path.join("projects", project_slug)
    story_path = os.path.join(proj_dir, "story.json")
    with open(story_path, "r", encoding="utf-8") as f:
        story = json.load(f)

    title_main = story["meta"].get("title", "Historical Campaign, Day by Day")
    unit_scale = story["meta"].get("unit_scale", 2000)
    if story["meta"].get("youtube"):
        return _write_curated_upload_package(proj_dir, story)

    # Calculate chapter timestamps automatically from beat durations
    chapters = []
    intro = (titles.INTRO_SEC if story["meta"].get("opening") else 0.0) + \
        (float(story["meta"].get("hook_sec", 0)) if story["meta"].get("hook") else 0.0)
    t_accum = intro
    for idx, b in enumerate(story["beats"]):
        if idx == 0 or idx % max(1, len(story["beats"]) // 8) == 0:
            tc = 0.0 if idx == 0 else t_accum
            mins = int(tc // 60)
            secs = int(tc % 60)
            header = b.get("bottom_card", {}).get("header", b["clock_main_label"])
            chapters.append(f"{mins}:{secs:02d} {b['clock_sub_label']} — {header}")
        t_accum += float(b.get("duration_sec", 5.0))
    end_note = ""
    if story["meta"].get("closing"):
        es = t_accum + titles.END_SCREEN_FROM
        end_note = (f"   - End screen: start it at {int(es // 60)}:{int(es % 60):02d}. Drag the video element (best for viewer) "
                    f"exactly over the framed UP NEXT panel on the {up_next_side(story, proj_dir)}, and the Subscribe element just right of the red SUBSCRIBE button.\n")

    upload_txt = f"""====================================================================
ERA OVERLAY (@EraOverlay) — YOUTUBE UPLOAD PACKAGE
====================================================================

1. THREE HIGH-CTR TITLE OPTIONS (Pick 1 or Test):
   Option A: {title_main}
   Option B: Where History Turned: {title_main}, With Real Sources
   Option C: Every Figure = {unit_scale:,} Men: {title_main}

2. DESCRIPTION (Copy & Paste):
{title_main}, mapped on its real clock at a fixed scale of 1 figure = {unit_scale:,} men.

Every soldier figure, movement arrow, and casualty counter comes from the historical record, at one fixed scale for the entire film.

CHAPTERS:
{chr(10).join(chapters)}

METHODOLOGY & SOURCES:
See research/FACTS.md for the full chronological bibliography, unit range estimates, and primary-source page citations. Corrections with an academic or primary source are welcome in the comments; verified fixes are logged below.
{story["meta"].get("loss_note", "")}

3. PINNED COMMENT (Copy, Paste & Pin Immediately After Upload):
Watch the attrition bars in the bottom-right corner closely: notice how the decisive losses mount BEFORE the final collapse even begins. Which turning point on the clock surprised you the most? If you spot a unit or timestamp that should be refined, reply with a source!

4. YOUTUBE STUDIO CHECKLIST:
   - Upload `thumb_A.png` and `thumb_B.png` into YouTube "Test & Compare".
   - "AI use": Yes only if one of YouTube's four cases applies (a real person shown or voiced, real footage altered
     by AI, a realistic scene generated, AI music as the main focus); the channel's synthetic narrator alone is No.
{end_note}"""
    out_txt = os.path.join(proj_dir, "youtube_upload.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(upload_txt)
    print(f"[Upload Kit] Wrote {out_txt}")


def remix_sound_only(args, story, proj_dir):
    """--sound-only: mixes the soundtrack again and re-muxes the finished picture (no frames are redrawn,
    thumbnails and upload kit are left as they are). For a changed sound design or narration timing."""
    silent_mp4 = os.path.join(proj_dir, "clips", "picture_only.mp4")
    if not os.path.exists(silent_mp4):
        sys.exit("[Sound only] No finished picture (clips/picture_only.mp4): run a full build first")
    meta = story["meta"]
    intro_sec = titles.INTRO_SEC if meta.get("opening") else 0.0
    outro_sec = titles.OUTRO_SEC if meta.get("closing") else 0.0
    hook_info = None
    if meta.get("hook") and meta.get("hook_sec"):
        hook_sec = float(meta["hook_sec"])
        intro_sec += hook_sec
        hook_info = {"vo": meta.get("hook_vo"), "start": 0.6, "sec": hook_sec,
                     "count_from": titles.HOOK_COUNT_FROM, "count_to": hook_sec - titles.HOOK_TAIL}
    prepare_story(story)
    beats = story["beats"]
    def camera_travels(a, b):
        wa, wb = a[2] - a[0], b[2] - b[0]
        shift = max(abs(a[0] - b[0]), abs(a[2] - b[2])) / max(wa, wb)
        return abs(wa - wb) / max(wa, wb) > 0.10 or shift > 0.10
    moving = {i for i in range(len(beats)) if camera_travels(previous_state(story, i)["camera_bbox"], beats[i]["camera_bbox"])}
    soundtrack = os.path.join(proj_dir, "audio", "soundtrack.wav")
    build_soundtrack(args.project, story, soundtrack, moving_beats=moving,
                     vo_offset=LEAD_IN if story.get("_timeline") else 0.0, intro_sec=intro_sec, outro_sec=outro_sec,
                     hook=hook_info)
    output_mp4 = os.path.join(proj_dir, "output_master.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent_mp4, "-i", soundtrack, "-map", "0:v", "-map", "1:a",
                    "-af", master_loudness(soundtrack), "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", output_mp4], check=True)
    print(f"[SUCCESS] New soundtrack muxed: {output_mp4}")


def main():
    parser = argparse.ArgumentParser(description="Era Overlay One-Click Local PC Video Builder")
    parser.add_argument("--project", required=True, help="Project folder name inside projects/")
    parser.add_argument("--voice", choices=["edge", "elevenlabs", "none", "import"], default="import",
                        help="Voiceover: 'import' (the owner's own recordings, the default), 'none' (no narrator); "
                             "'edge' or 'elevenlabs' only with the owner's approval in research/voice_approval.json")
    parser.add_argument("--workers", type=int, default=0, help="Parallel rendering workers (default: CPU cores minus 2)")
    parser.add_argument("--fps", type=int, default=60, help="Output video frame rate")
    parser.add_argument("--beats", default="",
                        help="Redraw only these beats (comma-separated beat indices, 0-based, or 'hops' for every long "
                             "camera jump); the other beats reuse their finished clips from the last build")
    parser.add_argument("--resume", action="store_true",
                        help="Keep frames a stopped build already drew and draw only the missing ones")
    parser.add_argument("--sound-only", action="store_true",
                        help="Mix the soundtrack again onto the finished picture; no frames are redrawn")
    args = parser.parse_args()
    if args.resume:
        os.environ["ERA_RESUME"] = "1"

    print(f"=== ERA OVERLAY STUDIO: Building '{args.project}' ===")
    fetch_gis_for_project(args.project)
    _story_meta = json.load(open(os.path.join("projects", args.project, "story.json"), encoding="utf-8"))["meta"]
    if _story_meta.get("sightlines"):
        from engine.terrain_sight import compute_dead_ground
        compute_dead_ground(os.path.join("projects", args.project, "gis"), _story_meta["sightlines"])
        print("[GIS] Dead ground computed from the elevation data")
    generate_all_sfx(args.project)
    # story meta "voice": "import" makes the owner's own recordings the default for this film
    if _story_meta.get("voice") in ("edge", "elevenlabs", "none") and args.voice == "import":
        args.voice = _story_meta["voice"]      # a generated voice still needs the owner's approval (voice lock)
    synthesize_voiceovers(args.project, voice_mode=args.voice)

    proj_dir = os.path.join("projects", args.project)
    with open(os.path.join(proj_dir, "story.json"), "r", encoding="utf-8") as f:
        story = json.load(f)
    if args.sound_only:
        remix_sound_only(args, story, proj_dir)
        return

    # Draw the film's unchanging map layers once, covering every camera view (including the drift and opening shot)
    prepare_story(story)
    beats = story["beats"]
    views = []
    for i, b in enumerate(beats):
        views += [fit_aspect(b["camera_bbox"]), fit_aspect(scale_bbox(b["camera_bbox"], 1.0 / HOLD_DRIFT)),
                  fit_aspect(previous_state(story, i)["camera_bbox"])]
    if story["meta"].get("base_mosaic", True):
        build_base_mosaic(story, load_palette(), os.path.join(proj_dir, "gis"),
                          os.path.join(proj_dir, "gis", "base_mosaic.png"), views)
    else:
        # films spanning very different scales (a whole subcontinent and a single town) draw the map per frame
        for f in ("base_mosaic.png", "base_mosaic.png.json"):
            if os.path.exists(os.path.join(proj_dir, "gis", f)):
                os.remove(os.path.join(proj_dir, "gis", f))
        print("[Base map] Drawn per frame (meta base_mosaic: false)")

    if story["meta"].get("map_style") == "satellite":
        from engine.basemap import prepare_satellite_tiles
        prepare_satellite_tiles(os.path.join(proj_dir, "gis"), story["meta"].get("satellite_grade", "dark"))

    # Frames are drawn in small chunks across all workers, then each beat is encoded
    total_beats = len(beats)
    workers = args.workers or default_workers()
    plans = [beat_plan(args.project, i, args.fps) for i in range(total_beats)]
    clips_dir = os.path.join(proj_dir, "clips")
    all_clips = [os.path.join(clips_dir, f"clip_{b['beat_id']:03d}.mp4") for b in beats]
    if args.beats == "hops":
        from engine.timeline import is_long_hop
        todo = [i for i in range(total_beats) if is_long_hop(previous_state(story, i)["camera_bbox"], beats[i]["camera_bbox"])]
    elif args.beats:
        todo = sorted({int(x) for x in args.beats.split(",") if x.strip()})
    else:
        todo = list(range(total_beats))
    todo = sorted(set(todo) | {i for i in range(total_beats) if not os.path.exists(all_clips[i])})
    if len(todo) < total_beats:
        print(f"[Render] Redrawing beats {todo}; the others reuse their clips from the last build")
    tasks = [(args.project, i, args.fps, -1, 0) for i in todo]
    for i in todo:
        p = plans[i]
        tasks += [(args.project, i, args.fps, a, min(a + CHUNK_FRAMES, p["n_draw"])) for a in range(0, p["n_draw"], CHUNK_FRAMES)]
    n_frames = sum(plans[i]["n_draw"] + 1 for i in todo)
    print(f"[Render] {workers} parallel workers drawing {n_frames} frames for {len(todo)} beats at {args.fps}fps...")
    t_start = time.time()
    # Each beat is encoded as soon as all its frames are drawn (one encoder thread in this process), and its
    # temporary frames are deleted, so a long film never needs disk space for all of its frames at once
    # (a 10-minute film is about 15,000 PNG frames, some 70 GB).
    from concurrent.futures import ThreadPoolExecutor, as_completed
    left = {i: 0 for i in todo}
    for t in tasks:
        left[t[1]] += 1
    with ProcessPoolExecutor(max_workers=workers) as pool, ThreadPoolExecutor(max_workers=1) as enc:
        futs = {pool.submit(render_frames_chunk, t): t[1] for t in tasks}
        encs = {}
        for f in as_completed(futs):
            f.result()
            i = futs[f]
            left[i] -= 1
            if left[i] == 0:
                encs[i] = enc.submit(encode_beat_clip, (args.project, i, args.fps))
        done = {i: e.result() for i, e in encs.items()}
    print(f"[Render] Frames drawn and beats encoded in {time.time() - t_start:.0f} s")
    clip_paths = [done.get(i, all_clips[i]) for i in range(total_beats)]

    # Title opening (ends exactly on the film's first frame) and closing with the call to action.
    # Default: signature titles drawn from this film's own story (engine/signature.py; owner rule, 7 Dec 2026:
    # "the intro and outro look like a template"); meta.title_style "classic" keeps the older fixed layout.
    intro_sec = outro_sec = 0.0
    meta = story["meta"]
    signature = meta.get("title_style", "signature") != "classic"
    film_first = titles.grab_frame(clip_paths[0])
    hook_bg = film_first
    if signature and (meta.get("opening") or meta.get("closing")):
        frames = signature_title_frames(args.project, args.fps, proj_dir)
    if meta.get("opening"):
        intro_clip = os.path.join(proj_dir, "clips", "clip_000_opening.mp4")
        if signature:
            f = frames
            spot = sig.render_opening(f["story"], film_first, f["first_map"], meta["opening"], intro_clip, fps=args.fps,
                                      gis_dir=f["gis_dir"], first_camera=f["first_camera"],
                                      wide_map=f["wide_map"], wide_camera=f["wide_camera"])
            print(f"[Titles] Signature opening: title block {spot}, "
                  f"{'wide story view' if f['wide_camera'] else 'first view'}")
            if f["wide_map"] is not None:
                hook_bg = f["wide_map"]
        else:
            titles.render_opening(film_first, meta["opening"], intro_clip, fps=args.fps)
            hook_bg = titles.grab_frame(intro_clip)
        clip_paths.insert(0, intro_clip)
        intro_sec = titles.INTRO_SEC
    if meta.get("closing"):
        outro_clip = os.path.join(proj_dir, "clips", "clip_999_closing.mp4")
        film_last = titles.grab_frame(clip_paths[-1], last=True)
        if signature:
            f = frames
            side = sig.render_closing(f["story"], film_last, f["last_map"], meta["closing"], outro_clip, fps=args.fps,
                                      gis_dir=f["gis_dir"], last_camera=f["last_camera"], hold=HOLD_DRIFT)
            print(f"[Titles] Signature closing: call to action on the {side}")
        else:
            titles.render_closing(film_last, meta["closing"], outro_clip, fps=args.fps)
        clip_paths.append(outro_clip)
        outro_sec = titles.OUTRO_SEC
    hook_info = None
    if meta.get("hook") and meta.get("hook_sec"):
        hook_sec = float(meta["hook_sec"])
        hook_clip = os.path.join(proj_dir, "clips", "clip_000_hook.mp4")
        titles.render_hook(hook_bg, meta["hook"], hook_clip, fps=args.fps, dur=hook_sec)
        clip_paths.insert(0, hook_clip)
        intro_sec += hook_sec
        hook_info = {"vo": meta.get("hook_vo"), "start": 0.6, "sec": hook_sec,
                     "count_from": titles.HOOK_COUNT_FROM, "count_to": hook_sec - titles.HOOK_TAIL}
    print(f"[Titles] Cold open {hook_info['sec'] if hook_info else 0:.1f} s, opening {titles.INTRO_SEC if meta.get('opening') else 0:.0f} s, closing {outro_sec:.0f} s")

    # Concatenate all clips into output_master.mp4
    concat_list = os.path.join(proj_dir, "clips", "concat.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for cp in clip_paths:
            f.write(f"file '{os.path.abspath(cp)}'\n")

    silent_mp4 = os.path.join(proj_dir, "clips", "picture_only.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0",
        "-i", concat_list,
        "-c", "copy",
        silent_mp4
    ], check=True)

    # One soundtrack for the whole film, then loudness-normalised to YouTube's -14 LUFS target
    prepare_story(story)
    beats = story["beats"]
    # Whoosh only where the camera really travels (more than 10% pan or zoom), not on every beat
    def camera_travels(a, b):
        wa, wb = a[2] - a[0], b[2] - b[0]
        shift = max(abs(a[0] - b[0]), abs(a[2] - b[2])) / max(wa, wb)
        return abs(wa - wb) / max(wa, wb) > 0.10 or shift > 0.10
    moving = {i for i in range(len(beats)) if camera_travels(previous_state(story, i)["camera_bbox"], beats[i]["camera_bbox"])}
    soundtrack = os.path.join(proj_dir, "audio", "soundtrack.wav")
    build_soundtrack(args.project, story, soundtrack, moving_beats=moving,
                     vo_offset=LEAD_IN if story.get("_timeline") else 0.0, intro_sec=intro_sec, outro_sec=outro_sec,
                     hook=hook_info)

    output_mp4 = os.path.join(proj_dir, "output_master.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", silent_mp4, "-i", soundtrack,
        "-map", "0:v", "-map", "1:a",
        "-af", master_loudness(soundtrack), "-ar", "48000",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
        output_mp4
    ], check=True)

    build_thumbnails(args.project)
    write_youtube_upload_package(args.project)
    print(f"\n[SUCCESS] Master video ready: {output_mp4}")


if __name__ == "__main__":
    main()
