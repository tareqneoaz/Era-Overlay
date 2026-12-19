# Production workflow: approval gates, nothing built without the owner's yes

Written 11 Dec 2026 after the owner's review of Pearl Harbor: "AI slop. You changed the voiceover, you give the
same template for each video, the same boring piano background music, flat animation, and you forget what I
directed earlier." Extended the same day with segment-by-segment approval, a music sample, realistic audible
effects, and five production improvements the owner adopted (three-column script, pilot segment, fast previews,
shared libraries, learning from viewers). This file overrides any older step in `CLAUDE.md` or the era-overlay
skill that says to build first and show the owner afterwards.

The failures and the rule that answers each one:

| Failure | Cause | Rule |
|---|---|---|
| The voice was changed | Scenes 07 and 32 of the owner's take were replaced and the loop Short's lines were generated, without asking | **Voice lock** (section 1) |
| Every film looks like a template | One fixed structure (counter hook, map fly-in, bottom cards, closing callout); only positions varied | **Treatment + sameness check** (Gate 1) |
| The same boring music | One code-generated piece for every film; mood only changed its loudness | **A score per film, sample approved first** (section 2, Gate 3a) |
| Flat animation, few war elements | "No invented routes" was read as "nothing moves"; Pearl Harbor had no aircraft and ships in 4 of 47 scenes | **Three-column script, motion library, pilot segment, motion audit** |
| Effects unrealistic and too quiet | One synthesised cannon sound, 14 dB under the voice | **Effects library, 6-8 dB under the voice** (Gate 0, section 4) |
| Earlier directions forgotten | Directions scattered through a 300-line `CLAUDE.md` | **Directions ledger** (`brand/DIRECTIONS.md`) checked at every gate |
| No way to know what works | The process ended at upload | **Viewer review after each upload** (Gate 6) |

Each gate ends with something the owner can look at or listen to, and a plain question. Claude does not start the
next gate until the owner says yes. Silence is not a yes.

## What the owner provides for each film (owner rule, 11 Dec 2026)
The owner starts every film by giving Claude three things:
1. **The raw script**: the owner's words. Claude may suggest changes (facts that do not hold up in the sources,
   unclear lines, timing), always as a marked list; the owner decides each one. Nothing is reworded silently.
2. **The film's title**: used exactly as given. Claude may point out a problem (length over 70 characters, a
   fact), but does not replace it or run its own title audit unless the owner asks.
3. **The thumbnail text**: the words on the thumbnail, used exactly as given. Claude designs the thumbnail around
   them (picture, layout, colour) and shows the owner options of the design, not of the words.

## Gate 0: Shared libraries (built once, approved once, reused by every film)
Built before the next film, then extended only with the owner's approval.
- **Effects library** (`assets/sfx/`): realistic effects sorted by kind (aircraft engines and dives, bombs and
  explosions, anti-aircraft fire, artillery, small arms, tanks, ships and horns, sea and wind, sirens, crowds,
  radio). Generated with ElevenLabs sound effects (owner's key) or licensed recordings the owner supplies. Every file
  is level-matched and listed in `assets/sfx/catalog.json` with its source and licence. The owner listens to the
  library (a short demo of each kind) and approves it.
- **Motion library** (`engine/war_icons.py` and friends): aircraft formations and dives, fire and smoke that
  grow and drift, ships listing and settling, artillery flashes, impacts, a slight 3D map tilt, photo pans. Shown to
  the owner as one **demo reel** (about 60-90 s, with effects) and approved once, so films use them instead of
  reinventing or forgetting them.
- **Music approach**: which source the channel uses (section 2), approved once. Each film still gets its own score.

## Gate 1: Treatment (before any research script or code)
A one-page plan built from the owner's raw script, title and thumbnail text, shown to the owner. It starts with
the fact check of the raw script (claims that the sources do not support, with the source) and Claude's suggested
script changes as a marked list. Then:
- **The question the film answers**, in one sentence.
- **Structure**, chosen for this story from the menu below, and why.
- **The opening**: the first 15 seconds, written for this film (not the counter hook by default).
- **The ending**: what the last 20 seconds show and say.
- **One new visual idea** this film adds, and which library and `brand/ANIMATION_STYLE.md` techniques it uses.
- **Music brief**: instruments, tempo, key, how it changes chapter by chapter.
- **Lessons from viewers**: what the last films' viewer reviews (Gate 6) say to do or avoid, and how this film
  acts on them.
- **Sameness check**: a table comparing this film with the last three in `brand/FILM_LOG.md` on structure,
  opening, ending, music, colour grade and the main visual device. Anything repeated is listed with a reason.
  Two or more repeats in the first five rows means the treatment is redone.
- **Directions check**: every line of `brand/DIRECTIONS.md` that applies, and how the film meets it.

Structure menu (add to it; never use the same one three films running):
countdown to a moment · mystery and reveal (the answer held back to the end) · two sides told in turn ·
one place across time (the map is the character) · one object or person followed through the story ·
"what if it had gone the other way" (with only sourced facts) · myth against record · day by day / hour by hour.

## Gate 2: Three-column script, then the owner's recording
1. **The owner's script is laid out in three columns**, scene by scene: what the narrator says (the owner's
   words, with only the changes the owner accepted at Gate 1) | what moves on screen (war elements, coloured and
   border-marked areas, lines, photos, numbers, camera) | what is heard (effects from the library, music section).
   Kept in `projects/<slug>/research/script_av.md`. The owner approves all three columns together; this is the plan
   every segment is checked against later.
