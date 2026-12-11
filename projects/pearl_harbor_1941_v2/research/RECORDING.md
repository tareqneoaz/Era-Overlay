# Recording sheet: Pearl Harbor (hybrid look) pickups

The owner records these lines in Google AI Studio, the same way as the full take:
- **Model:** gemini-3.8-flash-tts
- **Voice:** Charon

The lines are scene 7, scene 32 and the ten Shorts loop lines. Everything else in the film is the owner's existing
take, used read only.

## 1. Style box (paste exactly; the same narrator as the film)

A calm, grounded documentary narrator with a warm, low voice, explaining why Japan attacked Pearl Harbor on 7 December 1941 and why the gamble failed. A natural documentary pace of about 145 words per minute, clear diction, no theatrical flourishes. Even-handed throughout: never triumphant, never taking a side. Thoughtful and explanatory for the oil reserves; steady and clear for the carriers. Plain and careful with every number. For the short lines at the end, the same voice, a little brisker, each line complete in itself.

## 2. Text box (paste exactly; one take; only the angle-bracket tags are cues, every other word is spoken)

Japan had perhaps 18 months to two years of oil reserves. Its military faced a narrowing window to secure alternative supplies before fuel shortages threatened its ability to continue the war. <long pause>
Their survival mattered enormously. Aircraft carriers were becoming central to modern naval warfare. Their ability to project air power across vast ocean distances would shape the Pacific conflict. <long pause>
In the summer of 1941, America cut off Japan's oil. <long pause>
Japan planned to seize Southeast Asia's resources, and to cripple the fleet that could stop it. <long pause>
At 7:02 on a Sunday morning, a radar on Oahu saw a large formation coming. <long pause>
At 7:48, the first wave struck. <long pause>
The Arizona exploded. 1,177 of her crew were killed. <long pause>
But America's carriers were not in the harbor. <long pause>
The fuel and the shipyard survived. <long pause>
Six of the eight battleships came back. <long pause>
The gamble had bought Japan time, not victory. <long pause>
It had begun when Japan marched into southern Indochina.

## 3. Save and send

Save the take as **`pickups.wav`** and send it here in the chat (or put it in
`projects/pearl_harbor_1941_v2/audio/import/` on the PC and push).

Claude then:
1. transcribes it offline;
2. cuts it at the long pauses, the same way the full take was cut, into `07.wav`, `32.wav` and `loop_01.wav` to
   `loop_10.wav`;
3. gives the owner a list of every word that differs from the lines above.

Nothing is edited, trimmed or regenerated. If a line differs, the owner decides: keep it or record it again.

**Loop lines.** These are the first film's ten loop lines, unchanged and checked against FACTS.md. The last line
runs into the first, so the Short repeats without a seam. Change any line before recording if you wish.

## Result (11 Dec 2026)

`pickups.wav` was received: 68.25 s, 24 kHz mono.
- **Transcript:** every word matches the lines above.
- **Short pause:** the take left a short pause, not a long one, between loop lines 6 and 7. The cut still falls in
  silence (peak 9 of 28,345).
- **Split:** `research/split_pickups.py --apply`. The twelve pieces put back together are sample-identical to the
  take.
- **Level:** scenes 7 and 32 are within 1 dB of the scenes around them (-19.9 and -19.4 LUFS against -19.2 to -20.5).

The film's voice folder `audio/import/` holds:
- the owner's original hook, full take and 45 scenes, byte copies from `projects/pearl_harbor_1941/audio/import/`;
- the new `07.wav` and `32.wav`;
- `loop_01.wav` to `loop_10.wav`.

Everything is snapshotted in `audio/import_orig/` for the voice lock.

**On the PC** (audio is not in git):
1. Copy `projects/pearl_harbor_1941/audio/import/*.wav` into `projects/pearl_harbor_1941_v2/audio/import/`, except
   07 and 32.
2. Put `pickups.wav` there.
3. Run `.venv\Scripts\python.exe projects/pearl_harbor_1941_v2/research/split_pickups.py --apply`.
