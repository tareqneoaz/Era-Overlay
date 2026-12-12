# Directions ledger: everything the owner has directed, in one place

Read this at the start of every film, and check it at every gate of `brand/PRODUCTION_WORKFLOW.md`. Each line has
how it is enforced and how it is checked. When the owner gives a new direction, add it here in the same session,
with the date and the owner's words. Never delete a line; mark it "replaced by" if the owner changes it.

| # | Date | Direction (owner's words where recorded) | Enforced by | Checked at |
|---|---|---|---|---|
| 1 | 11 Dec 2026 | "Your generated seems like AI slop": follow the five-gate workflow, nothing built without the owner's yes | `brand/PRODUCTION_WORKFLOW.md` | Every gate |
| 2 | 11 Dec 2026 | "You has changes voiceover": the owner's voice is never changed or replaced | `engine/voice_lock.py`: the build and Shorts stop if the take differs from `audio/import_orig/` or narration would be generated without `research/voice_approval.json` | Gate 2 list, Gate 4 voice audit |
| 3 | 11 Dec 2026 | "Same template for each video": each film gets its own structure, opening and ending | Treatment + sameness check | Gate 1 |
| 4 | 11 Dec 2026 | "Same boring piano background music": a score per film | Workflow section 2; the build and Shorts stop without an owner-approved `meta.music` | Gate 1 brief, Gate 3 sample, Gate 4 music audit |
| 5 | 11 Dec 2026 | "Flat animation": every scene moves, with sourced motion | Workflow section 3 | Gate 3 motion plan, Gate 4 motion audit |
| 6 | 11 Dec 2026 | "Forgetting which I directed earlier": this ledger, checked at every gate | This file | Every gate |
| 27 | 11 Dec 2026 | "Before animating you should take approval segment by segment" | Gate 3b: plan, then clip, per segment | Gate 3 |
| 28 | 11 Dec 2026 | Animated war elements and coloured, boundary-marked areas in every film (Pearl Harbor had no aircraft at all and ships in only 4 of 47 scenes) | Segment plan must list them | Gate 3 |
| 29 | 11 Dec 2026 | "The sound effect should be realistic and loud enough to hear properly" | Effects library; `meta.fx_gain` (default 0.55, about 6-8 dB under the voice) | Gate 3 clips, Gate 4 |
| 30 | 11 Dec 2026 | "You should take approval a sample of background music" | Gate 3a, before any animation | Gate 3 |
| 31 | 11 Dec 2026 | Adopted: three-column script, pilot segment, fast previews, shared effects/motion libraries, viewer review after each upload | `brand/PRODUCTION_WORKFLOW.md` Gates 0, 2, 3, 6 | Every gate |
| 32 | 11 Dec 2026 | "I want to provide a raw script, title for the film, and thumbnail text": the owner's words are used as given; Claude suggests changes as a list, the owner decides | Workflow "What the owner provides" | Gate 1, Gate 5 |
| 33 | 11 Dec 2026 | "As the workflow changes you might need to update your file and give me to download" | `make_reference_pack.py`, run after every change to the workflow, engine or instructions; the new zip is sent to the owner | After every such change |
| 34 | 11 Dec 2026 | Effects library approved ("approved"): the 26 ElevenLabs effects and their level under the voice (`demo_under_voice.mp3`, about 7 dB under, fx_gain 0.55) | `assets/sfx/catalog.json` `approved_by_owner`; every build uses them | Gate 3 clips, Gate 4 |
| 35 | 11 Dec 2026 | "Use ElevenLabs Music for the score": every film gets its own score from ElevenLabs Music, built from a composition plan; the built-in loop is not used | Workflow section 2; `meta.music` points to the film's score after the owner approves its sample | Gate 1, Gate 3a |
| 36 | 11 Dec 2026 | Clock card: "text almost overlap" (date and day/time line nearly touching) | `engine/renderer.py`: day/time line 56 px under the date (Shorts card likewise); card shortened when there is no figure legend | Every phone check |
| 37 | 11 Dec 2026 | "Use best practice from this" (two map-explainer Shorts: Berlin's capital, the five communist countries; with screenshots of our own Russia-Ukraine and Six-Day War frames): nothing on screen the narrator is not talking about; each element arrives on the spoken word; one big date at a time; bold flat fills; name tags, notes, big numbers; captions with the current word lit; the picture never still | `engine/explainer.py` (`meta.hud: "clean"`, `meta.captions`, beat `cues`, vector `cue`), words timed from the owner's own recording; study in `brand/STYLE_REFERENCE.md`; demo `projects/explainer_demo` (waiting for approval) | Gate 1 (the treatment chooses the look), every segment preview |
| 38 | 11 Dec 2026 | "Incorporate this with Motion library demo reel so that hybrid animation will make the film strong": the explainer look and the living-motion library used together, every aircraft, hit and ship's fate on the narrator's word, the explainer naming and counting what the motion shows | `brand/ANIMATION_STYLE.md` section 6 "Hybrid look"; `cue`/`hit_cue`/`fate_cue` keys; demo `projects/hybrid_demo` | Gate 0 approval, then Gate 1 (treatment picks it per scene) and every segment plan |
| 39 | 11 Dec 2026 | "Approved, use the hybrid look for the next film": the hybrid look (motion library + explainer layer on the spoken words) is approved and is the next film's look; the motion library and explainer look are approved as its parts | Gate 1 treatment names the hybrid look and, per scene, its motion and cues; `meta.hud: "clean"`, `meta.captions: true`; `brand/ANIMATION_STYLE.md` section 6 | Gate 1, every segment plan, Gate 4 |
| 40 | 11 Dec 2026 | Pearl Harbor (hybrid look) treatment: "keep all five fixes, hybrid replaces the rule, approved": the five script fixes F1-F5 kept (the existing take is reused read only); the hybrid look replaces #7 for this film, with aircraft paths and counts disclosed as illustrative | `projects/pearl_harbor_1941_v2/research/TREATMENT.md` (approved); `meta.loss_note` | Gate 2, every segment, Gate 5 description |
| 41 | 11 Dec 2026 | Pearl Harbor (hybrid look) music sample: "approved" (segment 1, low strings and timpani building into the pizzicato of segment 2, under the owner's lines): the cue sheet is the film's score brief | `projects/pearl_harbor_1941_v2/research/music.json` (`approved`); whole score from it once the story is timed; `meta.music.owner_words` = "approved" | Gate 3b pilot, Gate 4 |
| 42 | 11 Dec 2026 | "Regenerate the effects too": the effects library made again on the paid ElevenLabs plan (commercial licence), same prompts | `assets/sfx/catalog.json` licence note; the effects are heard again in the pilot segment | Gate 3b |
| 43 | 12 Dec 2026 | Pearl Harbor (hybrid look) pilot, segment 4, the attack: "approved, go on to segment 1": the pilot is the standard for the rest of the film, with Nevada's route under way, the warm morning grade darkening under smoke and the segment's score (one near-silent second cut out) | `brand/ANIMATION_STYLE.md` section 6 (ships under way, scene grade: approved); `research/music.json` | Gate 3c, every segment preview |
| 44 | 12 Dec 2026 | Pearl Harbor (hybrid look) segment 1, the shock: "approved, go on to segment 2": the film opens already in motion over the burning row (no title card), the camera moves on the spoken words, the three questions and the title as big type over the map | `brand/ANIMATION_STYLE.md` section 6 (open in motion, word-timed camera, big type: approved); `meta.open_in_motion` | Every later segment, Gate 4 |
| 7 | Pearl Harbor script | "Do not animate reconstructed attack routes or tactical movements" (applies when the owner's script says so; **replaced by #40 for the hybrid Pearl Harbor film**) | Story choice | Gate 1, Gate 3 |
| 8 | 7 Dec 2026 | "The intro and extro looks like template": openings and endings drawn from the film's own story | `engine/signature.py` + treatment | Gate 1, Gate 3 |
| 9 | 6 Dec 2026 | "Background music should be dynamic. Should not have a sound break" | Score runs continuously and changes with the story | Gate 4 music audit |
| 10 | 6 Dec 2026 | Record every approved style in `brand/ANIMATION_STYLE.md`; pick the best-fit style per film | Treatment lists the techniques | Gate 1, Gate 5 |
| 11 | 6 Dec 2026 | Highlight the area the story points at (gold draw-on), limits from the sources | `highlight` beats | Gate 3 |
| 12 | 5 Dec 2026 | "Army's colour too white": figures in solid army colour, thin dark outline | Engine default | Gate 3 frames |
| 13 | 1 Dec 2026 | Phone first: every scene readable at 640x360 and 390x219 | `previews/phone_check.png` | Gate 3, Gate 4 |
| 14 | 1 Dec 2026 | Locate sequence whenever the film points to a place | `locate` beats | Gate 3 |
| 15 | 1 Dec 2026 | War symbols animated in real seconds, never "like a still image" | `engine/war_icons.py` | Gate 3, Gate 4 motion audit |
| 16 | 1 Dec 2026 | Country highlight in every film, 2-5 times; **no flags**, border and tint only | `highlight` beats | Gate 3 |
| 17 | 30 Nov 2026 | Narrator voice: Charon (AI Studio, gemini-3.8-flash-tts), the same narrator on every film | Voice lock | Gate 2 |
| 18 | 29 Nov 2026 | Real people in thumbnails only as licensed photos, cut out, never covering the map | `research/thumbnail_*.py` overlap measure | Gate 5 |
| 19 | Nov 2026 | Title trio (or thumbnail test), the owner's title and thumbnail prompts applied literally; no AI images | Title audit | Gate 5 |
| 20 | Nov 2026 | The owner's own voiceover is checked word by word; only differing scenes are re-recorded, **by the owner** | Gate 2 list | Gate 2 |
| 21 | Nov 2026 | Three vertical Shorts per film (hook, moment, loop), each linking the film; every line in the owner's voice | Shorts script | Gate 5 |
| 22 | 16 Nov 2026 | Sound: "punchy" trailer-style mix (A/B test) | `meta.sound_style` | Gate 3 sample |
| 23 | Nov 2026 | Phone-readable type scale; never enlarge text blindly | `CLAUDE.md` type scale | Gate 3 |
| 24 | Standing | Satellite map with dark-glass HUD; no mascots, props, cartoon faces or AI images | Engine | Gate 3 |
| 25 | Standing | PC has 7.6 GB: never build during another heavy render; never stop the owner's renders | Ask first | Before any build |
| 26 | Standing | Every number sourced; ranges where sources disagree; estimates say "about" | Lock 1-2 | Gate 1, Gate 4 |
