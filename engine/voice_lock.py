"""Voice lock (owner rule, 11 Dec 2026: "you changed the voiceover").

The owner's narration is never changed or replaced, and no narration is generated in any voice unless the owner
asked for it. Every path that can produce narration goes through this module:

  - build_full_video.synthesize_voiceovers (edge-tts, ElevenLabs, or the owner's import)
  - each film's research/gemini_tts.py (Google Gemini TTS)
  - engine/shorts.loop_mix (the Shorts loop lines)

Owner approval lives in projects/<slug>/research/voice_approval.json. Claude writes that file only when the owner
has asked, in their own words, for generated narration (which engine, which voice, which lines), and records those
words in it:

  {"owner_words": "...", "date": "2026-12-11", "engine": "elevenlabs", "voice": "...",
   "lines": ["loop_01", "loop_02"] or "all",
   "trims": ["07.wav"]}          # owner-approved trims of their own take (files allowed to differ from the original)

The owner's take is snapshotted into audio/import_orig/ the first time the build sees it; afterwards every file in
audio/import/ must be byte-identical to its snapshot unless the owner approved a trim.
"""
import hashlib
import json
import os
import shutil

AUDIO_EXT = (".wav", ".mp3", ".m4a", ".flac", ".ogg")


def _approval(proj_dir):
    path = os.path.join(proj_dir, "research", "voice_approval.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def snapshot_owner_take(proj_dir):
    """Copies every owner recording in audio/import/ into audio/import_orig/ the first time it is seen."""
    src = os.path.join(proj_dir, "audio", "import")
    dst = os.path.join(proj_dir, "audio", "import_orig")
    if not os.path.isdir(src):
        return
    os.makedirs(dst, exist_ok=True)
    for name in sorted(os.listdir(src)):
        if name.lower().endswith(AUDIO_EXT) and not os.path.exists(os.path.join(dst, name)):
            shutil.copy2(os.path.join(src, name), os.path.join(dst, name))


def check_owner_take(proj_dir):
    """Stops the build when any owner recording differs from its original without the owner's approval."""
    src = os.path.join(proj_dir, "audio", "import")
    orig = os.path.join(proj_dir, "audio", "import_orig")
    if not (os.path.isdir(src) and os.path.isdir(orig)):
        return
    trims = set(_approval(proj_dir).get("trims") or [])
    changed = [name for name in sorted(os.listdir(orig))
               if name.lower().endswith(AUDIO_EXT) and name not in trims
               and os.path.exists(os.path.join(src, name))
               and _sha(os.path.join(src, name)) != _sha(os.path.join(orig, name))]
    missing = [name for name in sorted(os.listdir(orig))
               if name.lower().endswith(AUDIO_EXT) and not os.path.exists(os.path.join(src, name))]
    if changed or missing:
        raise SystemExit(
            "[Voice lock] The owner's recordings were changed: "
            + (f"different from the original: {changed}. " if changed else "")
            + (f"missing: {missing}. " if missing else "")
            + f"Restore them from {orig}, or ask the owner; a trim the owner approves goes in "
            "research/voice_approval.json under \"trims\".")


def require_generation(proj_dir, engine, items):
    """Stops unless the owner approved generating these narration items with this engine."""
    items = [i for i in items if i]
    if not items:
        return
    ok = _approval(proj_dir)
    lines = ok.get("lines")
    if ok.get("engine") == engine and ok.get("owner_words") and (
            lines == "all" or (isinstance(lines, list) and all(i in lines for i in items))):
        return
    raise SystemExit(
        f"[Voice lock] Generating narration with {engine} for {items[:6]}{' ...' if len(items) > 6 else ''} "
        "is not approved by the owner. The owner records the narration (audio/import/). Generated narration is "
        "allowed only when the owner asks for it; it is then recorded in research/voice_approval.json "
        "(owner_words, engine, voice, lines).")


def check_loop_lines(proj_dir, paths):
    """Shorts loop lines must be the owner's recordings (audio/import/) or generated lines the owner approved."""
    own = os.path.abspath(os.path.join(proj_dir, "audio", "import"))
    ok = _approval(proj_dir)
    lines = ok.get("lines")
    bad = []
    for p in paths:
        stem = os.path.splitext(os.path.basename(p))[0]
        if os.path.abspath(p).startswith(own + os.sep):
            continue
        if ok.get("owner_words") and (lines == "all" or (isinstance(lines, list) and stem in lines)):
            continue
        bad.append(stem)
    if bad:
        raise SystemExit(
            f"[Voice lock] Shorts loop lines {bad} are not the owner's recordings. Put the owner's takes in "
            "audio/import/ (loop_01.wav, ...), or ask the owner before using generated lines.")
