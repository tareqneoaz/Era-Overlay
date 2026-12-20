"""Explainer layer: the clean, word-cued look of the best map-explainer Shorts (owner direction, 11 Dec 2026:
"use best practice from this", with two reference Shorts: "Why Is Germany's Capital Almost in Poland?" and
"Only 5 Countries Are Still Communist"; study in brand/STYLE_REFERENCE.md, "Clean explainer Shorts").

What the references do that our dashboard frames did not:
  * nothing on screen that the narrator is not talking about: no permanent clock card, minimap, loss box or
    bottom card; each element arrives ON THE WORD that names it and leaves when the sentence moves on;
  * one hero piece of type at a time: a big serif date/time that rolls to the new moment, then steps aside;
  * bold, flat, meaningful fills (one colour per side), areas that morph between dates, a focus area with the
    rest of the map dimmed;
  * red name tags with a gold ring that pop in, a measured distance, handwritten-style notes with an arrow,
    a big number that lands, a 1-in-3 pictogram, a dark beat on a question and a flash on its answer;
  * the picture is never still (a slow push-in through every beat) and captions light the current word.

Story format
  meta.hud: "clean"            the clean look for the whole film (no clock card, minimap, loss box, bottom card,
                               portrait card on the left, town names; corps names only when a cue names them)
  meta.captions: true          burned-in captions with the current word lit (landscape films; Shorts have their own)
  beat.cues: [ {type, at, ...} ]  each element appears on a spoken word:
      at      a word or phrase of the beat's narration ("Rafah", "Um Katef", "airfields#2" = its second time),
              or seconds into the narration (number); until: the same, for when it leaves (default: beat end)
      keep    true: stays through the next beat (fades with that beat's end instead)
    types:
      tag       {name, coordinates, color: red|blue|gold, side: "up"|"down"|"left"|"right"}  pin ring + name tag
      ring      {coordinates, r (px), color}                    a ring that draws itself round a place
      measure   {from, to, label}                               a distance line that draws on, label at its middle
      note      {text, coordinates, offset: [dx, dy] px, arrow: true}   italic serif note, arrow to the place
      number    {text | count_to, fmt, sub, pos: [fx, fy]}      a big number lands (counts up with count_to)
      ratio     {n, of, label, pos: [fx, fy], color}            n of `of` people figures in colour (1 in 3)
      fill      {country | area, color, alpha, focus, label, label_at}   bold flat fill; focus dims the rest
      morph     {from, to (country name or area), dur, color, alpha}      a shape grows/shrinks into another
      label     {corps: id}                                     that formation's name appears now
      dim       {level, hold_in}                                the map darkens for a question (hold_in: already
                                                                dark when the beat starts, e.g. at: -1.6)
      flash     {}                                              a white flash on the answer
      title     {text, sub, pos: [fx, fy], size (px), words: [{text, at}]}   big serif type that rises (a film's
                                                                title over the map, a question word); the words
                                                                pin under it one by one on their own spoken words
      fade_up   {sec}                                           the film's first picture fades up from black
      gauge     {coordinates | pos, label, level: [from, to], dur, color}   a tank gauge that drains (oil reserves)
      window    {from: bbox, to: bbox, dur, color}              two brackets close in round an area (a narrowing window)
      planes    {n, per, color, pos: [fx, fy], cols, label}     aircraft pictograms in a grid (1 symbol = `per`)
      ledger    {names: [...], fates: [{at, ships: [i..], fate: sink|beach|damaged|
                restore|grey|appear}], y, width, hidden: [i..], scales: [..]}
                                                                battleships in profile in a row along the bottom; on
                                                                each fate's word they go under, beach or turn amber
      hull      {pos, length (px), n, order, each (s), from_label, to_label}   a hull cut into compartments that
                                                                turn from flooded to sealed one by one
      compare   {heads: [{text, color}, {text, color}], rows: [[label, a, b], ...], pos: [fx, fy]}
                                                                two ledgers side by side in a dark panel
      radar     {coordinates, reach: [lon, lat], sweep_sec, color}   a radar scope: range rings and a turning sweep
                                                                with a fading trail, reaching just past `reach`
      blip      {coordinates, n, spread (px), grey: word}       a cluster of radar returns that pulse; on `grey`
                                                                they turn grey (a warning set aside)
    any cue: sfx (a library effect id in place of its default sound), sfx_gain
    measure options: label (optional), color, style: "morse" (a dot-dash signal line), cut: true (a red X at the
    far end: the line stops short), instant cues: give a negative `at` (seconds) to show a cue already drawn
  beat.camera_cues: [{at, bbox, sec}]  the camera eases to a new view on a spoken word, within the beat
  beat.hero_until: word        the big date steps aside on this word (default: the first element's word)
  vector.cue: word or seconds -> the arrow grows from that word over `grow` seconds (default 1.6)
  Hybrid (with engine/motion_fx.py): flights/flak/guns/fires `cue` start on a word; flights `hit_cue` put the
  first bomb or torpedo on a word; icons `fate_cue` start a ship's fate on a word. Rules in
  brand/ANIMATION_STYLE.md section 6 ("Hybrid look").

Word timings come from the owner's own recording, never from generated speech: `python engine/explainer.py words
<slug>` transcribes each beat's recorded file offline (faster-whisper) and aligns it to the script, so the words on
screen are the script's spelling, at the owner's timing (audio/words/beat_XXX.json). The recording is only read.
"""
import difflib
import json
import math
import os
import re
import sys

import numpy as np
import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch
from matplotlib.path import Path

COLORS = {"red": "#D9433E", "blue": "#2F6BE0", "gold": "#E8B94A", "navy": "#2F437E", "slate": "#5E6874",
          "green": "#4FAF6A", "white": "#F5F3EE", "radar": "#62E08C"}
RING = "#F2C14E"
INK = "#F5F3EE"
SHADOW = [pe.withSimplePatchShadow(offset=(2, -2), shadow_rgbFace="#000000", alpha=0.55),
          pe.withStroke(linewidth=4, foreground="#06090C", alpha=0.55)]
HERO_HOLD = 2.6          # seconds the big date holds after the clock has arrived, before it steps aside
CUE_KEYS = ("cues",)


def clean(story):
    return story["meta"].get("hud") == "clean"


def _c(name, default="red"):
    return COLORS.get(name or default, name or COLORS[default])


def _ramp(x, a, b):
    return 0.0 if x <= a else 1.0 if x >= b else (x - a) / (b - a)


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3.0 - 2.0 * x)


def _back(x, s=1.9):
    x = min(1.0, max(0.0, x))
    return 1.0 + (s + 1.0) * (x - 1.0) ** 3 + s * (x - 1.0) ** 2


def _pt(px):
    return px / 1.39               # matplotlib points from pixels at 1080p (CLAUDE.md type scale)


# ------------------------------------------------------------------ words: the owner's own timing, script spelling
def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def transcribe(audio_path):
    """[(start, end, word)] heard in a recording (offline, faster-whisper base.en). The file is only read."""
    import subprocess
    import wave
    from faster_whisper import WhisperModel
    tmp = audio_path + ".16k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio_path, "-ac", "1", "-ar", "16000", tmp], check=True)
    with wave.open(tmp) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
    os.remove(tmp)
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(a, word_timestamps=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]


def align(script_text, heard):
    """The script's own words with the times they were heard at: matched words take their time, mis-heard names
    ("Rafa", "Yofi") take the time of what was heard in their place, the rest are spread between neighbours."""
    script = script_text.split()
    a, b = [_norm(w) for w in script], [_norm(w[2]) for w in heard]
    times = [None] * len(script)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (heard[j1 + k][0], heard[j1 + k][1])
        elif tag == "replace":
            s0, e0 = heard[j1][0], heard[j2 - 1][1]
            n = i2 - i1
            for k in range(n):
                times[i1 + k] = (s0 + (e0 - s0) * k / n, s0 + (e0 - s0) * (k + 1) / n)
    known = [k for k, t in enumerate(times) if t]
    for k in range(len(times)):
        if times[k] is None:
            lo = max([j for j in known if j < k], default=None)
            hi = min([j for j in known if j > k], default=None)
            t0 = times[lo][1] if lo is not None else (times[hi][0] if hi is not None else 0.0)
            t1 = times[hi][0] if hi is not None else t0 + 0.3
            span = (hi if hi is not None else k + 1) - (lo if lo is not None else k - 1) - 1
            pos = k - (lo if lo is not None else k - 1)
            s = t0 + (t1 - t0) * (pos - 1) / max(1, span)
            times[k] = (s, s + (t1 - t0) / max(1, span))
    return [(round(s, 3), round(e, 3), w) for (s, e), w in zip(times, script)]


def words_path(proj_dir, beat):
    return os.path.join(proj_dir, "audio", "words", f"beat_{int(beat.get('beat_id', 0)):03d}.json")


def make_words(project_slug, force=False):
    """Writes audio/words/beat_XXX.json for every beat with a recorded narration file."""
    proj = os.path.join("projects", project_slug)
    with open(os.path.join(proj, "story.json"), encoding="utf-8") as f:
        story = json.load(f)
    for b in story["beats"]:
        src = b.get("vo_file")
        out = words_path(proj, b)
        if not src or not os.path.exists(src) or (os.path.exists(out) and not force):
            continue
        heard = transcribe(src)
        words = align(b.get("narration_text", ""), heard)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"source": src, "script": b.get("narration_text", ""), "words": words,
                       "heard": [list(h) for h in heard]}, f, indent=1)
        print(f"[Words] beat {b.get('beat_id')}: {len(words)} words timed from {src}")


