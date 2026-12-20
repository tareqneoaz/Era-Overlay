# Era Overlay style engine

**What this file is.** Every animation, sound, voice and packaging style the owner has approved, with when to use it.
Claude reads it with `brand/FILM_LOG.md` at the start of every film, **picks the best-fit style for that film** (§0)
and says which techniques it will use and why. **After every film, Claude adds or updates it** with any new style the
owner approved: what it is, the story keys, when to use it and when not, and the film it came from (change log at
the end). `CLAUDE.md` and `FILM_LOG.md` win if anything here disagrees with them.

The full recipe below (§1–§14) is the newest complete film, **"D-Day, Hour by Hour"** (`projects/dday_1944`,
8:29, December 2026). It can be rebuilt at any time:
- Story: `projects/dday_1944/research/build_story.py`, which writes `story.json`.
- Film: `build_full_video.py --project dday_1944`.
- Shorts: `research/shorts.py`.
- Thumbnails: `research/thumbnails.py`.

---

## 0. Choosing the best-fit style for a new film
**Always, in every film:**
- running clock card and timeline;
- code-drawn soldier figures in solid army colour with a dark outline;
- tapered growing arrows, the locate sequence, location stamps, and a focus-area highlight (2–5, one lifted);
- traces for named rivers, borders and fronts;
- phone-first scenes and type sizes;
- the Charon narrator with a tone tag per scene, the punchy sound mix at −14 LUFS;
- cold-open hook, opening title and closing card;
- the title trio with three thumbnails, and three Shorts;
- no AI images, cartoons, mascots or flags.

**Then pick by the kind of story:**

| Story | Map and look | Signature techniques | Reference film |
|---|---|---|---|
| One day or a few days, many sectors (a landing, an offensive) | NASA satellite + Sentinel-2 close-ups, natural grade | Hour-by-hour clock; sector highlights as each lands (key one lifted); warships, landing craft, planes, gliders, shells; parachute drops; portraits anchored to places; beachhead grouping for the wide summary | `dday_1944` |
| A short war on several fronts, day by day (days, not hours) | NASA satellite + Sentinel-2 close-ups on the city and the heights, `base_mosaic: false` | Day-by-day clock with `clock_suffix` ("Israel time") and `hide_time` on beats the sources date but do not time; a front-summary overview at 1 figure = about 10,000 (per-beat `unit_label`), then 5,000 per division, 1 brigade in a small sector; air strikes as jet salvos; `hide_losses` with ranges on a final card | `six_day_war_1967` |
| A US Civil War battle on a small field | USGS NAIP aerial (`satellite_grade: "natural"`), dark-glass HUD | Formations on dark plates edged in army colour, figures 30% larger; squares/rout; road styles; cold-open hook | `antietam_1862` (reference), `fredericksburg_1862` |
| An assault where terrain decides it (ridge, heights) | `satellite_grade: "slate"` with hillshade and contours | Computed dead ground (`sightlines`, `dead_ground`), ridge `profile` panel | `missionary_ridge_1863` |
| A mountain war or small high sectors | NASA base + Sentinel-2 close-ups | Line of Control or border as a `"border"` road, portrait cards | `kargil_1999` |
| A documentary explainer: causes, a single day, consequences (no battle reconstruction) | NASA satellite in the `"ocean"` grade (readable deep-sea blue) across the Pacific, one clear Sentinel-2 pass for the harbour | Archival photo cards (`photo`), chapter cards (`chapter`), a loss tally panel (`tally`), restrained damage markers (`style: "damage"`), regional callouts instead of routes, a clock that jumps for background years and a flash-forward (`clock_cut`, `clock_main`, `clock_note`), `meta.unit_legend: false`, `meta.timeline_bar: false` | `pearl_harbor_1941` |
| A war across a subcontinent, two fronts | NASA satellite, `base_mosaic: false`, `minimap_bbox` | Long camera jumps that fly out; `hide_losses` with ranges in captions; portrait cards | `india_pakistan_1971` |
| A whole war, month by month | NASA satellite + daily territory shading (`meta.territory`, VIINA) | Held / retaken ground, share-held panel, "Day N" label | `russia_ukraine_war` |
| A modern air and sea war (missiles, drones, blockades) | NASA satellite, wide regional views | Animated missiles, drones and jets in salvos; tankers, warships with wakes; country highlights | `iran_war_2026` |
| Pre-1900 battles without good imagery, or demos | Parchment (Natural Earth relief) | Classic look; only on request now | `gettysburg_1863`, `example_waterloo_1815` |

**How to choose:**
- **Scale of the action:** a single field calls for an aerial photo; a region for NASA plus Sentinel close-ups; a country or continent for NASA wide views.
- **What decides the story:** terrain calls for slate and dead ground; time and sequence for the hour-by-hour clock; held ground for territory shading; weapons for war symbols.
- **What the sources can support:** never invent an area, route or position to use a technique. Leave the technique out instead.

Combine freely: a landing film can borrow the slate grade for a cliff assault, and a whole-war film can use sector highlights for a key battle. Say in the plan which techniques are borrowed.

## 1. The film in one paragraph
A satellite map of the real ground, seen from above, on which history plays out on its real clock. A running clock
card (top left) ticks through the day. Armies are formations of small code-drawn soldier figures in solid army
colour. Movement arrows grow while the troops march. Places are pinned with location stamps as the clock reaches
them. Rivers and borders draw themselves on as the narrator names them. Warships, landing craft, planes, gliders
and shells move in real seconds. A calm documentary narrator (voice **Charon**) tells it scene by scene.

There are no AI images, stock footage, cartoons, mascots or flags. Everything is drawn by code from sourced data,
or comes from real public-domain photographs.

