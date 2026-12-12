# Pearl Harbor 1941 (hybrid look): Gate 4 rough cut report (12 Dec 2026)

Master: `output_master.mp4`, 1920x1080, 60 fps, H.264 + AAC 256k, **11:43** (703.0 s: the film 11:27, then a 16 s
end card). Segments 5-8 were designed, checked and rendered without previews under direction #47 ("no need to show
me. just complete full video as per our plan"); segments 1-4 are the owner-approved renders (#43-#46).

## Audits

| Audit | Result |
|---|---|
| Loudness | -14.1 LUFS integrated, LRA 5.1 LU, true peak -1.3 dBTP |
| Voice | every narration file identical to the owner's take (`audio/import` = `audio/import_orig`, VOICE_OK) |
| Music | no gap: the score crossfades over 1.5 s at every join (see below). The only silence is the end card's last 2.9 s, where the score's last note fades out. In the pauses between the narrator's sentences the ducked score sits at about -42 to -48 dB, exactly as in the approved segment previews. The score is this film's own (music.json samples 0-8), not a previous film's |
| Joins | 8 joins, score level through each join -23 to -39 dB (no dip under -40 dB), no click (20 ms edges on voice and effects) |
| Motion | frames at 10 fps, caption band excluded: 81.6% of frames move; 2 stretches over 4 s, both in owner-approved segments: 2:31.7-2:35.9 (4.2 s, segment 2, the dimmed question "less willing, or less able?") and 3:56.2-4:01.0 (4.8 s, segment 3, the wide Oahu view on "The danger had been discussed"). Fixed: segment 6 (4.9 s and 4.5 s on the carrier map) and segment 7 (6.5, 6.6 and 7.2 s in the salvage ledger) now have camera moves on the spoken words |
| Effects | every effect named in the three-column script plays in its scene (`fx_audit`: 0 missing; the time-jump whooshes of scenes 3 and 42 come from the camera move) |
| Phone | 16 frames across the film at 640x360: hero dates, captions, tags, numbers and the ledger read; the end card's UP NEXT panel is clear |

## The join's sound (fixed in this gate)
Each segment was mixed as a whole film would be, so its score faded in over its first second and out over its last
3.5 s. Joined plainly, that left a one-second dip of 20-30 dB in the music at every join, against direction #9
("should not have a sound break"). The segments are now mixed again as stems (`research/segment_stems.py`: the score
runs across the edges and 1.5 s past the end), and `research/rough_cut.py` lays them on one timeline, crossfading
the score at each join and into the end card's note, then one glue compressor and two-pass loudness for the whole
film. Engine: `engine/sound_design.build_soundtrack(music_edges, tail_sec, stems)`, `engine/segment_render.py --stems`.

## Directions report (`brand/DIRECTIONS.md`)
| # | Direction | Met | Where |
|---|---|---|---|
| 40 | Hybrid look; script fixes F1-F5; existing take read only | yes | `research/build_story.py`, VOICE_OK |
| 43-46 | Segments 1-4 as approved | yes, unchanged renders | `previews/segment_0-2.mp4` ... `segment_18-26.mp4` |
| 47 | Finish without previews | yes; previews waived, all checks run | this report |
| 8 | Opening and ending from the film's own story | yes: opens in motion over the burning row; ends on "That calculation failed." over Japan's reach and the US, then the quiet end card | frames 5 s, 694 s |
| 9 | Music never breaks | yes (joins crossfaded) | above |
| 11, 16 | Highlight the area the story points at; 2-5 country highlights; no flags | yes: China, Indochina, Indonesia, Japan's reach, the United States; border and tint only | segments 2, 8 |
| 13, 23 | Phone first, type scale | yes | phone frames |
| 15 | Symbols animated in real seconds | yes: flights, flak, fires, ships under way, work boats | segments 1, 4-7 |
| 17, 20 | Owner's Charon take, word-checked | yes | `audio/import_orig` |
| 22 | Punchy mix | yes | `meta.sound_style` |
| 24 | Satellite map, no mascots, props or AI images | yes | all frames |
| 26 | Numbers sourced; ranges where sources disagree; "about" on estimates | yes (49-68 civilians; Japanese dead 64 with the range in the description) | `research/FACTS.md`, `youtube_upload.txt` |
| 18, 19 | Thumbnails: the owner's text "What Japan Missed" exactly; 2-3 designs; no AI images | yes: A/B/C from the film's own frames | `thumb_A/B/C.png` |
| 21 | Three Shorts, every line in the owner's voice | not yet: Gate 5 (the loop lines are in the take) | - |

## Not done or not verified
- Shorts (Gate 5) are not made yet.
- Deviations from the script: no Europe view for Germany and Italy's declarations (a number card "11 December 1941"
  instead); Japan's reach is shown as Japan, Korea and Taiwan only (occupied China and Indochina are not shaded,
  said in the description); no West Virginia photograph (the hybrid film has no photo cards).
- Built in the cloud with stand-in fonts (EB Garamond, DejaVu Sans); a rebuild on the PC uses the real fonts.
