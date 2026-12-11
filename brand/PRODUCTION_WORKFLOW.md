# Production workflow: five gates, nothing built without the owner's yes

Written 11 Dec 2026 after the owner's review of Pearl Harbor: "AI slop. You changed the voiceover, you give the
same template for each video, the same boring piano background music, flat animation, and you forget what I
directed earlier." This file is the fix. It overrides any older step in `CLAUDE.md` or the era-overlay skill that
says to build first and show the owner afterwards.

The five failures and the rule that answers each one:

| Failure | Cause | Rule |
|---|---|---|
| The voice was changed | Scenes 07 and 32 of the owner's take were replaced and the loop Short's lines were generated, without asking | **Voice lock** (section 1) |
| Every film looks like a template | One fixed structure (counter hook, map fly-in, bottom cards, closing callout); only positions varied | **Treatment gate + sameness check** (Gate 1) |
| The same boring music | One code-generated piece for every film; mood only changed its loudness | **A score per film** (section 2, Gate 3) |
| Flat animation | "No invented routes" was read as "nothing moves" | **Motion plan + motion audit** (Gate 3, Gate 4) |
| Earlier directions forgotten | Directions scattered through a 300-line `CLAUDE.md` | **Directions ledger** (`brand/DIRECTIONS.md`) checked at every gate |

## The five gates

Each gate ends with something the owner can look at, and a plain question. Claude does not start the next gate
until the owner says yes. Silence is not a yes.

### Gate 1: Treatment (before any research script or code)
A one-page plan, shown to the owner:
- **The question the film answers**, in one sentence.
- **Structure**, chosen for this story from the menu below, and why.
- **The opening**: the first 15 seconds, written for this film (not the counter hook by default).
- **The ending**: what the last 20 seconds show and say.
- **One new visual idea** this film adds to the channel, and which existing techniques it uses (from
  `brand/ANIMATION_STYLE.md`).
- **Music brief**: instruments, tempo, key, how it changes chapter by chapter (section 2).
- **Sameness check**: a table comparing this film with the last three in `brand/FILM_LOG.md` on structure,
  opening, ending, music, colour grade and the main visual device. Anything repeated must be listed with a reason.
  Two or more repeats in the first five rows means the treatment is redone.
- **Directions check**: every line of `brand/DIRECTIONS.md` that applies, and how the film meets it.

Structure menu (add to it; never use the same one three films running):
countdown to a moment · mystery and reveal (the answer held back to the end) · two sides told in turn ·
one place across time (the map is the character) · one object or person followed through the story ·
"what if it had gone the other way" (with only sourced facts) · myth against record · day by day / hour by hour.

### Gate 2: Script and voice
1. The script is the owner's, or Claude's draft that the owner approves word for word.
2. The owner records it (AI Studio, Charon) **including the Shorts lines**, in the same session, so every line in
   every video is the owner's take.
3. Claude transcribes the take and gives the owner a list: scene, what the script says, what was spoken.
   **Claude changes nothing.** The owner decides for each line: keep, re-record, or (only if the owner says so)
   trim a few words at a pause.
4. If the owner provides an ElevenLabs key and chooses a voice, the same rule holds: only the voice the owner
   picked, only lines the owner approved, settings saved in `brand/voice.json` so every film sounds the same.

### Gate 3: Music sample, then segment-by-segment approval (owner rule, 11 Dec 2026)
**3a. Music sample first.** Before anything is animated, the owner hears a sample of the film's background music
(about 60 seconds, under the real narration) and approves it, or asks for another. No segment is animated on a
score the owner has not approved.

**3b. Segment by segment.** The film is split into segments (normally its chapters). For each segment, in order:
1. Claude shows the segment plan: every scene, what moves (war symbols, coloured and border-marked areas, lines,
   photos, numbers), where it comes from, and the sound effects in it.
2. The owner approves the plan or changes it.
3. Claude animates that segment only and sends a short clip of it with its own sound (voice, music, effects).
4. The owner approves the clip or asks for changes. Only then does Claude start the next segment.

**Every segment plan must answer:** which animated war elements appear (aircraft, ships, missiles, tanks, fire,
smoke, impacts: `engine/war_icons.py`), which areas are coloured and border-marked (`highlight`, `trace`), and which
realistic sound effects play where. A segment with none of these needs a reason the owner accepts.

