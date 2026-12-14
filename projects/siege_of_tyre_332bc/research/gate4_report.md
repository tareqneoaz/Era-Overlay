# Siege of Tyre: Gate 4 rough-cut audit (14 Dec 2026)

`output_master.mp4`, 1920x1080, 60 fps, 6:44.1 (404.1 s): seven segments (26.8 + 49.1 + 42.3 + 52.4 + 59.7 + 59.4 +
98.4 s) plus a 16 s end card, joined frame-exact by `research/rough_cut.py`; the sound laid again from the segments'
stems with the score crossfaded 1.5 s at every join.

| Check | Result |
|---|---|
| Loudness | -14.1 LUFS integrated, LRA 3.0 LU (target -14) |
| True peak | -1.6 dBTP (limit -1). The first join measured -0.9 dBTP: the AAC encode adds about 0.9 dB over the limiter, so the final pass now aims at -1.5 dBTP with a -2 dBFS limiter |
| Music gaps | none below -45 dB for 0.4 s anywhere in the film; the only quiet is the score's own 3 s fade at the very end of the end card. Each score part was gap-checked at -40 dB before use: `sample_2` (2.0 s of silence at its start) and `sample_6` (five 0.5 s holes as its drum hits died away) were patched, see `research/music.json` "fixes" |
| Voice lock | all 12 files in `audio/import` identical to `audio/import_orig` (01-07, full, shorts, short_1-3) |
| Motion | no frozen picture (ffmpeg freezedetect, 2.5 s at noise 0.0008: no hits) |
| Joins | the clock card at every join checked frame by frame: no stray date (see below) |
| Segments | each -13.9 to -14.1 LUFS, no gaps; frames checked from every segment |

## Fixed during the audit

1. **A placeholder date flashed at every join.** The first 10 frames (1/6 s) of each scene showed "1 January 1900 ·
   12:00 a.m." in the clock card: a scene's own line ("332 BC") applied only once its move had begun, and before that
   the card fell back to the placeholder date behind it. `engine/timeline.py` now keeps the previous scene's own line
   until then. The first 32 frames of all seven segments were drawn again with the fixed engine (they match the
   existing frames at 39-54 dB PSNR elsewhere) and patched into the segment pictures; the segments' sound was mixed
   again and the film rejoined.
2. **Segment 7: a headless white line over the land.** The "army marches on" arrow ran along the edge of the view and
   out of the bottom; it now runs inside the view, ends in its head and reads "on toward Egypt" (`[A]` 2.25.4-2.26.1).
3. **Segment 7: Thermopylae band with straight, boxed edges.** The band was simplified to 18 points when saved; it is
   now kept smooth (38 points) and tapers over 30% of its length at each end (about 37 km², `FACTS.md`).
4. **True peak** (above).

## Not verified / provisional

- The 332 BC coastline, sand bank and causeway line stay an approximate reconstruction until the owner can send
  Marriner et al. 2007 / Brocard et al. 2024 in full (said in the description).
- Fonts: the container has no Garamond / Segoe UI; matplotlib's fallbacks were used, as in the approved pilot.
- Segment 1 was drawn before the chart's edge fix (`_rim`); its views stay inside the drawn grid, so the fix does not
  show there.
