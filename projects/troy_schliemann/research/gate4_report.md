# Troy: Gate 4 rough-cut audit (20 Dec 2026)

`output_master.mp4`, 1920x1080, 60 fps, 7:11.3 (431.3 s): seven segments (40.7 + 62.0 + 67.4 + 66.2 + 59.5 + 76.1 +
59.4 s, the last with the 18 s end-screen hold) joined frame-exact by `research/rough_cut.py`; the sound laid again
from the segments' stems with the score crossfaded 1.5 s at every join. Approved by the owner: "Approve rough cut"
(DIRECTIONS #101). The motion, voice and effects audits below were measured after that approval, before packaging;
none changed the film.

| Check | Result |
|---|---|
| Loudness | -14.0 LUFS integrated, LRA 3.4 LU (target -14) |
| True peak | -2.0 dBFS |
| Music gaps | none (silencedetect -50 dB, 1 s); every score part gap-checked before use; segment 7's part fades out only under the end screen |
| Voice lock | `audio/import` identical to `audio/import_orig` (hook, 01-06, full); the only change from the locked take is the owner-approved Pınarbaşı line (#100), old files kept in `audio/import_superseded_five_km/` |
| Transcript | ElevenLabs speech-to-text of the whole film against the script: all 985 words; only "north-west" heard as "northwest" |
| Motion | 5 frames/s, mean change per frame: no stretch over 4 s below 0.25 except the last 4.8 s of the end-screen hold (the hold is 18 s for YouTube's end screen; the camera pulls back slowly through it) |
| Effects | every effect in the script's sound column is in the mix at its word; segment 7 has a faint surf on "The bay" where the script listed wind (kept: the old bay flashes up on screen there); `ui_hit` added on "hoard" |
| Joins | frames 0.3 s before to 4 s after every join checked, and the date chip frame by frame |
| Phone check | 28 stills across the film at 640x360 |

## Fixed during the audit (before sending)

1. **Section scenes flickered at two joins (2:50, 3:56).** The new scene's section faded in from nothing while the
   previous one faded out, so the satellite photo showed through for about half a second. `mound_section` key
   `cut_in: true` (segments 4 and 5) draws the continuing section at full strength from the first frame, with the
   previous scene's section fading out on top: only what changes (the July 1872 list) crossfades.
2. **A wrong date flashed for 0.1 s at three joins** ("TODAY", "1858", "MAY 1872"): before the move the chip showed
   the previous scene's own date, not the last date it had stepped to. `engine/timeline.py` now keeps the previous
   scene's last `hero_steps` label until the move begins. Segments 3-5 drawn again; segments 1, 2, 6 and 7 were
   already right.

## Directions report (applicable lines of `brand/DIRECTIONS.md`)

| # | Direction | Met? | Where |
|---|---|---|---|
| 1, 27, 47-style waiver #99 | gates and the owner's yes | yes: treatment, ledger (#89), title (#88), thumbnails, script (#94), take (#95), music (#96), pilot (#97), segment 1 (#98); segments 2-5 and 7 under the owner's waiver (#99); rough cut (#101) | DIRECTIONS #88-#101 |
| 2 | voice never changed | yes: the take is the locked ElevenLabs take; one line regenerated at the owner's request (#100), never edited | voice lock, `voice_approval.json` "changes" |
| 3 | own structure | yes: opens inside the section on Schliemann's own words, no title card template; ends on the plain with the bay's last flash | segment 1, segment 7 |
| 4, 35 | own score (ElevenLabs Music) | yes: G minor clarinets, alto flute, small strings, struck metal (`research/music.json`) | #96 |
| 5 | every scene moves | yes (motion audit) | above |
| 28 | animated elements, boundary-marked areas | yes: Türkiye border draw-on, the bay's teal area, the lower town (approx.), the dig and the section's lit bands | segments 2, 7 |
| 29, 51 | effects realistic, under the voice | yes: library effects at fx_gain 0.55, ducked under speech | `story.json` meta |
| 32 | owner's words exactly | yes: title and DUG TOO DEEP as given | `youtube.json` |
| 49 | AI use answer | "No", as Thermopylae (the owner may override) | `youtube_upload.txt` |
| 70 | text written for the voice | yes: tone tags, planned pauses | `voice_eleven.py` |
| 74 | Era Overlay Narrator voice | yes | `voice_approval.json` |
| phone rules (CLAUDE.md) | text sized for 640x360 | yes on the stills; the section's sub-lines (27 px) are the smallest map text | stills |

## Not verified / provisional

- Pınarbaşı's distance: `[W]` Troy says about 5 km; the film now says about ten kilometres from OpenStreetMap (village
  ~8 km, Ballı Dağ mound ~10 km). No distance is lettered on screen.
- The lower town's outline, the Troy VI wall line and the trench line in plan are approximate (said in the description).
- Fonts: matplotlib's fallbacks, as in the approved pilot.