**Sound effects must be realistic and loud enough to hear properly.** Synthesised effects are replaced by realistic
recorded or generated effects (ElevenLabs sound effects with the owner's key, or licensed recordings the owner
supplies). Each effect is placed on the action it belongs to. Key effects sit clearly audible under the voice (about
6-8 dB below the narration, not the old 14 dB), and the owner judges the level in each segment clip.

The segments approved here are the film's picture; Gate 4 joins them.

### Gate 3 (also): Look and motion samples
- **Five style frames** at full size and at phone size (640x360): the opening, two key scenes, a data card, the end.
- **A 60-second music sample** from the film's own score, under the real narration.
- **A motion plan**: one line per scene saying what moves, why, and its source (see the motion rules below).
- **An animatic**: the whole film at low resolution (about 480p, 12 frames a second, quick to draw) with the
  owner's voice and the score, so pacing and motion can be judged before hours of rendering.

### Gate 4: Rough cut
The full film at 1080p. Claude first runs its own checks and only then sends it:
- **Motion audit**: measured from the frames; any stretch longer than 4 seconds where only the slow drift moves
  is listed and fixed or justified.
- **Voice audit**: every narration file compared byte for byte with the owner's take (`audio/import_orig/`):
  must be identical except for owner-approved trims.
- **Music audit**: no gap, no repeat of a previous film's score (the cue sheet is compared).
- **Directions report**: each applicable line of `brand/DIRECTIONS.md`, met or not, with the frame or file that
  shows it.
- Phone check and loudness (-14 LUFS), as before.

### Gate 5: Packaging
Titles, thumbnails, Shorts, upload text: shown as options. Nothing is called final until the owner picks.
Then the `FILM_LOG.md` entry, written with the owner's choices.

## Section 1: Voice lock (hard rules)
- Files in `audio/import/` that came from the owner are **read-only**. Claude never replaces, splices, re-times,
  speeds up or regenerates them. A copy of the original take always stays in `audio/import_orig/`.
- Claude never generates narration in any voice (Gemini, edge-tts, ElevenLabs) unless the owner asked for that
  exact line in that exact voice. That includes Shorts and test clips that could end up in a video.
- When the take differs from the script, the owner is told and decides. "Fixing" it quietly is not allowed.

## Section 2: A score per film
The built-in score (`engine/sfx_synth.py`, `music_loop`) is one piece with one progression. From the next film it
is a fallback only, used when the owner says so.

Options, the owner picks per film at Gate 1:
1. **ElevenLabs Music** (needs the owner's ElevenLabs key and a plan that allows commercial use; check the plan
   before the first film). Claude writes a composition plan from the treatment: one section per chapter with its
   own instruments, tempo and intensity, and lengths taken from the narration timings. The owner hears the
   60-second sample at Gate 3 before the full score is generated.
2. **Licensed tracks the owner supplies** (library music with a licence for YouTube). Claude cuts them to the
   chapters and mixes them.
3. **A new built-in score**: different instruments, key, tempo and structure from the last three films, written
   for this film. The cue sheet is saved in `projects/<slug>/research/music.json` so the sameness check can
   compare it.

Sound effects: with an ElevenLabs key, the effects for each film (aircraft, explosions, ship horns, sea, crowds)
are generated from text prompts per scene and kept in `projects/<slug>/audio/sfx/`, instead of the same
synthesised set every time.

## Section 3: Motion rules
- No scene holds still. Every scene has at least one movement that carries meaning: something appears, spreads,
  moves, fills, counts, or is revealed, in step with the narration.
- Movement must be sourced. When routes are not documented (Pearl Harbor), move what is documented instead:
  damage appearing in the order the sources give it, smoke and fire at the recorded places, ships settling,
  numbers building, photographs revealed and explored with a slow pan across the detail the narrator names, maps
  of before and after, the camera travelling between real places.
- The motion plan at Gate 3 lists every scene. The motion audit at Gate 4 checks it.

## Section 4: Credentials
- Keys are never pasted in chat. In a cloud session Claude asks for the ElevenLabs key through the secure
  credential form (host `api.elevenlabs.io`, header `xi-api-key`). On the PC, the key goes in the
  `ELEVENLABS_API_KEY` environment variable, which the owner sets.
