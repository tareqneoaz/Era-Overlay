# Style Reference — Target Look (studied 2026-11-02)

Reference videos supplied by the channel owner, all from the YouTube channel **"By The Clock"**:
- Where Napoleon Lost His Army in Russia, Day by Day (1812) — https://www.youtube.com/watch?v=LVFcMKdxLRk (8:48, parchment style)
- The Korean War Every Day (1950-1953), With Real Voices — https://www.youtube.com/watch?v=miWDeqcq3Os (9:24, dark style)
- The Largest Empire in the World, Every Year Since 3400 BCE — https://www.youtube.com/watch?v=EQSb9Ulq6P0 (8:06, parchment world map + ranked bars)

Use these as the quality bar for craft, not as a template to copy: Era Overlay should stay recognisably its own channel (own palette, unit-marker shape, emblem, card layouts).

## What the references do that our renderer does not yet do
Items marked DONE are implemented in `engine/gis_fetcher.py` + `engine/basemap.py` (2026-11-02).
1. **Real base map.** DONE: rivers/streams with italic names, lakes, dotted woods, hillshade and contour lines from real elevation, sea/land from Natural Earth; map is now drawn at true ground proportions. Still open: dark historical road styling.
2. **Real minimap.** DONE: real countries and lakes with a red viewport box.
3. **Map memory.** Past battles stay on the map as crossed-swords icons with red date labels ("7 Sep", "24 Oct"); lost squares are left behind along the route as small coloured markers, so the trail of attrition is visible.
4. **Growing legend.** Loss categories (battle, sickness, captured, hunger and cold) appear in the legend only once they first happen.
5. **Environment panel.** Temperature sparkline with month axis under the loss bars; big current reading (e.g. "−31 °C (−24 °F)").
6. **Mid-map event callouts.** Short two-line cards placed on the map near the event ("Stragglers taken by thousands / few prisoners survive the cold").
7. **Quote card layout.** Small-caps red source line (WHO · WHERE · DATE), large italic quote, right-aligned citation with year and page.
8. **Camera.** Zooms close on key moments (river crossing, a single battle) and pulls wide for the campaign overview.
9. **Footer furniture.** (Scale bar and attribution line DONE.) Scale bar in km; data attribution line ("Map data: Natural Earth; rivers © OpenStreetMap contributors (ODbL)") — OSM attribution is required by its licence. Korea video adds a chapter bar ("China's spring offensives 22 Apr – 10 Jul 1951"), a time-scale note ("7 s = 1 week") and a methodology line.
10. **Territory mode (Korea / empires).** Filled front-line polygons interpolated between dated positions, big strength numbers placed on each side's territory, bilingual place names, "Seoul changed hands 1–4" tracker; empire video uses a ranked "Largest now / Largest in history" sidebar with bars.

## Frame-by-frame study of the Napoleon 1812 film (2026-11-02)
Sampled every 0.5 s and every 16-33 s across the 8:48 film, read its 65 on-screen captions, and measured its audio.

**Time never stops**
- The clock ticks continuously: one day every ~1.5 s on the march (16 -> 21 July in 8 s), hours during Borodino (7 Sep 6 a.m., 7 a.m., ... 7 p.m.), and quiet weeks squeezed (8 -> 26 Sep in 33 s). 174 days in 528 s.
- Units move a little every day, every frame; there are no frozen holds. The camera pans/zooms slowly and only zooms close for key moments (Niemen crossing, Borodino, Berezina).

**Story told by text, not a narrator** (no voice-over at all)
- A new caption about every 8 s (65 in 528 s), three kinds:
  1. Headline card with date and time: "7 SEP 1812 · 7 P.M. / Borodino: the bloodiest day / 35,000 French, 40,000 Russians lost".
  2. Map callout placed at the event: "Sick left in hospital camps / not one in ten who went in came out alive" (two lines: bold claim + small detail).
  3. Eyewitness quote: "[SÉGUR · SMOLENSK, NIGHT OF 17 AUG 1812] 'One vast blaze ... '".
- Each caption stays readable for about 6-10 s, then the next replaces it.

**The map remembers**
- Shaded blue area of French-held territory grows and shrinks with the front.
- Lost men are left behind as small coloured squares along the route (amber sickness, red battle, grey captured, blue hunger and cold) so the trail of attrition builds up.
- Past battles stay as crossed swords with red dates ("7 Sep", "24 Oct").
- The legend grows as each loss type first appears; numbers in it count down live.
- Temperature sparkline fills in under the loss bars; big current reading in winter (-31 °C).
- Season tint: the land turns white with snow from November.
- Ending: map fades, a summary card shows the whole army as squares (483,000 crossed; 70,000 left), then a nod to Minard's 1869 chart.

