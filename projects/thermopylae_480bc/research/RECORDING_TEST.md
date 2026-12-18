# Recording sheet: Thermopylae two-minute test (18 Dec 2026)

**What this is:** a test of pace and delivery before the timeline is locked (the owner's review, DIRECTIONS #68).
It is **not** the film's take: once the script is approved, the whole film is recorded in one paste, so the voice is
the same throughout. The test file stays out of `audio/import/`, so no build or voice lock ever uses it.

**What it covers:** segments 1-3 of script revision 2 (321 words): the hook, "Was Herodotus wrong?" and "How narrow,
and how sure?". Segments 1-2 alone are only about 1:30 at Tyre's real pace (165 words a minute), so segment 3 is
included to make a full two minutes and to test the most claim-heavy passage.

Record in Google AI Studio, the same way as the earlier films:
- **Model:** gemini-3.8-flash-tts
- **Voice:** Charon

## Style box (paste exactly)

A grounded documentary narrator with a warm, low voice, speaking to one curious listener who is looking at a map of Thermopylae, where the sea of 480 BC has turned into fields. A natural, unhurried documentary pace of about 140 words per minute, with clear diction and no theatrical flourishes. The opening is quiet and close: let "Many drowned" land, then a short beat before naming Herodotus; say "Fields. Open land." slowly. The question "So where was the sea when this battle was fought?" is a real question, not a rhetorical one. The investigation that follows is plain and curious, a little brisker, as if working it out together; lift slightly on "something extraordinary". When a line says "look" or "here", slow down a little, as if pointing. The section on how sure the map is sounds honest and calm, not defensive. The last line, "And that is exactly why a battle was fought here.", is firm and lands. Pronounce Thermopylae as "ther-MOP-ih-lee", Herodotus as "heh-ROD-uh-tus", Kolonos as "KOL-oh-nos".

## Text box (paste exactly; only the angle-bracket tags are cues, every other word is spoken)

In four eighty BC, Persian soldiers were driven into the sea at Thermopylae. Many drowned. <short pause> That's what the ancient historian Herodotus tells us. But look at Thermopylae today. <short pause> Fields. Open land. The nearest sea is more than four kilometres away. So where was the sea when this battle was fought? It didn't simply drain away. Back then, the sea stood a little higher than it does now. The answer is buried under these fields, and geologists have drilled down to it. <long pause> Maybe Herodotus got it wrong. Scholars think he saw this place himself. He describes the road: a steep mountain on one side. On the other, <short pause> marshes, and the sea. To find out where, geologists didn't look at the surface. They drilled through it. Each core is a column of the ground itself, layer on layer, from the fields down to the old sea floor. The geologists found something extraordinary. Beneath the modern plain, the old shoreline was still there. Around the time of the battle, the water reached almost to the foot of the mountains. Between the mountain and the sea was a narrow strip of land. This was the battlefield Herodotus described. One core even shows what lay at the water's edge around that era: <short pause> a marsh. <long pause> How narrow was that strip? Where the Greeks would make their stand, about ten to twenty metres. No sea cliff. Just a gentle slope down to a marshy shore, where boats could come in. A word on how sure this is. The line on this map is a reconstruction. Out in the gulf it could be off by a few hundred metres. But at the pass, the cores were drilled straight across the old shore, from the foot of the mountain out toward the sea. So Herodotus wasn't wrong. In four eighty BC the sea was a stone's throw from the road. <short pause> And that is exactly why a battle was fought here.

## Save and send

Save it as `test.wav` and send it here in the chat, or put it in `projects/thermopylae_480bc/audio/test/` on the PC.
If you like, make two takes with different pace words in the Style box (for example "about 140" and "about 120
words per minute") and send both: the comparison shows how far the model follows the request.

Claude then, without changing the file:
1. transcribes it offline and lists every word that differs from the text above (the model sometimes adds or drops
   words; you decide what to do about any of them);
2. measures the real pace (words a minute) and the pauses, and re-times the whole script from it, so the running time
   and the first reveal (planned at about 1:00) are known before anything is animated;
3. notes where the delivery matches or misses the Style box (the hook, the question, the reveal, the last line).

Nothing is edited, trimmed or regenerated.