def _find(words, phrase):
    """Start time of `phrase` ("Um Katef", "airfields#2") in the beat's timed words, or None."""
    nth = 1
    if isinstance(phrase, str) and "#" in phrase:
        phrase, nth = phrase.rsplit("#", 1)
        nth = int(nth)
    toks = [_norm(t) for t in str(phrase).split() if _norm(t)]
    seen = 0
    for i in range(len(words) - len(toks) + 1):
        ok = all(_norm(words[i + k][2]) == t or (k == len(toks) - 1 and _norm(words[i + k][2]).startswith(t))
                 for k, t in enumerate(toks))
        if ok:
            seen += 1
            if seen == nth:
                return words[i][0]
    return None


def resolve(story, proj_dir):
    """Turns every cue's spoken word into seconds into its beat (`_at`, `_until`), once per run."""
    if story.get("_cues_resolved"):
        return
    story["_cues_resolved"] = True
    from engine.timeline import LEAD_IN
    for b in story["beats"]:
        words = []
        wp = words_path(proj_dir, b)
        if os.path.exists(wp):
            with open(wp, encoding="utf-8") as f:
                words = json.load(f)["words"]
        b["_words"] = words
        start = (LEAD_IN if "datetime" in b else 0.0) + float(b.get("tts_pause_before", 0.0))
        b["_narr_start"] = start

        def when(v, what):
            if v is None:
                return None
            if isinstance(v, (int, float)):
                return start + float(v)
            t = _find(words, v)
            if t is None:
                print(f"[Layout QA] Cue word {v!r} not found in beat {b.get('beat_id')} ({what}); shown at the start")
                return start
            return start + t
        for c in b.get("cues", []):
            c["_at"] = when(c.get("at", 0.0), c.get("type"))
            c["_until"] = when(c.get("until"), c.get("type"))
            for w in c.get("words", []):
                w["_at"] = when(w.get("at", 0.0), "title word")
            if c.get("grey") is not None:
                c["_grey"] = when(c["grey"], "grey")
            for f in c.get("fates", []):
                f["_at"] = when(f.get("at", 0.0), "ledger fate")
            if isinstance(c.get("steps"), dict):     # a diagram built part by part on its words (Tyre fire ship)
                c["_steps"] = {k: round(when(v, "diagram step") - c["_at"], 3) for k, v in c["steps"].items()}
            if c.get("type") == "fade_up":
                c["_at"] = 0.0                       # from the film's first frame, before the narration
        for v in b.get("vectors", []):
            if "cue" in v:
                v["_at"] = when(v["cue"], "arrow")
            if "until" in v:                         # the arrow fades out from this word (over 0.8 s)
                v["_until"] = when(v["until"], "arrow end")
        for cc in b.get("camera_cues", []):
            cc["_at"] = when(cc.get("at", 0.0), "camera")
        if "hero_until" in b:
            b["_hero_until"] = when(b["hero_until"], "hero date")
        for h in b.get("hero_steps", []):            # the big date changes within the scene (Tyre: TODAY / 332 BC)
            h["_at"] = when(h.get("at", 0.0), "hero step")
            h["_until"] = when(h.get("until"), "hero step end")
        _resolve_motion(b, when, LEAD_IN)


def _resolve_motion(b, when, lead):
    """Hybrid look: living-motion elements (engine/motion_fx.py) on the owner's spoken words.
    flights/flak/guns/fires `cue`: the element starts on the word; flights `hit_cue`: the first bomb or torpedo
    lands on the word; icons `fate_cue`: the ship's fate (explode, capsize, sink, list) begins on the word;
    icons `path_cue` / `path_end_cue`: a ship gets under way on one word and stops on another; icons `hit_cue`:
    a bomb flash on the ship; flights `track_icon`: the bombs fall where that moving ship is.
    They become the library's own `start` / `fate_at`, so the pictures and motion_fx.sound_events agree."""
    from engine.motion_fx import first_hit, path_pos
    t0 = lead - 0.4                                   # motion elements are timed from the clock's arrival
    for ic in b.get("icons", []):                     # ships first: bombers may aim at where a ship will be
        if "path_cue" in ic:
            ic["path_at"] = ic["_at"] = when(ic["path_cue"], "path")
            if "path_end_cue" in ic:
                ic["path_sec"] = max(1.0, when(ic["path_end_cue"], "path end") - ic["path_at"])
        if "hit_cue" in ic:
            ic["hit_at"] = when(ic["hit_cue"], "hit")
        if "appear_cue" in ic:                         # the symbol fades in on a word (e.g. once the camera is close)
            ic["appear_at"] = when(ic["appear_cue"], "appear")
        if "vanish_cue" in ic:                         # and fades out on another (Thermopylae, Dec 2026)
            ic["vanish_at"] = when(ic["vanish_cue"], "vanish")
        if "burning_cue" in ic:                        # the fire ship is set alight on a word (Tyre, Dec 2026)
            ic["burning_at"] = when(ic["burning_cue"], "burning")
    for sq in b.get("squads", []):                    # ancient formations (engine/squads.py) on their words
        if "appear_cue" in sq:
            sq["_appear"] = when(sq["appear_cue"], "squad appear")
        for key in ("moves", "fades", "waves", "falls", "drown"):
            for e in sq.get(key, []):
                e["_at"] = when(e.get("cue", 0.0), f"squad {key}")
                if "until" in e:
                    e["_until"] = when(e["until"], f"squad {key} end")
    named = {ic["name"]: ic for ic in b.get("icons", []) if ic.get("name")}
    for key in ("flights", "flak", "guns", "fires"):
        for el in b.get(key, []):
            if "hit_cue" in el and key == "flights":
                el["_at"] = when(el["hit_cue"], "hit")
                el["start"] = round(el["_at"] - t0 - first_hit(el), 3)
                ship = named.get(el.get("track_icon"))
                if ship and ship.get("path"):        # each bomb lands where the moving ship is at that moment
                    gap = float(el.get("peel_gap", 0.7))
                    el["targets"] = [[round(float(c), 5) for c in path_pos(ship, el["_at"] + k * gap)[0]]
                                     for k in range(int(el.get("count", 6)))]
            elif "cue" in el:
                el["_at"] = when(el["cue"], key)
                el["start"] = round(el["_at"] - t0, 3)
            if "end_cue" in el:                     # a fire dies down from this word (engine/timeline.py)
                el["_end"] = when(el["end_cue"], key + " end")
    for ic in b.get("icons", []):
        if "fate_cue" in ic:
            ic["fate_at"] = ic["_at"] = when(ic["fate_cue"], ic.get("fate", "fate"))
    # one hero at a time: no big type lands within a second of an explosion or capsize
    big = [ic["fate_at"] for ic in b.get("icons", []) if ic.get("fate") in ("explode", "capsize")
           and float(ic.get("fate_at", -1)) >= 0]
    for c in b.get("cues", []):
        if c.get("type") in ("number", "note", "ratio") and any(abs(c["_at"] - t) < 1.0 for t in big):
            print(f"[Layout QA] Beat {b.get('beat_id')}: {c['type']} cue lands within 1 s of an explosion; "
                  f"move it to another word")


# ------------------------------------------------------------------ state (called from engine/timeline.state_at)
def apply_state(story, s, cur, prev, since, leave):
    """Adds the cue elements' timing to the beat state `s`; arrows with a cue grow from their word."""
    held = since >= 1e8
    out = []
    for c in cur.get("cues", []):
        at = c.get("_at", 0.0)
        t = 1e9 if held else since - at
        if t < 0:
            continue
        alpha = 1.0
        if c.get("_until") is not None and not held:
            alpha = 1.0 - _ramp(since, c["_until"], c["_until"] + 0.35)
        if alpha > 0.01:
            out.append(dict(c, t=t, alpha=alpha))
            if c.get("_grey") is not None:
                out[-1]["tg"] = 1e9 if held else since - c["_grey"]
            out[-1]["since"] = 1e9 if held else since
    if prev is not cur and not prev.get("_opening"):   # an open-in-motion film's "previous" scene is a copy of its
        for c in prev.get("cues", []):                    # first: its end-state cues never leak into frame 1 (Troy)
            if c.get("type") in ("dim", "flash"):
                continue
            if c.get("keep"):
                out.append(dict(c, t=1e9, alpha=1.0))
            elif leave > 0 and c.get("_until") is None:
                out.append(dict(c, t=1e9, alpha=leave))
    s["cues"] = out
    for v in s.get("vectors", []):
        if "_at" in v:
            v["progress"] = 1.0 if held else _smooth((since - v["_at"]) / float(v.get("grow", 1.6)))
            v["since"] = 1e9 if held else max(0.0, since - v["_at"])
        if v.get("_until") is not None:
            v["alpha"] = 0.0 if held else 1.0 - _smooth((since - v["_until"]) / 0.8)
            for r in s.get("routes", []):          # its route trail draws with it, from the same word
                if r.get("coordinates") == v.get("coordinates") and r.get("live") is not None:
                    r["progress"], r["live"] = v["progress"], v["progress"] < 0.999
    # the hero date rolls to the new moment while the clock runs, holds, then steps aside to a small chip
    changed = prev is not cur and (prev.get("_opening") or prev.get("datetime") != cur.get("datetime")
                                   or bool(cur.get("clock_main")))
    if cur.get("hero") is False:          # beat key "hero": false: no big date for this scene, the chip only
        changed = False
    s["_hero_t"] = since if (changed and not held) else None
    # the big date steps aside as soon as the first element arrives (one hero piece of type at a time)
    firsts = [c.get("_at", 0.0) for c in cur.get("cues", []) if c.get("type") not in ("label", "fade_up")]
    firsts += [v["_at"] for v in cur.get("vectors", []) if "_at" in v]
    firsts += [el["_at"] for k in ("flights", "flak", "guns", "fires", "icons") for el in cur.get(k, [])
               if "_at" in el]
    s["_hero_end"] = min(firsts) if firsts else None
    if cur.get("_hero_until") is not None:
        s["_hero_end"] = cur["_hero_until"]
    if clean(story):                     # battle markers without time labels: the hero date and chip say when
        for m in s.get("markers", []):
            m["label"] = None
    s["_words"] = cur.get("_words", [])
    s["_narr_start"] = cur.get("_narr_start", 0.0)