**Sound** (measured, not listened)
- Continuous music bed at a steady ~-18 dBFS RMS, warm and dark (energy 120-2,000 Hz, very little above 2 kHz).
- Battle passages add deep booms (sub-bass surges at Borodino); the first-snow passage drops the bass almost entirely and shifts to a mid-range, wind-like texture. Sound follows the story's mood.

## Sound reference: trailer-style promo reel (studied 2026-11-16)
A 57-second trailer-style promo reel supplied by the channel owner (music only, no narrator), measured with ffmpeg/numpy:
- A deep sub-bass boom (about 35 Hz, decaying over about 1 s) on nearly every scene or title change, every 4-10 s.
- Half a second of near silence just before the biggest hits (the high band drops by 40-50 dB), then the boom.
- A steady rhythmic pulse under everything; the music gets about 5 dB louder and fuller before the final section.
- Loudness -13 LUFS with only 5.8 LU range: dense all the way through.

Adopted as `meta.sound_style: "punchy"` (default since 2026-11-16, chosen over the classic mix in an A/B test on the
1971 film): booms on every scene change, sweep + silence + boom on climax beats and the title reveal, a soft
clock-tick pulse (fits "History mapped on its real clock"), music that builds through battle beats. Unlike the reel,
our films keep the narrator on top, so everything stays ducked under the voice. All sounds are made in code
(`engine/sound_design.py`); nothing is copied from the reel.

## Map-explainer Short (studied 2026-11-27)
"Two Countries Once Made HALF the World's GDP 🌏 What Happened?" — https://www.youtube.com/shorts/YVsVu3R_200
(2:17, native vertical 608x1080, @Map_Unboxed). A satellite-globe explainer: countries raised off the globe, big year +
percentage counters, captions phrase by phrase, a "Part 2" ending and a Related-video link to the long film.

**Adopted (DONE)**
- Native vertical Shorts: the map fills the 9:16 frame instead of a 16:9 crop in a box (`engine/shorts.py`, `renderer.set_frame`;
  Missionary Ridge Shorts, Nov 2026). Map drawn at 864x1536 and scaled up, so figures and labels are 25% larger on a phone.
- Open on a question and close the loop with one ("So... what happened?") — our hook and loop Shorts.
- Short phrase-by-phrase captions low on the frame — ours are word-timed with the current word in yellow.