2. The owner records the narration (AI Studio, Charon) **including the Shorts lines**, so every line in every
   video is the owner's take.
3. Claude transcribes the take and gives the owner a list: scene, what the script says, what was spoken.
   **Claude changes nothing.** The owner decides for each line: keep, re-record, or (only if the owner says so)
   trim a few words at a pause.
4. If the owner provides an ElevenLabs key and chooses a voice, the same rule holds: only the voice the owner
   picked, only lines the owner approved, settings saved in `brand/voice.json` so every film sounds the same.

## Gate 3: Music sample, pilot segment, then segment by segment
**3a. Music sample first.** Before anything is animated, the owner hears about 60 seconds of the film's own
music under the real narration, and approves it or asks for another. No segment is animated on a score the owner
has not approved.

**3b. Pilot segment at full quality.** One segment of 60-90 seconds (usually the film's biggest moment) is made
completely: animation, war elements, outlined areas, realistic effects, music and the owner's voice, at 1080p.
Sent with phone-size stills (640x360). Once approved it is the standard the rest of the film must match; if it is
not approved, the problem is fixed here, before any other segment is made.

**3c. The remaining segments, one at a time, in order.** For each segment:
1. Claude shows its rows of the three-column script, with any change since Gate 2 marked.
2. Claude sends a **fast preview**: the segment at low resolution (about 480p, 12 frames a second), with voice,
   music and effects, ready in minutes instead of hours.
   Before any segment (preview, pilot or full quality) is sent, Claude runs speech-to-text on the finished file
   and confirms the narration is in it, word for word and on time with the captions (Thermopylae, 19 Dec 2026:
   the pilot went out with music and effects only, because the story had no voice files listed; the segment tool
   now attaches the locked take itself and stops if a narrated scene has none).
3. The owner approves the preview or asks for changes; changes are made and previewed again.
4. Only after the owner's yes is the segment drawn at full quality, and Claude moves on to the next segment.

**Every segment must have:** animated war elements (aircraft, ships, missiles, tanks, fire, smoke, impacts),
coloured and border-marked areas where the story points to a place, and realistic effects on the actions. A segment
without them needs a reason the owner accepts.

**Effects must be realistic and loud enough to hear properly**: taken from the effects library, placed on the
action they belong to, with key effects about 6-8 dB under the narration (not the old 14 dB). **While the voice
speaks, effects dip lower so every word is clear** (owner, 12 Dec 2026; about 7 dB, story `meta.fx_duck`), and
play at full level in the pauses. The owner judges the level in each preview.

## Gate 4: Rough cut
The approved full-quality segments joined into the film at 1080p. Claude first runs its own checks and only then
sends it:
- **Motion audit**: measured from the frames; any stretch longer than 4 seconds where only the slow drift moves
  is listed and fixed or justified.
- **Voice audit**: every narration file compared byte for byte with the owner's take (`audio/import_orig/`):
  identical except for owner-approved trims.
- **Music audit**: no gap, no repeat of a previous film's score (the cue sheet is compared).
- **Effects audit**: every effect in the three-column script is present and audible at its moment.
- **Directions report**: each applicable line of `brand/DIRECTIONS.md`, met or not, with the frame or file that
  shows it.
- Phone check and loudness (-14 LUFS), as before.

## Gate 5: Packaging
- **Title:** the owner's, exactly as given.
- **Thumbnail:** the owner's text, exactly as given; Claude designs 2-3 picture and layout options around it
  (shown at full size and at phone size) and the owner picks.
- **Shorts and upload text** (description, chapters, tags), shown as drafts; the owner approves or edits.
Nothing is called final until the owner picks.
Then the `FILM_LOG.md` entry, written with the owner's choices.

## Gate 6: Viewer review (about 7 days after upload)
- Claude reads the video's audience retention, click-through rate and traffic sources (YouTube Studio data the
  owner shares, or vidIQ), and compares the retention graph with the three-column script: where viewers left,
  stayed or re-watched, and what was on screen and on the soundtrack at those moments.
