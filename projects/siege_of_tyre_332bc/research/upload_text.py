"""Write youtube_upload.txt for the Siege of Tyre from research/youtube.json, story.json and the rendered segments.

The film is joined from seven segments (research/rough_cut.py), one scene each, so chapter times come from the
segment files (previews/segment_k-k.mp4) and the end card follows the last scene. The end card has a framed panel
on the right for the playlist (later the Thermopylae video) and a marked place for Subscribe on the left.
Run: python projects/siege_of_tyre_332bc/research/upload_text.py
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
        cum.append(cum[-1] + dur(os.path.join(PROJ, "previews", f"segment_{i}-{i}.mp4")))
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
Siege of Tyre, 332 BC, {fmt(film_end + END_SEC)} including the end card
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
   - Thumbnails: upload thumb_A.png, then add the other options under "Test & Compare" (a thumbnail test under the
     one title; all carry the owner's words "SEA TO SAND").
   - Category: {yt.get("category", "Education")}.  Language: English.  Audience: not made for kids.
   - "AI use": No (owner, 13 Dec 2026). The visuals are code-drawn maps over unaltered satellite imagery; no real
     person is shown or voiced; no realistic scene is generated; the AI-made score is background music. The
     description still says the narration is a synthetic voice and the score is made with ElevenLabs Music.
   - Video chapters: on (automatic from the timestamps in the description).
   - End screen: start it at {fmt(es)} and let it run to the end ({int(film_end + END_SEC - es)} s). Put the playlist element
     ("{yt.get("playlist", "")}") exactly over the framed panel on the right, under NEXT: THERMOPYLAE, and the
     Subscribe element on the circle on the left. Once the Thermopylae film is live, swap the playlist element for
     that video.
   - Playlist: {yt.get("playlist", "")}.
"""
    path = os.path.join(PROJ, "youtube_upload.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print(path)
    print("\n".join(f"{t} {label}" for t, label in chapters))


if __name__ == "__main__":
    main()