**Backlog (worth building; all code-drawn, no assets)**
1. Lift the focus area: the region that matters rises off the map with a little thickness and a drop shadow while the
   rest dims (the ridge Bragg held, an army's ground, an empire).
2. Glow-draw a feature as the narrator names it (river, road, ridge crest, Line of Control), like our route trail.
3. Big number + split bar (or ring gauge) that counts up for comparisons: strengths, losses, shares — always "about"
   and sourced.
4. Shorts pacing: a visual change every 2-4 s (punch-in zooms, cuts) and whip moves with motion blur between places.
5. One-word concept cards in large Garamond capitals over the map ("ORDERS", "THE CREST").
6. Big serif place-name lettering for the 2-3 places that matter (CHINA / INDIA style), not every town.
7. A context pull-back at the start of a Short (region -> battlefield), since vertical Shorts have no minimap.
8. A slight 3D tilt (perspective) on establishing and pull-back shots for depth.
9. Re-hook lines about every 30 s in longer Shorts ("So, what was their secret?").
10. Shorts series: split a story into parts that end on "PART 2 — coming next", each with the Related-video link.
11. Start in motion: the very first frame of a Short is already moving (no static title frame).

**Rejected (against the channel's rules or tone)**
- Cartoon faces on countries, crowns, coins, rice bowls, vases, a Colosseum, balance-scale props (mascots and stock-style
  3D props; Era Overlay draws only data and real photographs).
  Not rejected: real licensed photographs of the people involved. The owner chose them for thumbnails on
  29 Nov 2026, cut out and placed on a side panel or outside the story area, never over the map's story
  (`brand/FILM_LOG.md`).
- Exact-looking numbers for rough historical estimates ("47%" in 1700) without "about" and a source.

## Border draw-on Short (studied 2026-12-01)
https://www.youtube.com/shorts/J23wym4IMmM (about 9 s, one continuous shot, satellite map of Asia). Supplied by the owner
with the instruction to use this animation in the current film and every future one.

What it does, second by second:
- 0-3 s: a bright neon-yellow line (about #FFE600, ~2.5 px) traces China's border from the south-east, round the west
  and north, until the polygon closes; the camera eases out at the same time and settles. Ease in-out.
- 3-4 s: the closed outline flashes with an inner glow; a warm red-orange fill ramps from 0 to about 45% opacity
  (ease-out, ~1 s).
- 4-6 s: the national flag fades in clipped exactly to the border (stars pop in with a slight bounce), holds about
  0.5 s, fades out (ease in-out); the glowing border stays.
- 6-8 s: a white city dot pops in (scale 0 -> 1.2 -> 1, ease-out-back) and its rounded label box expands with the text.

**Adopted (DONE, 1 Dec 2026)**: beat key `highlight` (`engine/highlight.py`; see `CLAUDE.md` §3 "Country highlight").
- Border draw-on with a soft glow and a bright moving head, in the channel's gold (#F2C14E, the brand #D4A84F lifted
  for satellite imagery), from real Natural Earth borders; 2.6 s, ease in-out.
- Glow flash when the border closes, then a soft fill in the channel red (#C83E3B) at about 22%, 1 s ease-out; lighter
  than the reference so the satellite ground stays readable under it.
- Optional flag crossfade clipped to the border (`flag`: a licensed PNG), 0.5 s in / 1.5 s hold / 0.8 s out. Not used:
  the owner decided on 1 Dec 2026 on border and tint only, no flags.
- Pop-in: location-stamp pins now scale in with a small overshoot (ease-out-back).
- First film: `iran_war_2026` (Iran on Day 1, Lebanon on 2 March, Yemen on 28 March).

**Not adopted**
- Neon yellow and a ~45% orange fill: replaced by the brand gold and a lighter channel red, to keep one channel look.
- Star "bounce" on the flag: a flag is shown as the real image only, never animated parts.

## War symbols (owner request, 2026-12-01)
The owner asked for missiles, planes, tanks and ships so the map "feels alive". Built as flat, code-drawn top-view
silhouettes in the army colours with white outlines, in the same family as the soldier figures (`engine/war_icons.py`):
- Flying symbols (missile, drone, jet) are the head of a thin trail that draws itself along the strike route, with a
  short white contrail; `salvo` sends several in a row; each lands with a small orange starburst and ring.
- Ships and tanks ride just ahead of a normal arrow, or sit at sourced positions (beat `icons`) and drift slowly along
  their heading; attacked ships get the impact burst. Civilian ships are neutral grey.
- Sizes at 1080p: missile 40 px, drone 34, jet 46, warship 58, tanker 64, tank 38 (map scale, not real size).
Kept within the channel's rules: no 3D props, no cartoon styling, every symbol tied to a sourced event and the kind of
weapon the sources name; illustrative positions disclosed in the description.

## Locate sequence and animated symbols (owner feedback, 2026-12-01)
- "When pointing to any location, show the border line and glow, then zoom in on the location": beat `locate` pulls
  the camera out to the country, draws its border with the gold glow and tint, then zooms in on the place, where the
  stamp pops in. The tint fades to a trace on the way in so the close-up keeps its true colours.
- "The war elements are like a still image": symbols are now animated in seconds, not by the beat's progress:
  waves of projectiles (2-3 s flights, contrails, flash + expanding ring on impact) launched once the camera has
  arrived, faint trails linking launch and target, ships with wakes and a slight bob, tanks with dust, smoke rising
  from hit ships.

## Regions-of-Europe explainer Short (studied 2026-12-01)
https://www.youtube.com/shorts/uQLT5aDBjIA (1:43, vertical, satellite map). Supplied by the owner "to take better
animation style for future films".

What it does: rapid region flashcards (a new coloured region and label every ~0.8 s); the Ural Mountains and the
Ural River traced point by point as glowing lines (orange for the mountains, blue for the river) with labels fading
in; Kazakhstan and Turkey split along that line; Europe lifted off a blueprint grid with a 3D drop shadow before
Eurasia slides in around it; the Iron Curtain drawn in gold, the two sides filled blue and crimson, then the line
"ignites" into a jittering fire glow; flag badges floating on each side; a 3D eraser wiping the line away; regions
filling one by one with white labels popping in (scale 0 -> 108% -> 100% in 0.25 s); thick curved white arrows; a
final pull-back to the whole patchwork.

**Adopted (DONE, 1 Dec 2026)**
- Glowing line trace (beat `trace`, `engine/trace.py`): rivers by name from Natural Earth, or any sourced line, in
  the channel's colours by kind (river blue, border gold, front red, mountains amber), 1.8 s with a moving head, name
  popping in when complete. This was backlog item 2 of the map-explainer Short ("glow-draw a feature as it is named").
- Live front (`style: "fire"`): a flickering red-orange-pale core with slight jitter, redrawn every frame; for
  contested lines only.
- Lifted territory (`highlight.lift`): soft offset shadow, brighter fill, thin white rim (backlog item 1, "lift the
  focus area"), without the blueprint grid.
- Popping labels: map captions and stamp names scale in with a small overshoot.

**Not adopted**
- The blueprint grid background, the multi-colour region palette and rapid 0.8 s flashcards (off the channel's
  look and pace for long films; flashcard pacing stays an option for Shorts, backlog item 4).
- Flag badges (owner's no-flags decision) and the 3D eraser (a prop).

## Phone-first scenes (owner rule, 2026-12-01)
"Most viewers use a mobile phone, so every visual scene should be clearly and easily visible on a phone." Applied to
the engine at once: war symbols about 40% larger (missile 56 px, drone 50, jet 62, warship 74, tanker 80, tank 52 at
1080p), trails, borders and traced lines about 30% thicker (3.4 pt cores), impact bursts 24 px, larger moving heads;
`renderer.py --preview` now checks animated elements mid-motion in `phone_check.png`. Story rules (one idea per scene,
close framing, contrast first, action clear of the HUD) are in `CLAUDE.md` §3.

## Clean explainer Shorts (studied 2026-12-11)
Supplied by the owner as video files with "use best practice from this", together with two screenshots of our own
published frames (Russia-Ukraine, 20 Nov 2025; Six-Day War, 5 June 1967 at Um Katef) for comparison:
- "Why Is Germany's Capital Almost in Poland? | Berlin Never Moved" (81 s, 720x1280, 189 words a minute)
- "Only 5 Countries Are Still Communist" (90 s, 720x1280, 137 words a minute)
Both studied frame by frame (1 fps sheets and 5 fps strips of key moments), transcribed, and measured: loudness about
-17 LUFS; picture change sampled 10 times a second: the Berlin Short is never still, the other is still for 0.5 s at most.

**What they do (and our frames did not)**
1. Nothing on screen that the narrator is not saying. No permanent cards: no clock card, minimap, loss box, legend,
   scale bar or portrait panel. Our Russia-Ukraine frame carries seven panels at once, the Six-Day frame ten labels.
2. Every element arrives on the word. "capital": the flag; "Berlin": the pin; "60 kilometres": the measuring line and
   "60 km" tag; "1618": the year; "Königsberg": the photo with its leader. When the sentence moves on, it leaves.
3. One hero piece of type at a time: a big serif year (1618, 1701, 1945, "1991 / CHRISTMAS DAY") that rolls in,
   holds, and steps aside; numbers as heroes ("338 : 320", "1.56 billion").
4. Bold, flat, meaning-coded fills: a whole country in one strong colour with a thin light edge (gold Germany, red
   Poland, navy empire, blue West against red East), recoloured or morphed between dates (Brandenburg grows into
   Prussia, Germany loses the east).
5. Small, consistent marks: a red name tag beside a gold ring; a white measuring line; handwritten-style italic notes
   ("the middle", "Berlin never moved.") with a drawn arrow; a ring that draws round the place in question.
6. Structure: hook in the first second (the claim is the title, built word by word), a question ("So why…?", "But do
   you know how…?"), a darkened beat on the question, a flash on the answer ("By mistake."), a twist, an ending that
   reframes the hook ("It's the country around it that moved west").
7. Constant motion: a slow push-in on every shot, a new element every one to two seconds, the camera gliding between
   places (a globe in the second Short), never a cut to a still map.
8. Captions with the current word lit (the second Short: bold, key words gold), low in the frame.
9. Era cue: modern satellite for "today", a parchment relief map for history ("Go back to the 1400s"), crossfaded.
10. Data pictograms: "one in three people" as three figures, one in red.

**Adopted (built 11 Dec 2026, `engine/explainer.py`; demo `projects/explainer_demo`, waiting for the owner's approval)**
- The clean look (`meta.hud: "clean"`): no permanent cards; a corps is named only when a cue names it; town names
  only as tags on the word; the licence credits stay as fine print.
- Word cues (beat `cues`, vector `cue`): every element and arrow starts on a word of the owner's own recording,
  timed offline from the recording itself and aligned to the script (`python engine/explainer.py words <slug>`).
- Hero date that rolls to the new moment and steps aside to a small date chip when the first element arrives, placed
  where the action is not.
- Bold fills (with `focus` dimming the rest), shape morphs between dates (signed-distance blend of two sourced
  shapes), name tags with a gold ring, rings, measuring lines, italic notes with drawn arrows, big numbers (counting
  up), people pictograms, a darkened question beat and a flash on the answer.
- Captions with the current word lit (`meta.captions`), the script's spelling at the owner's timing.
- A slow push-in through every beat that is drawn frame by frame (ends exactly where the next move begins).
- A soft pop or low hit on each element (code-made `ui_pop`, `ui_hit`), under the voice.

**Not adopted**
- Cartoon kings, soldiers, reporter hands, the TV set, the calendar prop, the balance scale and the question-mark
  doodles (mascots and props: channel rule); flags and flag badges (owner's no-flags decision, 1 Dec 2026).
- Music dropping to silence on the question (owner rule, 6 Dec 2026: no sound break; the score dips instead).
- Backlog (not built yet): a 3D globe for world-scale films; the parchment/satellite era switch within one film;
  crowd particles (thousands at the crossings); a title that builds word by word in the first second of a Short.
