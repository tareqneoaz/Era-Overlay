#!/usr/bin/env python3
"""Upload kit for Troy: youtube_upload.txt from research/youtube.json (Gate 5 draft).

The film was joined from segments (research/rough_cut.py), with no opening, hook or closing card, so chapter times
come straight from the beat durations in story.json, and the end screen starts on the film's own "UP NEXT" frame
(beat 6, endframe cue at 39.8 s of narration). Run: python projects/troy_schliemann/research/upload_kit.py
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LEAD_IN = 1.6


def t(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def main():
    yt = json.load(open(os.path.join(HERE, "youtube.json")))
    story = json.load(open(os.path.join(PROJ, "story.json")))
    durs = [float(b["duration_sec"]) for b in story["beats"]]
    starts = [sum(durs[:k]) for k in range(len(durs))]
    film = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                          "csv=p=0", os.path.join(PROJ, "output_master.mp4")]).decode())
    end_cue = next(c["at"] for c in story["beats"][-1]["cues"] if c.get("type") == "endframe")
    es = starts[-1] + LEAD_IN + float(end_cue)
    chapters = [f"0:00 {yt['chapter_intro']}"] + [f"{t(starts[i])} {label}" for i, label in yt["chapters"]]
    desc = "\n".join([yt["description_top"], "", "CHAPTERS", *chapters, "",
                      "HOW THIS FILM IS MADE / NOTES", story["meta"]["loss_note"], yt["made_with"], "", "SOURCES", *yt["sources"], "",
                      " ".join(yt["hashtags"])])
    tags = ", ".join(yt["tags"])
    title = yt["titles"][0]
    txt = f"""====================================================================
ERA OVERLAY (@EraOverlay) - YOUTUBE UPLOAD PACKAGE: TROY
====================================================================

1. TITLE ({len(title)} characters; the owner's, exactly)
   {title}

2. DESCRIPTION (copy everything between the lines; {len(desc)} of 5000 characters)
--------------------------------------------------------------------
{desc}
--------------------------------------------------------------------

3. TAGS (paste into the Tags box; {len(tags)} of 500 characters)
{tags}

4. PINNED COMMENT (post and pin right after publishing)
{yt["pinned_comment"]}

5. YOUTUBE STUDIO SETTINGS
   - Thumbnails (words "{yt["thumbnail_text"]}", all under the one title): Test & Compare takes at most three, so run
     two rounds. Round 1: upload thumb_A.png, then add thumb_B.png and thumb_C.png under "Test & Compare" as a
     THUMBNAIL test. Round 2, once YouTube names a winner: a new test of that winner against thumb_D.png (the
     owner's own design, added 20 Dec 2026).
   - Category: {yt["category"]}.  Language: English.  Audience: not made for kids.
   - "AI use" (altered or synthetic content): {yt["ai_use"]}
   - Video chapters: on (automatic from the timestamps in the description).
   - End screen: start it at {t(es)} (film ends {t(film)}; {film - es:.0f} s). Drag the video element exactly over the
     framed UP NEXT panel on the left over the Aegean (the Thermopylae film, or "best for viewer"), and the
     Subscribe element on the right, clear of the TROY tag.
   - Playlist: "{yt["playlist"]}"
"""
    out = os.path.join(PROJ, "youtube_upload.txt")
    open(out, "w", encoding="utf-8").write(txt)
    print(f"[Upload Kit] {out}: description {len(desc)} chars, end screen {t(es)}-{t(film)}")


if __name__ == "__main__":
    main()
