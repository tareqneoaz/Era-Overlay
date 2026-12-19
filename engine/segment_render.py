"""One segment of a film, drawn and mixed exactly as the full build does it (workflow Gate 3b pilot and Gate 3c
segment previews; brand/PRODUCTION_WORKFLOW.md). Nothing outside the segment is drawn; the segment's first scene
still moves in from the scene before it, as it will in the film.

    python engine/segment_render.py --project <slug> --beats 17-25 --music <segment score> [--fps 60] [--workers 4]
    python engine/segment_render.py --project <slug> --beats 17-25 --fps 24 --preview      # quick look

Sound: the film's own mix (engine/sound_design.build_soundtrack: the owner's recorded lines, read only; the
effects library on every motion event; punchy scene changes; ducking; -14 LUFS). The score is the approved
score's part for this segment (music_gen --sample <section>, which starts where the segment starts); story meta
"music" must already carry the owner's approval.
Output: projects/<slug>/previews/segment_<first>-<last>.mp4
"""
import argparse
import copy
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import build_full_video as B                                     # noqa: E402
from engine.sound_design import build_soundtrack, master_loudness  # noqa: E402
from engine.timeline import LEAD_IN                              # noqa: E402


def _range(spec, n):
    if "-" in spec:
        a, b = spec.split("-")
        return list(range(int(a), int(b) + 1))
    return sorted(int(x) for x in spec.split(","))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--beats", required=True, help="0-based beat indices: '17-25' or '3,4,5'")
    ap.add_argument("--music", help="this segment's part of the approved score (defaults to meta.music.path)")
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--preview", action="store_true", help="half-size frames encoded fast (a quick look only)")
    ap.add_argument("--sound-only", action="store_true", help="mix the sound again onto the segment already drawn")
    ap.add_argument("--stems", action="store_true",
                    help="for the film join: keep the score running across the segment's edges (it fades in only "
                         "at the film's start), add 1.5 s of score after the end and save the score and the rest "
                         "as stems (audio/segment_<tag>_music.npy / _rest.npy) so the join can crossfade the score")
    a = ap.parse_args()
    slug = a.project
    proj = os.path.join("projects", slug)
    with open(os.path.join(proj, "story.json"), encoding="utf-8") as f:
        story = json.load(f)
    idx = _range(a.beats, len(story["beats"]))
    clips_dir = os.path.join(proj, "clips")
    os.makedirs(clips_dir, exist_ok=True)

    B.generate_all_sfx(slug)                      # the film's effects folder, as the full build makes it
    tag = f"{idx[0]}-{idx[-1]}"
    silent = os.path.join(clips_dir, f"segment_{tag}_picture.mp4")
    if not (a.sound_only and os.path.exists(silent)):
        draw(slug, idx, a, story, clips_dir, tag, silent)
    mix(slug, idx, a, story, silent, tag, proj)


def draw(slug, idx, a, story, clips_dir, tag, silent):
    plans = {i: B.beat_plan(slug, i, a.fps) for i in idx}
    tasks = [(slug, i, a.fps, -1, 0) for i in idx]
    for i in idx:
        n = plans[i]["n_draw"]
        tasks += [(slug, i, a.fps, k, min(k + B.CHUNK_FRAMES, n)) for k in range(0, n, B.CHUNK_FRAMES)]
    print(f"[Segment] drawing {sum(plans[i]['n_draw'] for i in idx)} frames for scenes "
          f"{[story['beats'][i]['beat_id'] for i in idx]} at {a.fps} fps with {a.workers} workers", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(B.render_frames_chunk, tasks))
        clips = list(pool.map(B.encode_beat_clip, [(slug, i, a.fps) for i in idx]))
    lst = os.path.join(clips_dir, f"segment_{tag}.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in clips)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent],
                   check=True)


def attach_narration(slug, sub):
    """Every narrated scene gets its voice file before the mix. A story written by research/build_story.py has no
    `vo_file` (only a full build stores it), and a segment mixed without one came out with music and effects only
    (Thermopylae pilot, 19 Dec 2026). With `meta.voice: "import"` the owner's locked take is used (voice lock checked);
    a narrated scene still without a voice stops the mix instead of leaving it silent."""
    proj_dir = os.path.join("projects", slug)
    vo_dir = os.path.join(proj_dir, "audio", "vo")
    os.makedirs(vo_dir, exist_ok=True)
    if sub["meta"].get("voice", "import") == "import":
        from engine import voice_lock
        voice_lock.snapshot_owner_take(proj_dir)
        voice_lock.check_owner_take(proj_dir)
        import_dir = os.path.join(proj_dir, "audio", "import")
        for b in sub["beats"]:
            if b.get("narration_text", "").strip() and not (b.get("vo_file") and os.path.exists(b["vo_file"])):
                src = B.find_import_clip(import_dir, B.scene_clip_names(b["beat_id"]))
                if src:
                    out = os.path.join(vo_dir, f"beat_{b['beat_id']:03d}.mp3")
                    B.import_clip(src, out)
                    b["vo_file"] = out
                    print(f"[Segment] scene {b['beat_id']}: narration {os.path.basename(src)}", flush=True)
    silent = [b["beat_id"] for b in sub["beats"] if b.get("narration_text", "").strip()
              and not (b.get("vo_file") and os.path.exists(b["vo_file"]))]
    if silent:
        raise SystemExit(f"[Segment] no narration file for scenes {silent}: run the full build's voiceover step "
                         f"or save the recordings in audio/import")


def mix(slug, idx, a, story, silent, tag, proj):
    # The film's own mix for these scenes only
    B.prepare_story(story)
    sub = copy.deepcopy(story)
    sub["beats"] = [sub["beats"][i] for i in idx]
    attach_narration(slug, sub)
    if a.music:
        sub["meta"]["music"] = dict(sub["meta"].get("music") or {}, path=a.music)

    def travels(p, q):
        wa, wb = p[2] - p[0], q[2] - q[0]
        return abs(wa - wb) / max(wa, wb) > 0.10 or max(abs(p[0] - q[0]), abs(p[2] - q[2])) / max(wa, wb) > 0.10
    moving = {k for k, i in enumerate(idx)
              if travels(B.previous_state(story, i)["camera_bbox"], story["beats"][i]["camera_bbox"])}
    wav = os.path.join(proj, "audio", f"segment_{tag}.wav")
    edges = dict(music_edges=(idx[0] == 0, False), tail_sec=1.5,
                 stems=os.path.join(proj, "audio", f"segment_{tag}")) if a.stems else {}
    build_soundtrack(slug, sub, wav, moving_beats=moving, vo_offset=LEAD_IN if story.get("_timeline") else 0.0,
                     **edges)
    os.makedirs(os.path.join(proj, "previews"), exist_ok=True)
    out = os.path.join(proj, "previews", f"segment_{tag}{'_preview' if a.preview else ''}.mp4")
    vf = ["-vf", "scale=960:540"] if a.preview else []
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", *vf,
                    "-af", master_loudness(wav) + ",afade=t=in:d=0.03", "-ar", "48000", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "28" if a.preview else "18", "-preset", "veryfast" if a.preview else "medium",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    print(f"[Segment] {out}", flush=True)


if __name__ == "__main__":
    main()
