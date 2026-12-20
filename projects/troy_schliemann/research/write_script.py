"""Writes the Troy script draft (research/script.md) and its narration-only copy (research/narration_draft.txt) from
the rows below, so timings and word counts stay right after any edit.

Draft 1 (19 Dec 2026), from the approved spine (research/spine.md, Hook A, DIRECTIONS #92); revision 2
(20 Dec 2026) after the owner's script audit (84/100, DIRECTIONS #93).
Each row: (narration, tone, map action, on-screen data, sound, pause_after_seconds, claim IDs).
- Narration is written as it is spoken ("eighteen seventy-two"); the screen shows 1872. Angle-bracket tags
  (<short pause>, <breath>) are pacing cues and are not counted as words.
- Tone is the ElevenLabs v4 audio tag for the row (acted, never spoken); research/voice_script.py builds the voice
  text from these rows, so the spoken words can never drift from the script.
Times are estimates at 2.4 words a second plus the pauses (Thermopylae's take: 985 words in a 7:52 film).
Run: python3 research/write_script.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WPS = 2.4

HEADER = """# Troy: full script, revision 2 (Gate 5B draft)

**Status:** Claude's draft from the approved spine (Hook A; DIRECTIONS #92), **revised after the owner's audit of
20 Dec 2026** (84/100; "precision, not reinvention"; DIRECTIONS #93). Nothing is recorded until the owner approves it; then the narration is generated in the Era Overlay Narrator voice
(ElevenLabs, "Fireside") and checked word by word.

**Title (#88):** The Businessman Who Dug Through the Ruins of Troy.  **Thumbnail (#91):** DUG TOO DEEP, A/B/C.
**Length:** {words} words, about {runtime} with holds and the end screen (estimate at 2.4 words a second).
**Built by** `research/write_script.py` (edit the rows there and run it; it rewrites this file and
`narration_draft.txt`). Claim IDs refer to `research/FACTS.md` (approved #89, rows T08g, T08h and T12a added 19 Dec
2026 from the same sources).

## What changed in revision 2 (the audit's points)
| Audit point | What the script does now |
|---|---|
| 1. Troy VI and VIIa told as one | Told apart: Troy VI fell about 1300 BC, most likely in an earthquake (collapsed masonry, subsidence; not burned); Troy VIIa, rebuilt by survivors, was destroyed about 1180 BC with signs of an enemy attack (scorch marks) (T18a). "Which layer, if any, the stories remember" is still debated (T18). Schliemann "overlooked" the later cities (the source's word, T12a) instead of "looked straight past them" |
| 2. "Both men lived" from silence | Now verified in his own words: at the close of the dig, "no one has been killed, and no one has even been seriously hurt" (17 June 1873, p. 357; T08c) |
| 3. 79 m vs 30 m | Named apart: the 79 m **terrace** was his first plan (April 1872); after the collapse he cut one **trench**, 98 ft (about 30 m) across, inside it; on screen the trench is drawn inside the faint terrace band, both widths labelled |
| 4. The last line | The audit's line, used as given: "Schliemann found Troy. But the Troy he believed he had found was buried somewhere else in the hill." |
| 5. Segment 3 an inventory | Doctorate, strike and working hours cut from the narration (hours on screen); engineer and foremen in one line ("Railway men."); the tool list is one silent ledger card under one spoken number (400 francs a day). Segment 3 is about 30 s shorter |
| 6. The treasure's link | "Every find made him surer ... To him, it was proof that this was King Priam's city", then "His certainty was growing. So was his mistake." |
| 7. Balance | "He had made Troy famous, and the digging has hardly stopped since" (later digs 1893-94, 1932-38, 1988-2005, 2014-), then "But every team since has worked around his trench" |
| 8. Fewer names | Sophia unnamed in the narration ("his wife"; on screen only); the foremen's railway named on screen only |
| Kept, as the audit asked | The opening quote, "He was a businessman", the bay, the counters, the building pulled down, "Debris, to him.", the section, "He had dug too deep.", the quiet end |

## The film in one line per segment
*How did the man who made Troy famous destroy so much of it?* → *Why this hill?* → *How did a businessman dig?* →
*What did he dig through?* → *Why so deep?* → *Was he right?* → *What is left?*

## How certain each layer is, and how it is drawn
| Level | What | How it is drawn | Said where |
|---|---|---|---|
| 1. His own numbers and words | Laurent's cubic metres, the platform, the trench's width, the workmen, the quotes (T08-T08h) | Counters and quote cards, his words exactly, with the letter's date | segments 1, 3, 4 |
| 2. Places | Hisarlik, Pınarbaşı, today's coast (Pleiades, Sentinel-2 2025) | Pins and the real photo | segment 2 |
| 3. The old bay | Kayan's map, about 5000-4500 years ago (T21-T23) | Teal wash with a dashed shore, "after Kayan, approx." | segment 2; description |
| 4. The section through the mound | Order of the nine cities (T15-T16); trench depth about 17 m and top width about 30 m to scale | Bands of illustrative thickness, labelled "layer thicknesses illustrative" | segments 4-6; description |

---

"""

FOOTER = """
---

## Voice notes (Era Overlay Narrator, ElevenLabs v4; tags per row in the Tone column)
- **Segment 1 (hook):** the quote read plainly, never acted; a beat after it. "He was a businessman." lands alone.
- **Segment 2:** calm, curious; a small lift on "it wasn't always that far".
- **Segment 3:** brisk and matter-of-fact through the numbers, as if reading a ledger; each number on its own breath.
- **Segment 4:** tighter; the collapse quick and plain; "Both men lived." quiet; "Debris, to him." dry.
- **Segment 5:** thoughtful; his "I could swear" read plainly, the irony left to the pictures.
- **Segment 6:** the turn: slower, clear; "He had dug too deep." the hinge, then a full stop (music holds).
- **Segment 7:** slow and warm; the last line plain.

## Pronunciation (checked in the take; regenerated only at the owner's request)
| Name | Say |
|---|---|
| Schliemann | SHLEE-mahn |
| Hisarlik | hih-SAR-lik |
| Pınarbaşı | puh-NAR-bah-shuh |
| Calvert | KAL-vert |
| Adolphe Laurent | ah-DOLF loh-RAHN |
| Dörpfeld | DURP-felt |
| Ilion | ILL-ee-on |
| Dardanelles | dar-duh-NELZ |
| Türkiye | TUR-kee-yeh |

## Fact checks
- The hook's quote is Schliemann's letter of 23 May 1872 as printed in English in 1875 (T08d); on screen in full.
- "Not a trained archaeologist", "a businessman": T01 (merchant, amateur; Wikipedia's Troy article: "German
  businessman").
- The platform's 14 m and 79 m are his plan (T08a): said as "the plan". Laurent's 78,545 m3 and about 8,500 m3 in
  17 days, 120 men, five to six (T08, T08b, T08h).
- "Both men lived": both were cut out with breathing space, and at the close of the dig he wrote that "no one has
  been killed, and no one has even been seriously hurt" (T08c).
- 130,000 cubic yards is said as "about a hundred thousand cubic metres" (T08e).
- His belief: "I could swear ... I am among the ruins of the Homeric Troy" at 8-10 m (T08g, June 1872); the burnt
  layer at about 9 m (T08f); Troy II as Homer's (T17).
- Troy VI and VIIa told apart (T18a): VI about 1300 BC, earthquake most likely (alternatives: uprising, attack; not
  burned, no victims found); VIIa about 1180 BC, signs of enemy attack (scorch marks). Schliemann "overlooked" them
  (T12a). The script does **not** say the trench destroyed Troy VI (only the outermost Troy VI terrace is well
  preserved, and our sources do not say why).
- The 79 m terrace was his first plan; the 30 m trench is what he cut after the June collapse (T08a, T08c).
- "The age the stories describe", never "the Trojan War happened" (T18). The treasure: "in 1873", no day; the
  shawl story untrue, as he later admitted (T14).
- About four kilometres to today's nearest sea (T24, Natural Earth; to re-measure on Sentinel-2 before the render).

## Illustrative elements for `loss_note` and the description
The section's layer thicknesses and the trench's floor width; the hill's shape in the plan view; the diggers; the
old bay's shore (generalised map, about 0.3 km); the treasure's findspot (approximate).
"""

SEGMENTS = [
    ("1", "Dug too deep (hook)", "score: low held drone, a single struck-metal note on the quote card", [
        ("\"To my regret, however, it must in any case be pulled down, to allow us to dig still deeper.\"",
         "[reading plainly]",
         "**Opens in motion** on the section through the mound (thumbnail A): the bands of cities, the red-edged "
         "cut going down. A small building sits on a pillar of earth inside the cut.",
         "Quote card (held 4.5 s+): his words in full, \"Heinrich Schliemann, 23 May 1872\"",
         "stone_work, faint; wind_open", 1.0, "T08d"),
        ("Heinrich Schliemann wrote that in May eighteen seventy-two, about a building standing in the middle of his "
         "trench.",
         "[matter-of-fact]",
         "On *standing* the building on its pillar glows; on *trench* the camera pulls back to show the whole cut. "
         "As the sentence ends (about 0:15) the question appears on screen, so it is asked by 0:15; the narrator "
         "says it at about 0:30.",
         "Hero date **1872**; question HOW DID HE DESTROY SO MUCH OF TROY?", "-", 0.6, "T08d"),
        ("He was not a trained archaeologist. <short pause> He was a businessman. <short pause> And the deeper he "
         "dug into the hill of Troy, the more of Troy he carried away.",
         "[quietly]",
         "On *businessman* a small name tag: HEINRICH SCHLIEMANN, MERCHANT. On *carried away* the building crumbles "
         "and the bands above the cut thin as spoil is lifted out (a few dust puffs).",
         "Tag: HEINRICH SCHLIEMANN, MERCHANT", "wall_collapse, soft and distant", 0.8, "T01, T10"),
        ("So how does the man who made Troy famous end up destroying so much of it? <short pause> He was looking for "
         "one city. And he was sure it lay at the very bottom.",
         "[curious]",
         "The question chip stays while it is spoken. On *very bottom* the camera drops down the cut to the rock; "
         "the title rises over the dimmed section and clears.",
         "Title card",
         "score drops to the held note; a low hit on the title", 1.2, "T10, T08g"),
    ]),
    ("2", "A hill on a plain that was a bay", "score: the theme, sparse; wind", [
        ("This is the plain of Troy today, in north-west Türkiye, near the mouth of the Dardanelles.",
         "[calm]",
         "**Locate:** pull out to Türkiye, the border draws on; zoom to the plain on today's Sentinel-2 photo; the "
         "strait named as it is said.",
         "Stamp: HISARLIK (TROY) 39.96 N, 26.24 E; credit: Contains modified Copernicus Sentinel data 2025",
         "wind_open", 0.6, "coordinates"),
        ("In eighteen sixty-eight, most travellers put Homer's Troy on another hill, about ten kilometres south, at "
         "Pınarbaşı. Schliemann dug there, and was disappointed.",
         "[storytelling]",
         "A pin at Pınarbaşı (approx.); a short dashed line from Hisarlik to it (no distance tag; the line was changed from five to ten kilometres at the owner's yes, #100). On *disappointed* the "
         "pin greys out.",
         "Pin: PINARBAŞI (approx.)", "-", 0.5, "T03"),
        ("A local man had a better idea. Frank Calvert's family owned part of a low mound called Hisarlik, and he "
         "had already dug into it. He thought it was ancient Ilion, the Greek and Roman city of Troy.",
         "[thoughtful]",
         "Back to Hisarlik; the mound's outline draws on in gold.",
         "Tag: FRANK CALVERT, DUG HERE 1865", "-", 0.5, "T02"),
        ("Calvert talked Schliemann into digging there instead.",
         "[matter-of-fact]", "A short arrow from Pınarbaşı back to Hisarlik.", "-", "-", 0.5, "T03"),
        ("The mound was about two hundred metres long, and rose some thirty metres above the plain.",
         "[matter-of-fact]",
         "Close on the mound; a measure line along its length and a height tick.",
         "Measure: ~200 m; ~31 m above the plain", "-", 0.5, "T05"),
        ("But why would a city stand here, four kilometres from the sea? <short pause> Because it wasn't always that "
         "far. Drill cores show that early Troy stood on the shore of a shallow bay. The river filled it with silt, "
         "and the coast moved away.",
         "[curious]",
         "**The bay comes back:** the camera pulls back; the old bay fills in teal up to the dashed shore at the foot "
         "of the ridge (Kayan's map), then drains back to today's coast as *the coast moved away* is said. "
         "**Hold.**",
         "Tag: BAY, ABOUT 3000-2500 BC (after Kayan, approx.); arrow tag ~4 km TO THE SEA TODAY",
         "sea_surf_shore, faint, fading out", 0.8, "T21, T22, T23, T24"),
        ("This is the hill Schliemann would cut open.",
         "[serious]", "Push in on the mound; the trench's line flickers once across it.", "-", "-", 1.0, "D02"),
    ]),
    ("3", "The businessman's dig", "score: a working rhythm (low pulse, a ticking figure)", [
        ("Schliemann had made a fortune in trade. By thirty-six he was rich enough to retire. In eighteen seventy he "
         "dug a first trench into the hill, and in eighteen seventy-one the real digging began.",
         "[storytelling]",
         "Portrait card (public domain photograph, anchored beside the mound); a short trench line draws on at the "
         "north edge as the dates tick.",
         "Card: HEINRICH SCHLIEMANN (1822-1890), MERCHANT; dates 1870, 1871", "stone_work", 0.5, "T01, T04"),
        ("In April eighteen seventy-two he came back with something new. Railway men. <short pause> A railway "
         "builder lent him an engineer, Adolphe Laurent, for one month, and a railway director lent him two "
         "foremen.",
         "[matter-of-fact]",
         "A small card slides in: the engineer (no picture known), two foreman figures beside it.",
         "Card: ADOLPHE LAURENT, ENGINEER (lent for a month) · 2 FOREMEN (Piraeus-Athens railway)",
         "-", 0.5, "T08, T08j"),
        ("His first plan was a vast terrace, cut into the north slope and through the entire hill, seventy-nine "
         "metres wide and fourteen metres down.",
         "[matter-of-fact]",
         "**The terrace (platform), drawn wide:** a broad pale band across the north side of the hill in plan, its "
         "79 m width measured; then the section shows its floor as a level line 14 m down. It stays on screen, "
         "faint, so the narrower trench later reads against it.",
         "Measure: TERRACE 79 m WIDE, 14 m DOWN (his plan, April 1872)", "-", 0.4, "T08a"),
        ("Laurent worked out what had to go. <short pause> Seventy-eight thousand, five hundred and forty-five cubic "
         "metres of earth.",
         "[precisely]",
         "A counter appears over the hill.",
         "Number: 78,545 m3 (Laurent, April 1872)", "-", 0.6, "T08"),
        ("Seventeen days later he measured what was gone. About eight thousand five hundred cubic metres, moved by "
         "about a hundred and twenty men.",
         "[matter-of-fact]",
         "The counter rolls up to 8,500 while the clock runs 17 days; tiny diggers fill the terrace line.",
         "Number: ~8,500 m3 in 17 days; ~120 MEN; WORKDAY 5:00-18:00", "stone_work, a busy bed", 0.6,
         "T08, T08b, T08h"),
        ("By the summer, the dig cost him more than four hundred francs a day.",
         "[matter-of-fact]",
         "**One visual ledger** ticks down the side (no narration over the items): his own list of July 1872.",
         "Ledger card: BATTERING RAMS · WINDLASSES · 24 IRON LEVERS · 108 SPADES · 103 PICKAXES · 88 WHEELBARROWS "
         "· >400 FRANCS A DAY (July 1872)",
         "-", 1.0, "T08i"),
        ("This was an excavation run like a railway cutting. <short pause> Measured in cubic metres.",
         "[dryly]", "Hold on the counter; the hill visibly lower along the terrace.", "-", "-", 1.0, "T08, T08j"),
    ]),
    ("4", "Through the ruins", "score: tighter; low strings", [
        ("And there were things in the way. In May, the workmen uncovered a very ancient building, standing, he "
         "wrote, as it were in mid air.",
         "[tense]",
         "Section view: the cut deepens band by band; the building on its pillar of earth appears.",
         "Quote: \"standing as it were in mid air\" (23 May 1872)", "-", 0.5, "T08d"),
        ("It was pulled down.",
         "[quietly]", "The building crumbles into the cut.", "-", "wall_collapse", 1.0, "T08d"),
        ("In June, a wall of earth gave way inside the cutting and buried two men. <short pause> Schliemann cut one "
         "of them out with his own knife. <short pause> Both men lived.",
         "[urgent]",
         "A slab of the cut's wall slides in; two small figures vanish; a beat; they reappear.",
         "Date: JUNE 1872", "wall_collapse, close", 0.8, "T08c"),
        ("After that, he changed the plan. Not the whole terrace at once, but one trench, ninety-eight feet across "
         "at the top, about thirty metres, carried down to the rock, through the entire hill.",
         "[firmly]",
         "**The trench:** inside the faint 79 m terrace band, the 30 m trench draws on in red and runs north to "
         "south across the hill (plan); in the section it cuts down to the rock. Both widths labelled side by side "
         "for a beat.",
         "Measure: TRENCH 98 FT (~30 m) ACROSS THE TOP vs TERRACE 79 m; ~17 m DEEP", "stone_work", 0.6,
         "T08c, T06, T07"),
        ("By March eighteen seventy-three, by his own count, he had pulled down more than a hundred and thirty "
         "thousand cubic yards of debris. <short pause> About a hundred thousand cubic metres.",
         "[matter-of-fact]",
         "The counter returns and rolls up.",
         "Quote: \"more than 130,000 cubic yards of debris\" (1 March 1873); ~100,000 m3",
         "-", 0.6, "T08e"),
        ("Debris, to him. <short pause> To anyone who came after, the walls and floors of older towns. Much of it "
         "was never recorded.",
         "[dryly]",
         "The bands that were inside the cut show as faint ghosts, then fade.",
         "-", "-", 1.0, "T10"),
        ("And he came back. In eighteen seventy-eight, and again in eighteen eighty-two, he made the trench deeper "
         "still.",
         "[serious]",
         "The cut's floor steps down once more; the clock jumps to 1878, then 1882.",
         "Dates: 1878-79, 1882", "stone_work", 0.6, "T09"),
    ]),
    ("5", "Why the bottom?", "score: the theme, thoughtful", [
        ("Why dig so deep? <short pause> Because Schliemann believed Homer's Troy lay far below the ruins of the "
         "Greek and Roman city, down near the rock.",
         "[thoughtful]",
         "Section: the top bands labelled GREEK AND ROMAN ILION; an arrow runs down the cut to the lowest bands.",
         "Quote: \"It is above all things necessary for me to reach the primary soil\" (5 April 1872)",
         "-", 0.6, "T08g"),
        ("About nine metres down, his men reached a layer of burnt slag. He took it for the burning of Troy.",
         "[storytelling]",
         "A dark band glows ember-red across the section at about 9 m.",
         "Label: BURNT LAYER, ~9 m", "fire_large, very faint", 0.5, "T08f"),
        ("In June eighteen seventy-two he wrote, I could swear that I am among the ruins of the Homeric Troy.",
         "[reading plainly]",
         "Hold on the glowing band.",
         "Quote card: \"I could swear that ... I am among the ruins of the Homeric Troy\" (18 June 1872)",
         "-", 0.8, "T08g"),
        ("Every find made him surer. Deep in the hill stood old walls and a gate. He called them the Tower of "
         "Ilion. In eighteen seventy-three he found a hoard of gold and silver, and named it Priam's Treasure. "
         "<short pause> To him, it was proof that this was King Priam's city.",
         "[storytelling]",
         "The Troy II band lights; walls drawn in it; a small gold marker at the findspot (approx.).",
         "Labels: TROY II; PRIAM'S TREASURE, 1873 (findspot approx.)", "-", 0.5, "T06, T14, T17"),
        ("Even his story of how it was found was not true. His wife, he said, carried it out in her shawl. "
         "<short pause> She was not there.",
         "[dryly]", "-", "Note: SOPHIA WAS IN ATHENS", "-", 0.6, "T14"),
        ("His certainty was growing. <short pause> So was his mistake.",
         "[quietly]", "Hold on the Troy II band.", "-", "-", 1.2, "T17"),
    ]),
    ("6", "Too deep", "score: the turn; slower, the theme in full at the overlay", [
        ("In eighteen eighty-two an architect joined the dig, Wilhelm Dörpfeld. He read the hill layer by layer.",
         "[clearly]",
         "Card: Dörpfeld (public domain photograph). The section's bands draw their boundaries one by one.",
         "Card: WILHELM DÖRPFELD, ARCHITECT", "-", 0.5, "T11, T12"),
        ("Nine cities, one on top of another. The oldest, from around three thousand BC. The youngest, Roman "
         "Ilion.",
         "[clearly]",
         "Each band names itself, I at the bottom to IX at the top.",
         "Labels: TROY I-IX; ~3000 BC ... AD 500", "-", 0.5, "T15, T16"),
        ("The city Schliemann called Homer's Troy was the second from the bottom. It is roughly a thousand years "
         "older than the age the stories of the Trojan War describe.",
         "[serious]",
         "Troy II's band lights red; a bracket spans up from it to the Troy VI band: ~1,000 YEARS.",
         "Bracket: ~1,000 YEARS", "-", 0.6, "T16, T17"),
        ("That age lies higher in the hill. <short pause> Troy Six, a great walled city, fell around thirteen hundred "
         "BC, most likely in an earthquake. Troy Seven A, rebuilt by its survivors, was destroyed around eleven "
         "eighty BC, and its ruins show signs of an enemy attack.",
         "[serious]",
         "**Overlay moment:** the Troy VI band lights gold with a crack through it (VI, ~1300 BC: COLLAPSE, "
         "EARTHQUAKE LIKELY); then the VIIa band above it lights with scorch marks (VIIa, ~1180 BC: ATTACK, "
         "SCORCH MARKS), both high above Troy II; everything else dims. **Hold.**",
         "Labels: TROY VI ~1300 BC: EARTHQUAKE LIKELY · TROY VIIa ~1180 BC: SIGNS OF ATTACK",
         "a low swell", 0.8, "T18, T18a"),
        ("Dörpfeld uncovered Troy Six's great walls of sloping limestone, and became convinced that this, not "
         "Schliemann's city, was Homer's Troy. Scholars still debate which layer, if any, the stories remember.",
         "[thoughtful]",
         "Inset: the Troy VI wall drawn in profile beside the section, sloping, with a 9 m tick.",
         "Measure: WALL >9 m HIGH (Troy VI)", "-", 0.6, "T19, T12a, T18"),
        ("Schliemann's eyes had been on Troy Two. The later cities above it, he overlooked.",
         "[serious]", "The trench's red edge glows where it passes the gold bands.", "-", "-", 0.8, "T12a"),
        ("He had dug too deep.",
         "[very slowly]", "Hold on the whole section: the cut, the gold bands, Troy II far below.",
         "Words: DUG TOO DEEP (the thumbnail's)", "score holds", 1.6, "T10, T17, T18"),
    ]),
    ("7", "What is left", "score: quiet, the theme on a single instrument", [
        ("Schliemann died in eighteen ninety. He had made Troy famous, and the digging has hardly stopped since. "
         "Later teams found that the Troy of the late Bronze Age had a lower town below the citadel, protected by "
         "a ditch.",
         "[reflective]",
         "Back to the satellite photo; dates of later digs tick on the clock (1893-94, 1932-38, 1988-2005, "
         "2014-); the lower town's area shades softly south of the mound (approx.).",
         "Tag: LOWER TOWN (approx.)", "wind_open", 0.6, "T12, T20, news check"),
        ("But every team since has worked around his trench. It is still there, about seventeen metres deep, cut "
         "through the middle of the hill.",
         "[quietly]",
         "Plan view: the trench line glows across the mound.",
         "Measure: ~17 m deep", "-", 0.6, "T07, T10"),
        ("Part of those great walls still stands, at the edge of the hill.",
         "[quietly]",
         "The Troy VI wall line glows along the mound's edge in plan (approx.).",
         "-", "-", 0.5, "T19"),
        ("The bay that once reached this hill is fields now.",
         "[reflective]",
         "A last flash of the old bay's dashed shore over the fields, fading.",
         "-", "-", 0.8, "T21, T24"),
        ("Schliemann found Troy. <short pause> But the Troy he believed he had found was buried somewhere else in "
         "the hill.",
         "[warmly]",
         "Slow pull back over the plain; end screen.",
         "End screen", "score resolves", 15.0, "owner's review; T17, T18"),
    ]),
]


def words(text):
    return len(re.sub(r"<[^>]+>", " ", text).split())


def tag_seconds(text):
    return sum({"short pause": 0.4, "long pause": 1.0, "breath": 0.3}.get(t, 0.3)
               for t in re.findall(r"<([^>]+)>", text))


def mmss(t):
    m, s = divmod(int(round(t)), 60)
    return f"{m}:{s:02d}"


def spoken(text):
    return re.sub(r"\s*<[^>]+>\s*", " ", text).strip()


def main():
    t = 0.0
    total_words = 0
    md = []
    plain = []
    for num, name, music, rows in SEGMENTS:
        seg_start = t
        body = []
        for narr, tone, mapa, data, sound, pause, ids in rows:
            w = words(narr)
            total_words += w
            dur = w / WPS + tag_seconds(narr) + pause
            body.append(f"| {mmss(t)} | {spoken(narr)} | {tone} | {mapa} | {data or '-'} | {sound or '-'} | {ids or '-'} |")
            t += dur
        md.append(f"## Segment {num}: {name} ({mmss(seg_start)}-{mmss(t)}). {music[0].upper() + music[1:]}\n")
        md.append("| Time | Narration | Tone | Map action | On-screen data | Sound | Claims |")
        md.append("|---|---|---|---|---|---|---|")
        md.extend(body)
        md.append("")
        plain.append(" ".join(spoken(r[0]) for r in rows))
    runtime = mmss(t)
    (HERE / "script.md").write_text(HEADER.format(words=total_words, runtime=runtime) + "\n".join(md) + FOOTER,
                                    encoding="utf-8")
    (HERE / "narration_draft.txt").write_text(
        "# Troy narration, revision 2 (Claude's draft from the approved spine, revised after the owner's audit, 20 Dec 2026; not yet approved).\n"
        "# One block per segment; every word is spoken.\n\n" + "\n\n".join(plain) + "\n", encoding="utf-8")
    print(f"words {total_words}, running time about {runtime} (end screen included)")


if __name__ == "__main__":
    main()
