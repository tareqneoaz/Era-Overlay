# Era Overlay (@EraOverlay) — map-film studio

Makes the channel's history films: battles and campaigns animated on real maps, on their real clock, with
narration, music, sound effects, an opening title, an end card, thumbnails and the YouTube upload text.
Every picture is drawn by code from real map data (no stock footage, no AI images).

## What's where
| Folder / file | What it is |
|---|---|
| `CLAUDE.md` | The rulebook: look of the films, the 3-step accuracy checks, how the pipeline works. Claude reads it automatically. |
| `build_full_video.py` | Builds a whole film from a project folder with one command. |
| `engine/` | The drawing, sound, title, thumbnail and channel-art tools the build uses. |
| `projects/<film>/` | One folder per film: research, story, finished video, thumbnails, upload text. |
| `brand/` | Channel logo, banner, colours and the channel setup kit (`CHANNEL_METADATA.md`). |
| `.claude/commands/era-overlay.md` | The `/era-overlay` recipe Claude follows to make a new film. |
| `.claude/agents/` | Helper checkers: researcher, fact-checker, picture inspector. |

### Films so far
- `projects/gettysburg_1863/`: Battle of Gettysburg, hour by hour (8:59, final with opening, end card, thumbnails and upload kit).
- `projects/example_waterloo_1815/`: Battle of Waterloo, hour by hour (1:42 demo, final with opening, end card, thumbnails and upload kit).
- `projects/antietam_1862/`: Battle of Antietam, hour by hour (5:50). Real satellite map, dark-glass cards, bright armies, a cold-open hook before the title.
- `projects/fredericksburg_1862/`: Battle of Fredericksburg (5:50, satellite).
- `projects/india_pakistan_1971/`: India–Pakistan War of 1971, two fronts (5:46, NASA satellite, portrait cards).
- `projects/kargil_1999/`: Kargil War 1999, day by day (5:31; NASA + 10 m Sentinel-2 satellite close-ups, Line of Control, portrait cards, the new trailer-style sound).
- `projects/missionary_ridge_1863/`: Missionary Ridge, hour by hour (5:40; slate satellite grade, computed blind ground and ridge profile, phone type scale, audited titles and thumbnails, three native vertical Shorts in `shorts/`: hook, moment and a seamless loop).

### Two map looks
- **Classic parchment** (Gettysburg, Waterloo): works anywhere in the world.
- **Satellite** (Antietam): real US government aerial photos, so it works for battles in the United States. Turned on with `"map_style": "satellite"` in the story.
- **Satellite outside the US** (1971, Kargil): NASA imagery for wide views plus sharp Copernicus Sentinel-2 photos for close-ups (`"satellite_source": "nasa"` and `"sentinel"`).

### Sound
The default "punchy" sound (chosen in an A/B test): a deep boom on every scene change, a moment of silence before the biggest hits, a soft clock-tick pulse under the narration and music that builds through battles. `"sound_style": "classic"` gives the older, quieter mix.

## Making a film (Windows)
Everything runs with the project's own Python, never plain `python` (that opens the Microsoft Store):

```bash
.venv\Scripts\python.exe build_full_video.py --project gettysburg_1863
```

Useful extras: `--resume` continues a build that stopped (keeps the frames already drawn), `--beats 6,7` redraws only
those scenes, and `--sound-only` puts a new soundtrack on a finished film in a few minutes.

Or ask Claude in this folder: `/era-overlay Make "The Battle of Antietam, Hour by Hour"`. Claude researches, checks the
facts, previews key frames, builds the film (40–120 minutes), checks the result and hands you the files.

### Results in each film folder
- `output_master.mp4`: the finished video
- `thumb_A.png`, `thumb_B.png`: two thumbnails for YouTube "Test & Compare"
- `youtube_upload.txt`: title, description with chapters, tags, pinned comment, Studio settings and end-screen time

### Channel art
```bash
.venv\Scripts\python.exe engine/brand_gen.py
```
Remakes `brand/logo_800x800.png` and `brand/banner_2560x1440.png`.

## First-time setup (already done on this PC)
1. Python virtual environment in `.venv` with `requirements.txt` installed:
   `.venv\Scripts\python.exe -m pip install -r requirements.txt`
2. FFmpeg installed (`winget install Gyan.FFmpeg`).
3. Optional: an `ELEVENLABS_API_KEY` for a different narrator voice (the free Microsoft voice is the default).
