"""Write youtube_upload.txt for Pearl Harbor v2 from research/youtube.json, story.json and the rendered clips.

The film is joined from segments (research/rough_cut.py), so chapter times come from the per-beat clips
(clips/clip_NNN.mp4) and the end card follows the last scene. The end card has only the framed UP NEXT panel,
centred (no Subscribe button is drawn), so the end-screen line is written here rather than by the build.
Run: python projects/pearl_harbor_1941_v2/research/upload_text.py
"""
import json
import os
import subprocess

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
END_SEC = 16.0


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]))


def fmt(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def main():
    yt = json.load(open(os.path.join(PROJ, "research", "youtube.json"), encoding="utf-8"))
    story = json.load(open(os.path.join(PROJ, "story.json"), encoding="utf-8"))
    n = len(story["beats"])
    cum = [0.0]
    for i in range(n):
        cum.append(cum[-1] + dur(os.path.join(PROJ, "clips", f"clip_{i:03d}.mp4")))
    film_end = cum[-1]
    chapters = [("0:00", yt["chapter_intro"])] + [(fmt(cum[i]), label) for i, label in yt["chapters"]]
    chapters.append((fmt(film_end), yt.get("chapter_outro", "End")))
    starts = [cum[0]] + [cum[i] for i, _ in yt["chapters"]] + [film_end]
    short = [b - a for a, b in zip(starts, starts[1:]) if b - a < 10]
    assert not short, f"chapter shorter than 10 s: {short}"
    title = yt["titles"][0]
    tags = ", ".join(yt["tags"])
    assert len(tags) <= 500
    es = film_end + 1.2                       # the panel is fully up after the 1.2 s crossfade
    note = story["meta"].get("loss_note", "")
    out = f"""====================================================================
ERA OVERLAY (@EraOverlay) — YOUTUBE UPLOAD PACKAGE
Pearl Harbor 1941 (v2), {fmt(film_end + END_SEC)} including the end card
====================================================================

1. TITLE (the owner's title, exactly as given)
   {title}   ({len(title)} characters)

2. DESCRIPTION (copy everything between the lines)
--------------------------------------------------------------------
{yt["description_top"]}

CHAPTERS
""" + "\n".join(f"{t} {label}" for t, label in chapters) + f"""

{yt["description_body"]}

HOW THIS FILM IS MADE / NOTES
{note} The narration is the channel's own recording, made with a synthetic voice (Google AI Studio). Music: an original score made for this film with ElevenLabs Music.

SOURCES
""" + "\n".join(yt["sources"]) + f"""

{" ".join(yt["hashtags"])}
--------------------------------------------------------------------

3. TAGS (paste into the Tags box; {len(tags)} of 500 characters)
{tags}

4. PINNED COMMENT (post and pin right after publishing)
{yt["pinned_comment"]}

5. YOUTUBE STUDIO SETTINGS
   - Thumbnails: upload thumb_A.png, then add thumb_B.png and thumb_C.png under "Test & Compare"
     (a thumbnail test under the one title; all three carry the owner's words "What Japan Missed").
   - Category: {yt.get("category", "Education")}.  Language: English.  Audience: not made for kids.
   - "AI use" ("Was AI used to generate or edit your content..."): No. None of the four cases applies: no real
     person is shown or made to say anything (the narrator is the channel's own synthetic voice, not anyone's
     likeness); no footage of a real event or place is altered by AI (maps and animation are drawn by code over
     unaltered satellite imagery and archival photographs); no realistic-looking scene is generated (an animated
     map); the AI-made score is background music, not the focus. The description still says the narration is a
     synthetic voice and the score is made with ElevenLabs Music (owner, 12 Dec 2026).
   - Video chapters: on (automatic from the timestamps in the description).
   - End screen: start it at {fmt(es)} and let it run to the end ({int(film_end + END_SEC - es)} s). Drag the video element
     (best for viewer) exactly over the framed UP NEXT panel in the centre of the screen. No Subscribe button is
     drawn on this card; if you add YouTube's Subscribe element, put it in the empty ocean to the left of the panel.
   - Playlist: {yt.get("playlist", "")}.
"""
    path = os.path.join(PROJ, "youtube_upload.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print(path)
    print("\n".join(f"{t} {label}" for t, label in chapters))


if __name__ == "__main__":
    main()
