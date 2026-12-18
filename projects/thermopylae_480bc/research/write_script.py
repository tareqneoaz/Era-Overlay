"""Writes the Thermopylae script draft (research/script.md) and its narration-only copy
(research/narration_draft.txt) from the rows below, so timings and word counts stay right after any edit.

Each row: (narration, map action, on-screen data, sound, pause_after_seconds, claim IDs).
Narration is written as it should be spoken ("four eighty BC"); the screen shows 480 BC.
Angle-bracket tags are AI Studio cues and are not counted as words.
Times are estimates at 2.8 words a second (Siege of Tyre: about 1,070 words in 6:26), plus the pauses.
Run: python3 research/write_script.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WPS = 2.8

HEADER = """# Thermopylae, 480 BC: full script draft (Gate 5B draft)

**Status:** Claude's draft, written at the owner's request ("Draft the full script from the spine", 18 Dec 2026),
from the approved spine (#66, Hook A). **Not approved.** The owner edits it freely; once the owner approves it,
it is the owner's script and is used as given. Nothing is recorded or generated from it until then.

**Title (#63):** Battle of Thermopylae on the Map: Where Did the Sea Go?  **Thumbnail (#65):** SEA TO FIELDS, A/B/C.
**Length:** {words} words, about {runtime} with the end screen (estimate at 2.8 words a second plus the written
pauses; the cut adds about 1.5 s between segments, so about 9:00).
**Built by** `research/write_script.py` (edit the rows there and run it; it rewrites this file and
`narration_draft.txt`, the narration-only copy for AI Studio).

**How to read it.**
- **Narration**: as it is to be spoken. Numbers are written for the voice ("four eighty BC"); the screen shows 480 BC.
- **Map action**: the view is named (wide, medium, close-up, cross-section); a word in *italics* is the cue the
  element arrives on. "Approx." places are labelled so on screen. Uncertain lines are dashed (#62).
- **Sound**: effects from the approved library (about 7 dB under the voice, lower while it speaks; #34, #51) and
  what the score does there. The score itself is still to be briefed and sampled (Gate 3a); the notes are intent.
- **Claims**: ledger IDs in `research/FACTS.md`; every number and quote on screen comes from them.

Retention checks: question asked at 0:13; "the sea dropped" rejected at 0:16 and the traced coast teased at 0:23;
first piece of the answer on the map at 2:00 (quarter of the film: about 2:10); the question is touched at least every
70 s; the overlay moment at about 6:52; something new on the map about every 10 s (rows are 5-15 s).

---

"""

FOOTER = """
---

## Voice notes at the peaks
- **0:00 hook:** quiet and close, not dramatic; let "and drowned" land, then a beat before "That's Herodotus."
- **4:56 "driven into the sea, and drowned":** slower, lower; the long pause before "And there" is the film's
  hinge.
- **5:14 the last stand:** plain and slow; no lift.
- **6:52 the overlay:** each date on its own breath, rising slightly to "And today."
- **8:11 the end:** warm and settled; "Next, we go to Troy" lighter, a step up.

AI Studio style box suggestion (the owner's choice; Charon, #17): "A calm, grounded documentary narrator with a
warm, low voice, telling how the sea at Thermopylae turned into fields. A natural, unhurried pace, clear diction,
no theatrical flourishes. Quieter and slower at the drowning and the last stand; a little lift on the dates."

## Pronunciation (check in the take; the owner re-records any miss)
| Name | Say |
|---|---|
| Thermopylae | ther-MOP-ih-lee |
| Herodotus | heh-ROD-uh-tus |
| Pausanias | paw-SAY-nee-us |
| Xerxes | ZURK-seez |
| Leonidas | lee-ON-ih-dus |
| Hydarnes | hy-DAR-neez |
| Cissians | SISS-ee-unz |
| Phocians | FOH-shunz |
| Thespians | THES-pee-unz |
| Ephialtes | ef-ee-AL-teez |
| Abronichus | uh-BRON-ih-kus |
| Artemisium | ar-teh-MIZ-ee-um |
| Carneia | kar-NEE-uh |
| Trachis | TRAY-kis |
| plethron | PLETH-ron |
| Kolonos | KOL-oh-nos |
| Spyridon Marinatos | SPEE-ree-don mah-ree-NAH-tos |
| Sperchios | SPER-kee-os |
| Asopus, Melas, Dyras | uh-SOH-pus, MEE-lus, DY-rus |
| travertine | TRAV-er-teen |

## Fact checks and sources
Every row cites its claim IDs. Points to know before recording:
- "Persian soldiers were driven into the sea, and drowned" is Herodotus's report (T29), told as his.
- Army sizes are given as Herodotus's claim against the modern range (T21, T22); no casualty counter (T34).
- "About ten to twenty metres" at the wall (T04); "a single cart wide" only of the spots in front of and behind
  Thermopylae (T03); Herodotus's "half a plethron" is at the entry near Trachis (T02).
- "About ten kilometres" is said only of the delta at the river mouth (T14); the pass is "more than four
  kilometres" from the sea, our Sentinel-2 measurement 4.3 km (T28).
- The mountain path is drawn dashed and called uncertain (T26, T58); Abronichus's boat gets no exact place (T57).
- "On today's plain there would be nothing to hold. An army could simply walk around." is the spine's stakes, an
  inference from T24 and T28, not a source's words; the arrow under it is marked illustrative.
- The geologists' line is reported speech; on screen only the verified fragment "is bound to be misleading" (T42).
- The epitaph is "the epitaph Herodotus recorded", never "Simonides wrote" (T36); the stone is of 1955 (T38).
- The 1830 and 1876 lines are hand-read from Rapp's Fig. 6 after Kraft et al. 1987; all lines +/- 200-300 m
  (said in the narration at 7:00, and in the description).

## Before the render (open items, none change the narration)
- Place Artemisium and the Asopus gorge (coordinate table); snap Kolonos Hill, the springs and the Leonidas monument
  on OpenStreetMap (Overpass still unreachable from this session).
- Trace Rapp's Fig. 4 for the gates and a finer 480 BC line at the pass (the gate ticks are approx. until then).
- The Troy line names only the next film; any claim about Troy waits for its ledger (#61).
- Illustrative elements for `loss_note` and the description: the Persian approach arrow, the 279 BC triremes, the
  arrowhead marks, the "walk around" arrow, figure counts, cross-section depths (vertical scale exaggerated).

## Not used (ledger items left out on purpose)
"Then we will fight in the shade" (T37) and Leonidas's head (T33): famous, but they do not move the question; the
motorway (T16, T39), Leake (T49), the delta's recent growth (T59), Xerxes' viewpoint (T56), Rapp's other hill (T55)
and the wall's restoration (T40) are unresolved or unneeded.
"""


SEGMENTS = [
    ("1", "The men who drowned (Hook A)", "score: low held drone, one frame-drum hit on the title", [
        ("In four eighty BC, at Thermopylae, Persian soldiers were driven into the sea, and drowned. "
         "<short pause> That's Herodotus.",
         "**Opens in motion** (no title card) on today's Sentinel-2 photo, slowly closing in on Kolonos Hill. "
         "The dashed white 480 BC line lies across the fields. **No water is drawn.**",
         "Hero date **480 BC**; on *Herodotus*: chip HERODOTUS 7.223",
         "sea_surf_shore, very faint (a sea that isn't there); wind_open", 0.4, "T29"),
        ("This is Thermopylae today. <short pause> Fields. The nearest sea is more than four kilometres away.",
         "On *today* the hero date flips to TODAY. On *more than four* a red arrow runs north from Kolonos Hill "
         "to today's nearest gulf water (close-up widening to a medium view).",
         "Arrow tag **4.3 km**; corner credit: Contains modified Copernicus Sentinel data 2025",
         "wind_open; gulls_coast at the arrow's head", 0.3, "T28, D04"),
        ("So where did the sea go? <short pause> It didn't drain away. Back then, the sea stood a little higher "
         "than it does now. Something else happened here.",
         "On *where* the map dims for the question. On *higher* a small water-level gauge (no number) ticks up a "
         "notch.",
         "Gauge: SEA LEVEL, 480 BC: SLIGHTLY HIGHER",
         "score dips to the held note under the question (never silence, #9)", 0.3, "T47"),
        ("Geologists drilled into this plain and found the old shore. We've traced it onto today's map.",
         "On *drilled* seven core dots drop into the plain with a small dust ring each. On *traced* the dashed "
         "480 BC line glows and runs its full length. The title rises over the dimmed map and clears.",
         "Title: Battle of Thermopylae on the Map: Where Did the Sea Go?; credit: shoreline after Kraft et al. 1987",
         "stone_work (soft knock per core); frame-drum hit on the title", 1.2, "T41, D02"),
    ]),
    ("2", "The clue in the text", "score: the theme, sparse (a low string line and frame drum)", [
        ("Start with the man who wrote the battle down. Herodotus describes the road through Thermopylae. "
         "On one side, a steep, high mountain. On the other side, <short pause> marshes, and the sea.",
         "Wide view: the Malian Gulf, Kallidromon and Oeta on the drawn base map. On *mountain* the ridge is "
         "shaded; on *marshes, and the sea* a soft blue wash fills the gulf (wide, not yet the 480 BC line).",
         "Quote card (bottom, held 4.5 s+): \"...marshes and sea\" (Herodotus 7.176)",
         "sea_surf_shore", 0.3, "T01"),
        ("He says the gulf here has a tide every day, and the low ground around it is sometimes wide, and "
         "sometimes very narrow.",
         "The wash breathes in and out once along the shore (a tide, not to scale).",
         "Label: MALIAN GULF",
         "sea_surf_shore, slow", 0.2, "T07"),
        ("He also says where the road was narrowest. Not at Thermopylae itself, but just in front of it and just "
         "behind it: two spots only a single cart wide.",
         "Two small gate ticks light up on either side of the pass on the drawn map (approx.).",
         "Quote card: \"...only the breadth of a cart-way\" (Herodotus 7.176)",
         "", 0.3, "T03"),
        ("Two hundred years later, Gauls fought their way to this same pass. Athenian warships tried to come in "
         "close, and could not. The mud, Pausanias writes, ran far out to sea.",
         "Hero date 279 BC. Two white trireme symbols come in from the east and stop short, rocking; a brown "
         "mud band shows offshore. Medium view.",
         "Quote card: \"...the mud that extends far out to sea\" (Pausanias 10.21)",
         "oars_rowing, stopping; splash_heavy", 0.4, "T09"),
        ("So the sea was here, right beside the road. <short pause> Now look at the same place today.",
         "Crossfade from the drawn map to the Sentinel-2 photo, same view. Close-up on Kolonos.",
         "Hero date TODAY",
         "wind_open", 0.2, "T01, D04"),
        ("Fields, running out across the plain, for more than four kilometres before you reach the water.",
         "The 4.3 km arrow redraws from Kolonos to today's water; the camera follows its head, then returns.",
         "4.3 km",
         "gulls_coast at the far end", 0.3, "T28"),
        ("So either Herodotus got the place wrong, <short pause> or the place has changed.",
         "Split for one beat: the Herodotus quote card on the left, the fields on the right.",
         "", "score: a two-note question figure", 0.8, ""),
    ]),
    ("3", "What the drill found", "score: low pulse, a new texture for the ground (bowed metal, quiet)", [
        ("To find out, geologists didn't look at the surface. They drilled through it. Seven core holes, down "
         "into the mud and rock that now fill this end of the gulf.",
         "**New device, the core:** the map tilts away into a cross-section at the middle gate (thumbnail C's "
         "drawing). A drill core sinks through the layers: fields, travertine, silt.",
         "Label: 7 CORE HOLES; cross-section note: vertical scale exaggerated",
         "low rumble under the core's descent (whoosh family)", 0.3, "T41, D07"),
        ("The cores agree with Herodotus. From about four thousand BC until Roman times, the shore here lay "
         "just twenty to a hundred metres from the foot of the cliffs.",
         "The core reaches the old ground: the 480 BC surface glows, the shallow sea beside it fills teal in the "
         "section. Then the section folds back up into the map.",
         "Callout: SHORE 20-100 m FROM THE CLIFFS",
         "sea_surf_shore returns, close", 0.3, "T46"),
        ("Herodotus gives his own width for the pass near Trachis: half a plethron, about fifteen metres. The cores "
         "and the historian tell the same story.",
         "Within the section, a bracket spans the strip.",
         "HERODOTUS: ABOUT 15 m (half a plethron)",
         "", 0.3, "T02"),
        ("And this is that shore, traced from the geologists' map onto today's satellite photo. It runs right past "
         "the foot of Kolonos Hill, where the last stand would come.",
         "**First piece of the answer on the map (about 2:15):** close-up at Kolonos on the Sentinel-2 photo; the "
         "dashed 480 BC line runs along the mountain foot, and only a thin teal ribbon is drawn along its sea side "
         "(the full sea waits for the overlay moment).",
         "Line tag: SHORE, ABOUT 480 BC (after Kraft et al. 1987, approx.); stamp KOLONOS HILL 38.80 N 22.54 E",
         "", 0.3, "T41, D02"),
        ("Where the Greeks would make their stand, the strip of land between mountain and water was about ten to "
         "twenty metres wide. At the gates further west and east, it was narrower still.",
         "A measure bar spans the strip at the middle gate. On *west and east* two small gate ticks light at about "
         "2.5 km west and about 3 km east (approx.).",
         "Measure: ABOUT 10-20 m; gate tags WEST GATE (approx.), EAST GATE (approx.)",
         "", 0.3, "T04, T51"),
        ("There was no sea cliff. The ground sloped gently down to a marshy shore, where boats could come in.",
         "Back to the cross-section for one move: a gentle slope to reeds and shallow water; a small boat "
         "symbol rests at the shore.",
         "Callout: NO SEA CLIFF HERE",
         "reeds in wind (wind_open, light)", 0.3, "T50"),
        ("And the sea was not lower then. If anything it stood slightly higher, so the water came further in, "
         "and the pass was narrower.",
         "The section's water line rises a touch; the strip narrows on the map.",
         "Gauge returns: SLIGHTLY HIGHER", "", 0.3, "T47"),
        ("So in four eighty BC the sea was right here, a stone's throw from the road. <short pause> And that "
         "narrow strip is the whole reason there was a battle here.",
         "Pull back to a medium view of the pass: mountain shaded, the thin ribbon of shore, the line glowing.",
         "", "score lifts into the next segment", 0.8, "T46"),
    ]),
    ("4", "Why that strip was worth holding", "score: marching frame drums enter, low brass-like reed", [
        ("In the late summer of four eighty BC, Xerxes, king of Persia, led a huge army into Greece. The road "
         "south ran through here, squeezed between the mountain and the sea.",
         "Locate: pull out to Greece (modern borders, gold draw-on), a red Persian arrow comes down from the "
         "north toward the Malian Gulf (illustrative), then the camera lands back on the pass.",
         "Stamp THERMOPYLAE, LATE SUMMER 480 BC; minimap label: modern borders",
         "marching drums (score); wind_open", 0.3, "T18, T01"),
        ("Long before, the Phocians had built a wall across the pass. The Greeks rebuilt it. Thermopylae means "
         "hot gates, and the Phocians had even turned the hot springs' water into the pass.",
         "Close-up on the middle gate: the wall line draws across the strip (stone texture), a pale steam wisp "
         "rises at the springs.",
         "Labels: PHOCIAN WALL (approx.), HOT SPRINGS; tag: THERMOPYLAE = \"HOT GATES\"",
         "stone_work", 0.3, "T05, T06"),
        ("Who held it? Three hundred Spartans, and allies from across Greece. Most historians put the whole "
         "force at about seven thousand.",
         "Blue Greek figures fill in behind the wall, 1 figure = 500 men.",
         "Legend: GREEKS, ABOUT 7,000 (300 SPARTANS)",
         "battle_shouts_distant, low", 0.3, "T20, T21"),
        ("Why only three hundred from Sparta? It was the time of the Carneia festival there, and of the Olympic "
         "games. The main Spartan army stayed at home and sent an advance force.",
         "Locate glance: a faint line to Sparta far to the south (pin, modern borders), then back.",
         "Tag: CARNEIA AND THE OLYMPIC GAMES",
         "", 0.3, "T19"),
        ("Against them, Herodotus counts one point seven million Persian soldiers. Modern historians put the real "
         "number far lower: from tens of thousands, to about three hundred thousand.",
         "Red Persian camp area (soft, unlabelled outline: probable camp) fills the plain to the west; a number "
         "card shows Herodotus's claim struck through beside the modern range.",
         "HERODOTUS: 1,700,000 (his claim) | MODERN: TENS OF THOUSANDS TO ~300,000",
         "", 0.3, "T22, T54"),
        ("In the open, numbers like that win. Here, they had to come through a gap between a mountain and the "
         "sea.",
         "The camera narrows to the strip; the mountain and the water side both glow for a beat.",
         "", "", 0.3, "T24"),
        ("Xerxes waited four days. <short pause> On the fifth, he attacked.",
         "The clock card counts DAY 1 to DAY 4, then DAY 5.",
         "Clock: DAY 1 ... DAY 5", "score: a held breath, then the drums", 0.8, "T23"),
    ]),
    ("5", "The battle on the strip", "score: full drums and strings; a low choir on the last stand", [
        ("First the Medes and Cissians went in. Then the king's own Immortals, under Hydarnes.",
         "Red arrows push along the strip from the west into the wall, wave after wave (tapered, growing).",
         "Labels: MEDES AND CISSIANS, then IMMORTALS",
         "melee_ancient; arrow_volley", 0.2, "T24"),
        ("In that narrow space their numbers didn't help, and their spears were shorter. The Greeks fought in "
         "turns, one contingent after another, and they held.",
         "Close-up: the strip with the water at its side; red figures pile up at the wall and fall back.",
         "Clock: DAY 1-2",
         "melee_ancient; battle_shouts_distant", 0.2, "T24, T23"),
        ("Two days of this. Every attack had to come along that strip, with the water at its side.",
         "The teal ribbon glows beside the fighting.", "", "sea_surf_shore under the battle bed", 0.3, "T23, T46"),
        ("Out at sea, the Greek fleet was fighting too, at Artemisium, on the same days. An Athenian named "
         "Abronichus waited with Leonidas, with a thirty-oared boat, ready to carry the news to the fleet.",
         "Wide pull-out north to Artemisium (pin, approx.); white Greek ship symbols there. A small oared boat "
         "symbol waits near the pass (its spot unknown: no exact place drawn).",
         "Stamp ARTEMISIUM (approx.); tag: SAME DAYS",
         "oars_rowing; distant naval clash (splash_heavy)", 0.3, "T35, T57"),
        ("Then a local man, Ephialtes, showed Xerxes a path over the mountain. At lamp-lighting time, Hydarnes led "
         "his men up it. By dawn they were at the top.",
         "Medium view over the mountain: a dashed red route climbs from the west (route uncertain), the light "
         "grade darkens to night and lifts to dawn.",
         "Label: THE MOUNTAIN PATH (ROUTE UNCERTAIN)",
         "wind_open, night", 0.2, "T25, T26, T58"),
        ("A thousand Phocians guarding the path heard the oak leaves under their feet. They were shot at, and "
         "fell back up the mountain.",
         "A small blue group on the ridge; red arrows fly at it; it pulls back up-slope.",
         "Legend: PHOCIANS, 1,000",
         "arrow_volley; leaves (wind_open)", 0.3, "T26"),
        ("Warned, most of the Greeks left. The Spartans stayed, with seven hundred Thespians, and the Thebans, "
         "kept there, Herodotus says, as hostages.",
         "Most blue figures fade back east; a small block stays at the wall.",
         "Legend: SPARTANS, THESPIANS (700), THEBANS",
         "score drops to the low choir", 0.4, "T27"),
        ("On the last day, they did something new. They moved out from the wall into the wider part of the pass. "
         "<long pause> And there, Herodotus writes, many Persians were driven into the sea, and drowned.",
         "**Peak.** The blue block steps forward past the wall; red figures are pushed toward the teal ribbon and "
         "fall into it (figures sink, small splash rings).",
         "Quote card: \"...driven into the sea\" (Herodotus 7.223)",
         "melee_ancient; splash_heavy x3; score swells", 0.5, "T29"),
        ("Leonidas fell. Two of Xerxes' brothers fell. The Greeks fought over his body.",
         "The block stops; red closes in on it.", "", "melee_ancient, then fading", 0.3, "T30"),
        ("The survivors fell back behind the wall, onto a small hill at the mouth of the pass, and were overwhelmed "
         "by a rain of missiles. The Thebans surrendered. And Abronichus rowed off to tell the fleet.",
         "Close-up on Kolonos: the last figures on the hill; arrow volleys from all sides; figures fall one by one.",
         "Stamp KOLONOS HILL", "arrow_volley x2; then only wind", 0.6, "T31, T57"),
        ("In nineteen thirty-nine, the archaeologist Spyridon Marinatos dug on this hill, Kolonos, and found Persian "
         "arrowheads. Many of them.",
         "Small red arrowhead marks scatter across the hilltop (illustrative, not find spots).",
         "Tag: 1939: PERSIAN ARROWHEADS (Marinatos)",
         "", 0.3, "T32"),
        ("That hill is still here. <short pause> The sea beside it is not.",
         "Crossfade to today's photo, same close-up: the hill in fields, the teal ribbon gone.",
         "Hero date TODAY", "wind_open; score resolves", 1.0, "T28"),
    ]),
    ("6", "The land comes out to meet the sea", "score: the theme returns, rising and fuller", [
        ("So where did the sea go? <short pause> It didn't go anywhere. The land came out to meet it.",
         "Wide view of the gulf on the drawn base map. The question tag returns, then is answered.",
         "Card: THE LAND CAME OUT", "score: the theme returns", 0.3, "T10, D03"),
        ("This pass was never fixed. Over thousands of years it opened and closed. When the sea stood high, the "
         "water lapped against the mountain itself, and no one could walk through. When it fell, the strip widened.",
         "Cross-section loop: the water line rises to the cliff (strip gone), falls (strip wide), settles.",
         "Tag: THE PASS OPENED AND CLOSED",
         "sea_surf_shore swelling and ebbing", 0.3, "T45"),
        ("Two things kept pushing the shore out. The first is rivers. In four eighty BC, the Asopus, the Melas and "
         "the Dyras each ran into the gulf on its own. Today, all three end in one river, the Sperchios.",
         "River trace: three blue lines draw down from the mountains to three separate mouths (480 BC); then they "
         "bend and join the Sperchios (today). Medium-wide view.",
         "River names pop in as spoken; hero date 480 BC then TODAY",
         "", 0.3, "T52"),
        ("The Sperchios carries silt, and drops it where it meets the sea. At the head of the gulf, its delta has "
         "pushed out about ten kilometres since the battle.",
         "Wide view at the river mouth: the delta grows out into the gulf (brown fill advancing).",
         "Measure: DELTA: ABOUT 10 km SINCE 480 BC",
         "", 0.3, "T10, T14"),
        ("The second is the hot springs that gave Thermopylae its name. Their water lays down a rock called "
         "travertine. At the wall, most of it formed after the battle, layer on layer, over the old ground.",
         "Cross-section at the middle gate: pale travertine layers stack up over the 480 BC surface.",
         "Label: TRAVERTINE (MOSTLY AFTER 480 BC)",
         "", 0.3, "T11, T12"),
        ("Even so, the narrow strip at the pass held on, for more than two thousand years after Leonidas.",
         "Back on the map: the strip at the pass still narrow while the delta grows beside it.",
         "Clock runs: 480 BC ... AD 1700s", "", 0.3, "T48"),
        ("Then, early in the eighteen hundreds, a branch of the Sperchios swung past Thermopylae, and filled the "
         "shore in.",
         "A river channel swings east toward the pass; brown fill spreads in front of it.",
         "Hero date EARLY 1800s", "score builds (rising sweep)", 0.4, "T48"),
        ("Here it is, on today's map. <short pause> Four eighty BC. <short pause> Eighteen thirty. "
         "<short pause> Eighteen seventy-six. <short pause> And today.",
         "**The overlay moment (about 7:10).** Close-up at Kolonos on the Sentinel-2 photo. The sea fills back "
         "in up to the dashed 480 BC line; then the coast steps out to the 1830 line, the 1876 line and today's "
         "shore, each a thin dashed line that stays; the 4.3 km arrow draws last.",
         "Line tags 480 BC, 1830, 1876, TODAY (after Kraft et al. 1987, approx.); 4.3 km",
         "climax: rising sweep, impact on TODAY", 0.6, "T41, T48, T28, D06"),
        ("Each line is a reconstruction from the geologists' cores and maps, so read them as approximate, to within a "
         "few hundred metres.",
         "The four lines dim slightly to dashed; small plus-minus marks along the 480 BC line.",
         "Note: LINES APPROX. +/- 200-300 m (after Kraft et al. 1987)",
         "", 0.3, "T41"),
        ("The narrow pass along the shore was gone. <short pause> The plain in front of it is only about two hundred "
         "years old.",
         "Hold on the four lines; the plain between them lit softly.",
         "Card: THE PLAIN IS ABOUT 200 YEARS OLD", "score settles", 0.8, "T48"),
    ]),
    ("7", "Under the fields today", "score: quiet, the theme on a single reed", [
        ("So the ground where the Greeks fought is still here. It's just underneath.",
         "Cross-section returns (thumbnail C): fields on top, the 480 BC surface far below.",
         "", "", 0.2, "T12"),
        ("At the wall, it lies under up to twenty metres of travertine and silt. The plain where the Persians "
         "probably camped is buried almost as deep.",
         "A depth bar runs down the section; the view slides west across the buried plain.",
         "Measure: UP TO 20 m; tag: PROBABLE PERSIAN CAMP (buried 15-20 m)",
         "", 0.3, "T12, T54"),
        ("On top, there are fields. From Kolonos Hill to the nearest water, a twenty twenty-five satellite photo "
         "gives four point three kilometres.",
         "Today's photo, the arrow from Kolonos to the water once more, final time.",
         "4.3 km; credit: Contains modified Copernicus Sentinel data 2025",
         "wind_open; gulls_coast", 0.3, "T28, D04"),
        ("The hot springs still flow near the hill. But on today's plain there would be nothing to hold. "
         "An army could simply walk around.",
         "Steam wisp at the springs; then a red arrow sweeps across the open plain past Kolonos, without stopping "
         "(illustrative: today's ground, not a historical move).",
         "Tag: TODAY'S PLAIN: ILLUSTRATIVE",
         "wind_open", 0.4, "T06, T28 (interpretation: spine stakes)"),
        ("On the hill stands a stone with the epitaph Herodotus recorded. <short pause> Foreigner, go tell the "
         "Spartans that we lie here, obedient to their commands.",
         "Close-up on Kolonos; the epitaph sets in serif across the lower third.",
         "Epitaph card (Herodotus 7.228); tag: STONE OF 1955",
         "score: the theme, softly", 0.8, "T36, T38"),
        ("The geologists who drilled here put it plainly. Reading this battle from today's landscape alone is bound "
         "to be misleading. <short pause> To see Thermopylae, you have to put the sea back.",
         "On *put the sea back* the 480 BC sea fills in one last time over the fields.",
         "Quote card: \"...is bound to be misleading\" (Kraft et al. 1987)",
         "sea_surf_shore returns under the score", 0.6, "T42"),
    ]),
    ("8", "End", "score: resolves; a new rhythm on Troy", [
        ("The men who held this pass fought with the sea at their side. <short pause> Today, the spot is a field, "
         "more than four kilometres from the shore.",
         "Slow pull-back from Kolonos to the whole gulf; the 480 BC sea fades to the dashed line alone.",
         "", "score resolves", 0.5, "T29, T28"),
        ("Next, we go to Troy.",
         "End screen: the map flies east across the Aegean toward Troy (pin only); Up next panel.",
         "Up next: Troy", "a new rhythm (the Troy score's motif, if approved)", 15.0, "#61"),
    ]),
]


def words(text):
    return len(re.sub(r"<[^>]+>", " ", text).split())


def tag_seconds(text):
    return sum({"short pause": 0.4, "long pause": 1.0, "breath": 0.3}.get(t, 0.3)
               for t in re.findall(r"<([^>]+)>", text))


def mmss(t):
    return f"{int(t // 60)}:{int(round(t % 60)):02d}" if round(t % 60) < 60 else f"{int(t // 60) + 1}:00"


def main():
    t = 0.0
    total_words = 0
    md = []
    plain = []
    for num, name, music, rows in SEGMENTS:
        seg_start = t
        body = []
        for k, (narr, mapa, data, sound, pause, ids) in enumerate(rows):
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
        "# Thermopylae narration draft (Claude's draft at the owner's request, 18 Dec 2026; not yet approved).\n"
        "# One block per segment. Angle-bracket tags are AI Studio cues; every other word is spoken.\n\n"
        + "\n\n".join(plain) + "\n", encoding="utf-8")
    print(f"words {total_words}, running time about {mmss(t)} (end screen included)")


if __name__ == "__main__":
    main()
