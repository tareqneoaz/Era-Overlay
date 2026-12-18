"""Writes the Thermopylae script draft (research/script.md) and its narration-only copy
(research/narration_draft.txt) from the rows below, so timings and word counts stay right after any edit.

Revision 2 (18 Dec 2026), after the owner's review: "Approach B", a vanished landscape discovered through a
famous battle; each section answers one question and opens the next; the owner's suggested lines used where
given ("owner" in the Claims column; any change to them is marked with a pencil and explained).

Each row: (narration, map action, on-screen data, sound, pause_after_seconds, claim IDs).
Narration is written as it should be spoken ("four eighty BC"); the screen shows 480 BC.
Angle-bracket tags are AI Studio cues and are not counted as words.
Times are estimates at 2.6 words a second (a slower delivery than Tyre's 2.8), plus the pauses and holds.
Run: python3 research/write_script.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WPS = 2.6

HEADER = """# Thermopylae, 480 BC: full script draft, revision 2 (Gate 5B draft)

**Status:** Claude's draft at the owner's request (#67), **revised after the owner's review of 18 Dec 2026**
(Approach B: a vanished landscape, discovered through a famous battle). **Approved by the owner, 18 Dec 2026**
("Approve voice and script", DIRECTIONS #75, Gate 5B): it is now the owner's script, used as given; the narration is
generated from it in the Era Overlay Narrator voice and checked word by word.

**Title (#63):** Battle of Thermopylae on the Map: Where Did the Sea Go?  **Thumbnail (#65, words #69):** THE SEA WAS HERE, A/B/C.
(Owner, 18 Dec 2026: the title stays as approved; the thumbnail words change to THE SEA WAS HERE.)
**Length:** {words} words, about {runtime} with holds and the end screen (estimate at 2.6 words a second). **Record a
two-minute test (segments 1-2) before the timeline is locked**: the real pace sets the running time.
**Built by** `research/write_script.py` (edit the rows there and run it; it rewrites this file and
`narration_draft.txt`, the narration-only copy for AI Studio). Claims checked against Rapp's own text:
`research/claims_check.md`.

## What changed in revision 2 (the review's points)
| Review point | What the draft does now |
|---|---|
| The story is told as information | Each segment answers one question and opens the next: *Was Herodotus wrong? → Where exactly was the shore? → How narrow, and how sure? → Why did that matter in the battle? → How did the sea disappear? → What is left?* |
| Opening | Your suggested lines, with one word changed ("Some drowned" → "Many drowned": Herodotus says many, T29) |
| First visual reveal by 45-60 s | The 480 BC sea appears on today's photo at about 1:00 |
| Pausanias interrupts | Moved to segment 5 as the first sign of the land growing (two sentences) |
| Too many numbers | One number per idea: the strip "about ten to twenty metres"; the rest on screen only or cut (20-100 m, 15 m, 4000 BC, 1.7 million, 700 Thespians, 1,000 Phocians) |
| "The cores agree with Herodotus" | Replaced: the cores show a narrow strip, and a marsh at the old shore from around that era: "the battlefield Herodotus described" (D08, T46) |
| Battle loses the sea | Cut by about a third (no Artemisium, Abronichus, Carneia, Medes and Cissians); every beat tied to the mountain and the water; your "the landscape worked against them" line |
| River and travertine too technical | Your rivers line; travertine gets its own beat (scale inside a kettle); "the land itself was rebuilt"; the delta's 10 km is said to be at the river mouth, not the pass |
| Visual precision | Four levels of certainty, drawn differently (below), and the narrator says it once in plain words (segment 3) |
| "The narrow pass along the shore was gone" | Now "The narrow strip between the mountain and the sea was gone. In its place, a wide plain" (T48, T10) |
| Ending repeats | Your ending, then "Next, we go to Troy"; the 4.3 km figure is said once (0:09) |
| Pacing and labels | Fewer labels; arrows only in the battle; marked holds (map still while the narrator explains) at the reveal, the hill, the travertine, the overlay and the end; effects only at the hook, the battle and the overlay |
| Delivery all the same | Voice notes per segment: quiet hook, plain investigation, faster and harder battle, slow peak, lift at the overlay, warm end |

## How certain each layer is, and how it is drawn
| Level | What | How it is drawn | Said where |
|---|---|---|---|
| 1. Broad reconstruction | The 480 BC coast of the gulf (Rapp Fig. 6 after Kraft et al. 1987), +/- 200-300 m | A soft band about 400 m wide, not a crisp line; the teal sea fades into it; credit "after Kraft et al. 1987, approx." | segment 3; description |
| 2. The pass at the middle gate | About 10-20 m of land; shore 20-100 m from the cliffs (cores drilled across it, D13) | Never measured on the photo: a **diagram inset, "not to scale"**, cut across the pass (cliff, strip, wall, marsh, shallow sea) | segment 3 |
| 3. Gates and wall | West gate about 2.5 km W, east gate about 3 km E, the Phocian wall | Soft circles labelled "approx.", no hard ticks | on screen only |
| 4. Battle moves | Attacks, the mountain path, the last stand | Arrows and figures marked illustrative; the mountain path dashed, "route uncertain" | description (`loss_note`) |

---

"""

FOOTER = """
---

## Voice notes
- **Segment 1 (hook):** quiet and close. "Many drowned" lands, a beat, then the source. "Fields. Open land." slow.
- **Segments 2-3 (the investigation):** plain, curious, a little faster; the reveal ("something extraordinary")
  slightly lifted.
- **Segment 4 (the battle):** faster and harder through the attacks and the path; slow and low from "On the last
  day"; the long pause before "And there" is the film's hinge. After "That hill is still here." a full stop
  (the music holds) before "The sea beside it is not."
- **Segment 5 (the answer):** clear and confident; weight on "The land itself was rebuilt."; each date in the
  overlay on its own breath, rising to "And today."
- **Segments 6-7 (the end):** slow and warm; "Next, we go to Troy." a step lighter.

AI Studio style box suggestion (the owner's choice; Charon, #17): "A grounded documentary narrator with a warm, low
voice, telling how the sea at Thermopylae turned into fields. Curious and clear while explaining, faster and harder
in the fighting, slow and quiet at the drowning and the last stand, a lift on the dates of the coastline, warm at
the end. No theatrical flourishes."

## Pronunciation (check in the take; the owner re-records any miss)
| Name | Say |
|---|---|
| Thermopylae | ther-MOP-ih-lee |
| Herodotus | heh-ROD-uh-tus |
| Pausanias | paw-SAY-nee-us |
| Xerxes | ZURK-seez |
| Leonidas | lee-ON-ih-dus |
| Thespians | THES-pee-unz |
| Kolonos | KOL-oh-nos |
| Sperchios | SPER-kee-os |
| travertine | TRAV-er-teen |

## Fact checks (details and Rapp's own words in `research/claims_check.md`)
- Herodotus's reports are told as his (T29 the drowning, T01 the road); army sizes only on screen, as his claim
  against the modern range (T21, T22); no casualty counter (T34).
- One width in the narration: "about ten to twenty metres" at the middle gate (T04, `[RA]` p. 21).
- "About ten kilometres" only of the delta at the river mouth (T14); "more than four kilometres" for the pass (T28).
- Pausanias's mud (T09) is his episode of 279 BC, "two hundred years after the battle".
- "The land came out to meet it" and "the land itself was rebuilt" sum up T10, T11, T48 and D11. Tectonics and
  sea-level changes also played a part (T42, T45); the description says so.
- "Heading down behind the Greeks" follows Herodotus (T26: the path came down toward Alpenus); the route is
  uncertain.
- Kraft et al. 1987 itself is still unread: its findings come through Rapp, one of its authors, and its abstract.

## Before the render (open items; none change the narration)
- Artemisium is no longer needed. Still to do: the Asopus gorge (the path's start, dashed), OSM snapping of Kolonos
  Hill, the springs and the monument, and a Fig. 4 trace for the approx. gate circles.
- Illustrative elements for `loss_note` and the description: the Persian approach arrow, figures, the mountain
  path, the arrowhead marks, the inset diagram (not to scale), cross-section depths (vertical scale exaggerated),
  the band's width.

## Cut in revision 2 (kept in the ledger)
The cart-wide outer gates (T03), Herodotus's half plethron (T02), the daily tide (T07), the Carneia (T19), the Medes
and Cissians (T24 names), Abronichus and Artemisium (T57, T35), the 1,000 Phocians, the Thebans as hostages (T27
detail), "walk around today's plain", the repeated 4.3 km arrows.
"""

SEGMENTS = [
    ("1", "The sea was here (hook)", "score: low held drone; one frame-drum hit on the title", [
        ("In four eighty BC, Persian soldiers were driven into the sea at Thermopylae. Many drowned. <short pause> "
         "That's what the ancient historian Herodotus tells us.",
         "**Opens in motion** (no title card) on today's Sentinel-2 photo, slowly closing in on Kolonos Hill. "
         "Nothing drawn yet: the fields as they are.",
         "Hero date **480 BC**; on *Herodotus*: chip HERODOTUS 7.223",
         "sea_surf_shore, very faint (a sea that isn't there); wind_open", 0.5, "owner; T29 (✎ Some → Many)"),
        ("But look at Thermopylae today. <short pause> Fields. Open land. The nearest sea is more than four "
         "kilometres away.",
         "**Hold** on the fields. On *more than four* a red arrow runs north from Kolonos Hill to today's nearest "
         "water; the view widens to follow it. As the arrow lands (about 0:12) the question appears on screen, "
         "WHERE DID THE SEA GO?, so it is asked by 0:15 even though the spoken question comes at about 0:21 "
         "(the voice test's timing).",
         "Hero date flips to TODAY; arrow tag **4.3 km**; on-screen question WHERE DID THE SEA GO?; credit: "
         "Contains modified Copernicus Sentinel data 2025",
         "wind_open; gulls_coast at the arrow's head", 0.5, "owner; T28, D04"),
        ("So where was the sea when this battle was fought?",
         "The map dims for the question.", "",
         "score drops to the held note (never silence, #9)", 0.8, "owner; D01"),
        ("It didn't simply drain away. Back then, the sea stood a little higher than it does now. The answer is "
         "buried under these fields, and geologists have drilled down to it.",
         "On *higher* a small water-level gauge ticks up a notch. On *drilled* core dots drop into the plain with a "
         "soft dust ring each. The title rises over the dimmed map and clears.",
         "Gauge: SEA LEVEL IN 480 BC: SLIGHTLY HIGHER; title card",
         "stone_work (a soft knock per core); frame-drum hit on the title", 1.2, "T47, T41"),
    ]),
    ("2", "Was Herodotus wrong?", "score: the theme, sparse (low strings, frame drum)", [
        ("Maybe Herodotus got it wrong. Scholars think he saw this place himself. "
         "He describes the road: a steep mountain on one side. On the other, <short pause> marshes, and the sea.",
         "Close-up on the foot of the mountain at Kolonos. On *mountain* the slope is shaded; on *marshes, and the "
         "sea* a pale wash breathes over the fields and fades (a hint, not yet the reconstruction).",
         "Quote card (held 4.5 s+): \"...marshes and sea\" (Herodotus 7.176)",
         "sea_surf_shore, faint", 0.3, "D09, T01"),
        ("To find out where, geologists didn't look at the surface. They drilled through it. Each core is a column of "
         "the ground itself, layer on layer, from the fields down to the old sea floor.",
         "**New device, the core:** the map tilts away into a cross-section; one core sinks through the layers "
         "(fields, spring rock, river silt, marsh mud, sea mud), each layer lighting as it passes.",
         "Label: 7 CORE HOLES (Kraft et al. 1987); layer names small",
         "low rumble under the core's descent (whoosh family)", 0.3, "owner (kept); T41, D08"),
        ("The geologists found something extraordinary. Beneath the modern plain, the old shoreline was still "
         "there. Around the time of the battle, the water reached almost to the foot of the mountains.",
         "**The first reveal (on *found*):** back to today's photo, the view pulled back to the whole plain; the 480 BC sea fills in as a teal wash up to a soft band "
         "along the mountain foot. **Hold.**",
         "Band tag: SHORE, ABOUT 480 BC (approx.); credit: after Kraft et al. 1987",
         "sea_surf_shore, close; score lifts", 0.8, "owner; T41, T46"),
        ("Between the mountain and the sea was a narrow strip of land. This was the battlefield Herodotus "
         "described.",
         "The camera settles on the strip at Kolonos; the mountain and the water glow for a beat.",
         "", "", 0.5, "owner; T46, T01"),
        ("One core even shows what lay at the water's edge around that era: <short pause> a marsh.",
         "A small core column pops up beside the shore with a green marsh layer lit.",
         "Core TP-2: MARSH, ABOUT 2,300 YEARS AGO",
         "reeds in wind (wind_open, light)", 0.5, "D08"),
    ]),
    ("3", "How narrow, and how sure?", "score: low pulse, quiet", [
        ("How narrow was that strip? Where the Greeks would make their stand, about ten to twenty metres.",
         "**Diagram inset (not to scale)**, cut across the pass: cliff, the strip, the wall line, marsh, shallow sea. "
         "A bracket spans the strip.",
         "Inset: ABOUT 10-20 m (diagram, not to scale)",
         "", 0.4, "T04"),
        ("No sea cliff. Just a gentle slope down to a marshy shore, where boats could come in.",
         "In the inset the shore slope eases into reeds; a small boat rests at the edge.",
         "", "", 0.3, "T50"),
        ("A word on how sure this is. The line on this map is a reconstruction. Out in the gulf it could be off by a "
         "few hundred metres. But at the pass, the cores were drilled straight across the old shore, from the foot "
         "of the mountain out toward the sea.",
         "Back to the photo, medium view: the band visibly wide out in the gulf; then the camera slides to the pass, "
         "where a short row of core dots runs from the cliff foot across the band.",
         "Note: ± 200-300 m IN THE GULF; CORES ACROSS THE PASS",
         "", 0.4, "T41, D13"),
        ("So Herodotus wasn't wrong. In four eighty BC the sea was a stone's throw from the road. <short pause> And "
         "that is exactly why a battle was fought here.",
         "Pull back to a medium view of the pass: the shaded mountain, the thin strip, the teal water.",
         "", "score lifts into the next segment", 0.8, "T46, T01"),
    ]),
    ("4", "Why the sea mattered in the battle", "score: marching frame drums; full drums and strings in the fight; "
     "a low choir on the last stand", [
        ("In the late summer of four eighty BC, Xerxes, king of Persia, led a huge army south into Greece. Here, "
         "the road squeezed between the mountain and the sea.",
         "Locate: pull out to Greece (modern borders, gold draw-on); one red arrow comes down from the north toward "
         "the gulf (illustrative); the camera lands back on the pass.",
         "Stamp THERMOPYLAE, LATE SUMMER 480 BC; minimap: modern borders",
         "marching drums (score)", 0.3, "T18, T01"),
        ("A few thousand Greeks, perhaps seven thousand, rebuilt an old wall across the strip, and waited. Three "
         "hundred of them were Spartans. The Persian army was far larger. Exactly how much larger is still argued "
         "over.",
         "Close-up at the middle gate: the wall line draws across the strip; blue Greek figures fill in behind it. "
         "A small card shows the numbers.",
         "GREEKS: ABOUT 7,000 (300 SPARTANS) | PERSIANS: HERODOTUS 1.7 MILLION (his claim); MODERN: TENS OF "
         "THOUSANDS TO ~300,000",
         "", 0.4, "T05, T20, T21, T22"),
        ("The Persians had the larger army. But the landscape worked against them. They couldn't spread out. They "
         "had to attack through a narrow strip of land, with the sea on one side and the mountain on the other.",
         "Red figures gather on the plain to the west (probable camp, soft outline) and funnel into the strip; the "
         "water side and the mountain side glow.",
         "", "battle_shouts_distant, low", 0.3,
         "owner; T24, T54 (✎ \"across the plain\" cut: in front of the pass it was sea)"),
        ("For two days they attacked, wave after wave. <short pause> For two days, the Greeks held.",
         "Red arrows push along the strip into the wall and fall back, wave after wave.",
         "Clock: DAY 1, DAY 2",
         "melee_ancient; arrow_volley", 0.3, "T23, T24"),
        ("The sea closed one side of the pass. The mountain should have closed the other. <short pause> It didn't. "
         "A local man showed Xerxes a path over the top. By dawn, Persian troops were on the mountain, heading down "
         "behind the Greeks.",
         "Medium view over the mountain: a dashed red route climbs from the west (route uncertain); night grade, "
         "then dawn.",
         "Label: THE MOUNTAIN PATH (ROUTE UNCERTAIN); EPHIALTES OF MALIS (small)",
         "wind_open, night", 0.3, "T25, T26, T58"),
        ("Most of the Greeks left. The Spartans stayed, with the Thespians and the Thebans.",
         "Most blue figures fade back east; a small block stays at the wall.",
         "", "score drops to the low choir", 0.5, "T27"),
        ("On the last day, they moved out from the wall, into the wider part of the pass. <long pause> And there, "
         "Herodotus says, many Persians were driven into the sea, and drowned.",
         "**Peak.** The blue block steps forward past the wall; red figures are pushed toward the water and fall "
         "into it (figures sink, small splash rings).",
         "Quote card: \"...driven into the sea\" (Herodotus 7.223)",
         "melee_ancient; splash_heavy x3; score swells", 0.6, "T29"),
        ("Leonidas was killed. The last of the Greeks fell back to a small hill behind the wall, and died there "
         "under a storm of arrows and thrown weapons.",
         "Close-up on Kolonos: the last figures on the hill; volleys from all sides; figures fall one by one.",
         "Stamp KOLONOS HILL", "arrow_volley x2; then only wind", 0.6, "T30, T31"),
        ("In nineteen thirty-nine, an archaeologist dug on that hill, and found Persian arrowheads. Lots of them.",
         "Small red arrowhead marks scatter across the hilltop (illustrative, not find spots).",
         "Tag: 1939: PERSIAN ARROWHEADS (Spyridon Marinatos)", "", 0.4, "T32"),
        ("That hill is still here. <long pause> The sea beside it is not.",
         "Crossfade to today's photo, same close-up: the hill among fields, the water gone. **Hold** (map still).",
         "Hero date TODAY", "wind_open; the score holds one note, then resolves", 1.8, "owner (kept); T28"),
    ]),
    ("5", "How did the sea disappear?", "score: the theme returns, rising and fuller", [
        ("So where did the sea go? <short pause> It didn't go anywhere. The land came out to meet it.",
         "Wide view of the gulf on today's photo.", "Card: THE LAND CAME OUT",
         "score: the theme returns", 0.4, "T10, D03"),
        ("Rivers don't just carry water. They carry soil, sand and rock from the mountains. When a river reaches the "
         "sea, it drops that load. Slowly, the shoreline moves outward.",
         "River trace: the Sperchios draws on in blue with fine silt particles drifting down it and settling at the "
         "mouth in a growing fan.",
         "Label: SPERCHIOS", "", 0.3, "owner; T10"),
        ("Back then, three smaller rivers ran into this gulf on their own. Today all three end in the Sperchios.",
         "Three short blue lines draw to three separate mouths (480 BC), then bend and join the Sperchios (today).",
         "Hero date 480 BC, then TODAY", "", 0.3, "T52"),
        ("Two hundred years after the battle, the mud already ran far out to sea. Pausanias says Athenian warships "
         "couldn't get close.",
         "Hero date 279 BC: two trireme symbols come in from the east and stop short, rocking, off a brown mud band.",
         "Quote card: \"...the mud that extends far out to sea\" (Pausanias 10.21)",
         "oars_rowing, stopping", 0.3, "T09 (moved here)"),
        ("Where the Sperchios comes in, the delta has grown about ten kilometres since the battle. That's at the "
         "river's mouth, not at the pass. But the pass had a second builder.",
         "Wide view at the river mouth: the delta grows out (brown fill advancing), with its own measure; then the "
         "camera glides to the pass.",
         "Measure: DELTA, ABOUT 10 km (at the river mouth)", "", 0.3, "T14"),
        ("The hot springs that gave Thermopylae its name, the hot gates. Their water carries dissolved limestone. "
         "Where it meets the air, it leaves that stone behind, like scale inside a kettle. Layer on layer, over "
         "centuries. At the pass, most of this rock formed after the battle, right on top of the battlefield.",
         "Cross-section at the middle gate: steam at the springs; pale travertine layers stack up over the 480 BC "
         "surface, slowly. **Hold** while the layers build.",
         "Label: TRAVERTINE (MOSTLY AFTER 480 BC)", "", 0.4, "T06, T11"),
        ("So the sea didn't just leave this battlefield. <short pause> The land itself was rebuilt.",
         "The section and the map side by side for a beat.", "", "", 0.8, "owner (idea); T10, T11"),
        ("Even so, a narrow strip along the shore survived for more than two thousand years after the battle. "
         "Then, early in the eighteen hundreds, a branch of the Sperchios swung past Thermopylae, and filled the "
         "shore in. In geological terms, that was astonishingly fast.",
         "A river channel swings east toward the pass; brown fill spreads in front of it.",
         "Hero date EARLY 1800s", "score builds (rising sweep)", 0.4, "T48, D11"),
        ("Here it is, on today's map. <short pause> Four eighty BC. <short pause> Eighteen thirty. <short pause> "
         "Eighteen seventy-six. <short pause> And today.",
         "**The overlay moment.** Close-up at Kolonos on the Sentinel-2 photo. The sea fills back to the 480 BC "
         "band; then the coast steps out to 1830, 1876 and today's shore, each a dashed line that stays. **Hold.**",
         "Line tags 480 BC, 1830, 1876, TODAY (after Kraft et al. 1987, approx.)",
         "climax: rising sweep, impact on TODAY", 1.5, "T41, T48, D06"),
        ("The narrow strip between the mountain and the sea was gone. <short pause> In its place, a wide plain, "
         "only about two hundred years old.",
         "Hold on the four lines; the plain between them lit softly.",
         "Card: THE PLAIN IS ABOUT 200 YEARS OLD", "score settles", 0.8, "T48, T10"),
    ]),
    ("6", "What is left", "score: quiet, the theme on a single reed", [
        ("So the ground where the Greeks fought is still here. It's just underneath.",
         "Cross-section returns: fields on top, the 480 BC surface far below.",
         "", "", 0.4, "owner (kept); T12"),
        ("Stand near Kolonos Hill today and look toward the springs, and you look up at a thick bank of spring rock. "
         "From the same spot in four eighty BC, you'd be looking down, as much as twenty metres, to the ground of "
         "the battle.",
         "The section's eye line from Kolonos: today it meets the rock bank above; a second, dashed line drops to "
         "the 480 BC surface below, and a depth bar runs down beside it.",
         "Measure: UP TO 20 m", "", 0.5, "D10, T12"),
        ("On the hill stands a stone with the epitaph Herodotus recorded. <short pause> Foreigner, go tell the "
         "Spartans that we lie here, obedient to their commands.",
         "Close-up on Kolonos on today's photo; the epitaph sets in serif across the lower third.",
         "Epitaph card (Herodotus 7.228); tag: STONE OF 1955",
         "score: the theme, softly", 1.0, "T36, T38"),
        ("The geologists put it plainly: reading this battle from today's landscape alone is bound to be "
         "misleading. <short pause> To see Thermopylae, you have to put the sea back.",
         "On *put the sea back* the 480 BC sea fills in one last time over the fields.",
         "Quote card: \"...is bound to be misleading\" (Kraft et al. 1987)",
         "sea_surf_shore returns under the score", 0.8, "owner (kept); T42"),
    ]),
    ("7", "End", "score: resolves; a new rhythm on Troy", [
        ("The men who fought here knew a landscape that no longer exists. <short pause> The mountain is still here. "
         "Kolonos Hill is still here. <short pause> But the sea that once reached the battlefield has been pushed "
         "kilometres away. <short pause> And beneath these fields, the old Thermopylae is still buried.",
         "Slow pull-back from Kolonos over the fields to the whole gulf; the sea fades to the dashed band alone. "
         "**Hold** at the end.",
         "", "score resolves", 1.0, "owner; T28, T12, T48"),
        ("Next, we go to Troy.",
         "End screen: the map flies east across the Aegean toward Troy (pin only); Up next panel.",
         "Up next: Troy", "a new rhythm (the Troy score's motif, if approved)", 15.0, "owner; #61"),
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


def main():
    t = 0.0
    total_words = 0
    md = []
    plain = []
    for num, name, music, rows in SEGMENTS:
        seg_start = t
        body = []
        for narr, mapa, data, sound, pause, ids in rows:
            w = words(narr)
            total_words += w
            dur = w / WPS + tag_seconds(narr) + pause
            spoken = re.sub(r"\s*<[^>]+>\s*", " ", narr).strip()
            body.append(f"| {mmss(t)} | {spoken} | {mapa} | {data or '-'} | {sound or '-'} | {ids or '-'} |")
            t += dur
        md.append(f"## Segment {num}: {name} ({mmss(seg_start)}-{mmss(t)}). {music[0].upper() + music[1:]}\n")
        md.append("| Time | Narration | Map action | On-screen data | Sound | Claims |")
        md.append("|---|---|---|---|---|---|")
        md.extend(body)
        md.append("")
        plain.append(" ".join(r[0] for r in rows))
    runtime = mmss(t)
    (HERE / "script.md").write_text(HEADER.format(words=total_words, runtime=runtime) + "\n".join(md) + FOOTER,
                                    encoding="utf-8")
    (HERE / "narration_draft.txt").write_text(
        "# Thermopylae narration, revision 2 (drafted by Claude at the owner's request; approved by the owner "
        "18 Dec 2026, DIRECTIONS #75).\n# One block per segment. Angle-bracket tags are AI Studio cues; every other word is spoken.\n\n"
        + "\n\n".join(plain) + "\n", encoding="utf-8")
    print(f"words {total_words}, running time about {runtime} (end screen included)")


if __name__ == "__main__":
    main()
