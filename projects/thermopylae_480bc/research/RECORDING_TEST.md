# Recording sheet: Thermopylae two-minute test (18 Dec 2026, TTS-optimised)

**What this is:** a test of pace and delivery before the timeline is locked (the owner's review, DIRECTIONS #68).
It is **not** the film's take: once the script is approved, the whole film is recorded in one paste
(`research/voice/full_script.txt`), so the voice is the same throughout. Save the test outside `audio/import/`, so
no build or voice lock ever uses it.

**What it covers:** segments 1-2 of script revision 2: the hook and "Was Herodotus wrong?", up to the first
reveal. 209 words with 11 short pauses, 11 long pauses,
4 breaths and 10 tone tags: about 1:56
at 130 words a minute.

**How it is written for the voice** (the house method, `brand/ANIMATION_STYLE.md` section 8):
- each passage opens with a **tone tag in square brackets** (for example `[quiet, close, slightly ominous, slow]`):
  the model acts it and should not say it;
- `<short pause>`, `<long pause>` and `<breath>` set a human rhythm: a beat after each idea, a real silence after
  the big lines ("Many drowned.", "Fields.", the question, "a marsh.");
- punctuation does the small timing: full stops for beats, commas for small breaths, "..." for a held thought;
- the spoken words are exactly the script's (checked by `research/voice_script.py`), so nothing drifts.

Known risk (Six-Day War): the model sometimes **reads a bracketed tone tag aloud**. The transcript check catches it;
if it happens often, say so and the tone moves into the Style box.

Record in Google AI Studio:
- **Model:** gemini-3.8-flash-tts
- **Voice:** Charon

## Style box (paste exactly)

A grounded documentary narrator with a warm, low, intimate voice, speaking to one curious listener who is looking at a map of Thermopylae, where the sea of 480 BC has turned into fields. A slow, human pace, about 130 words per minute, never rushed: breathe between thoughts and honour every pause tag with a real silence. Follow the tone in square brackets at the start of each passage; never read the bracketed words aloud. Vary the energy as a person telling a story would: quiet and close at the start, curious while investigating, faster and harder in the fighting, slow and grave at the deaths, a lift of wonder at the answer, warm at the end. Quotes and inscriptions are read plainly, never acted. Numbers are said carefully. No theatrical flourishes, never triumphant. Pronounce Thermopylae as "ther-MOP-ih-lee", Herodotus as "heh-ROD-uh-tus", Xerxes as "ZURK-seez", Leonidas as "lee-ON-ih-dus", Kolonos as "KOL-oh-nos", Sperchios as "SPER-kee-os", Pausanias as "paw-SAY-nee-us", travertine as "TRAV-er-teen".

## Text box (paste exactly)

[quiet, close, slightly ominous, slow] In four eighty BC... Persian soldiers were driven into the sea at Thermopylae. <short pause> Many drowned. <long pause> [matter-of-fact, gentle] That's what the ancient historian Herodotus tells us. <long pause> [softer, wondering, slow, as if looking out over the land] But look at Thermopylae today. <long pause> Fields. <short pause> Open land. <short pause> The nearest sea is more than four kilometres away. <long pause> [a real question, curious, unhurried] So where was the sea... when this battle was fought? <long pause> [clear, confident, a little brisker] It didn't simply drain away. <short pause> Back then, the sea stood a little higher than it does now. <breath> The answer is buried under these fields, and geologists have drilled down to it. <long pause> <long pause>

[thoughtful, open, investigating] Maybe Herodotus got it wrong. <short pause> Scholars think he saw this place himself. <breath> He describes the road. A steep mountain on one side. <short pause> On the other... <short pause> marshes, and the sea. <long pause> [brisker, purposeful, a hint of intrigue] To find out where, geologists didn't look at the surface. <short pause> They drilled through it. <breath> Each core is a column of the ground itself, layer on layer, from the fields, down to the old sea floor. <long pause> [lifted, quietly excited, a discovery] The geologists found something extraordinary. <short pause> Beneath the modern plain, the old shoreline was still there. <breath> Around the time of the battle, the water reached almost to the foot of the mountains. <long pause> [slower, weighty, letting it land] Between the mountain and the sea was a narrow strip of land. <short pause> This was the battlefield Herodotus described. <long pause> [intimate, a small reveal] One core even shows what lay at the water's edge, around that era... <short pause> a marsh.

## Save and send

Save it as `test.wav` and send it here in the chat, or put it in `projects/thermopylae_480bc/audio/test/` on the PC.

Claude then, without changing the file:
1. transcribes it offline and lists every word that differs from the text, and any tone tag read aloud;
2. measures the real pace (words a minute) and how long each pause tag actually lasts, and re-times the whole script
   from them, so the running time and the first reveal (planned at about 1:00) are known before anything is
   animated;
3. notes where the delivery follows or misses each tone tag.

Nothing is edited, trimmed or regenerated.
