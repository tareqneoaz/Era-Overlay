# Film log: final results and the owner's decisions (permanent record)

This file is the channel's memory. It does **not** depend on the video files: `output_master.mp4`, Shorts, clips,
frames and audio may be deleted to free disk space at any time. A missing video never means a film was not made or
that a decision is undone. Every film can be rebuilt from its `projects/<slug>/research/` scripts and `story.json`
(`build_full_video.py --project <slug>`; Shorts with `research/shorts.py`).

Small copies of each film's final thumbnails and its upload texts are kept in `brand/film_log/<slug>/`
(thumb_*.jpg at 640x360, youtube_upload.txt, shorts_upload.txt, title_audit.md where there is one).

**After every new film, or any change to a finished film's packaging:** add or update its entry below, and refresh
`brand/film_log/<slug>/`. Use the snippet at the end of this file.

## Standing decisions for every new film (owner's final choices, newest first)
- **Hybrid look for the next film (11 Dec 2026, "approved, use the hybrid look for the next film").** The living-motion library (`engine/motion_fx.py`) and the explainer layer (`engine/explainer.py`) together, every aircraft, hit, ship's fate, tag and number arriving on the owner's spoken word; clean screen with captions; one hero at a time; tilt on attack scenes. Rules: `brand/ANIMATION_STYLE.md` section 6 ("Hybrid look"); demo `projects/hybrid_demo`.
- **No template titles (7 Dec 2026).** "The intro and extro looks like template. So, you have to engineer something which would solve this problem." Every film's opening and closing are now drawn from its own story (`engine/signature.py`, the build default): the opening shows the whole story area with the film's routes, battles and places drawing on in order, a running date and the title placed where the map has room, then glides into scene 1; the closing recaps the routes and areas, pins the closing number to its place, and puts the call to action on the emptier side with "Up next" on the other (the upload kit says which). `meta.title_style: "classic"` only to rebuild an older film as published.
- **Dynamic music, never a sound break (6 Dec 2026).** "Background music should be dynamic. Should not have a sound break." The score runs continuously from the cold open to the end card and keeps moving with the story (quieter under the cold open, swell on the title, builds through battle scenes, gentle swells on calm scenes, lifts on climaxes); it never drops out: the trailer "suck-out" before booms only dips to about half, quote scenes go softer but stay audible (engine default in `engine/sound_design.py`).
- **Style engine kept up to date (6 Dec 2026).** `brand/ANIMATION_STYLE.md` holds every approved style. Claude picks the best-fit techniques for each new film from it, and adds or updates it with every new style the owner approves in a film (what, story keys, when to use and not, source film), before the film is logged here.
- **Highlight the focus area (6 Dec 2026).** The area the story is pointing at gets the gold draw-on highlight (the key one lifted), with limits from the sources (D-Day: the four beach sectors, Omaha lifted).
- **Army figures in solid colour (5 Dec 2026).** "Army's colour too white": soldier figures are drawn in the army colour with a thin dark outline, not a white one (engine default for aerial films, `unit_edge` in `engine/renderer.py`); arrows and war symbols keep their white edge.
- **Phone-first scenes (1 Dec 2026).** Most viewers watch on a phone: every scene is designed for 640x360 and 390x219, not a monitor (one idea per scene, close framing, large symbols and thick glowing lines, strong contrast, action clear of the HUD), and checked in `previews/phone_check.png` including mid-motion frames (`CLAUDE.md` §3, Phone-first scenes).
- **Locate sequence and animated war symbols (1 Dec 2026).** Whenever the film points to a place, the camera pulls out, the country's border glows on, then the camera zooms in on the place (beat `locate`). War symbols are animated in real seconds (waves of missiles/drones/jets with contrails, animated impacts, trails linking launch and target, ships with wakes, tanks with dust, smoke on hit ships), never sliding like a still picture.
- **War symbols to make the map feel alive (1 Dec 2026).** Missiles, drones, jets, warships, tankers and tanks as flat code-drawn silhouettes in the army colours (`engine/war_icons.py`; vector `icon`, beat `icons`), each standing for a reported event, with impact bursts on arrival. Not cartoons or 3D props. First used on `iran_war_2026`.
- **Country highlight in every film (1 Dec 2026).** The owner asked for the border draw-on animation of a reference Short (https://www.youtube.com/shorts/J23wym4IMmM) in this and all future films: the border of the country or area entering the story traces itself on in gold with a glow, flashes, then fills with a soft red tint (beat key `highlight`, `engine/highlight.py`). First used on `iran_war_2026` (Iran on Day 1, Lebanon on 2 March, Yemen on 28 March). **No flags** (owner's decision, 1 Dec 2026): border and tint only; the engine's flag fill stays unused.
- **Narrator voice: Charon (30 Nov 2026).** The owner records in Google AI Studio with `gemini-3.8-flash-tts`,
  voice **Charon**, so every film sounds like the same narrator. First used on `iran_war_2026`. Method that worked:
  the Style field holds the overall direction (`research/voice/style.txt`), and each scene in the text box starts with a
  short square-bracket tone tag (`[calm, warm documentary narrator, grave, quiet]`), which the model does not speak.
  A "Say in ...:" prefix in the text box was read aloud in tests. The take is checked and cut with
  `projects/iran_war_2026/research/split_voice.py` (offline faster-whisper).
- **Thumbnails with characters (29 Nov 2026).** Real people are welcome as a supporting element: licensed real
  photographs (PD, GODL, CC0 or CC BY only; never AI or cartoons) cut out along a hand-traced outline. They must
  **never block the map**: put them on a solid side panel beside the map, or over ground outside the story area
  (another country, the sea). The thumbnail script measures the key map pixels (arrows, shaded ground, glow)
  under a person or the words; the count must be about 0. Note "cut out and colour-adjusted" in the CC BY credit.
  The owner rejected the first version, where the leaders covered the map. Reference: `projects/russia_ukraine_war/research/thumbnail_faces.py`.
- **Title trio (Nov 2026).** The owner runs their own 4-stage title prompt (12-point matrix, kill below 11/12) and
  16-point thumbnail prompt and wants them applied literally. The usual result is a Test & Compare **title trio**
  from three different archetypes, each paired with its own thumbnail (thumb_A/B/C) that completes the title
  without repeating its words. AI image prompts from those templates are always replaced by code-drawn builds.
- **Own voiceover (Nov 2026).** The owner may voice a film in Google AI Studio (gemini-3.8-flash-tts) as one whole
  paste: cues only as angle-bracket tags; emotions in the Style field. The recording is always checked word by
  word against the script by transcript, and only the scenes that differ are re-recorded (`CLAUDE.md` §3).
- **Shorts (Nov 2026).** Three native vertical Shorts per film (hook, moment, loop), each linking to the full
  film. Use the suitable ideas from the `brand/STYLE_REFERENCE.md` backlog.
- **Sound (16 Nov 2026).** `"punchy"` trailer-style mix, chosen in an A/B test.
- **Phone-readable text (Nov 2026).** The type scale in `CLAUDE.md` §3. Text is checked at 640x360, and
  thumbnails at 168 px; text is never enlarged blindly.
- **Look.** Satellite map with a dark-glass HUD for modern and US films; parchment was only for the first films.
  No mascots, props, cartoon faces or AI images. Everything is drawn from data, or from real licensed photographs.
- **Memory limit.** The PC has 7.6 GB. Never build while another heavy render is running, and never stop the
  owner's other renders.

## Films

| Film (slug) | Length | Style | Final titles (A / B / C) | Thumbnails | Shorts |
|---|---|---|---|---|---|
| The Businessman Who Dug Through the Ruins of Troy (`troy_schliemann`) | 7:11 | the dig told inside a code-drawn section through the hill (`mound_section`: nine cities as bands, the cut deepening on the spoken words, the terrace plan, workers, a slip, counters and his tool list, lit bands and dated callouts) between real 10 m Sentinel-2 views of the plain with the bay of about 2500 BC painted back (Kayan 2023) and draining to today's coast; Türkiye locate with the border draw-on; public-domain portraits of Schliemann and Dörpfeld; quotes from his letters as titles; hero dates and a date chip; captions; the channel's designed ElevenLabs voice "Fireside"; its own ElevenLabs chamber score (G minor) per segment, crossfaded at every join | "The Businessman Who Dug Through the Ruins of Troy" (the owner's title, #88) | thumbnail test under the one title, the owner's words "DUG TOO DEEP": A the cut through nine cities · B zoom circle on the scar in the hill · C the hill in 1868 and cut, side by side (approved 19 Dec); round 2: the winner against D, the owner's own design (3D cut through the mound, Bangers title, oval portrait; added 20 Dec, #104) | hook "The Businessman Who Dug Through Troy" 40.7 s (the opening, ending on the title) and moment "Schliemann Dug Too Deep at Troy" 57.7 s (the nine cities, "He had dug too deep"), both from the film's own sound; no loop; approved 20 Dec (#103) |
| Battle of Thermopylae, 480 BC (`thermopylae_480bc`) | 7:52 | drawn chart over the real 10 m Sentinel-2 photo with the 480 BC sea painted back (Kraft et al. 1987) and fading to today's fields on a word; hoplite and Persian blocks on the old coast (drowning on the third day); cut-away cards (a drilled core, the pass in section, the spring rock building up); rivers and dated coasts drawn on with the line cue (480 BC, 1830, 1876, today); hero dates TODAY / 480 BC; captions; the channel's designed ElevenLabs voice "Fireside" (in place of the owner's recording, #71-#75); its own ElevenLabs score per segment, crossfaded at every join | "Battle of Thermopylae on the Map: Where Did the Sea Go?" (the owner's title) | thumbnail test under the one title, the owner's words "THE SEA WAS HERE": A zoom circle on the strip · B the coast walking away (480 BC, 1830, 1876, today) · C the buried pass in section | hook "Where Did the Sea Go?" 41 s (the opening, ending on the title) and moment "The Plain Is Only About 200 Years Old" 43 s (the coast steps), both from the film's own sound; no loop (it would need new narration); approved 19 Dec (#87) |
| Siege of Tyre, 332 BC (`siege_of_tyre_332bc`) | 6:44 | drawn sea chart for a whole film: the 332 BC coast and the island, the causeway growing and widening, galleys, the fire ship and its diagram card, walls that rise, burn and breach, sand drift; the real Sentinel-2 photo and OSM streets for "today"; Natural Earth for regional views (Issus, Cyprus, Thermopylae); hero dates stepping TODAY / 332 BC; the owner's Charon take; its own ElevenLabs score per segment, crossfaded at every join | "Siege of Tyre: How an Island Became Mainland" (the owner's title) | thumbnail test under the one title, the owner's words "SEA TO SAND": A two panels 332 BC / TODAY · B today's photo with the old strait in blue · C diagonal wipe, 332 BC above, today below | the owner's own three Shorts (#53): "It Was an Island" 24.8 s, "A Floating Fire" 24.9 s, "The Hidden Sand" 21.9 s |
| Pearl Harbor 1941 (hybrid look, `pearl_harbor_1941_v2`) | 11:43 | hybrid look (motion library + explainer layer on the owner's spoken words): opens in motion over the burning row, clean screen with captions, hero dates, word-cued tags, numbers, fills and camera moves; flights, flak, fires, ships under way and the battleship ledger; NASA + Sentinel-2 satellite; the owner's Charon take; its own ElevenLabs score per segment, crossfaded at every join | "Pearl Harbor 1941: Why Japan Struck — and Why the Gamble Failed" (the owner's title) | thumbnail test under the one title, the owner's words "What Japan Missed": A the burning row from above with the tank farms and Navy Yard ringed · B the burning row close · C the row with the six-blue, two-grey ledger | approved by the owner 12 Dec (Gate 5): hook "Why Did Japan Strike?" (37 s, the film's opening + the three questions), moment "What Japan Missed" (54 s, scenes 31-33), loop "Pearl Harbor in 47 Seconds" (the owner's ten loop lines); all -14 LUFS |
| Pearl Harbor 1941: why Japan struck and why the gamble failed (`pearl_harbor_1941`) | 11:48 | documentary explainer on NASA satellite in the new `ocean` grade + a Sentinel-2 pass over Pearl Harbor (`sentinel_prefer`), archival photo cards, chapter cards ("WHAT SURVIVED", "THE FLEET RECOVERED"), loss tally panel, damage markers instead of attack routes, clock that jumps for background and flash-forward, owner's script and AI Studio voice (Charon) | A "Pearl Harbor 1941: Why Japan Struck, and Why the Gamble Failed" / B "Pearl Harbor on the Map: What Japan Missed on 7 December 1941" / C "Why Japan's Pearl Harbor Gamble Failed: Carriers, Fuel and Salvage" (title trio) | A "2,403 KILLED" (Arizona photo + Battleship Row) · B "0 CARRIERS" (the empty carrier berths) · C "6 OF 8 BACK" (West Virginia photo + the salvaged battleships ringed) | hook 45 s, moment 41 s, loop 44 s |
| The Six-Day War, day by day (`six_day_war_1967`) | 11:00 | NASA satellite + Sentinel-2 close-ups (Jerusalem, the Golan), locate sequences, country and area highlights, jet salvos, torpedo boats and ships as war symbols, front-summary overview at 1 figure = 10,000, Nasser portrait card, owner's AI Studio voice (Charon) | A "The Six-Day War, Day by Day \| Satellite Map (June 1967)" / B "07:45, 5 June 1967: The Strike That Opened the Six-Day War" / C "Six Days That Redrew the Middle East Map (1967)" (title trio) | A "~100,000 MEN" (into Sinai at 07:50) · B "ALL BUT 12 JETS" (the first wave over the sea) · C "70,000 KM²" (every area taken, 11 June) | hook 65 s, moment 46 s, loop 39 s |
| D-Day, hour by hour (`dday_1944`) | 8:29 | NASA satellite + Sentinel-2 close-ups, beach-sector highlights (Omaha lifted), locate sequences, landing craft, ships and aircraft as war symbols, portrait cards, owner's AI Studio voice (Charon) | A "D-Day, Hour by Hour \| Satellite Battle Map (6 June 1944)" / B "At Omaha Beach, Everything Went Wrong at Once (D-Day 1944)" / C "156,000 Men Landed on D-Day, and Caen Still Held" (title trio) | A "5 BEACHES 1 DAY" (all five beachheads at midnight) · B "27 TANKS SANK" (Dog Green, Omaha) · C "5 KM SHORT" (Caen still German at midnight) | hook 50 s, moment 36 s, loop 39 s |
| Russia-Ukraine war, month by month (`russia_ukraine_war`) | 10:35 | NASA satellite, VIINA territory shading, owner's AI Studio voice | A "How Russia Came to Hold One Fifth of Ukraine" / B "Russia Held a Quarter of Ukraine Within One Month" / C "Ukraine Won Back Kherson Yet Russia Holds More Now" (title trio) | A "DAY 1" (Putin on a side panel, arrows on Kyiv) · B "NOW 20%" (Zelensky west of Ukraine, Putin over Russia) · C "STILL MOVING" (Zelensky on a side panel, ground taken since Kherson glowing) | hook 32 s, moment 30 s, loop 29 s |
| Missionary Ridge 1863 (`missionary_ridge_1863`) | 5:40 | slate satellite, computed dead ground, ridge profile | "23,000 Men Disobeyed Orders and Charged a Ridge" (live) / alternatives "Bragg's Guns Couldn't See the Men Climbing Toward Them", "Battle of Missionary Ridge, the Charge Nobody Ordered" | thumbnail test: three thumbnails under title A | hook 35 s, moment 45 s, loop 33 s |
| Kargil 1999 (`kargil_1999`) | 5:31 | NASA + Sentinel-2 close-ups, Line of Control, portrait cards | "How India Took Back Peaks 5,000 m High (Kargil 1999)" / "Kargil 1999 Began While Both Sides Signed for Peace" / "Kargil War and the Guns Above India's Only Road" (title trio) | thumb_A/B/C, one per title | none |
| India-Pakistan War 1971 (`india_pakistan_1971`) | 5:46 | NASA satellite, two fronts, portrait cards | "India Pakistan War 1971, Day by Day \| Satellite Map (13 Days)" / "1971 War: 13 Days That Made Bangladesh, Day by Day" / "India Pakistan War 1971 Explained on a Satellite Map" | A/B, designed from the real surrender photograph | none |
| Antietam 1862 (`antietam_1862`) | 5:50 | natural satellite + dark-glass HUD, cold-open hook (reference for US battles) | "Battle of Antietam, Hour by Hour \| Satellite Battle Map (1862)" / "Antietam: The Bloodiest Day in American History, Hour by Hour" / "Battle of Antietam Explained on a Real Satellite Map (17 Sept 1862)" | A/B | none |
| Fredericksburg 1862 (`fredericksburg_1862`) | 5:50 | natural satellite | "Battle of Fredericksburg, Hour by Hour \| Satellite Battle Map (1862)" / "Fredericksburg: 14 Charges at Marye's Heights, Hour by Hour" / "Battle of Fredericksburg Explained on a Real Satellite Map (1862)" | A/B | none |
| Gettysburg 1863 (`gettysburg_1863`) | 8:59 | parchment | "Battle of Gettysburg, Hour by Hour \| Animated Map (All 3 Days)" / "Gettysburg Day 1, 2 and 3 on an Animated Map, Hour by Hour" / "Pickett's Charge and All 3 Days of Gettysburg \| Animated Map" | A/B | none |
| Waterloo 1815 demo (`example_waterloo_1815`) | 1:42 | parchment demo | "Battle of Waterloo, Hour by Hour \| Animated Map (18 June 1815)" / "Waterloo in Under 2 Minutes: The Whole Day on an Animated Map" / "How Napoleon Lost Waterloo, Hour by Hour \| Animated Map" | A/B | none |

### The Businessman Who Dug Through the Ruins of Troy (`troy_schliemann`, finished 20 Dec 2026)
- The third "the place changed under the story" film (Tyre -> Thermopylae -> Troy), and the first about a dig rather
  than a battle. The owner's first title "The Engineer Who..." failed the title check (Schliemann was a businessman;
  the engineer Laurent was lent for a month), so the owner chose "The Businessman Who Dug Through the Ruins of Troy"
  (#88); thumbnail words DUG TOO DEEP. Ledger (#89), script revision 2 after the owner's audit (#94), the Fireside take
  locked (#95), score cue sheet `research/music.json` (#96: clarinet and bass clarinet, alto flute, small strings with
  pizzicato and col legno, tuned struck metal, a five-note downward theme, G minor).
- Gates: pilot = segment 6 "Too deep" (#97); segment 1 previewed and approved (#98); then "No need to ask approval for
  other segments" (#99): segments 2-5 and 7 designed, checked and drawn without previews; the Pınarbaşı line
  regenerated from "about five" to "about ten kilometres south" at the owner's yes (#100: OpenStreetMap puts the
  village ~8 km and the Ballı Dağ mound ~10 km from Hisarlik; only that sentence regenerated); rough cut approved
  (#101), upload text (#102), Shorts (#103).
- Master: 1080p60, 7:11 (431.3 s), -14.0 LUFS, peak -2.0 dBFS, LRA 3.4. Seven segments joined by
  `research/rough_cut.py` from their stems, the score crossfaded 1.5 s at every join. Speech-to-text of the master:
  all 985 script words ("north-west" heard as "northwest"). Gate 4 report `research/gate4_report.md` (motion, voice,
  effects, joins, directions). The film opens inside the section on Schliemann's "pulled down ... to dig still
  deeper" (no title card template); the end screen is the film's own last 18 s (the pull back over the plain, UP NEXT
  on the left over the Aegean; start at 6:53).
- Fixed before sending the rough cut: section scenes flickered through to the map at two joins (`cut_in`), and the
  date chip flashed an older date for 0.1 s at three joins (now continues from the previous scene's last date).
  In the Shorts: the section callouts stacked on one line (now the newest only) and a label ran off the upright
  frame (chips centred).
- Packaging: `research/youtube.json` and `research/upload_kit.py` -> `youtube_upload.txt` (chapters from the
  segments, notes = loss_note, AI use "No" by the house rule, the description says the narration is a synthetic
  voice and the score ElevenLabs Music). Thumbnails `research/thumbnail_design.py` (A/B/C) and `research/thumbnail_d.py` (D, from the owner's brief). Shorts
  `research/shorts.py` (hook and moment, captions from the take's word timings with dates and layers written as on
  screen: "1180 BC", "Troy VI").
- Engine added for this film (`brand/ANIMATION_STYLE.md`, 20 Dec entries): `engine/mound.py` (`mound_section`:
  camera, pillar, chips, veil, trench `dig`, terrace, workers, slip, ghost, arrow, markers, counters, ledger,
  `cut_in`), hero steps `chip_only`, highlight `end`, the open-in-motion first-frame fix, the date chip continuing
  across joins.
- **Not verified / open:** the bay of about 2500 BC is traced from Kayan's map (approx.); the section is a diagram,
  not to scale, and shows the burnt layer on Troy II where Schliemann placed it; the lower town, the Troy VI wall line
  and the trench line in plan are approximate; `[W]` Troy's "about 5 km" to Pınarbaşı disagrees with OpenStreetMap
  (the film says about ten); built with stand-in fonts in the cloud; segment 7 has a faint surf where the script
  listed wind; the owner has not picked a lead thumbnail (A first; D goes against the A/B/C winner in a second test, since
  Test & Compare takes three; D's "HOMER'S TROY" states as fact what the film calls debated, flagged to the owner); Thermopylae's end screen can now point to Troy
  once it is live; stats wanted at 48 h and 7 days after upload (Gate 6 viewer review).

### Battle of Thermopylae, 480 BC (`thermopylae_480bc`, finished 19 Dec 2026)
- The first ancient battle on the channel, and the first film narrated by the channel's own designed ElevenLabs voice
  "Fireside" (#71-#77: the owner asked Claude to choose and then design the voice; the take was locked and never
  changed). Owner's title (#63) and thumbnail words "THE SEA WAS HERE" (#69), used exactly. Script revision 2 as
  the owner's script (#75); score cue sheet `research/music.json` (#78: harp, solo cello, string sea-swells,
  timpani, E Dorian), one generated part per segment.
- Gates: pilot = segment 4, the battle (#79); segments 1, 2, 3 and 5 previewed and approved (#80-#83); then "no need
  to show each segment. complete full film" (#84): segments 6 and 7 drawn without previews; film approved (#85);
  upload text approved (#86); Shorts approved (#87).
- Master: 1080p60, 7:52 (471.98 s), -14.0 LUFS, peak -1.8 dBFS, LRA 3.1. Seven segments
  (`engine/segment_render.py`) joined by `research/rough_cut.py` from their stems, the score crossfaded over 1.5 s
  at every join (checked: no dip at any join). Speech-to-text of the master: 985 words, every segment's first and
  last word within 0.03 s of the take; the voice files byte-identical to `audio/import_orig/`. The end screen is
  the film's own last 18 s (the hop to Troy and an UP NEXT frame bottom right; start at 7:34). No opening or
  closing title template: the film opens in motion on today's fields and the title lands on "to it".
- Packaging: `research/youtube.json` and `research/upload_kit.py` -> `youtube_upload.txt` (chapters from the
  segments; the film's notes printed once; AI use "No" by the house rule, the description says the narration is a
  synthetic voice and the score ElevenLabs Music). Thumbnails `research/thumbnail_design.py` (A/B/C, #64-#65).
  Shorts `research/shorts.py`: hook and moment from the film's own picture and mastered sound, captions from the
  take's word timings with spoken dates shown as numbers; the hook drops the map title that repeated its
  headline, the moment drops the fading spring-rock card at its start (engine: titles and gauges now fit a
  Short's frame).
- Engine added for this film: the ancient sea over the real photo (`meta.chart.photo_base`), hoplite/Persian
  squads, cut-away diagram cards (`core`, `pass_section`, `travertine`), the `line` cue, `vanish_cue`, the
  `endframe` cue (`brand/ANIMATION_STYLE.md`, 19 Dec entry).
- **Not verified / open:** the 480 BC, 1830 and 1876 coasts are approximate reconstructions traced from Rapp's
  Fig. 6 (after Kraft et al. 1987), as the description says; river mouths of 480 BC, the early-1800s branch, the
  silt fan and the 279 BC mud width are illustrative; built with stand-in fonts in the cloud (EB Garamond, Selawik,
  Inter Display Black); no formal Gate 4 motion audit was written (frames were checked at every join and in
  segments 6-7 instead); at 7:31 the satellite photo shows as a square for under half a second during the
  pull-out to the Aegean (left as a transition); the Shorts are at -13.7 and -13.8 LUFS; the owner has not picked
  a lead thumbnail (A first); the end screen points to "best for viewer" until the Troy film is live; stats wanted
  at 48 h and 7 days after upload (Gate 6 viewer review).

### Siege of Tyre, 332 BC (`siege_of_tyre_332bc`, rough cut approved 14 Dec 2026)
- From the owner's script (`research/raw_script.txt`), title and thumbnail text exactly as given. Treatment
  decisions #52-#53 (held low note instead of the script's three music silences; labels on the thumbnail halves;
  the owner's own three Shorts; Thermopylae next; a drawn chart). Recording kept as made (#54); music sample (#55),
  Gate 0 demo and three-column script (#56-#57), pilot = segment 4 Fire (#58: "Approved, complete the film");
  rough cut "Proceed" (#60).
- Master: 1080p60, 6:44 (the film 6:28 + a 16 s end card: NEXT: THERMOPYLAE panel on the right, Subscribe circle on
  the left), -14.1 LUFS, -1.6 dBTP, LRA 3.0. Seven segments (`engine/segment_render.py`) joined by
  `research/rough_cut.py`; Gate 4 report `research/gate4_report.md`.
- Fixed in Gate 4: a placeholder date ("1 January 1900") flashed for 1/6 s at every join (engine fixed, the first
  32 frames of every segment redrawn and patched); a headless march arrow in segment 7 (now "on toward Egypt");
  the Thermopylae band's boxed edges; the true peak (AAC overshoot). Score: two generated parts had holes
  (`sample_2` silent start, `sample_6` drum decays), patched from the music itself (`research/music.json`, "fixes").
- Thumbnails `research/thumbnail_design.py` (A/B/C from clean film frames, `research/thumbnail_frames.py`); upload
  text `research/upload_text.py` (chapters from the segments, end screen at 6:29); `research/youtube.json` from
  the owner's publishing pack.
- Shorts `research/shorts.py`: the owner's three recorded Shorts (`audio/import/short_1-3.wav`), pictures taken from
  the film by anchors (each Short phrase paired with the same moment in the film), captions from the script timed
  by offline Whisper, vertical views per scene (`FOCUS`); Short 3 leaves the march arrow out.
- **Not verified / open:** the 332 BC coastline, sand bank and causeway line are an approximate reconstruction until
  the owner sends Marriner et al. 2007 / Brocard et al. 2024 in full (said in the description); built with
  stand-in fonts in the cloud (no Garamond / Segoe UI / Bahnschrift: Shorts use Inter Display Black); the owner has
  not picked a lead thumbnail (A first); stats wanted at 48 h and 7 days after upload (impressions, CTR, average
  view duration, share still watching at 30 s).

### Pearl Harbor 1941, hybrid look (`pearl_harbor_1941_v2`, rough cut 12 Dec 2026)
- Made after the owner called v1 "AI slop": the first film through the gated workflow (`brand/PRODUCTION_WORKFLOW.md`).
  Gate 0 libraries (motion, explainer, hybrid) approved; treatment and three-column script approved; pilot
  (segment 4, the attack) approved 12 Dec, then segments 1-3 one by one (DIRECTIONS #43-#46). After segment 3 the
  owner said "no need to show me. just complete full video as per our plan" (#47): segments 5-8 were designed,
  checked and rendered without previews.
- Master: 1080p60, 11:43 (the film 11:27 + a 16 s end card with one framed UP NEXT panel, centred), -14.1 LUFS,
  -1.3 dBTP. Eight segments rendered on their own (`engine/segment_render.py`) and joined by `research/rough_cut.py`.
- Title and thumbnail text exactly as the owner gave them. Thumbnails `research/thumbnails.py` (A/B/C, a thumbnail
  test under the one title). Upload text `research/upload_text.py` (chapters from the clips, end screen at 11:28).
- Gate 4 report: `projects/pearl_harbor_1941_v2/research/gate4_report.md`. Two fixes made in the gate: the motion
  audit found the carrier map and the salvage ledger holding still for 4.5-7 s (camera moves on the spoken words
  added); the joins dipped the score by 20-30 dB for about a second (each segment's mix faded its score at its
  edges), now crossfaded from stems (`research/segment_stems.py`; `build_soundtrack(music_edges, tail_sec, stems)`).
- **Shorts (Gate 5, approved by the owner 12 Dec 2026: "approved, the Shorts are good to upload"):** `research/shorts.py`. Hook = the film's own opening (Battleship Row
  burning, 2,403 killed) into the three questions, cliffhanger; moment = scenes 31-33 straight through (carriers
  away, why it mattered, shipyard and fuel survived); loop = the owner's ten loop lines over the approved segment 2
  score with a crossfaded seam, last picture runs into the first. First Shorts of a hybrid film: living scenes drawn
  on every vertical frame, word-timed camera moves in vertical, two phone-only edits (scene 9 crosses to Pearl
  Harbor on "military"; Saratoga's tag left out where off screen). Hook 37.2 s, moment 54.2 s, loop 46.7 s; -14.0 /
  -14.0 / -14.1 LUFS; voice lock OK.
- **Not done / open:** the owner has not commented on segments 5-8 or the joined film yet; Shorts approved; no Europe view for Germany and Italy (a number card); Japan's reach shown as
  Japan, Korea and Taiwan only; built with stand-in fonts in the cloud.

### Pearl Harbor 1941 (finished 11 Dec 2026)
- The owner's own script, "Pearl Harbor 1941: Why Japan Struck, and Why the Gamble Failed", in 7 parts (the
  shock, Japan's gamble, warnings, the attack, what survived, the fleet recovered, why the gamble failed), 48
  scenes. Owner's direction: a historical documentary with maps, archival photographs and restrained data
  graphics; **no reconstructed attack routes or tactical movements**, so the film shows only the places hit
  (damage markers at the berths and airfields) and the damage recorded. The Dutch East Indies is a separate
  January 1942 scene.
- Master: 1080p, 11:48 (708.2 s), -14.1 LUFS. Signature opening with a hand-placed title block (`opening.spot`)
  and a date line that counts 1937 to 1944 in order; closing on 2,403 killed.
- Lock 2: 26 findings (5 must-fix, 15 should, 6 notes), all fixed in `build_story.py`; none needed a new
  recording. Disputed numbers are given as the script has them, with the range in the description: Japanese dead
  64 (some counts about 129-130), civilian dead 49 to 68, oil reserves "perhaps 18 months to two years".
- New styles (recorded in `brand/ANIMATION_STYLE.md`): archival photo cards, chapter cards, the loss tally panel,
  damage markers, the `ocean` satellite grade, Sentinel-2 windows read from the COGs, `sentinel_prefer` (the NASA
  Oahu tile has clouds), a light highlight tint over real clouds (`fill_alpha` 0.08), the chronological date run
  and `opening.spot`.
- Voice: the owner's AI Studio take (Charon), checked by transcript and cut into scenes. Shorts loop lines
  recorded with `research/gemini_tts.py`; loop line 2 needed two retakes (garbled, then the tone tag read aloud)
  and was finally read from plain text.
- Thumbnails: `research/thumbnails.py`, a real photograph beside the film's own map for A and C, the film frame
  with the empty carrier berths for B (`research/title_audit.md`). Shorts: `research/shorts.py` (hook = the
  Opana radar warning into the first wave; moment = what Japan missed, the carriers and the fuel; loop = the
  whole story in about 40 s).
- Built in a cloud session with stand-in fonts (EB Garamond, DejaVu Sans, Inter Black); a rebuild on the PC uses
  the real fonts and will look slightly different.
- **Not verified / open:** only 2 of the 17 photographs are in the film (Arizona burning, West Virginia).
  Wikimedia refused the cloud session's downloads (robot policy, then "Too Many Requests"). The owner runs
  `.venv\Scripts\python.exe projects/pearl_harbor_1941/research/fetch_photos.py` on the PC (it waits 45 s
  between files) and pushes the `photos/` folder; then check `photos/licences.json` (all public domain), set the
  credits for Wheeler and Hickam, preview the photo scenes (1, 15, 18, 19, 21-24, 32, 33, 36-38, 44) and the
  portrait scenes (8, 34, 39), and redraw only those with `--beats`. Until then those scenes play without their
  photo card, and the description's photo credits name sources not yet on screen. Berth, carrier and Kido Butai
  positions are approximate (said in the description). Places are at Wikipedia coordinates (OpenStreetMap was
  unreachable from the cloud session).

### The Six-Day War 1967 (finished 6 Dec 2026)
- Scope: the May crisis (22 May, the Straits of Tiran) to the ceasefire on 10/11 June and Resolution 242 (22 Nov),
  in 29 scenes. Hook and closing: about 70,000 km² taken by Israel in six days (Arnold 2016, via Wikipedia).
  Told neutrally: both sides' accounts, casualty ranges on one card ("Killed, as the sources give it"), no running
  counter.
- Master: 1080p, 11:00 (cold open 22.4 s, opening 7 s, closing 13 s), -14.0 LUFS, true peak -0.7 dBTP (AAC
  overshoot, accepted as before). Music checked for breaks: no half-second outside the fades is more than about
  15 dB under the average.
- Style chosen from `brand/ANIMATION_STYLE.md` (new recipe row "a short war on several fronts, day by day"): NASA
  GIBS base, Sentinel-2 close-ups of Jerusalem and the Golan, `clock_suffix` "Israel time", `hide_time` for events
  the sources date but do not time, a 4 June front overview at 1 figure = about 10,000 (one block per front),
  divisions at 5,000, Golan brigades at 1 brigade, jet salvos for the air strikes, torpedo boats and jets on the
  USS Liberty, highlights of Sinai, Gaza, the West Bank with East Jerusalem and the Golan, punchy sound.
- New owner rule during this film: dynamic music, never a sound break (now the engine default; see the standing
  decisions).
- Voice: the owner's AI Studio take (Charon), checked word by word with faster-whisper small.en. The model spoke a
  tone tag aloud in scene 23 (cut) and garbled scenes 08 and 20; 08 was re-recorded with `gemini_tts.py scene`, 20
  spliced from the new take's first half and the original's second half. Shorts loop lines: two spoke their tone
  tag and were trimmed at the silence.
- Thumbnails: `research/thumbnails.py`, frames of the finished film, one per title (`research/title_audit.md`).
  Shorts: `research/shorts.py` (hook = the cold open into 07:45 and the tanks crossing into Sinai; moment = Dayan's
  "Can you attack? Then attack." and the climb up the Golan escarpment; loop = the war in 39 s; lines after a long
  camera jump take the end of their scene, `"settled"`, so the picture is never open sea).
- Engine fix: a "·"-separated list on a card wraps between its items (the casualty card had a line starting "·").
- A build stopped at the 2-hour background limit after 25 scenes; `--resume --beats 25` finished it, and every clip
  was checked against its beat's length before sending.
- Built in a cloud session with stand-in fonts (EB Garamond, DejaVu Sans, Inter Display Black); a rebuild on the PC
  uses the real fonts and will look slightly different.
- Not verified / open: only Nasser's portrait card is in the film; Hussein, Dayan, Amer and Gur were not downloaded
  (Wikimedia's robot policy refused scripted downloads). If the owner saves `hussein.jpg`, `dayan.jpg`, `amer.jpg`
  and `gur.jpg` into `projects/six_day_war_1967/portraits/`, rerun `build_story.py` (the credit follows the files)
  and redraw those beats with `--beats`. Places are at Wikipedia coordinates: no place was snapped to
  OpenStreetMap, because Overpass, Nominatim and Photon were unreachable from the cloud session;
  `research/snap_osm.py` is ready to run on the PC. Britannica was not read; facts rest on Wikipedia and the books it cites.

### D-Day 1944 (finished 6 Dec 2026)
- Scope: 4 June (Eisenhower's decision) to midnight on 6/7 June, in 30 scenes. Hook: "Over 156,000" Allied
  soldiers landed by sea and air (British official history, via Wikipedia). Closing: the same number, then the
  question for the comments.
- Master: 1080p, 8:29 (cold open 16.9 s, opening 7 s, closing 13 s), -14.0 LUFS, true peak -0.5 dBTP (AAC
  overshoot, as on Russia-Ukraine; accepted).
- Style chosen from `brand/ANIMATION_STYLE.md` (the D-Day recipe there is this film): NASA GIBS base with Sentinel-2
  close-ups on the beaches and bridges, locate pull-outs on stamped places, the four sourced beach sectors drawn on
  in gold (Omaha lifted), drops and gliders, ships, landing craft and aircraft as animated war symbols, portrait
  cards (Stagg, Eisenhower, Howard, Rudder, Taylor), traces of the Orne, the Caen Canal and the Merderet, punchy sound.
- Voice: the owner's AI Studio take (Charon). The take repeated two passages (at 367.15-375.48 s and 385.80-411.82 s
  of the raw file); both repeats were cut, then the take was checked against the script with faster-whisper small.en
  (base.en skipped words) and split into hook + 30 scenes.
- Thumbnails: `research/thumbnails.py`, frames of the finished film, one per title. Shorts: `research/shorts.py`
  (hook = Omaha at 06:30 with the cold open; moment = Taylor's "two kinds of people"; loop = the day in 39 s with
  new lines in the owner's voice, recorded with `research/gemini_tts.py loop`).
- Lessons: (1) a build stopped mid-encode left scene 11 at 3.7 s instead of 15.1 s, so the picture ran 11 s short of
  the soundtrack; after any stopped build, compare every `clips/clip_NNN.mp4` with its beat's `duration_sec` and the
  master's video and audio lengths before sending. (2) `--beats` takes 0-based beat indices; the workers' "Completed
  Beat NNN" and the clip names are 1-based scene numbers. (3) Films with `meta.base_mosaic: false` now also draw their
  Shorts per frame (`engine/shorts.py`); one vertical mosaic could not cover the locate pull-outs.
- Built in a cloud session with stand-in fonts (EB Garamond for Garamond, DejaVu Sans for Segoe UI, Inter Display
  Black for the thumbnails); a rebuild on the PC uses the real fonts and will look slightly different.
- Not verified: portrait licences were checked from Commons metadata only. The beach sectors are drawn along the
  modern shore traced from the 2025 Sentinel-2 image, between the places the sources name as their limits. Many
  clock times differ between sources by 5-60 minutes (listed in `meta.loss_note`).

### Russia-Ukraine war (finished 29 Nov 2026)
- Scope: the whole war from the eve of 24 Feb 2022 to 16 Nov 2026, in 41 scenes. Hook: 1,727 days. Closing
  stat: "About 1 in 5". Russia held about 7% of Ukraine before 2022, about a quarter (peak about 27%) within a month,
  and about 20% by Nov 2026 (VIINA).
- Master: 1080p60, -14.0 LUFS; true peak -0.5 dBTP (0.5 dB over the -1 target, AAC overshoot; accepted).
- Voice: the owner's own AI Studio recording. Scenes 09, 16, 27 and 28 were re-recorded after the transcript check,
  and two small "has"→"is" slips (scenes 06 and 22) were kept.
- Thumbnails: character versions installed. The map-only versions are kept in `projects/russia_ukraine_war/previews/thumb_options/map_only/`.
- Playlist: "Wars mapped month by month". Description credits VIINA (ODbL; the derived file is offered on
  request), NASA, Natural Earth, OSM and the CC BY portraits.
- Not verified: portrait licences were checked from Commons metadata only. Events after June 2025 are based on
  contemporary reporting. The VIINA shading in the first days is broad.

### Missionary Ridge 1863
- Reference for terrain-driven assaults: slate grade, computed dead ground, ridge profile, phone type scale.
- Thumbnail test under title A (`"test": "thumbnails"`), from `research/thumbnail_title_a.py`. The trio designs
  are in `research/thumbnail_trio.py`. First film with the three native vertical Shorts.

### Kargil 1999
- Reference for mountain and non-US films: NASA base + Sentinel-2 close-ups, Line of Control as a border road,
  portrait cards, punchy sound. First title trio with thumb_C (`research/thumbnail_trio.py`).

### India-Pakistan 1971
- Two fronts across a subcontinent, portrait cards, `hide_losses` with ranges in captions. Thumbnails designed in
  `research/thumbnail_design.py` from the real surrender photograph.

### Antietam, Fredericksburg, Gettysburg, Waterloo
- Antietam is the reference for new US battles (natural satellite, dark-glass HUD, cold-open hook). Gettysburg and
  Waterloo are the early parchment style, no longer used for new films.

## Snippet: refresh `brand/film_log/<slug>/` after a film's packaging changes
```
.venv\Scripts\python.exe -c "import os,glob,shutil;from PIL import Image;s='<slug>';p='projects/'+s;d='brand/film_log/'+s;os.makedirs(d,exist_ok=True);[Image.open(t).convert('RGB').resize((640,360)).save(d+'/'+os.path.basename(t)[:-4]+'.jpg',quality=88) for t in glob.glob(p+'/thumb_*.png')];[shutil.copy(p+'/'+f,d) for f in ('youtube_upload.txt','shorts/shorts_upload.txt','research/title_audit.md') if os.path.exists(p+'/'+f)]"
```