## 2. Structure and pacing
| Part | Length | What happens |
|---|---|---|
| Cold-open hook (`meta.hook`) | about 17 s | The battlefield dark and soft. A big serif counter rolls up to the sourced number ("156,000"), with a one-line label under it. One red closing line ("By midnight, Caen was still in German hands."). The narrator reads the hook sentence. |
| Opening title (`meta.opening`) | 7 s | **Signature opening (default from 7 Dec 2026, `engine/signature.py`):** a wide view of the whole story; the film's own routes, battle markers and stamps draw on in story order while a date line runs through the beats' dates; the title block (kicker, red rule, title, italic subtitle) sits in the map's quiet quarter; then the camera glides into scene 1 and the HUD fades in, ending exactly on the film's first frame. (Older films: letterbox, soft-focus map, fixed centred title; `meta.title_style: "classic"`.) |
| Scenes (beats) | 30 scenes, 9–24 s each, average about 16 s | One idea per scene, one narration paragraph per scene (about 25–60 words). 1,163 words in all, at about 145 words a minute. |
| Closing card (`meta.closing`) | 13 s | **Signature closing (default from 7 Dec 2026):** the HUD falls away from the last scene; the sourced areas draw on and every route and pin replays as a recap; the sourced summary stat is pinned to its place as a callout with a leader line (`closing.anchor`, else the areas' centre); then the "Your turn" question, comment icon and red Subscribe button on the emptier half and the framed "Up next" panel on the other (the upload kit says which side). (Older films: fixed card, "Up next" on the right.) |

- **Total:** 8:29 at 1080p, 60 fps.
- **Arc of the film:**
  - the decision (2 scenes);
  - the fleet sails (1);
  - the night: glider coup, airborne drops, battery (6);
  - the bombardment (2);
  - H-hour on each beach, with the worst beach told in detail (10);
  - midday link-ups (4);
  - the one counter-attack (3);
  - midnight balance and cost (2).
- **Story rule:** every scene answers "what happened at this hour, where?", and the clock only moves forward.

## 3. The frame and the HUD (dark-glass look)
- **Clock card, top left:**
  - Date in Garamond serif ("6 June 1944").
  - Below it: weekday and exact time ("Tuesday · 6:30 a.m."), from `meta.clock: "hours"`.
  - Unit legend: "1 figure = about 2,000 men" (`meta.unit_label`).
- **Minimap, top right:** a slate minimap with the red view box as its only accent, and capitals named. It is labelled with `meta.region_label` ("NORMANDY · MODERN BORDERS"), so it says modern borders. Its extent is `meta.minimap_bbox`.
- **Bottom card, centre:** at least 4.5 s on screen. There are two kinds:
  - **Event cards:** a Garamond headline ("06:30: Omaha Beach") over a sans line ("27 swimming tanks sink; the bombs missed").
  - **Quote cards:** a small red header (who, how and where: "Col. George Taylor · 16th Infantry · said to his men"), the quote in Garamond italic, and a citation line.
- **Timeline, bottom right:** a slim bar from the first to the last moment of the film.
- **No running casualty counter here** (`hide_losses: true` on every beat): sources disagree by beach, so numbers go in cards and narration with who reports them.
- **Credits line:** at the very bottom in fine print, naming every data source. It includes the Copernicus Sentinel credit and `meta.extra_credit` for OpenStreetMap.
- **Card style:**
  - Charcoal glass at about 66–80%, hairline white edges at 16%, 10 px corners.
  - Garamond serif only for dates, card headlines and quotes.
  - Sans (Segoe UI on the PC) for every data row and map label.
- **Keep-out zones:** labels are placed automatically and never cover the HUD cards. They also keep 8 px from the frame edge.

## 4. The map (Layer 1)
- **Imagery:** `meta.map_style: "satellite"`, `satellite_source: "nasa"`, `satellite_grade: "natural"`.
  - **Wide views:** NASA GIBS imagery (Blue Marble colour, Landsat WELD detail; public domain).
  - **Sharper base tiles:** `meta.satellite_tiles`, for example the south coast of England at 5,000 px and Normandy at 6,000 px.
  - **Close views:** 10 m Copernicus Sentinel-2 true colour (`meta.sentinel`: one cloud-free June scene, two tiles around the beaches). It fades in only as the camera zooms close.
    - A base tile counts as covering the view when it holds 90% of it, so close-up tiles never show as boxes over the sea.
    - Ask the owner before downloading a Sentinel scene (about 370 MB).
- **Rivers:** thin translucent traces over the real water. Named rivers from OpenStreetMap (Orne, Caen Canal, Merderet) are credited as ODbL.
- **Place labels:**
  - Off-white `#F5F3EE` with a soft dark shadow, never coloured glows.
  - Key towns in semibold capitals ("BAYEUX", "CAEN"); minor towns in regular weight.
  - A minor town with no clear spot is simply left out (the `[Layout QA]` lines in the log are expected).
- **Disclose in `loss_note`:** the imagery shows the modern landscape.

## 5. The armies (Layer 3)
- **Soldier figures:** code-drawn, in **solid army colour with a thin dark outline** (`unit_edge` `#0A0F18`, width 1.1; owner rule of 5 Dec 2026, after "army's colour too white").
  - Allies blue `#4D8DFF`; Germans red `#F0473E` (`meta.palette`).
- **Scale:** 1 figure = 2,000 men (`meta.unit_scale`). Numbers are rounded down and labelled "about".
- **Formation labels:**
  - Unit names in bold capitals beside the grid ("1ST & 29TH INFANTRY DIV").
  - A formation that fades out or routs loses its label.
- **Phone-first grouping:** at most 4–6 formations per scene. In the wide midnight view, the formations are grouped by beachhead ("Utah & US airborne", "Omaha", "Gold & Juno", "Sword & 6th Airborne") with summed figures, so the five beachheads read on a phone.
- **Positions:** each beach force sits on its landing point, never half in the water.
  - Illustrative positions (exact locations not published) are kept in a separate `X` table in `build_story.py` and disclosed in `loss_note`.

## 6. Motion (Layers 2 and 4)
- **Camera:**
  - The film opens on a wide establishing shot that glides into scene 1 while the armies fade in.
  - Each scene opens with an eased move from the previous one (camera, troops, arrows), with a whoosh.
  - During the hold, the map drifts 3.5% inward, so nothing is ever frozen.
  - A jump of more than 1.5 view-widths flies like a map app: it pulls out, crosses and settles.
- **Arrows:**
  - Tapered, gently curved arrows (`curve` 0.12) that grow while the troops move.
  - An optional italic caption fades in ("192nd Panzergrenadiers").
  - `route: true` on the main moves only (the fleet's crossing) leaves a glowing white dashed trail that stays for the rest of the film.
- **Locate sequence** (`locate: {country, wide}`), used on 12 scenes whenever the film points to a place:
  1. The camera pulls out to the wide view.
  2. The country's border draws itself on in gold with a glow and a moving head, then fills with a soft red tint.
  3. The camera zooms in on the place, and the tint fades as it closes in.
  4. Only then does the location stamp pop in.
- **Focus-area highlight** (`highlight: {area | country, name, lift}`; owner rule: highlight the area the story is pointing at):
  - When the story reaches an area, its outline draws itself on in brand gold with a glow and a moving head (2.2–2.6 s), flashes, then fills with a soft channel-red tint (1 s). It fades out over the next scene's first second, or stays faintly with `persist: true`.
  - `lift: true` makes the area rise off the map (soft shadow, brighter fill, thin white rim). Use it for **the one area the film dwells on**; on D-Day that is the Omaha sector.
  - D-Day used four beach sectors, each lit as its landing starts: Omaha (Vierville to Sainte-Honorine-des-Pertes, lifted), Gold (the landings between Le Hamel and La Rivière), Juno (La Rivière to Saint-Aubin) and Sword (Saint-Aubin to Ouistreham).
  - The limits come from the sources. The outline follows the real shore, traced from the film's own Sentinel-2 image (`research/beach_sectors.py`: the northernmost beach sand in each column, then a strip 350 m to each side).
  - **Never draw an area the sources don't bound.** Utah has no stated extent, so it got no highlight.
  - Use it 2–5 times per film (a country entering the story, a beach, a front, an occupied zone, the gap an attack drives into), never on every scene.
  - Write the limits into `loss_note` ("drawn approximately along the modern shore").
  - A highlight starts once the camera has landed, so it can share a scene with `locate`.
- **Location stamps** (`stamp: {name, coordinates, detail}`), used on 11 scenes:
  - A pin with an opening ring and a small overshoot.
  - The name in bold capitals over a red rule ("PEGASUS BRIDGE").
  - Latitude and longitude to two decimals, plus a detail line ("Caen Canal").
- **Battle markers** (`markers`): crossed swords that stay for the rest of the film, labelled with the scene's time ("7:25 a.m.").
- **Callouts** (`callouts: {text, detail, coordinates}`): short captions lettered on the map with a pointer line and no frame ("CAEN / not taken until July").
- **River traces** (`trace`): when the narrator names a river or canal, it draws itself on in 1.8 s (1.2 s on a repeat) with a glow and a moving head, then its name pops in. Use `label_at` / `label_side` to place a name by hand when two lines are close (the Orne and the Caen Canal).
- **Portrait cards** (`portrait: {img, name, role, anchor}`), 5 in the film (Stagg, Eisenhower, Howard, Rudder, Taylor):
  - Real public-domain photographs, greyscale, cropped to the face, in a round frame.
  - The name in Garamond, the role underneath; "(later photo)" when the photo is not from 1944.
  - `anchor` puts the card beside the place with a connector line.
- **War symbols** (`engine/war_icons.py`): flat top-view silhouettes in army colour with white outlines, animated in real seconds.
  - **Kinds used here:**
    - `warship` (13 placed ships steaming offshore with a wake, `drift` 12);
    - `landing_craft` (6 runs to the beach, 4.5 s each, with a wake);
    - `plane` (4 troop-carrier streams, 3.0 s);
    - `glider` (3, 3.0 s);
    - `shell` (4 naval bombardment salvos, 1.2 s each, with impact bursts);
    - `tank` (3, rolling with dust).
  - `salvo: n` sends several one after another, each landing with a burst and an expanding ring.
  - Symbols stand for the kind of weapon reported, not for numbers or real size (say so in `loss_note`).
- **Parachute drops** (`drops: {coordinates, radius_km, count}`): canopies open over scattered spots and leave small dots where sticks landed. Used for the 6th, 101st and 82nd Airborne.
- **Living motion (Gate 0 motion library, 11 Dec 2026, `engine/motion_fx.py`; shown in `projects/motion_demo`; approved by the owner 11 Dec 2026 as part of the hybrid look):** answers the owner's "flat animation" critique. Every beat that uses these keys is drawn frame by frame to its end (no still drift), the camera settles early (`move_sec`, default 30% of the beat, 2.5-4 s) so the action plays on a steady view, and each event's sound from the effects library lands on its frame, panned to its place (`motion_fx.sound_events`).
  - `flights`: aircraft formations (`vee`, `line`, `echelon`, `stream`) with ground shadows that show height; `attack: "dive"` (peel off in turn, dive, bomb, pull out), `"torpedo"` (low run, drop, the wake runs to the target, water column), `"level"` (a stick of bombs). Use for any air attack; never more than 2 formations on screen.
  - `flak`: anti-aircraft bursts (dark puffs with a light rim, so they read on dark imagery) with tracers from gun positions.
  - `fires`: flickering flames with a glow and a rolling charcoal plume downwind; `persist: true` keeps a fire burning for the rest of the film (burning ships, oil, cities).
  - `guns`: artillery or naval gunfire, muzzle flash and smoke, shells on an arc, bursts scattered round the target.
  - `icons[*].fate`: `list`, `sink` (oil slick, bubbles, rings, the hull goes under), `capsize` (rolls keel-up, anti-fouling red), `explode` (fireball, shock ring, debris, then fire); `fate_at` in seconds.
  - `tilt` (0..1): the map leans into a 3D oblique view with a haze on the horizon; HUD cards stay flat. 0.3-0.5 for attack scenes; ease back to 0 for overviews.
  - Photo `pan`: `{from, to, zoom}` travels across an archival photograph.
  - Positions, numbers of aircraft and timings are illustrative unless sourced: say so in `loss_note`.
- **Explainer look (Gate 0, 11 Dec 2026, `engine/explainer.py`; owner direction "use best practice from this" with two map-explainer Shorts, study in `STYLE_REFERENCE.md`; shown in `projects/explainer_demo` as before/after on the Six-Day War; approved by the owner 11 Dec 2026 as part of the hybrid look):** answers "same template" and the dashboard frames. Nothing on screen that the narrator is not saying; each element arrives on the word.
  - `meta.hud: "clean"`: no clock card, minimap, loss box, timeline bar, bottom card, left portrait card or town names; a formation is named only by a `label` cue; credits stay as fine print. The date is a big serif hero that rolls to the new moment, then steps aside to a small chip at the top left when the first element arrives (placed away from the action).
  - Beat `cues` (`at` = a word or phrase of the narration, or seconds; `until`; `keep`): `tag` (gold ring + red name tag, pops), `ring`, `measure` (distance line + label), `note` (italic serif note written in, arrow drawn to the place), `number` (big number, `count_to` counts up), `ratio` (n of m people figures), `fill` (bold flat colour, `focus` dims the rest, `label`), `morph` (one sourced shape grows into another), `label` (a formation's name), `dim` (question beat), `flash` (the answer).
  - Vector `cue`: the arrow (and its route trail) grows from that word over `grow` seconds.
  - `meta.captions: true`: burned-in captions, current word in gold, the script's spelling at the owner's timing.
  - Word timings: `python engine/explainer.py words <slug>` transcribes each recorded line offline and aligns it to the script; the recording is only read.
  - Beats drawn frame by frame push in slowly to their end (3.5%), so the picture is never still and the next move starts where it ended.
- **Hybrid look (Gate 0, 11 Dec 2026; owner direction "incorporate this with Motion library demo reel so that hybrid animation will make the film strong"; shown in `projects/hybrid_demo` as before/after on five Pearl Harbor attack scenes; **approved by the owner 11 Dec 2026 (\"approved, use the hybrid look for the next film\"): the default look for the next film**):** the living-motion library and the explainer layer together, both on the owner's spoken words. Motion carries the action; the explainer names it and counts it.
  - Word cues for motion (`engine/explainer.py`, `_resolve_motion`): `flights`/`flak`/`guns`/`fires` `cue` = the element starts on that word; flights `hit_cue` = the first bomb or torpedo lands on that word (computed from the attack geometry, `motion_fx.first_hit`); icons `fate_cue` = a ship's fate (explode, capsize, sink, list) starts on that word. They become the library's own `start`/`fate_at`, so the frame and its sound (`motion_fx.sound_events`) agree. `from_list: true` starts a capsize from the angle a ship was already listing at.
  - One hero at a time: no big number, note or pictogram within 1 s of an explosion or capsize (the build prints `[Layout QA]` if one does); the hero date steps aside as soon as the first cued element (label or motion) arrives.
  - Name the thing, then show what happens to it: the tag lands on the ship's name, the hit on the verb ("suffered"), the fate on its word ("explosion", "capsized"), the number on the number. Tags go on the side away from the fireball and the smoke's drift.
  - Tilt (0.3-0.45) on attack scenes, flat (0) on data and overview scenes; flat overlays (tags, rings, notes) are projected onto the tilted map (`renderer.tilt_point`), so they stay pinned to their place.
  - Frame close (phone-first): the berths of Battleship Row are 0.0012° apart, so placed ships read as single ships only in views up to about 0.065° wide; on wider views shrink them (`scale` 0.5) so the row reads as one line of ships.
  - Clean HUD and captions on; fires set with `persist` keep burning (and are heard faintly) in later scenes.
  - Aircraft paths, counts, flak and the moment each ship is hit follow the narration: disclose it in `loss_note`.
  - Ships under way (Pearl Harbor v2 pilot, 11 Dec 2026, approved by the owner with the pilot, 12 Dec 2026): icon `path` = `[[lon, lat], ...]` with `path_cue` (she gets under way on that word) and `path_end_cue` (she stops on that word), eased start and stop, a wake while moving; a `fate` then plays where she stopped (Nevada: under way on "underway", aground at Hospital Point on "grounded", listing on "preserve"). Icon `hit_cue` = a bomb flash and smoke that follow the ship; flights `track_icon: "<name>"` aims each bomb at where that moving ship is when it lands. Trace the route on the satellite image so it stays on the water (draw it over a flat frame first); say in `loss_note` that the route is illustrative.
  - Scene grade (same pilot, approved by the owner with the pilot, 12 Dec 2026): beat `grade` = `{warm, dark}` (0-1, eased between scenes), a low-sun warm wash and a darkening drawn over the base map only, so fires, ships, aircraft and labels stay bright. Pearl Harbor uses it as "warm morning, darkening as the smoke builds" through the attack (warm 1.0 to 0.65, dark 0.05 to 0.3); keep `dark` at or under 0.3 on close harbour views or the water turns muddy on a phone. Disclose it in `loss_note` (a grade, not a record of the light).
  - Open in motion (Pearl Harbor v2 segment 1, 12 Dec 2026, approved by the owner, 12 Dec 2026): `meta.open_in_motion` = `{zoom: 1.08}` makes the film start on its first scene with no establishing glide or title card: the picture fades up from black (cue `fade_up` `{sec}`) while the camera pushes in from 8% wider; the opening line (the owner's `hook.wav`) is scene 0 (`beat_id` 0; the build takes `hook.wav` for it), so every word-cue works on it. Beat `hero_until` = the word on which the big date steps aside. Use it when the treatment chooses an opening "already in motion" instead of a counter hook or signature title.
  - Word-timed camera (same segment): beat `camera_cues` = `[{at, bbox, sec}]` eases the camera to a new view on a spoken word, within one scene (the burning row, out to the airfields on "Aircraft", back on "escape"); the next scene starts from the last view. Keep the stays at least 3 s long and land tags only after the camera has arrived (numeric `at`, seconds into the line).
  - Big type over the map (same segment): cue `title` = `{text, sub, pos, size, words: [{text, at}]}` rises into place above any dim; one question word at a time on a dark beat ("Why?", "What for?", "How did it fail?"), and the film's title over the harbour with its three key words pinned under it on their own words. Cue `dim` `hold_in: true` starts a scene already dark (a question carried over a scene change) until the answer's flash. Cue `fill` `edge: false` gives a soft area with no outline (an oil slick, illustrative).
  - Background chapters (Pearl Harbor v2 segment 2, approved by the owner 12 Dec 2026): beat `grade` `{cool: 1}` lays a slate wash over the map (flat, tilt 0), so the viewer knows the film has left the morning; it eases back to the warm grade with the camera. Cue `gauge` `{coordinates, label, level: [from, to], dur}` is a tank that drains while the narrator speaks (oil reserves); cue `window` `{from, to, dur}` closes two brackets round an area ("a narrowing window"); `note` takes `size`. A fleet's crossing: placed ships with one shared `path` (offset per ship) moving from one word to another, wakes only, no route line; say in `loss_note` that the crossing is illustrative.
  - Warnings and signals (Pearl Harbor v2 segment 3, approved by the owner 12 Dec 2026): `measure` with `style: "morse"` draws a dot-dash signal line (intercepts, a message sent), `cut: true` stops it short with a red X (the message that never said where); cue `radar` `{coordinates, reach, sweep_sec}` is a scope with range rings and a turning sweep, cue `blip` `{coordinates, n, spread, grey}` is the return that pulses and turns grey when the warning is set aside; parked aircraft are placed `plane` icons with a two-point `path` and `keep_heading: true`, sliding wingtip to wingtip on the spoken words, and `appear_cue` (a word) so they fade in only once the camera is close. A close-up of one place can get its own cloud-free Sentinel-2 tile: `meta.sentinel.tiles[]` `scenes` (which scene it is made from) and `max_view` (drawn only on views narrower than that, so wide shots already approved do not change). All illustrative: say so in `loss_note`.
  - Losses, recovery and the ending (Pearl Harbor v2 segments 5-8, 12 Dec 2026; built and rendered under direction #47, "no need to show me", so the owner sees them first in the rough cut): cue `planes` `{n, color, cols, pos, scale, gap, label}` is a pictogram grid of aircraft (say "1 symbol = N aircraft" on screen); cue `ledger` `{names, fates, y, width, hidden, scales}` is the battleships in profile along the bottom, and each fate lands on its word: `sink` (settles, tower tips still showing), `beach`, `damaged` (amber), `restore` (rises back and turns blue), `grey` (a wreck partly showing), `appear` (a hidden extra hull, e.g. the target ship Utah); fates apply in order, each from the state the ship was left in, so the same row tells the loss and the recovery; cue `compare` `{heads, rows, pos}` is two ledgers side by side in a dark panel; cue `hull` `{pos, length, n, order, each}` is a hull cut into compartments that turn from flooded (dark) to sealed and pumped out (light) one by one, with a swatch legend; icon `midget_sub`; any cue can name its own library effect with `sfx` (`sfx: null` for silence), e.g. a distant explosion under each ring of a coordinated offensive. Beat `fires_out: true` drops fires that persist from earlier scenes (a flash-forward, days later); fires also fade out on views wider than about 3 degrees, so a harbor fire never reads as a huge blast on an ocean-wide map. A NASA tile with `always: true` extends the base imagery past its edge on every view (the eastern US, the far north). Endings: the last line alone in serif over a dimmed map (`dim` + `title`), the score eased down under it, then a quiet end card on one low note. Gate 4 motion audit (frames at 10 fps, caption band excluded, any stretch over 4 s where only the hold drift moves): a ledger or overview scene whose changes are small and far apart holds still too long, so give it `camera_cues` on the spoken words (a slow push toward the ships being named, then across to the next place; keep pinned rings clear of the ledger band). Hide a tag (`until`) while the camera moves in past its place, and bring it back on its next mention, so it is never clipped at the frame edge. Joining segments: never concatenate the segments' own mixes (each fades its score at its edges, a one-second dip at every join); mix them again as stems and crossfade the score over 1.5 s at each join and into the end card (`engine/segment_render.py --stems`, Pearl Harbor v2 `research/rough_cut.py`).
- **Drawn sea chart and ancient siege pieces (Siege of Tyre Gate 0, 13 Dec 2026; demo `projects/tyre_demo`; approved by the owner 13 Dec 2026, #56):** `meta.map_style: "chart"` draws a clean code-drawn sea chart (`engine/chart.py`): sand land, deep-to-shallow water from a Sentinel-2 shallow proxy, a slow swell, the coast redrawn every frame from dated land masks (`gis/chart_*.npz`, e.g. `bc332`, `today`) morphing smoothly between them (signed-distance blend); the real Sentinel-2 photo is a stage of its own (`photo`), feathered at its edges, used only on the "today" moments. Beat `chart` holds the state; cue `{type: "chart", at, dur, to: {...}}` eases any field on a word: `shore` (stage index), `bank` (clear water over a sand bank), `photo`, `road` (0-1, the gold road grows with block courses) and `road_w` (widening), `island` (red tint), `walls` (two-tone walls rise), `breach` (a fallen section with rubble), `towers` and `burnt` (towers char), `drift` (sand particles along the coast that stop at the road), `haul` (stone flowing to the road head). War symbols `galley` (oars sweep while under way or with `rowing`) and `fireship`; icon `burning_at`/`burning_cue` sets a ship on fire. Cue `diagram` `{kind: "fireship", side, labels}` builds a side-view cutaway part by part on a dark card (labelled illustrative). Number cues are kept inside the frame (measured on the final count). Effects: 13 "ancient" library effects (surf, gulls, stonework, tower creak, oars, splash, chain, arrow volley, distant shouts, ram, wall collapse, catapult, melee). When: one place told across time, coastal sieges, ancient and pre-modern films where satellite imagery would show the modern town. When not: battles whose story is the modern terrain (use the satellite grades). Disclose reconstructed coasts as approximate.
- **Chart for a whole film, and new explainer pieces (Siege of Tyre, 14 Dec 2026; segments built under the owner's "Approved, complete the film", #58):**
  - *Regional views on the chart film:* Natural Earth land (`gis/natural_earth.geojson`) carries views wider than `chart.WIDE_DEG` (0.30°); from `FADE_DEG` (0.12°) the detailed grid, its coast and the photo fade into it (edge-feathered), so a camera can fly from the island to the region (Issus, Cyprus, the Levant) and to another country (Thermopylae) without a box edge. The measured rasters' rims are continued before padding (`chart._rim`), so no band ends hard at the grid's edge.
  - *Chart fields:* `plan` (gold dashed planned course of the road, 0-1), `stakes` (dark posts along both road edges up to the road head), `streets` (today's OpenStreetMap streets, `gis/streets.json` from `research/streets.py`, growing out from the causeway; credit OSM, ODbL).
  - *Explainer:* beat `hero_steps` `[{at, big, small, chip, until}]` (the hero date changes on words: TODAY / 332 BC / TODAY / 480 BC); vector `until` (an arrow fades on a word, e.g. the march arrow once the camera closes in); highlight `end` (a country's tint goes before close views, where its coarse border would cross the sea); dim `under_text: true` (the map dims under numbers and captions, which stay bright, for the human cost); `measure` from a place to today's shore with a tag and no number when the narration gives none ("kilometres away").
  - *Sourced areas as fills:* a strip of sea that is land today traced from the dated masks (`research/areas.py`, `strait`), an approximate band of an ancient sea (Thermopylae), tapered at its ends and smoothed, never a boxed shape.
  - *Shorts from the owner's own Short recordings:* anchors pair each Short phrase with the same moment in the film (`research/shorts.py`, `plan_picks`); the scene runs between anchors at the speed that lands the next anchor on its word (0.5-2.5x), so the film's word cues fall on the Short's words; a change of scene is a cut.
  - *Fixed in the engine during the Tyre rough cut (14 Dec 2026):* the clock card keeps the previous scene's own line (`clock_main`/`clock_note`) until the new scene's move begins, so no placeholder date flashes at a join (Tyre showed "1 January 1900" for 1/6 s at every join; `engine/timeline.py`); in Shorts the compact clock card follows `hero_steps` (TODAY / 332 BC) like the landscape chip, and the diagram card fits the narrow frame, centred (`engine/renderer.py`, `engine/chart.py`); the master and the Shorts aim at -1.5 dBTP with a -2 dBFS limiter, because the AAC encode adds about 0.9 dB (`research/rough_cut.py`, `engine/shorts.py`). Check at Gate 4: crop the clock card at every join, frame by frame.
  - When: one place told across time with a regional context (an island, a delta, a harbour). When not: when the whole story is regional (use the satellite or parchment looks).
  - Colours carry meaning and stay fixed for the film (e.g. blue = ground Israel took, red = Egyptian-held); one strong fill at a time; numbers on screen only when spoken and sourced.
- **Climax scenes** (`climax: true`): 4 in the film (Pegasus Bridge, Utah, Omaha, the Panzer counter-attack). The music lifts with a rising sweep and an impact.

## 7. Type sizes (phone-first; most viewers watch on a phone)
| Level | Size at 1080p | Used for |
|---|---|---|
| Headline | 44–48 px | Date, bottom-card headline |
| Primary | 34–40 px | Quote body, stamp name, card body |
| Map labels | at least 26 px | Unit names, key places, arrow captions, portrait name |
| Secondary | at least 22 px | Minor towns, coordinates, roles, legend rows |

- Neighbouring levels differ by about 1.2–1.33.
- When text is too small, cut what is on screen before enlarging anything.
- Check every scene at 640x360 and 390x219 (`renderer.py --preview` writes `previews/phone_check.png`, including mid-motion frames).
- No more than about 6 map labels and 3–4 moving symbol groups at once. The action fills at least a third of the frame and stays clear of the HUD corners and the bottom 15%.

## 8. Narration and voice
- **Voice:** the owner's own recording in Google AI Studio, model `gemini-3.8-flash-tts`, **voice Charon**, the whole script in one take.
- **Style field** (`research/voice/style.txt`), with the tone fitted to the story:
  > A calm, grounded documentary narrator with a warm, low voice, telling the story of a single day in 1944. A natural documentary pace of about 145 words per minute, clear diction, no theatrical flourishes. Quiet and measured in the planning scenes; hushed and suspenseful through the night drops; taut and slightly faster as the landings begin; grave and slower where men die, above all at Omaha; steady and sober through the afternoon; reflective at midnight. Quotes are spoken plainly, as a narrator reading someone's words, never acted. Numbers are spoken plainly and carefully. Never triumphant. End the final scene slowly, leaving silence after the last line.
- **Text box:**
  - Each scene starts with a square-bracket tone tag (`[calm, warm documentary narrator, hushed, suspenseful]`), which the model does not speak.
  - Heavy scenes end with `<short pause>`; `<long pause>` separates scenes.
  - Written by `research/voice_script.py`, which produces `full_script.txt`, `scenes.json` and `style.txt`.
- **Checking the take:**
  - `research/split_voice.py` compares the take with the script word by word (offline faster-whisper; use `small.en` for the final check, because `base.en` skips words).
  - The tool cuts `hook.wav`, `01.wav` … `30.wav` into `audio/import/`.
  - **Known problem:** AI Studio sometimes repeats a passage. On D-Day it read scene 24 twice, then scenes 23–25 again. Cut the repeats at silences rather than re-recording, and keep the raw take as `full_raw.wav`.
  - **Known problem (Six-Day War):** the model sometimes speaks the square-bracket tone tag aloud ("Quiet, somber…"), in the owner's take and in single-scene re-records alike, and a re-take of the same text often repeats it. Check every clip by transcript and cut the spoken tag at the silence before the real first word; keep the original as `take1/NN.wav`. A re-record can also mishear a name (Whisper heard "Dion" for "Dayan"): splice in the original take's good half instead.
- **Writing rules:**
  - Plain spoken sentences, with times said as words ("half past six").
  - Estimates prefixed with "about", ranges where sources disagree.
  - Quotes attributed exactly (said vs. wrote, to whom), and say "by one account; others say …" where needed.
- **Pronunciation:** `meta.pronunciations` holds respellings for the voice only (Caen "Kahn", Ouistreham "Wee-streh-am", Pointe du Hoc "Pwant doo Ock"). On-screen text keeps the real spelling.

## 9. Sound
- **Mix:** `meta.sound_style: "punchy"` (`engine/sound_design.py`).
  - **Narration:** goes through a broadcast chain.
  - **Music:** a minor-key bed by mood, about 26 dB under the voice. `mood: "calm"` for the decision, the BBC broadcast, Pointe du Hoc's empty casemates and midnight; `"battle"` elsewhere.
  - **Scene changes:** a trailer boom, with a sweep and a short dip (to about half, never silence) before it on climax scenes.
  - **Never a sound break (owner rule, 6 Dec 2026):** the score is continuous and dynamic from the cold open to the end card; it rises and falls with the story (builds through battle scenes, gentle swells on calm ones, lifts on climaxes, softer on quotes) but never drops out.
  - **Pulse:** a soft clock-tick pulse under the narration.
  - **Battle bed:** a living battle bed under battle scenes.
  - **Effects:** panned to the action.
- **Scene sound cues used:**
  - `winter_wind` on the storm forecast;
  - `cannon_salvo` on the bombardment;
  - `bell_toll` on the final balance.
- **Loudness:** −14 LUFS integrated, true peak at most −1 dBTP. AAC overshoot to about −0.5 dBTP has been accepted twice.

## 10. Accuracy (the 3 locks, as run on D-Day)
1. **`research/FACTS.md`:** every fact tagged with its source. It includes a coordinate table of every place, snapped where possible, and a section listing each portrait's file, licence and source.
2. **Lock 2 audit:** the fact-checker agent compares the story with FACTS before recording, and the corrections go back into `build_story.py`. Rules:
   - "about" on estimates;
   - ranges where sources disagree;
   - casualty labels say what they count ("killed, wounded, missing or captured");
   - "modern borders" on the minimap;
   - every illustrative or approximate thing listed in `meta.loss_note`, which goes into the video description.
3. **Lock 3 visual check:** preview frames and the phone check before the build; frames from every scene of the finished film after it. Fix things by changing a scene's camera view or caption, never by moving a historical position.
   - D-Day examples: Normandy view shifted south so Bayeux cleared the quote card; a caption shortened so it cleared the timeline.

## 11. Packaging
- **Titles:** a trio for YouTube Test & Compare, each 70 characters or fewer, the main search phrase first in A:
  - A: "D-Day, Hour by Hour | Satellite Battle Map (6 June 1944)" (search)
  - B: "At Omaha Beach, Everything Went Wrong at Once (D-Day 1944)" (story)
  - C: "156,000 Men Landed on D-Day, and Caen Still Held" (paradox)
- **Thumbnails** (`research/thumbnails.py`): one per title, each completing its title without repeating its words.
  - A frame of the finished film, cropped clear of the HUD.
  - 1–3 concrete words in heavy block type with a black stroke, at 15–25% of the height.
  - One focal colour (channel red) for the number.
  - A mid-tone slate panel behind the words, never near-black.
  - A hairline light edge, and the bottom-right 15% left empty for YouTube's time stamp.
  - Check every thumbnail at 168 px wide.
  - D-Day words: A "5 BEACHES / 1 DAY", B "27 TANKS SANK", C "5 KM SHORT".
- **Shorts:** three native vertical 1080x1920 Shorts (`research/shorts.py`), each linking to the full film. The map is redrawn vertically, 25% larger, with a gold kicker, a 2–4 word headline and word-timed captions.
  - **hook:** the cold open, into Omaha at H-hour, ending on a cliffhanger.
  - **moment:** Taylor's "two kinds of people", then the climb up the bluffs.
  - **loop:** the whole day in about 36 s, with eight new lines recorded in Charon via `research/gemini_tts.py loop`. The last line ("It all began the night before.") runs into the first, so it repeats without a seam.
  - **Hybrid films (Pearl Harbor v2, approved by the owner 12 Dec 2026):** a living scene (aircraft, fires, ships' fates, word cues, the
    clean HUD) is drawn on every vertical frame to its end, never as one held picture (`engine/shorts.frame_jobs`,
    the same timing as the film's `beat_plan`). Word-timed camera moves get vertical views too (`vertical_story`
    `cue_focus` = `{(beat, k): (cx, cy, w)}`). Where two places of one scene do not fit a phone frame, the Short
    adds its own camera cue on the word (scene 9: Southeast Asia, then Pearl Harbor on "military") or leaves out a
    tag that would sit off screen (Saratoga), in the project's `vertical_edits`; the film is unchanged. Tags slide
    inside the frame, the hero date and titles shrink to fit, and the ship ledger stands in two rows above the
    captions. Hook and moment are consecutive scenes played straight through (no cut inside the score); the
    hook can be the film's own opening when the film opens in motion. The loop runs over one of the film's
    approved segment scores (`loop_mix(score=...)`), its next 1.5 s crossfaded into its start, and its last line
    plays the opening scene up to the frame where the first line's picture starts. Loop lines are the owner's
    recordings (`audio/import/loop_XX.wav`), captions timed by offline Whisper.
- **Upload kit:** `research/youtube.json`, containing:
  - the titles, description and chapters (11 chapters, by scene);
  - the sources, the three hashtags and tags (500 characters or fewer);
  - the pinned comment and playlist.
- **Disclose:** a synthetic narrator voice, the Copernicus Sentinel and OpenStreetMap credits, and the illustrative positions (in the description). YouTube's "AI use" question: No unless one of its four cases applies (`brand/CHANNEL_METADATA.md`).

## 12. Best practices that make an Era Overlay film stand out
These come from the reference films studied (`brand/STYLE_REFERENCE.md`), the owner's feedback and the lessons of
eight films.

**Hook and retention**
1. **Open on a number, not a date.** The cold open counts up to one sourced, surprising number ("156,000") and closes on a single red line that sets the question the film answers ("By midnight, Caen was still in German hands."). The first frame is already moving.
2. **Promise the clock.** The opening subtitle says exactly what the viewer will get ("Hour by hour, from the decision to midnight"). The running clock card then keeps that promise in every frame.
3. **Something changes every 3–5 seconds.** A camera move, an arrow growing, a stamp landing, a border drawing on, a symbol launching. The hold drift (3.5%) means the picture is never still, even during a long sentence.
4. **Re-hook at the turns.** Each new phase opens with a change of view, sound (a boom, a sweep on climax scenes) and tone. Chapters follow the same turns, so YouTube's chapter bar reads as a story ("05:30: the bombardment", "06:30: Utah and Omaha").
5. **Give the worst moment time.** Spend 4–5 scenes where the stakes peak (Omaha: the bombs missed, the tanks sank, Dog Green, "two kinds of people", up the bluffs). Lower the music under quotes, softer but never silent.

**Clarity on a phone**
6. **One idea per scene.** One place, at most 4–6 formations, about 6 labels and 3–4 moving symbol groups. If a moment is busy, split it over two scenes.
7. **Always show where we are.** Every new place gets the locate pull-out and a location stamp. The area the story is about gets a highlight (lifted for the key one). Every river, canal, ridge or border the narrator names draws itself on as it is named.
8. **Frame close.** The action fills at least a third of the frame. Use wide views only for establishing shots, locate pull-outs, long camera jumps and the final balance.
9. **Group for the wide shot.** In wide summary views, merge formations by sector with summed figures ("Gold & Juno") instead of crowding many small grids.
10. **Colour carries meaning, nothing else.** Army colour only in figures, arrows and symbols. Gold for borders and named features, red for the focus fill, white for labels. No decorative colour.

**Trust (the channel's edge)**
11. **Every number has a source; every estimate says "about"; disputed numbers become ranges.** Cards say what they count ("killed, wounded, missing or captured").
12. **Real people, real words.** Portrait cards from licensed real photographs, and quotes attributed exactly ("said to his men", "as reported", "by one account"). A cut-down quote shows its cut ("…start the war from right here.").
13. **Say what is approximate.** Illustrative positions, symbol counts, traced shorelines and modern imagery all go into `loss_note`. It goes into the description, where viewers who check will find it.
14. **Real ground.** Satellite imagery of the actual place (Sentinel-2 close-ups) with the real rivers and coast. Viewers recognise it, and it is what sets the channel apart from cartoon maps.

**Sound and voice**
15. **One narrator for the channel** (Charon), calm and never triumphant, with a tone tag per scene (hushed at night, taut at the landings, grave where men die, reflective at the end).
16. **Sound follows the picture.** A boom on each scene change, effects panned to where the action is, a battle bed only under fighting, a bell on the final toll, softer music under quotes; the score never breaks. Effects dip about 7 dB while the narrator speaks and play at full level in the pauses, so every word is clear (owner, 12 Dec 2026; `meta.fx_duck`). Loudness −14 LUFS.

**Ending and packaging**
17. **End on the cost and a question.** The final scene states the sourced toll. The end card asks the viewer a specific, answerable question ("Which beach should we map minute by minute next?"), which drives comments.
18. **Three titles, three thumbnails.** Each thumbnail completes its title with 1–3 concrete words (a number, a command, a verdict) over a real frame that shows the clash. Run all three in Test & Compare.
19. **Shorts that point home.** Three per film (hook, moment, seamless loop), each linking to the full film. The loop's last line runs into its first.

**Still to try** (backlog in `brand/STYLE_REFERENCE.md`, item numbers as there):
- a count-up number with a split bar for comparisons (strengths, losses) (3);
- one-word concept cards in large Garamond capitals (5);
- big serif lettering for the 2–3 places that matter (6);
- a slight 3D tilt on establishing shots (8);
- Part 1 / Part 2 Shorts series (10).

## 13. A typical scene in `build_story.py`
```python
beat("1944-06-06T00:16", SWORD_ORNE,
     "Sixteen minutes after midnight, the first glider landed beside the bridge over the Caen Canal. Major John "
     "Howard's men took it, and the bridge over the Orne, within fifteen minutes. It was the first Allied action of "
     "D-Day.",
     ev("00:16: Pegasus Bridge", "The first Allied action of D-Day"),
     vectors=[vec("Channel north", "Pegasus Bridge", curve=0.08, icon="glider", salvo=3, impact=False),
              vec([-0.24, 49.70], "Horsa Bridge", curve=-0.05, icon="glider", salvo=2, impact=False)],
     stamp=stamp("Pegasus Bridge", detail="Caen Canal"), locate={"country": "France", "wide": NORMANDY},
     markers=mk("Pegasus Bridge"), corps=[G716()], climax=True,
     trace=[dict(river("Canal de Caen à la Mer", "Caen Canal"), start=1.0, label_at=[-0.307, 49.222], label_side="left"),
            dict(river("L'Orne", "Orne"), start=2.2, label_at=[-0.234, 49.272])],
     portrait=portrait("howard.jpg", "Major John Howard", "Glider force at the bridges", anchor="Pegasus Bridge")),
```
Each scene has:
- a `datetime`, so the clock runs continuously between scenes;
- a named camera view (`[lon0, lat0, lon1, lat1]`), close for action and wide only for establishing shots, locate pull-outs and the midnight balance;
- the narration paragraph;
- one bottom card;
- at most 4–6 formations;
- the features from §6 that this moment needs (a highlight where the scene is about an area), and no more.

## 14. Checklist for the next film in this style
1. Read `brand/FILM_LOG.md`, `CLAUDE.md` and this file. Pick the topic, the narrator (Charon) and who writes the script.
2. Research: `research/FACTS.md` with source tags, a coordinate table and a portrait licence list.
3. `research/build_story.py`: places table (`P`), illustrative points (`X`), camera views, formation helpers and scenes. Plan where the locate, highlight (2–5, one lifted), trace, stamp and portrait moments go, and source every highlighted area's limits.
4. Lock 2: the fact-checker agent, then corrections.
5. Previews and the phone check (`renderer.py --preview`); fix the layout by changing views and captions.
6. Voice: `voice_script.py` → the owner records the whole script in AI Studio (Charon) → `split_voice.py` checks it and cuts the scenes.
7. Full build (`build_full_video.py --project <slug>`), then the Lock 3 frame check. Redraw only the scenes that need it with `--beats` (scene numbers are **0-based** there: scene 9 is `--beats 8`).
8. Loudness check (−14 LUFS), thumbnails (`research/thumbnails.py`), Shorts (`research/shorts.py`) and the upload kit.
9. Make a smaller 1080p copy to send; then add the film's entry to `brand/FILM_LOG.md` and `brand/film_log/<slug>/`, and commit.

---

## Change log (add an entry after every film)
- **20 Dec 2026, `troy_schliemann` (pilot approved, #97; an archaeology film, the owner's audit: "the cross-section is the visual identity"):**
  - **New: the section through a settlement mound** (`diagram` kind `mound_section`, `engine/mound.py`): a near full-frame dark card over a dimmed map; the hill's layers (`layers`, bottom to top, illustrative thicknesses) draw their boundaries one by one on "bands", numerals pop in on "names", and each idea lands on its word: `callouts` (a dot on the band's edge, a leader to the right column, a 36 px title and a 27 px line; `dy` separates neighbours), `light` (a band lit red or gold, `mark` `crack` for a collapse or `scorch` for fire, `dim_others` for the overlay moment), `bracket` (a time span between two bands), `split` (a band drawn in halves, Troy VIIa/VIIb), `trench` (the excavator's cut with a red edge; `glow` lights the edge where it passes named bands), `wall` (an inset of a wall profile with its height), `portrait` (a licensed photograph in the right column while the section is introduced) and `headline` (the thumbnail's words, big, in the sky band). Every key in `steps` is a spoken word; `until` on a part names a step key. Use it for any story told through layers in the ground (tells, cores of a city, a quarry face); never call it to scale (`note`: "Diagram, not to scale", and in `loss_note`).
  - **Scene entry:** the scene opens on the real place (Sentinel-2) with its big date; the card and its dim rise on the first spoken word that introduces the subject ("architect"), so the date never sits over the card.
  - **Music parts:** a short run-in (6-12 s) made ElevenLabs Music repeat that section's length with seconds of digital silence (5 takes); segment parts are made without `--run-in` and checked with silencedetect before drawing; the cue sheet asks for a sustained low string pad underneath and avoids rests between phrases.
  - **Segment 1, the hook (approved #98): the film opens inside the section** (`open_in_motion`, beat `hero: false`, cues `at: -1.6` so card, dim and quote are there from the first frame; the date as the small chip only). New `mound_section` keys: `camera` (a list of `{step, z, focus: [fx, fy], dur}`: the section is drawn into its own zoomed inset, so the camera can start close on a detail, pull back to the whole cut on a word and drop down the cut to the rock; focus is in section fractions, x across, y from rock 0 to peak 1), `pillar` (`{x, w, top, glow, crumble}`: a pillar of the hill's own layers left standing in the cut with a building of stone courses on top; it glows on one word and falls in dust on another), `chips` (`{step, text, pos, color, until}`: name tags in the right column) and `veil` (`{step, level}`: the card darkens for the title). Rule: a quote must be gone before another title rises in the same place, and a title rises only after the camera has settled. Engine fix: an open-in-motion film's first scene no longer shows its own end state (title, fallen building) in the first 0.35 s.
  - **Segments 2-5 and 7 (owner's waiver #99: designed, checked and drawn without a preview each):** when the place is too small for the photo (the mound is about 20 pixels at 10 m), tell the dig inside the section, not on the map. New `mound_section` keys: trench `f0` + `dig` [{step, f, dur}] (the cut deepens on words; the floor narrows to `floor_w` at the rock), `terrace` {step, x, w, depth, w_label/w_step, d_label/d_step, faint, progress [{step, p}]} (a planned cut drawn dashed in gold with its measures; `progress` lowers the hill inside it), `workers` {step, n, until} (small figures with swinging picks on the lowered ground), `slip` {show, step, back, side} (a slab of the cut's wall slides onto two figures; they reappear with a gold ring), `ghost` {step, until} (what was inside the cut shows faintly, then fades), `arrow` {step, label} (down the cut), `markers` [{step, band, x}] (a gold findspot diamond), `counters` [{step, to, dur, fmt, round, sub, pos}] and `ledger` {step, title, rows, each} (big numbers and a list in the right column, above the card), pillar `appear`/`gone`, mark `walls`, and a band lit twice takes the colour of its latest light (ember, then red). Hero steps `chip_only: true` move the date in the top-left chip while a card fills the frame. Rules: `until` names a step key, never a word; a section scene continues from the previous one's state (trench depth, terrace) so segments join without a jump.
  - **Joins between section scenes (rough cut, 20 Dec 2026):** a scene that continues the previous scene's section takes `cut_in: true` on its `mound_section` cue: it is drawn at full strength from the first frame while the previous section fades out on top, so only what changes (a list, a label) crossfades and the map never flickers through. The date chip now starts each scene on the last date the previous scene showed (its last `hero_steps` label), not on that scene's own date, so no older date flashes for 0.1 s at a join (`engine/timeline.py`).
  - **Section in a Short (Troy Shorts, 20 Dec 2026):** in the upright frame the `mound_section` callouts have one place, above the section, so only the newest is shown there and the one before it fades as it arrives; the lit bands and their numerals keep the earlier ones on screen. The landscape film is unchanged.
  - **Thumbnail from the owner's brief (D, 20 Dec 2026, in the test, not yet a house style):** a cut-away 3D section of the place as the thumbnail's subject (grass cap going back, layered face with stones and burnt debris, the excavator's wedge edged in red, tiny workers to show scale), the real Sentinel-2 landscape behind as a ground plane in perspective (each row a distance from the site, each column a bearing), a comic display title (Bangers, SIL OFL: off-white with grain, thick black stroke, orange glow, drop shadow), sticker badges with an arrow to the exact layer, and a licensed portrait in a brass oval (`projects/troy_schliemann/research/thumbnail_d.py`). Use it when the story is a cut through the ground; keep labels to what the film can source, and judge it by the test result before making it a house style.
- **19 Dec 2026, `thermopylae_480bc` (pilot approved, #79; the first ancient battle):**
  - **New: the ancient sea over the real photo** (`meta.chart.photo_base`, `engine/chart.py`): the 10 m Sentinel-2 photo of today is the map, and the coast of the battle's time (`gis/shore_states.npz`, traced from a published reconstruction, Kraft et al. 1987) is washed over it in deep teal; the band along the old shore narrows near the key place (`band_near`); a word cue (`chart_cue` with `wash: 0`) fades the old sea away on the reveal line so today's farmland appears. Use it whenever a coast, river or lake has moved since the event; disclose "approx." in the map credit (`meta.map_credit`).
  - **New: ancient formations** (`engine/squads.py`, beat `squads`): `hoplite` and `persian` figures (40 px) in blocks with `moves`, `waves` (surges toward a point and back), `falls`, `drown` (figures slide into the water with splash rings and a heavy splash effect) and `fades`, all on spoken words. Keep every block on the land of the time (check against the old coast mask, not today's).
  - **New: uncertain routes dashed** (vector `dashed: true`): a dashed line in the army colour with a white casing that draws itself on, no bold arrow, its caption saying "route uncertain".
  - **New: a light arrow storm** (guns `kind: "arrows"` with `arrow_color`, `arrow_len`, `arrow_n`, `src_spread`): off-white shafts with a dark casing and red fletching from archers spread along a line, readable over dark ground on a phone; keep `dur` short so the storm ends before the next idea.
  - **New: vector `scale`** (a bolder arrow on a wide view) and compare panel `cols` (column centres, for a long range such as "tens of thousands to ~300,000").
  - **Night:** a `dim` with `under_text: true` at about 0.45, so the note and path stay readable.
  - **Cloud renders:** EB Garamond and Selawik (SIL OFL, `assets/fonts/`) stand in for Garamond and Segoe UI when those are not installed.
  - **Segments 1-3 and 5 (approved #80-#83):** cut-away cards on a dimmed map for what a map cannot show: a drilled core sinking through its layers (`diagram` kind `core`), a cross-section across the pass (`pass_section`, bracket and marsh on their words), and the spring-rock section (`travertine`: layers stack over the dashed old ground on "stack"; `dock` moves the card to the right half so the map shows beside it, type kept at 84% or more). Always labelled "diagram, not to scale".
  - **New: the line cue** (`cues` type `line`, `engine/explainer.py`): a river, channel or dated coast drawn on along its length on a word; `flow` sends silt grains down a river to its mouth, `head` marks a mouth, `dashed` for dated or uncertain lines, a tag label at `label_at`. Rivers from OpenStreetMap (ODbL, credited); old mouths where today's course meets the reconstructed coast, marked approx. Use it whenever the narration names a river or a dated coast; dated coasts stay on screen to the end of the scene (the overlay moment: 480 BC, 1830, 1876, today).
  - **New: the coast steps through time on spoken dates** (`chart_cue` shore 0 -> 1 with the dated dashed lines landing on their words), then the young land glows softly (`fill` without edge, clipped to a soft lens, never a straight window edge).
  - **New: icons fade out on a word** (`vanish_cue`), so placed ships never linger into the next idea; the 279 BC triremes stop short of a mud band (`fill`, width illustrative) with a cut measure (red X).
  - **Segments 6-7, the whole film and Shorts (#84-#86, Shorts drafts 19 Dec 2026):** the whole film joined from segment stems with the score crossfaded at every join (`research/rough_cut.py`); a segment that runs out of memory while drawing is resumed with `ERA_RESUME=1` and fewer workers (frames already drawn are kept). Shorts without new narration (`research/shorts.py`): hook = the film's opening scene, moment = the tail of one scene from a sentence start (`start: (word, -0.35)`), both with the film's mastered sound faded in/out; spoken dates shown as numbers in the captions ("four eighty" -> 480). Engine fixes for the phone frame: `title` cues centre and stay below the headline band (fy at most 0.70); `gauge` labels wrap to two lines and the gauge stays inside the frame; a map title that repeats the Short's headline is dropped in `vertical_edits`.
- **11 Dec 2026, `pearl_harbor_1941` (the owner's own script, a documentary explainer):**
  - **Owner's brief: "Do not animate reconstructed attack routes or tactical movements."** The attack is told by stamps, restrained damage markers at the berths and airfields, and real photographs; no arrows over Oahu. Use this approach whenever the sources cannot carry routes or the story is "why", not "how".
  - **New: archival photo cards** (`engine/cards.py`, beat `photo` `{img, caption, credit, side, anchor?, focus?, width}` or a list shown in turn across the move). Public-domain photographs only (NARA, NHHC, Library of Congress via Commons, 960 px standard thumbnails); a slow push-in to about 6% so the hold never freezes; caption 33 px, credit fine print; map labels keep clear of the card.
  - **New: chapter cards** (beat `chapter` `{kicker, title}`): the script's own chapter titles ("WHAT SURVIVED", "THE FLEET RECOVERED") over a deep veil for the first ~3 s of the beat.
  - **New: the loss tally panel** (beat `tally`): people and equipment in separate groups, one column per side, cells that count up as they are named (`new`), dashes where no figure applies, and the ship status row (sunk / beached / damaged hulls). Fill it over consecutive beats as the narration names each figure.
  - **New: damage markers** (marker `style: "damage"`): a red dot in a soft ring with its time; earlier hits shrink to faint dots. For ships hit at their moorings and airfields, where crossed swords would claim a fight.
  - **New: a clock for films told out of date order:** beat `clock_cut` (jump to this beat's date, no sweep through years or backwards), `clock_main` / `clock_note` (the card's lines for a span: "1941 · The plan", "1942 – 1944 · Flash-forward", "Back to December 1941"). `meta.timeline_bar: false` (the bar would jump), `meta.unit_legend: false` (no troops).
  - **New: Pacific mode.** Longitudes run 0-360 (Hawaii = lon + 360) so a view can cross the date line; Natural Earth, NASA GIBS, terrain tiles and Sentinel reprojection all handle it; stamps print real longitudes.
  - **New: the `"ocean"` satellite grade.** NASA's open ocean is near-black and a Pacific map read as a black screen on a phone; the darkest water-coloured pixels are pulled to one deep-sea blue, and finer tiles are drawn over land (plus 2 km) only, so their sea never shows as boxes. Sentinel close-ups keep their own water.
  - **New: Sentinel-2 windows instead of whole scenes.** When a swath edge runs through the place (it ran straight through Pearl Harbor), search the neighbouring orbit for a same-day pair of tiles, compare small crops by eye for clouds over the key spot, and read only the needed window of each COG (rasterio over `/vsicurl/`, about 60 MB instead of 2 x 180 MB). Later scenes are brightness-matched to the first, and pixels touching a swath edge are skipped (no dark seam line).
  - **New: `meta.sentinel_prefer`.** The cloud-free Sentinel-2 image is drawn over land whenever it is a fair size on screen, not only when a close view needs its sharpness: the coarser NASA Oahu tile had clouds over the harbour on the wider views. Real clouds in the Sentinel scene itself stay, so a highlight over cloudy mountains gets a light tint (`fill_alpha` 0.08), or the clouds turn pink.
  - **New: signature openings for films told out of date order.** The running date line counts through the film's years in order and settles on the span ("1937 – 1944") instead of jumping between dates; `opening.spot` places the title block by hand when the story's markers fill every quarter of the wide view (Pearl Harbor: the open sea below Hawaii).
  - **Voice:** the transcript check caught a scene recorded from the old script (oil "roughly 18 months") and one broken sentence; both were regenerated in Charon with `gemini_tts.py` and level-matched (the owner's originals kept in `audio/import_orig/`).
- **7 Dec 2026, owner rule: no template titles.** "The intro and outro look like a template." From the next film on, openings and closings are drawn from the film's own data (`engine/signature.py`, default in `build_full_video.py`):
  - **Opening:** the wide story view (`story_camera`), the film's routes, markers and stamps drawn on in beat order, a running date line, the title block placed in the map's quiet quarter (`pick_spot`), a glide into scene 1 ending on the film's first frame. The cold-open hook plays over the same wide view.
  - **Closing:** HUD falls away, areas draw on, routes and pins replay, the stat pinned to its place (`closing.anchor`), the call to action on the emptier half and "Up next" on the other (`closing_side`, named in the upload kit).
  - **When not:** `meta.title_style: "classic"` only to rebuild an older film exactly as published.
  - **Check:** at 2.5 s and 4.3 s of the opening (names clear of town labels, the title block clear of routes) and at 3 s and 7 s of the closing (stat callout and leader, "Up next" frame) before the full build.
- **6 Dec 2026, `six_day_war_1967`:**
  - **New owner rule: dynamic music, never a sound break.** The score runs from the cold open to the end card; the pre-boom dip only falls to about half, quotes soften the music but never silence it, calm scenes swell gently (`engine/sound_design.py`, now the default for every film).
  - **New: `hide_time` beats.** The hour only orders the beat; the clock shows the date alone and markers are labelled with the date, so a film never shows an invented hour.
  - **New: `meta.clock_suffix`** ("Israel time") when the sides kept different clocks (Egypt and Syria were an hour ahead).
  - **New: per-beat `unit_label`.** A whole-theatre overview drawn at 1 figure = about 10,000 men, one block per front, so a phone can read it; the scale change is disclosed in `loss_note` and the description.
  - **New: `meta.profile_elevation`** fetches a detailed elevation grid for a small ridge profile (built, then left out of this film when the profile panel crowded the Golan view).
  - **Fixed in the engine:** a "·"-separated list on a card wraps between its items and drops the dot at the break (`TextFitter`, `_split_groups`).
  - **Portraits:** Wikimedia refuses scripted downloads (robot policy); only Nasser's card was fetched. Missing portrait images are skipped by the renderer, so the owner can add them later and redraw those beats with `--beats`.
- **6 Dec 2026, `dday_1944`:**
  - **New: focus-area highlight on sourced sectors.** Beach strips traced from the film's own Sentinel-2 image; the key one lifted.
  - **New: WWII symbols.** `plane`, `glider`, `landing_craft`, `shell`; parachute `drops`.
  - **New: solid-colour soldier figures with a dark outline** (owner: "army's colour too white").
  - **New: OSM river traces with hand-placed names** (`label_at`, `label_side`).
  - **New: anchored portrait cards with "(later photo)".**
  - **New: beachhead grouping for the wide summary view.**
  - **New: three thumbnails from clean crops of film frames**, with heavy block type on a slate panel (`research/thumbnails.py`).
  - **New: Shorts loop lines recorded in Charon** with `gemini_tts.py loop`.
  - **Fixed in the engine:**
    - close-up tiles never show as boxes over the sea (a base tile covering 90% of the view counts as covering it);
    - labels keep 8 px from the frame edge;
    - Shorts follow `meta.base_mosaic: false` and draw the map per frame, so locate pull-outs stay inside the map;
    - the Shorts cold open wraps its red closing line to the vertical frame;
    - Shorts vertical views (`FOCUS`) are set from the beats' measured unit, stamp and arrow pixels, not by eye.
  - **Voice:** cut AI Studio's repeated passages instead of re-recording.
- **Earlier films:** see `brand/FILM_LOG.md` and `brand/STYLE_REFERENCE.md` (the parchment look, the satellite dark-glass HUD, the slate ridge grade, territory shading, war symbols, the locate sequence, country highlights, phone-first scenes, the punchy sound).