def is_live(beat):
    return bool(beat.get("cues")) or bool(beat.get("squads")) or bool(beat.get("camera_cues")) or any("cue" in v for v in beat.get("vectors", [])) or any(
        "cue" in el or "hit_cue" in el or "fate_cue" in el or "path_cue" in el or "burning_cue" in el
        for k in ("flights", "flak", "guns", "fires", "icons") for el in beat.get(k, []))


# ------------------------------------------------------------------ geometry helpers
def _area_rings(spec, gis_dir):
    from engine.highlight import _rings
    if isinstance(spec, str):
        spec = {"country": spec}
    return _rings(spec, gis_dir)


def _rings_path(rings):
    verts, codes = [], []
    for r in rings:
        r = np.asarray(r, float)
        verts += list(r) + [r[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(r) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes)


def _sdf(rings, gx, gy, cell):
    """Signed distance (negative inside) of a set of rings on a lon/lat grid, in grid cells."""
    from scipy.ndimage import distance_transform_edt
    pts = np.c_[gx.ravel(), gy.ravel()]
    inside = np.zeros(len(pts), bool)
    for r in rings:
        inside |= Path(np.asarray(r, float)).contains_points(pts)
    inside = inside.reshape(gx.shape)
    return distance_transform_edt(~inside) - distance_transform_edt(inside)


_SDF_CACHE = {}


def _morph_field(spec_a, spec_b, view, gis_dir, n=360):
    key = (json.dumps(spec_a, sort_keys=True), json.dumps(spec_b, sort_keys=True), tuple(round(v, 3) for v in view))
    if key not in _SDF_CACHE:
        x0, y0, x1, y1 = view
        pad_x, pad_y = (x1 - x0) * 0.15, (y1 - y0) * 0.15
        gx, gy = np.meshgrid(np.linspace(x0 - pad_x, x1 + pad_x, n), np.linspace(y0 - pad_y, y1 + pad_y, int(n * 0.6)))
        _SDF_CACHE.clear()
        _SDF_CACHE[key] = (gx, gy, _sdf(_area_rings(spec_a, gis_dir), gx, gy, 1),
                           _sdf(_area_rings(spec_b, gis_dir), gx, gy, 1))
    return _SDF_CACHE[key]


# ------------------------------------------------------------------ drawing
def draw_map_layer(ax, beat, view, palette, gis_dir):
    """Fills, focus dimming and morphs: on the map, under the troops and arrows."""
    for c in beat.get("cues", []):
        a, t = float(c.get("alpha", 1.0)), float(c.get("t", 1e9))
        if c["type"] == "fill":
            k = _smooth(t / 0.5) * a
            if k <= 0.01:
                continue
            rings = _area_rings({"country": c["country"]} if c.get("country") else {"area": c["area"]}, gis_dir)
            if not rings:
                continue
            path = _rings_path(rings)
            if c.get("focus"):
                x0, y0, x1, y1 = view
                big = [[x0 - 5, y0 - 5], [x1 + 5, y0 - 5], [x1 + 5, y1 + 5], [x0 - 5, y1 + 5]]
                hole = _rings_path([big] + [r[::-1] for r in rings])
                ax.add_patch(PathPatch(hole, facecolor="#05080C", edgecolor="none", alpha=0.5 * k, zorder=3.2))
            col = _c(c.get("color"), "gold")
            ax.add_patch(PathPatch(path, facecolor=col, edgecolor="none", alpha=float(c.get("alpha_fill", 0.62)) * k,
                                   zorder=3.3))
            if c.get("edge", True):
                ax.add_patch(PathPatch(path, facecolor="none", edgecolor=to_rgba("#FFFFFF", 0.85 * k), linewidth=2.2,
                                       zorder=3.35, path_effects=[pe.withStroke(linewidth=6, foreground=to_rgba(col, 0.35 * k))]))
        elif c["type"] == "morph":
            dur = float(c.get("dur", 2.2))
            u = _smooth(t / dur)
            gx, gy, sa, sb = _morph_field(c["from"], c["to"], view, gis_dir)
            f = sa * (1 - u) + sb * u
            col = _c(c.get("color"), "red")
            ax.contourf(gx, gy, f, levels=[-1e9, 0], colors=[col], alpha=float(c.get("alpha_fill", 0.62)) * a,
                        zorder=3.3, antialiased=True)
            cs = ax.contour(gx, gy, f, levels=[0], colors=[to_rgba("#FFFFFF", 0.85 * a)], linewidths=2.0, zorder=3.35)
            cs.set_path_effects([pe.withStroke(linewidth=6, foreground=to_rgba(col, 0.35 * a))])


def _tag(hud, x, y, text, color, k, alpha, side="up", size=30):
    """Gold ring on the place and a red name tag beside it; `k` is the pop (0..~1.1)."""
    r = 13 * k
    hud.add_patch(Circle((x, y), r, facecolor="none", edgecolor=to_rgba(RING, alpha), linewidth=3.2, zorder=9))
    hud.add_patch(Circle((x, y), 3.2 * k, facecolor=to_rgba(RING, alpha), edgecolor="none", zorder=9))
    off = {"up": (0, 24, "center", "bottom"), "down": (0, -24, "center", "top"),
           "right": (24, 0, "left", "center"), "left": (-24, 0, "right", "center")}[side]
    fg = "#1C1608" if color in ("gold", "white") else "#FFFFFF"     # dark letters on the light tags
    txt = hud.text(x + off[0] * k, y + off[1] * k, text, fontsize=_pt(size) * max(0.2, k), color=to_rgba(fg, alpha),
                   ha=off[2], va=off[3], fontweight="bold", family=_SANS, zorder=10,
                   bbox=dict(boxstyle="round,pad=0.32,rounding_size=0.25", facecolor=to_rgba(_c(color), alpha),
                             edgecolor="none"))
    _keep_in(hud, txt, pad=0.32)


def _line_cue(hud, c, t, a, to_px, S):
    """Cue {"type": "line", "line": [[lon, lat], ...], "at": word}: a river, channel or dated coastline that draws
    itself on along its length (Thermopylae, Dec 2026). Keys: color (a COLORS name or hex; default blue), width (px,
    default 3.4), dashed (a dated or uncertain line), draw_sec (default 1.6), flow (n silt grains drifting down the
    line to its end once drawn; flow_color, flow_sec = seconds for one grain to run the line), head (a bright dot
    at the end, e.g. a river mouth), label + label_side + label_at ([lon, lat]; default the line's end; a tag in
    the label's colour, label_color), until."""
    pts = np.array([to_px(p) for p in c["line"]], float)
    if len(pts) < 2:
        return
    cum = np.r_[0.0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    L = max(1e-6, cum[-1])
    ds = float(c.get("draw_sec", 1.6))
    u = _smooth(t / ds) if ds > 0 else 1.0

    def upto(d):
        k = int(np.searchsorted(cum, d))
        if k <= 0:
            return pts[:1]
        if k >= len(pts):
            return pts
        f = (d - cum[k - 1]) / max(1e-6, cum[k] - cum[k - 1])
        return np.vstack([pts[:k], pts[k - 1] + (pts[k] - pts[k - 1]) * f])

    def at(d):
        return upto(d)[-1]

    part = upto(u * L)
    col = _c(c.get("color"), "blue")
    lw = float(c.get("width", 3.4)) * S
    kw = dict(linestyle=(0, (3.2, 2.2)), dash_capstyle="round") if c.get("dashed") else dict(solid_capstyle="round")
    if len(part) >= 2:
        hud.plot(part[:, 0], part[:, 1], color=to_rgba(col, 0.95 * a), linewidth=lw, zorder=7.8,
                 solid_joinstyle="round",
                 path_effects=[pe.withStroke(linewidth=lw + 7 * S, foreground=to_rgba(col, 0.22 * a)),
                               pe.withStroke(linewidth=lw + 2.6 * S, foreground=to_rgba("#06090C", 0.55 * a)),
                               pe.Normal()], **kw)
    if u < 0.999:                                    # the moving head while it draws
        hx, hy = part[-1]
        hud.add_patch(Circle((hx, hy), 5.5 * S, facecolor=to_rgba("#FFFFFF", a), edgecolor=to_rgba(col, a),
                             linewidth=2.0, zorder=7.9))
    elif c.get("head"):
        k = _back((t - ds) / 0.35)
        hud.add_patch(Circle(tuple(pts[-1]), 7.5 * S * max(0.2, k), facecolor=to_rgba(col, a),
                             edgecolor=to_rgba("#FFFFFF", a), linewidth=2.2, zorder=7.9))
    if c.get("flow") and t > ds * 0.5:               # silt grains drifting down the river to its mouth
        n = int(c["flow"])
        sec = float(c.get("flow_sec", 4.0))
        fcol = c.get("flow_color", "#C89A5A")
        g = np.random.default_rng(int(c.get("seed", 3)))
        jit = g.normal(0, 3.0 * S, (n, 2))
        fade = min(1.0, (t - ds * 0.5) / 0.6)
        for i in range(n):
            f = ((t / sec) + i / n) % 1.0
            x, y = at(f * u * L) + jit[i]
            hud.add_patch(Circle((x, y), 5.5 * S, facecolor=to_rgba(fcol, a * fade * min(1.0, 4 * (1 - f) + 0.2)),
                                 edgecolor=to_rgba("#2A1C0C", 0.6 * a * fade), linewidth=0.6, zorder=7.85))
    if c.get("label") and t > ds * 0.9:
        x, y = to_px(c["label_at"]) if c.get("label_at") else pts[-1]
        k = _back((t - ds * 0.9) / 0.38)
        _tag(hud, x, y, c["label"], c.get("label_color", c.get("color", "blue")), k, a, c.get("label_side", "up"),
             size=c.get("size", 30) * S)


def _keep_in(hud, txt, pad=0.0, margin=14):
    """Slides a label sideways so it (and its box) stays inside the frame; the ring stays on the place. Needed in
    the narrow vertical frame of a Short (Pearl Harbor v2: "Lexington", "Fuel tank farms" ran off the edge)."""
    r = hud.figure.canvas.get_renderer()
    bb = txt.get_window_extent(r)
    p = pad * txt.get_fontsize() * hud.figure.dpi / 72.0
    W = hud.figure.bbox.width
    dx = 0.0
    if bb.x0 - p < margin:
        dx = margin - (bb.x0 - p)
    elif bb.x1 + p > W - margin:
        dx = (W - margin) - (bb.x1 + p)
    if dx:
        inv = hud.transData.inverted()
        txt.set_x(txt.get_position()[0] + (inv.transform((dx, 0))[0] - inv.transform((0, 0))[0]))


def _fit_width(hud, txt, frac=0.92):
    """Shrinks big type that would be wider than `frac` of the frame (hero date and titles in a Short)."""
    r = hud.figure.canvas.get_renderer()
    w = txt.get_window_extent(r).width
    lim = frac * hud.figure.bbox.width
    if w > lim:
        txt.set_fontsize(txt.get_fontsize() * lim / w)
    return txt


def _bezier(p0, p2, bend=0.25, n=40):
    p0, p2 = np.asarray(p0, float), np.asarray(p2, float)
    d = p2 - p0
    p1 = (p0 + p2) / 2 + np.array([-d[1], d[0]]) * bend
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u ** 2 * p2


_SANS = ["Segoe UI", "Selawik", "DejaVu Sans"]       # Selawik: the open Segoe UI look-alike (assets/fonts)


def draw_overlay(fig, ax, hud, story, beat, palette, FW, FH, vertical=False):
    """Everything in screen space: tags, notes, numbers, pictograms, hero date, captions, dim and flash."""
    global _SANS
    if palette.get("label_font"):
        lf = palette["label_font"]
        _SANS = (list(lf) if isinstance(lf, (list, tuple)) else [lf]) + ["DejaVu Sans"]
    to_px = ax.transData.transform
    tilt = float(beat.get("_tilt", beat.get("tilt", 0.0)) or 0.0)
    if tilt > 0.01:                       # the map is tilted in 3D after drawing: pin the flat overlays to it
        from engine.renderer import tilt_point
        to_px = lambda p, _f=ax.transData.transform: tilt_point(_f(p), tilt, FW, FH)
    S = FH / 1080.0
    for c in beat.get("cues", []):
        a, t, typ = float(c.get("alpha", 1.0)), float(c.get("t", 1e9)), c["type"]
        if a <= 0.01:
            continue
        if typ == "tag":
            x, y = to_px(c["coordinates"])
            k = _back(t / 0.38)
            _tag(hud, x, y, c["name"], c.get("color", "red"), k, a * min(1.0, t / 0.12 + 0.2), c.get("side", "up"),
                 size=c.get("size", 30) * S)
        elif typ == "swim":                         # men swimming away from a ship: heads with small wakes
            (xa, ya), (xb, yb) = to_px(c["from"]), to_px(c["to"])
            sec = float(c.get("sec", 5.0))
            u = _smooth(t / sec)
            g = np.random.default_rng(int(c.get("seed", 7)))
            for k_ in range(int(c.get("n", 5))):
                dx, dy = g.uniform(-1, 1, 2) * float(c.get("spread", 40)) * S
                lag = g.uniform(0, 0.25)
                v = _smooth((t / sec - lag) / (1 - lag))
                if v <= 0:
                    continue
                x, y = xa + (xb - xa + dx) * v, ya + (yb - ya + dy) * v
                d = np.array([xb - xa + dx, yb - ya + dy])
                d = d / max(1e-6, np.linalg.norm(d))
                n_ = np.array([-d[1], d[0]])
                for sgn in (1, -1):                     # a small V of wake behind each swimmer
                    q = np.array([x, y]) - d * 16 * S + n_ * sgn * 7 * S
                    hud.plot([x - d[0] * 4 * S, q[0]], [y - d[1] * 4 * S, q[1]],
                             color=to_rgba("#E6F2F5", 0.7 * a * (1 - 0.6 * u)), linewidth=1.4, zorder=7.6)
                hud.add_patch(Circle((x, y), 4.2 * S, facecolor=to_rgba("#F5F3EE", a),
                                     edgecolor=to_rgba("#0A0F18", a), linewidth=0.8, zorder=7.7))
        elif typ == "line":
            _line_cue(hud, c, t, a, to_px, S)
        elif typ == "ring":
            x, y = to_px(c["coordinates"])
            u = _smooth(t / 0.55)
            r = float(c.get("r", 60)) * S
            th = np.linspace(math.pi / 2, math.pi / 2 + 2 * math.pi * u, 80)
            hud.plot(x + r * np.cos(th), y + r * np.sin(th), color=to_rgba(_c(c.get("color"), "gold"), a),
                     linewidth=3.4, solid_capstyle="round", zorder=8,
                     path_effects=[pe.withStroke(linewidth=7, foreground=to_rgba("#000000", 0.35 * a))])
        elif typ == "measure":
            (x0, y0), (x1, y1) = to_px(c["from"]), to_px(c["to"])
            u = _smooth(t / float(c.get("draw_sec", 0.7)))
            xe, ye = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            col = _c(c.get("color"), "white")
            kw = dict(linestyle=(0, (0.6, 2.4, 4.0, 2.4)), dash_capstyle="round", linewidth=3.4) \
                if c.get("style") == "morse" else dict(linewidth=3.0, solid_capstyle="round")
            hud.plot([x0, xe], [y0, ye], color=to_rgba(col, a), zorder=8,
                     path_effects=[pe.withStroke(linewidth=6.5, foreground=to_rgba("#000000", 0.45 * a))], **kw)
            for xx, yy in ((x0, y0), (xe, ye)):
                hud.add_patch(Circle((xx, yy), 5 * S, facecolor=to_rgba(col, a), edgecolor="none", zorder=8))
            if c.get("cut") and u > 0.95:                 # the line stops short: a red X where it breaks
                k = _back((t - float(c.get("draw_sec", 0.7))) / 0.35) * 15 * S
                if k > 0.5:
                    for sx in (1, -1):
                        hud.plot([x1 - k, x1 + k], [y1 - sx * k, y1 + sx * k], color=to_rgba(COLORS["red"], a),
                                 linewidth=5.0, solid_capstyle="round", zorder=9,
                                 path_effects=[pe.withStroke(linewidth=8.5, foreground=to_rgba("#000000", 0.45 * a))])
            if u > 0.95 and c.get("label"):
                k = _back((t - 0.65) / 0.35)
                hud.text((x0 + x1) / 2, (y0 + y1) / 2 + 22 * S, c["label"], fontsize=_pt(30 * S) * max(0.2, k),
                         color=to_rgba("#FFFFFF", a), ha="center", va="bottom", fontweight="bold", family=_SANS,
                         zorder=10, bbox=dict(boxstyle="round,pad=0.32,rounding_size=0.25",
                                              facecolor=to_rgba(COLORS["red"], a), edgecolor="none"))
        elif typ == "radar":
            from matplotlib.patches import Wedge
            x, y = to_px(c["coordinates"])
            rx, ry = to_px(c["reach"]) if c.get("reach") else (x, y + 300 * S)
            r = 1.12 * math.hypot(rx - x, ry - y) * min(1.0, 0.25 + _smooth(t / 0.8))
            col = _c(c.get("color"), "green")
            hud.add_patch(Circle((x, y), r, facecolor=to_rgba(col, 0.05 * a), edgecolor=to_rgba(col, 0.55 * a),
                                 linewidth=2.2, zorder=7.9))
            for f in (0.33, 0.66):
                hud.add_patch(Circle((x, y), r * f, facecolor="none", edgecolor=to_rgba(col, 0.22 * a),
                                     linewidth=1.4, zorder=7.9))
            ang = 90.0 - 360.0 * (t % 1e4) / float(c.get("sweep_sec", 3.0))     # clockwise, from north
            for k_ in range(14):                                                # the trail fades behind the beam
                hud.add_patch(Wedge((x, y), r, ang + 3.2 * k_, ang + 3.2 * (k_ + 1), facecolor=to_rgba(col, 0.20 * a * (1 - k_ / 14)),
                                    edgecolor="none", zorder=7.95))
            hud.plot([x, x + r * math.cos(math.radians(ang))], [y, y + r * math.sin(math.radians(ang))],
                     color=to_rgba(col, 0.85 * a), linewidth=2.4, zorder=8)
        elif typ == "blip":
            x, y = to_px(c["coordinates"])
            n, sp = int(c.get("n", 7)), float(c.get("spread", 20)) * S
            k = _back(t / 0.4)
            g = _smooth(float(c.get("tg", -1.0)) / 0.8) if c.get("tg", -1.0) >= 0 else 0.0
            base = np.array(to_rgba(_c(c.get("color"), "green")))
            col = base * (1 - g) + np.array(to_rgba("#8E959E")) * g
            pulse = 0.75 + 0.25 * math.sin(t * 5.0) if g < 0.5 else 0.6
            rng = np.random.default_rng(7)
            for _ in range(n):
                dx, dy = rng.normal(0, sp * 0.6), rng.normal(0, sp * 0.45)
                hud.add_patch(Circle((x + dx * k, y + dy * k), 7.5 * S * max(0.2, k), zorder=8.6,
                                     facecolor=to_rgba(col[:3], a * pulse), edgecolor=to_rgba("#000000", 0.5 * a),
                                     linewidth=1.0))
            if g < 0.5:                                    # a soft halo while it is a live return
                hud.add_patch(Circle((x, y), sp * 1.9 * max(0.2, k), facecolor=to_rgba(col[:3], 0.12 * a * pulse),
                                     edgecolor="none", zorder=8.5))
        elif typ == "note":
            x, y = to_px(c["coordinates"]) if c.get("coordinates") else (
                c["pos"][0] * FW, (min(0.68, max(0.36, c["pos"][1])) if vertical else c["pos"][1]) * FH)
            dx, dy = c.get("offset", [0, 80])
            tx, ty = x + dx * S, y + dy * S
            text = c["text"]
            n = int(round(len(text) * _ramp(t, 0.0, 0.05 * len(text) ** 0.5 + 0.45)))
            if n > 0:
                nt = hud.text(tx, ty, text[:n], fontsize=_pt(float(c.get("size", 44)) * S), style="italic",
                              color=to_rgba(INK, a), ha="center", va="center", zorder=10, path_effects=SHADOW)
                if vertical:                               # the whole note inside the narrow frame, arrow from it
                    full = hud.text(tx, ty, text, fontsize=nt.get_fontsize(), style="italic", ha="center", va="center",
                                    alpha=0.0)
                    _keep_in(hud, full)
                    tx = full.get_position()[0]
                    nt.set_x(tx)
                    full.remove()
            if c.get("arrow", True) and c.get("coordinates"):
                u = _smooth((t - 0.35) / 0.6)
                if u > 0.01:
                    start = (tx, ty - 30 * S if dy > 0 else ty + 30 * S)
                    pts = _bezier(start, (x, y + (14 if dy > 0 else -14) * S), bend=0.28 * (1 if dx >= 0 else -1))
                    m = max(2, int(len(pts) * u))
                    hud.plot(pts[:m, 0], pts[:m, 1], color=to_rgba(INK, a), linewidth=2.6, zorder=10,
                             solid_capstyle="round", path_effects=[pe.withStroke(linewidth=5.5, foreground=to_rgba("#000000", 0.4 * a))])
                    if u > 0.98:
                        p, q = pts[-1], pts[-4]
                        ang = math.atan2(p[1] - q[1], p[0] - q[0])
                        for s_ in (2.6, -2.6):
                            hud.plot([p[0], p[0] - 16 * S * math.cos(ang + s_ / 6)],
                                     [p[1], p[1] - 16 * S * math.sin(ang + s_ / 6)], color=to_rgba(INK, a),
                                     linewidth=2.6, zorder=10, solid_capstyle="round")
        elif typ == "diagram":                      # a cutaway card (engine/chart.py; the Tyre fire ship)
            from engine.chart import draw_diagram
            draw_diagram(hud, c, FW, FH, a, t, fonts=tuple(_SANS))
        elif typ == "number":
            fx, fy = c.get("pos", [0.5, 0.30])
            if vertical:                     # a Short: clear of the headline, clock card and captions
                fy = min(0.64, max(0.36, fy))
            k = _back(t / 0.42, 1.2)
            if c.get("count_to") is not None:
                v = float(c["count_to"]) * _smooth(t / float(c.get("count_sec", 1.1)))
                text = c.get("fmt", "{:,.0f}").format(v)
            else:
                text = c["text"]
            _fit_width(hud, hud.text(fx * FW, fy * FH, text, fontsize=_pt(118 * S) * (0.85 + 0.15 * k),
                                     color=to_rgba("#FFFFFF", a), ha="center", va="bottom", fontweight="bold",
                                     family=_SANS, zorder=11,
                                     path_effects=[pe.withSimplePatchShadow(offset=(3, -3), shadow_rgbFace="#000000", alpha=0.6),
                                                   pe.withStroke(linewidth=7, foreground=to_rgba("#06090C", 0.6 * a))]), 0.9)
            # keep the whole number inside the frame: measured on the final text, so a count-up never slides
            num = hud.texts[-1]
            if c.get("count_to") is not None:
                num.set_text(c.get("fmt", "{:,.0f}").format(float(c["count_to"])))
            half = num.get_window_extent(hud.figure.canvas.get_renderer()).width / 2 * FW / hud.figure.bbox.width
            num.set_text(text)
            cx = min(max(fx * FW, 0.04 * FW + half), 0.96 * FW - half)
            num.set_x(cx)
            if c.get("sub"):
                hud.text(cx, fy * FH - 14 * S, c["sub"], fontsize=_pt(38 * S), color=to_rgba(INK, a * _ramp(t, 0.25, 0.6)),
                         ha="center", va="top", family=_SANS, zorder=11, path_effects=SHADOW)
        elif typ == "ratio":
            fx, fy = c.get("pos", [0.5, 0.35])
            n_all, n_on = int(c.get("of", 3)), int(c.get("n", 1))
            h = 96 * S
            gap = 74 * S
            x0 = fx * FW - gap * (n_all - 1) / 2
            for k_ in range(n_all):
                k = _back((t - 0.14 * k_) / 0.35)
                if k <= 0.01:
                    continue
                col = _c(c.get("color"), "red") if k_ < n_on else "#F2EEE6"
                _person(hud, x0 + gap * k_, fy * FH, h * k, col, a)
            if c.get("label"):
                hud.text(fx * FW, fy * FH - 18 * S, c["label"], fontsize=_pt(36 * S), color=to_rgba(INK, a * _ramp(t, 0.5, 0.8)),
                         ha="center", va="top", fontweight="bold", family=_SANS, zorder=11, path_effects=SHADOW)
        elif typ == "gauge":
            x, y = to_px(c["coordinates"]) if c.get("coordinates") else (
                c["pos"][0] * FW, (min(0.68, max(0.36, c["pos"][1])) if vertical else c["pos"][1]) * FH)
            w, h = 54 * S, 170 * S
            label = c.get("label", "")
            if vertical:                           # a Short: the label on two lines, gauge and label inside the frame
                import textwrap
                label = textwrap.fill(label, 18)
                x = min(max(x, FW * 0.30), FW * 0.70)
            k = _back(t / 0.4)
            lv0, lv1 = c.get("level", [1.0, 0.3])
            lv = lv0 + (lv1 - lv0) * _smooth(t / float(c.get("dur", 8.0)))
            col = _c(c.get("color"), "gold")
            hud.add_patch(FancyBboxPatch((x - w / 2, y), w, h * k, boxstyle=f"round,pad=0,rounding_size={10 * S}",
                                         facecolor=to_rgba("#0B1016", 0.72 * a), edgecolor=to_rgba(INK, a),
                                         linewidth=2.4, zorder=10))
            if k > 0.9:
                hud.add_patch(FancyBboxPatch((x - w / 2 + 6 * S, y + 6 * S), w - 12 * S, max(0.0, (h - 12 * S) * lv),
                                             boxstyle=f"round,pad=0,rounding_size={6 * S}",
                                             facecolor=to_rgba(col, 0.95 * a), edgecolor="none", zorder=10.5))
            if label:
                hud.text(x, y - 12 * S, label, fontsize=_pt(28 * S), color=to_rgba(INK, a * _ramp(t, 0.2, 0.5)),
                         ha="center", va="top", fontweight="bold", family=_SANS, zorder=11, path_effects=SHADOW,
                         multialignment="center")
        elif typ == "endframe":                     # the "Up next" frame for YouTube's end-screen video element
            u = _smooth(t / 0.6)
            fx0, fy0, fx1, fy1 = c.get("box", [0.36, 0.30, 0.72, 0.66])
            X0, Y0, X1, Y1 = fx0 * FW, fy0 * FH, fx1 * FW, fy1 * FH
            hud.add_patch(FancyBboxPatch((X0, Y0), X1 - X0, Y1 - Y0, boxstyle="square,pad=0",
                                         facecolor=to_rgba("#0A0806", 0.45 * a * u),
                                         edgecolor=to_rgba(INK, 0.45 * a * u), linewidth=1.5, zorder=9))
            arm = 46 * S
            for xx, yy, sx, sy in ((X0, Y0, 1, 1), (X1, Y0, -1, 1), (X0, Y1, 1, -1), (X1, Y1, -1, -1)):
                xx, yy = xx - 10 * S * sx, yy - 10 * S * sy
                hud.plot([xx + arm * sx, xx, xx], [yy, yy, yy + arm * sy], color=to_rgba(INK, a * u), linewidth=4,
                         solid_capstyle="round", zorder=9.1)
            hud.text(X0, Y1 + 30 * S, c.get("header", "UP NEXT"), fontsize=_pt(30 * S), color=to_rgba(INK, a * u),
                     ha="left", va="bottom", fontweight="bold", family=_SANS, zorder=9.2,
                     bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.2", facecolor=to_rgba("#0A0806", 0.8 * a * u),
                               edgecolor="none"))
            if c.get("sub"):
                hud.text((X0 + X1) / 2, Y0 - 26 * S, c["sub"], fontsize=_pt(48 * S), style="italic",
                         color=to_rgba(INK, a * u), ha="center", va="top", zorder=9.2, path_effects=SHADOW)
        elif typ == "window":
            u = _smooth(t / float(c.get("dur", 2.5)))
            b0, b1 = c["from"], c["to"]
            bb = [b0[j] + (b1[j] - b0[j]) * u for j in range(4)]
            (x0, y0), (x1, y1) = to_px([bb[0], bb[1]]), to_px([bb[2], bb[3]])
            col = to_rgba(_c(c.get("color"), "white"), a * min(1.0, t / 0.25))
            arm = 0.16 * abs(y1 - y0)
            for xe, d in ((x0, 1), (x1, -1)):
                hud.plot([xe + d * arm * 0.6, xe, xe, xe + d * arm * 0.6], [y0, y0, y1, y1], color=col, linewidth=4.2,
                         solid_capstyle="round", solid_joinstyle="round", zorder=9,
                         path_effects=[pe.withStroke(linewidth=8, foreground=to_rgba("#000000", 0.4 * a))])
        elif typ == "planes":
            from engine.war_icons import draw_icon
            fx, fy = c.get("pos", [0.5, 0.5])
            n, cols = int(c["n"]), int(c.get("cols", 10))
            gap = float(c.get("gap", 50)) * S
            rows = (n + cols - 1) // cols
            x0 = fx * FW - gap * (min(n, cols) - 1) / 2
            y0 = fy * FH + gap * (rows - 1) / 2
            col = _c(c.get("color"), "red")
            for k_ in range(n):
                k = _back((t - 0.035 * k_) / 0.3)
                if k > 0.01:
                    draw_icon(hud, "plane", x0 + gap * (k_ % cols), y0 - gap * (k_ // cols), math.pi / 2, col,
                              {"figure_edge": "#FFFFFF"}, alpha=a, scale=float(c.get("scale", 0.62)) * S * k, zorder=10.5)
            if c.get("label"):
                hud.text(fx * FW, y0 - gap * rows + 4 * S, c["label"], fontsize=_pt(30 * S),
                         color=to_rgba(INK, a * _ramp(t, 0.3, 0.6)), ha="center", va="top", fontweight="bold",
                         family=_SANS, zorder=11, path_effects=SHADOW)
        elif typ == "ledger":
            _ledger(hud, c, t, a, FW, FH, S, vertical)
        elif typ == "compare":
            _compare(hud, c, t, a, FW, FH, S)
        elif typ == "hull":
            _hull(hud, c, t, a, FW, FH, S)
        elif typ == "fill" and c.get("label"):
            k = _back((t - 0.3) / 0.4)
            if k > 0.01:
                lx, ly = to_px(c["label_at"])
                hud.text(lx, ly, c["label"].upper(), fontsize=_pt(40 * S) * max(0.2, k), color=to_rgba("#FFFFFF", a),
                         ha="center", va="center", fontweight="bold", family=_SANS, zorder=9, path_effects=SHADOW)
    for c in beat.get("cues", []):
        if c["type"] == "title" and float(c.get("alpha", 1.0)) > 0.01:
            _title(hud, c, FW, FH, vertical)
    _hero_and_chip(hud, story, beat, FW, FH, vertical)
    if story["meta"].get("captions") and not vertical:
        _captions(hud, beat, FW, FH)
    # a dark beat for the question, a white flash for the answer (screen-wide, over everything)
    for c in beat.get("cues", []):
        a, t = float(c.get("alpha", 1.0)), float(c.get("t", 1e9))
        if c["type"] == "dim":
            v = float(c.get("level", 0.78)) * (1.0 if c.get("hold_in") else _smooth(t / 0.45)) * a
            # "under_text": true darkens the map and its symbols only; tags, numbers, notes and captions stay bright
            # (Tyre: the death toll lands quietly over a dark map)
            hud.add_patch(FancyBboxPatch((0, 0), FW, FH, boxstyle="square,pad=0", facecolor=to_rgba("#020305", v),
                                         edgecolor="none", zorder=8.4 if c.get("under_text") else 20))
        elif c["type"] == "fade_up" and t < float(c.get("sec", 1.2)):
            v = 1.0 - _smooth(t / float(c.get("sec", 1.2)))
            hud.add_patch(FancyBboxPatch((0, 0), FW, FH, boxstyle="square,pad=0", facecolor=to_rgba("#000000", v),
                                         edgecolor="none", zorder=30))
        elif c["type"] == "flash" and t < 0.5:
            hud.add_patch(FancyBboxPatch((0, 0), FW, FH, boxstyle="square,pad=0",
                                         facecolor=to_rgba("#FFFDF6", 0.85 * (1 - _smooth(t / 0.45))), edgecolor="none",
                                         zorder=21))


# a battleship in profile, length 1 along x, waterline at y = 0 (hull, superstructure, turrets, funnel, mast)
_BB = [np.array([(-0.50, 0.07), (-0.47, -0.035), (0.43, -0.035), (0.52, 0.08), (0.30, 0.07)]),
       np.array([(-0.13, 0.07), (0.11, 0.07), (0.11, 0.15), (-0.13, 0.15)]),
       np.array([(-0.05, 0.15), (0.02, 0.15), (0.02, 0.28), (-0.05, 0.28)]),
       np.array([(0.04, 0.12), (0.09, 0.12), (0.09, 0.21), (0.04, 0.21)]),
       np.array([(0.17, 0.07), (0.31, 0.07), (0.29, 0.115), (0.19, 0.115)]),
       np.array([(-0.33, 0.07), (-0.19, 0.07), (-0.21, 0.115), (-0.31, 0.115)])]


def _ledger(hud, c, t, a, FW, FH, S, vertical=False):
    """The ship ledger (Pearl Harbor segment 5): battleships in profile along the bottom; each fate on its word.
    In a Short's narrow frame (vertical) the ships stand in two rows above the captions, names fitted to their
    slot (Pearl Harbor v2 Shorts: one row of nine ran the names together)."""
    from matplotlib.patches import Polygon, Rectangle
    names = c["names"]
    n = len(names)
    shown = n - len(c.get("hidden", []))
    per_row = (shown + 1) // 2 if vertical else n
    n_rows = -(-n // per_row) if vertical else 1
    wy0 = (0.36 if vertical else float(c.get("y", 0.24))) * FH  # the waterline (bottom row)
    span = (0.92 if vertical else float(c.get("width", 0.82))) * FW
    step = span / per_row
    L = min(step * 0.80, 190 * S)
    row_h = L * 0.62 + 46 * S
    x0 = FW / 2 - span / 2 + step / 2
    since = float(c.get("since", 1e9))
    band = _ramp(t, 0.0, 0.4)                                 # a soft dark band behind the row, for contrast
    row_of = lambda i: min(n_rows - 1, i // per_row) if vertical else 0
    for r_ in range(n_rows if vertical else 1):
        wy = wy0 + (n_rows - 1 - r_) * row_h
        for j in range(6):
            hh = (150 - 18 * j) * S
            hud.add_patch(FancyBboxPatch((FW / 2 - span / 2 - 60 * S, wy - 0.42 * hh), span + 120 * S, hh,
                                         boxstyle=f"round,pad=0,rounding_size={hh * 0.4}",
                                         facecolor=to_rgba("#05080C", 0.12 * a * band), edgecolor="none", zorder=10.3))
        hud.plot([FW / 2 - span / 2 - 20 * S, FW / 2 + span / 2 + 20 * S], [wy, wy], color=to_rgba("#9FCBE6", 0.55 * a),
                 linewidth=2.0, zorder=10.4)
    for i, name in enumerate(names):
        k = _back((t - 0.07 * i) / 0.35)
        if k <= 0.01:
            continue
        # fates apply in order, each easing from the state the ship was left in (restore lifts a sunk ship back)
        L_i = L * (c.get("scales") or [1.0] * n)[i]
        ang, dy, col, vis, beach, rings = 0.0, 0.0, np.array(to_rgba(INK)), 0.0 if i in c.get("hidden", []) else 1.0, 0.0, 0.0
        for f in c.get("fates", []):
            if i not in f["ships"] or since < f["_at"]:
                continue
            u = _smooth((since - f["_at"]) / float(f.get("sec", 1.6)))
            tgt = {"sink": (7.0, -0.16, "#6F7A86", 0.35), "beach": (-6.0, 0.03, None, 0), "damaged": (None, None, "#E8A33A", 1),
                   "restore": (0.0, 0.0, "#4D8DFF", 1), "grey": (4.0, -0.08, "#6F7A86", 0.8),
                   "appear": (None, None, None, 0)}[f["fate"]]
            if tgt[0] is not None:
                ang += (math.radians(tgt[0]) - ang) * u
                dy += (tgt[1] * L_i - dy) * u
            if tgt[2] is not None:
                col = col + (np.array(to_rgba(tgt[2])) - col) * u * tgt[3]
            if f["fate"] == "appear":
                vis += (1.0 - vis) * u
            beach = beach + ((1.0 if f["fate"] == "beach" else 0.0) - beach) * u
            rings = u if f["fate"] == "sink" else rings * (1 - u)
        if vis <= 0.01:
            continue
        cx = x0 + step * ((i % per_row) if vertical else i)
        wy = wy0 + (n_rows - 1 - row_of(i)) * row_h if vertical else wy0
        clip = Rectangle((0, wy), FW, FH, transform=hud.transData)
        av, L0, L = a * vis, L, L_i
        rot = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
        for j, part in enumerate(_BB):
            pts = (part * L * k) @ rot.T + (cx, wy + dy)
            poly = Polygon(pts, closed=True, facecolor=to_rgba(col[:3], av), edgecolor=to_rgba("#0A0F18", 0.9 * av),
                           linewidth=1.4, zorder=10.5 + 0.01 * j)
            hud.add_patch(poly)
            poly.set_clip_path(clip)
        if beach > 0.05:                                     # the shore she was put on
            hud.plot([cx - 0.62 * L, cx + 0.62 * L], [wy - 0.06 * L, wy + 0.07 * L * beach],
                     color=to_rgba("#D9C9A8", a * beach), linewidth=4.0, solid_capstyle="round", zorder=10.45)
        if rings > 0.05:                                     # rings on the water where she went down
            u = rings
            hud.add_patch(FancyBboxPatch((cx - 0.4 * L * u, wy - 3 * S), 0.8 * L * u, 6 * S,
                                         boxstyle=f"round,pad=0,rounding_size={3 * S}",
                                         facecolor=to_rgba("#CFE6F5", 0.35 * a * (1 - 0.6 * u)), edgecolor="none",
                                         zorder=10.6))
        nm = hud.text(cx, wy - 18 * S, name, fontsize=_pt(22 * S), color=to_rgba(INK, av * _ramp(t, 0.4, 0.8)),
                      ha="center", va="top", family=_SANS, zorder=11, path_effects=SHADOW)
        _fit_width(hud, nm, 0.94 * step / FW)
        L = L0


def _hull(hud, c, t, a, FW, FH, S):
    """A battleship hull in profile, cut into compartments that turn from flooded (dark water) to sealed and
    pumped dry (light), one after another (the salvage, Pearl Harbor segment 7)."""
    from matplotlib.patches import Polygon, Rectangle
    fx, fy = c.get("pos", [0.5, 0.5])
    L = float(c.get("length", 900)) * S
    n = int(c.get("n", 7))
    k = _ramp(t, 0.0, 0.5)
    cx, wy = fx * FW, fy * FH
    hull = _BB[0] * np.array([L, L * 2.6]) + (cx, wy)            # the hull drawn deeper, so its inside reads
    hx0, hx1, hy0, hy1 = hull[:, 0].min(), hull[:, 0].max(), hull[:, 1].min(), hull[:, 1].max()
    hud.add_patch(FancyBboxPatch((hx0 - 50 * S, hy0 - 40 * S), hx1 - hx0 + 100 * S, hy1 - hy0 + 120 * S,
                                 boxstyle=f"round,pad=0,rounding_size={18 * S}", facecolor=to_rgba("#070B10", 0.72 * a * k),
                                 edgecolor="none", zorder=10.5))
    shape = Polygon(hull, closed=True, facecolor="none", edgecolor=to_rgba(INK, 0.95 * a * k), linewidth=3.0,
                    zorder=10.8)
    hud.add_patch(shape)
    x0, x1 = hull[:, 0].min(), hull[:, 0].max()
    y0, y1 = hull[:, 1].min(), hull[:, 1].max()
    w = (x1 - x0) / n
    order = c.get("order") or list(range(n))
    sec = float(c.get("each", 0.45))
    for j in range(n):
        u = _smooth((t - 0.6 - order.index(j) * sec) / 0.6)
        col = np.array(to_rgba("#16324C")) * (1 - u) + np.array(to_rgba("#DCE7EF")) * u
        r = Rectangle((x0 + j * w + 1.5 * S, y0), w - 3 * S, y1 - y0, facecolor=to_rgba(col[:3], 0.92 * a * k),
                      edgecolor="none", zorder=10.6)
        hud.add_patch(r)
        r.set_clip_path(shape)
        if j:
            hud.plot([x0 + j * w] * 2, [y0, y1], color=to_rgba(INK, 0.7 * a * k), linewidth=1.6, zorder=10.7,
                     clip_path=shape)
    sw = 26 * S                                                  # a legend: the two states as swatches
    lx = cx - 300 * S
    for txt, col in ((c.get("from_label", "flooded"), "#16324C"), (c.get("to_label", "sealed and pumped out"), "#DCE7EF")):
        hud.add_patch(FancyBboxPatch((lx, y1 + 30 * S), sw, sw, boxstyle=f"round,pad=0,rounding_size={5 * S}",
                                     facecolor=to_rgba(col, a * k), edgecolor=to_rgba(INK, 0.8 * a * k), linewidth=1.4,
                                     zorder=11))
        hud.text(lx + sw + 12 * S, y1 + 30 * S + sw / 2, txt, fontsize=_pt(28 * S), color=to_rgba(INK, a * k),
                 ha="left", va="center", fontweight="bold", family=_SANS, zorder=11, path_effects=SHADOW)
        lx += 330 * S


def _compare(hud, c, t, a, FW, FH, S):
    """Two ledgers side by side: a dark panel with a column per side (label, then each side's figure)."""
    fx, fy = c.get("pos", [0.5, 0.55])
    rows = c["rows"]
    rh, w = 66 * S, float(c.get("w", 1000)) * S
    h = rh * (len(rows) + 1) + 30 * S
    k = _back(t / 0.4)
    x0, y1 = fx * FW - w / 2, fy * FH + h / 2
    hud.add_patch(FancyBboxPatch((x0, y1 - h * k), w, h * k, boxstyle=f"round,pad=0,rounding_size={14 * S}",
                                 facecolor=to_rgba("#0B1016", 0.78 * a), edgecolor=to_rgba(INK, 0.35 * a),
                                 linewidth=1.4, zorder=10))
    if k < 0.9:
        return
    cols = [x0 + w * f for f in c.get("cols", [0.30, 0.62, 0.86])]     # column centres (a long range: wider third)
    y = y1 - 20 * S - rh / 2
    for j, hd in enumerate(c["heads"]):
        hud.text(cols[j + 1], y, hd["text"].upper(), fontsize=_pt(28 * S), color=to_rgba(_c(hd.get("color"), "white"), a),
                 ha="center", va="center", fontweight="bold", family=_SANS, zorder=11)
    for i, (label, va_, vb_) in enumerate(rows):
        y -= rh
        r = _ramp(t, 0.3 + 0.18 * i, 0.55 + 0.18 * i)
        if r <= 0:
            continue
        hud.text(cols[0], y, label, fontsize=_pt(30 * S), color=to_rgba(INK, a * r), ha="center", va="center",
                 family=_SANS, zorder=11)
        for j, v in enumerate((va_, vb_)):
            hud.text(cols[j + 1], y, v, fontsize=_pt(40 * S), color=to_rgba("#FFFFFF", a * r), ha="center",
                     va="center", fontweight="bold", family=_SANS, zorder=11)


def _title(hud, c, FW, FH, vertical=False):
    """Big serif type that rises into place over the map (the film's title, a question), above the dim; its words
    (`words`: [{text, at}]) pin underneath one by one, each on its own spoken word."""
    S = FH / 1080.0
    a, t = float(c.get("alpha", 1.0)), float(c.get("t", 1e9))
    fx, fy = c.get("pos", [0.5, 0.56])
    if vertical:                                   # a Short's narrow frame: centred, or it runs off an edge,
        fx, fy = 0.5, min(fy, 0.70)                # and below the headline band
    u = _smooth(t / 0.7)
    y = fy * FH - 46 * S * (1.0 - u)
    size = float(c.get("size", 92)) * (0.78 if vertical else 1.0)
    fx_shadow = [pe.withSimplePatchShadow(offset=(3, -3), shadow_rgbFace="#000000", alpha=0.65),
                 pe.withStroke(linewidth=7, foreground=to_rgba("#06090C", 0.55 * a * u))]
    _fit_width(hud, hud.text(fx * FW, y, c["text"], fontsize=_pt(size * S), color=to_rgba("#FFFFFF", a * u),
                             ha="center", va="bottom", fontweight="bold", zorder=22, path_effects=fx_shadow))
    below = y - 16 * S
    if c.get("sub"):
        k = _ramp(t, 0.35, 0.9)
        hud.text(fx * FW, below, c["sub"], fontsize=_pt(size * 0.44 * S), style="italic",
                 color=to_rgba("#F2C14E", a * k), ha="center", va="top", zorder=22, path_effects=SHADOW)
        below -= size * 0.44 * S * 1.55
    words = c.get("words", [])
    if words:
        r = hud.figure.canvas.get_renderer()
        fs = _pt(36 * S)
        arts, widths, ks = [], [], []
        for w in words:
            wt = t - (float(w.get("_at", c.get("_at", 0.0))) - float(c.get("_at", 0.0)))
            k = _back(wt / 0.38) if wt > 0 else 0.0
            on = min(1.0, max(0.0, wt) / 0.12)
            txt = hud.text(0, below - 10 * S, w["text"].upper(), fontsize=fs, color=to_rgba("#FFFFFF", a * on),
                           ha="center", va="top", fontweight="bold", family=_SANS, zorder=22,
                           bbox=dict(boxstyle="round,pad=0.38,rounding_size=0.22",
                                     facecolor=to_rgba(COLORS["red"], 0.92 * a * on), edgecolor="none"))
            arts.append(txt)
            widths.append(txt.get_window_extent(r).width)        # measured at full size, box included
            ks.append(k)
        gap = 46 * S                                             # room for each label's box padding
        total = sum(widths) + gap * (len(widths) - 1)
        x = fx * FW - total / 2
        for txt, w_, k in zip(arts, widths, ks):               # fixed places; each pops in at its own spot
            txt.set_x(x + w_ / 2)
            txt.set_fontsize(fs * max(0.2, min(1.15, k)))
            x += w_ + gap


def _person(hud, x, y, h, col, a):
    """A plain person pictogram (head and body), standing on y."""
    w = h * 0.42
    body = FancyBboxPatch((x - w / 2, y), w, h * 0.58, boxstyle=f"round,pad=0,rounding_size={w * 0.45}",
                          facecolor=to_rgba(col, a), edgecolor=to_rgba("#0A0F18", 0.9 * a), linewidth=1.6, zorder=11)
    hud.add_patch(body)
    hud.add_patch(Circle((x, y + h * 0.78), h * 0.17, facecolor=to_rgba(col, a), edgecolor=to_rgba("#0A0F18", 0.9 * a),
                         linewidth=1.6, zorder=11))


def current_step(beat):
    """The hero step on screen now (beat "hero_steps"), or None: the moment the clock should name."""
    since = beat.get("_since")
    steps = [h for h in beat.get("hero_steps", []) if h.get("_at") is not None]
    if steps and since is not None and since < 1e8:
        on = [h for h in steps if since >= h["_at"]]
        if on:
            return on[-1]
    return None


def _hero_and_chip(hud, story, beat, FW, FH, vertical):
    """The big date rolls to the new moment, holds, then steps aside to a small date chip at the top left."""
    if not clean(story) or "clock_main_label" not in beat:
        return
    from engine.timeline import LEAD_IN, _fmt_time, WEEKDAYS, MONTHS
    S = FH / 1080.0
    dt = beat.get("_when")
    sub = beat.get("clock_sub_label", "")
    show_time = dt is not None and story.get("_hourly") and ("a.m." in sub or "p.m." in sub)
    if show_time:
        big = _fmt_time(dt)
        small = f"{WEEKDAYS[dt.weekday()]} · {dt.day} {MONTHS[dt.month - 1]} {dt.year}".upper()
        if story["meta"].get("clock_suffix"):
            small += " · " + story["meta"]["clock_suffix"].upper()
        chip = f"{dt.day} {MONTHS[dt.month - 1]} {dt.year} · {_fmt_time(dt)}"
    else:
        big, small, chip = beat["clock_main_label"], beat.get("clock_sub_label", "").upper(), beat["clock_main_label"]
    ht = beat.get("_hero_t")
    end = LEAD_IN + HERO_HOLD
    if beat.get("_hero_end") is not None:
        end = max(LEAD_IN + 0.6, min(end, beat["_hero_end"] - 0.15))
    hero = 0.0 if ht is None else _ramp(ht, 0.0, 0.3) * (1.0 - _ramp(ht, end, end + 0.45))
    # beat "hero_steps": [{at, main, sub, until}]: the big date rolls to a new moment on a spoken word, holds until
    # `until` (default 2.6 s), then steps aside again; the chip keeps the latest moment (Siege of Tyre: the film
    # moves between TODAY and 332 BC inside one recorded scene)
    since = beat.get("_since")
    steps = [h for h in beat.get("hero_steps", []) if h.get("_at") is not None]
    if steps and since is not None and since < 1e8:
        on = [h for h in steps if since >= h["_at"]]
        if on:
            h = on[-1]
            big, small, chip = h["main"], h.get("sub", "").upper(), h["main"]
            u = h["_until"] if h.get("_until") is not None else h["_at"] + HERO_HOLD
            hero = _ramp(since, h["_at"], h["_at"] + 0.3) * (1.0 - _ramp(since, u, u + 0.45))
            if h.get("chip_only"):           # the date moves on in the chip only (a diagram card fills the frame)
                hero = 0.0
            ht = since - h["_at"]
    if hero > 0.01:
        k = 0.92 + 0.08 * _smooth(ht / 0.5)
        y = FH - (190 if not vertical else 430) * S
        hx = _hero_x(beat, FW, FH, y) if not vertical else FW / 2
        _fit_width(hud, hud.text(hx, y, big, fontsize=_pt(132 * S) * k, color=to_rgba("#FFFFFF", hero), ha="center",
                                 va="bottom", zorder=12,
                                 path_effects=[pe.withSimplePatchShadow(offset=(3, -3), shadow_rgbFace="#000000", alpha=0.6),
                                               pe.withStroke(linewidth=6, foreground=to_rgba("#06090C", 0.5 * hero))]),
                   0.9)
        _fit_width(hud, hud.text(hx, y - 10 * S, small, fontsize=_pt(28 * S), color=to_rgba("#F2C14E", hero),
                                 ha="center", va="top", zorder=12, family=_SANS, fontweight="bold",
                                 path_effects=SHADOW), 0.92)
    chip_a = 1.0 - hero
    if chip_a > 0.01 and not vertical:
        hud.text(46 * S, FH - 52 * S, chip, fontsize=_pt(34 * S), color=to_rgba("#FFFFFF", chip_a), ha="left", va="center",
                 zorder=12, path_effects=SHADOW)


def _hero_x(beat, FW, FH, y):
    """Where the big date goes along the top: the centre unless the action is there (troops, tags, areas)."""
    view = beat.get("camera_bbox")
    if not view:
        return FW / 2
    from engine.geo import fit_aspect
    v = fit_aspect(view)
    pts = [c["coordinates"] for c in beat.get("corps", [])]
    pts += [c["coordinates"] for c in beat.get("cues", []) if c.get("coordinates")]
    for vec in beat.get("vectors", []):
        pts += vec.get("coordinates", [])
    for c in beat.get("cues", []):
        if c.get("area"):
            pts += c["area"][::max(1, len(c["area"]) // 40)]
    px = [((x - v[0]) / (v[2] - v[0]) * FW, (yy - v[1]) / (v[3] - v[1]) * FH) for x, yy in pts]
    best, score = FW / 2, None
    for cx in (FW / 2, FW * 0.30, FW * 0.70):
        n = sum(1 for x, yy in px if abs(x - cx) < 360 and yy > y - 170)
        if score is None or n < score - 0.5:
            best, score = cx, n
    return best


def _captions(hud, beat, FW, FH):
    """Burned-in captions: a short phrase at a time, the word being spoken lit in gold."""
    words = beat.get("_words") or []
    since = beat.get("_since")
    if not words or since is None or since >= 1e8:
        return
    now = since - beat.get("_narr_start", 0.0)
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(" ".join(x[2] for x in cur)) > 34 or re.search(r"[.,;:?!]$", w[2]):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    show = None
    for g in groups:
        if g[0][0] - 0.05 <= now <= g[-1][1] + 0.25:
            show = g
    if show is None:
        return
    S = FH / 1080.0
    fs = _pt(46 * S)
    # lay the words out left to right, measured, centred
    r = hud.figure.canvas.get_renderer()
    arts, widths = [], []
    for w in show:
        lit = w[0] <= now + 0.02
        cur_word = w[0] <= now < w[1] + 0.08
        txt = hud.text(0, 0, w[2], fontsize=fs, color="#F2C14E" if cur_word else ("#FFFFFF" if lit else "#E6E2DA"),
                       ha="left", va="baseline", fontweight="bold", family=_SANS, zorder=13, path_effects=SHADOW)
        arts.append(txt)
        widths.append(txt.get_window_extent(r).width)
    space = 14 * S
    total = sum(widths) + space * (len(widths) - 1)
    x = FW / 2 - total / 2
    for txt, w_ in zip(arts, widths):
        txt.set_position((x, 70 * S))
        x += w_ + space


# ------------------------------------------------------------------ sound: a soft pop or whoosh on each element
def sound_events(beat):
    """(effect id, seconds into the beat, gain, pan) for each cue element (engine/sound_design.py)."""
    ev = []
    view = beat.get("camera_bbox")
    for c in beat.get("cues", []):
        at = c.get("_at")
        if at is None:
            continue
        pan = 0.0
        xy = c.get("coordinates")
        if xy and view:
            pan = max(-1.0, min(1.0, ((xy[0] - view[0]) / max(1e-6, view[2] - view[0])) * 2 - 1))
        cue = {"tag": "ui_pop", "ring": "ui_pop", "measure": "ui_pop", "note": "ui_pop", "ratio": "ui_pop",
               "number": "ui_hit", "flash": "ui_hit", "fill": "whoosh_1", "morph": "whoosh_2", "gauge": "ui_pop",
               "window": "whoosh_2", "blip": "ui_pop", "planes": "ui_pop", "ledger": "ui_pop",
               "compare": "whoosh_1", "hull": "ui_pop", "swim": "splash_heavy"}.get(c["type"])
        cue = c.get("sfx", cue)                           # a cue may name its own library effect
        if c["type"] == "measure" and c.get("style") == "morse":
            cue = "morse_radio"
        if cue:
            ev.append((cue, at, float(c.get("sfx_gain", 0.55 if cue == "ui_pop" else 0.7)), pan))
        for f in c.get("fates", []):                     # the ledger: a soft sound as each ship's fate lands
            if f.get("_at") is not None:
                ev.append(({"sink": "whoosh_2", "beach": "whoosh_1", "restore": "whoosh_1"}.get(f["fate"], "ui_pop"),
                           f["_at"], 0.4, 0.0))
    return ev


def make_ui_sfx(sfx_dir):
    """Two small interface sounds, code-made: a soft pop for tags and notes, a low hit for big numbers."""
    from engine.sfx_synth import save_wav, _t, _filt, _reverb, RNG
    os.makedirs(sfx_dir, exist_ok=True)
    t = _t(0.18)
    pop = np.sin(2 * np.pi * (520 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 28)
    pop += 0.25 * _filt(RNG.normal(0, 1, len(t)), "band", [2000, 6000]) * np.exp(-t * 90)
    save_wav(os.path.join(sfx_dir, "ui_pop.wav"), _reverb(pop * 0.6, 0.6, 0.15))
    t = _t(1.4)
    hit = np.sin(2 * np.pi * (48 + 60 * np.exp(-t * 9)) * t) * np.exp(-t * 3.2)
    hit += 0.3 * _filt(RNG.normal(0, 1, len(t)), "low", 900) * np.exp(-t * 14)
    save_wav(os.path.join(sfx_dir, "ui_hit.wav"), _reverb(hit * 0.9, 1.4, 0.25))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "words":
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        make_words(sys.argv[2], force="--force" in sys.argv)
    else:
        print("usage: python engine/explainer.py words <slug> [--force]")