- Written to `projects/<slug>/research/viewer_review.md`, with 3-5 concrete lessons ("viewers left during the
  40-second background section with no movement", "re-watches on the aircraft sequence").
- The lessons go into the film's `FILM_LOG.md` entry, and the next treatment (Gate 1) must say how it acts on them.
  The owner decides which lessons become standing directions in `brand/DIRECTIONS.md`.

## Section 1: Voice lock (hard rules)
- Files in `audio/import/` that came from the owner are **read-only**. Claude never replaces, splices, re-times,
  speeds up or regenerates them. A copy of the original take always stays in `audio/import_orig/`.
- Claude never generates narration in any voice (Gemini, edge-tts, ElevenLabs) unless the owner asked for that
  exact line in that exact voice. That includes Shorts and test clips that could end up in a video.
- When the take differs from the script, the owner is told and decides. "Fixing" it quietly is not allowed.

## Section 2: A score per film
**Channel decision (owner, 11 Dec 2026): "use ElevenLabs Music for the score".** Every film gets its own score
from ElevenLabs Music, made with `engine/music_gen.py` from the film's cue sheet `research/music.json` (written at
Gate 1 from the treatment: global style, what to avoid, one section per chapter with its own instruments, tempo and
intensity; section lengths come from the owner's recording). Gate 3a: `--sample <section> --run-on 14` makes one section and
carries on 14 s into the next (as the score will: one request holds several sections, so a lone section would end on
a fade of its own and could not be judged), and lays it under the owner's own lines (`sample_<n>_with_voice.mp3`,
the owner's files only read, -14 LUFS). Before the story exists the sections are timed from the owner's recording
with the build's spacing. Claude checks every sample second by second for dips and breaks before sending it (the
first Pearl Harbor v2 take dropped almost to silence for a second and was not sent). Only after the owner's yes is the whole score made (crossfaded into one
continuous track of exactly the film's length) and `meta.music` set to it with the owner's words. Needs a paid
ElevenLabs plan: the Music API refuses free accounts, and paid plans carry the commercial licence. A segment's part of the score for its preview (Gate 3c) adds `--run-in 12`: the request starts 12 s inside the previous section and that run-in is cut off again, because a request's first section otherwise opens like the start of a piece (near silent for 10-15 s, Pearl Harbor segment 2, two takes). Check every part for dips before rendering (per-second level; nothing under about -40 dB inside the segment).

The built-in score (`engine/sfx_synth.py`, `music_loop`) is one piece with one progression. It is a fallback
only, used when the owner says so. The options were (kept for reference):
1. **ElevenLabs Music** (needs the owner's ElevenLabs key and a plan that allows commercial use; check the plan
   before the first film). Claude writes a composition plan from the treatment: one section per chapter with its
   own instruments, tempo and intensity, lengths taken from the narration timings.
2. **Licensed tracks the owner supplies** (library music licensed for YouTube), cut to the chapters.
3. **A new built-in score**: different instruments, key, tempo and structure from the last three films.

Every film's cue sheet is saved in `projects/<slug>/research/music.json`, so the sameness check and the music
audit can compare films.

## Section 3: Motion rules
- No scene holds still. Every scene has at least one movement that carries meaning: something appears, spreads,
  moves, fills, counts, or is revealed, in step with the narration.
- Movement must be sourced. When routes are not documented (Pearl Harbor), move what is documented instead:
  aircraft over the places the sources say were hit, damage appearing in the order the sources give it, smoke and
  fire at the recorded places, ships settling, numbers building, photographs explored with a slow pan across the
  detail the narrator names, before-and-after maps, the camera travelling between real places.
- The three-column script lists every scene's movement; the motion audit at Gate 4 checks it.

## Section 4: Where the work runs
- **Owner's PC:** photo and archive downloads (Wikimedia refuses cloud downloads), final full-quality renders with
  the real fonts, and anything that needs the owner's accounts.
- **Cloud session:** research, scripts, plans, libraries, fast previews and checks.

## Section 5: Credentials
- Keys are never pasted in chat. In a cloud session Claude asks for the ElevenLabs key through the secure
  credential form (host `api.elevenlabs.io`, header `xi-api-key`). On the PC, the key goes in the
  `ELEVENLABS_API_KEY` environment variable, which the owner sets.

## Tools this workflow needs (status, 11 Dec 2026)
| Tool | Status |
|---|---|
| Effects library + catalog (Gate 0) | Built 11 Dec 2026: 26 ElevenLabs effects in `assets/sfx/` (`engine/sfx_library.py`, `catalog.json`), levelled to -16 LUFS, used by every build; approved by the owner 11 Dec 2026. **Made on the free plan: regenerate after upgrading** (`sfx_library.py generate --force`) so they carry the commercial licence |
| Motion library demo reel (Gate 0) | Built 11 Dec 2026: `engine/motion_fx.py` (aircraft formations, dive and torpedo attacks, flak, fire and smoke, artillery, ships listing/sinking/capsizing/exploding), 3D `tilt`, photo `pan`; reel `projects/motion_demo/motion_demo_reel.mp4`; **approved by the owner 11 Dec 2026 as part of the hybrid look** |
| Explainer look (Gate 0) | Built 11 Dec 2026 from the owner's two reference Shorts: `engine/explainer.py` (clean look with no permanent cards, hero date, word-cued tags, notes, numbers, fills, morphs, captions with the current word lit); before/after demo `projects/explainer_demo/explainer_before_after.mp4` on three Six-Day War scenes with the owner's own lines; **approved by the owner 11 Dec 2026 as part of the hybrid look** |
| Hybrid look (Gate 0) | Built 11 Dec 2026 on the owner's direction to combine the explainer look with the motion library: motion elements start, hit and sink on spoken words (`cue`, `hit_cue`, `fate_cue`), tags pinned to the tilted map, one hero at a time; before/after demo `projects/hybrid_demo/hybrid_before_after.mp4` on five Pearl Harbor attack scenes with the owner's own lines; **approved by the owner 11 Dec 2026; the look of the next film** |
| ElevenLabs music and effects client | Effects: built, regenerated on the paid plan 11 Dec 2026 (commercial use; `engine/sfx_library.py generate`; key saved as a network secret in the cloud, `ELEVENLABS_API_KEY` on the PC). Music: built and working (`engine/music_gen.py`, cue sheet `research/music.json`, sample per section with run-on, under the owner's voice, seamless joins); paid plan since 11 Dec 2026, first sample made for Pearl Harbor v2 |
| Segment render: fast preview and full quality | Built 11 Dec 2026: `engine/segment_render.py --project <slug> --beats 17-25 --music <segment score>` draws only that segment (moving in from the scene before), mixes it with the film's own sound design and the segment's part of the approved score; `--preview --fps 12` for the fast preview (half size), `--fps 60` for the pilot and approved segments |
| Motion, voice, effects and music audits (Gate 4) | To build |
| Viewer review (Gate 6) | Needs the owner's YouTube data (shared, or through vidIQ) |
