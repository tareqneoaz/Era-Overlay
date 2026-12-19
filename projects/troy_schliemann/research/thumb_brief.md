# Troy: thumbnail brief (era-overlay-engine THUMB; layout lock, then Gate 4 after the render check)

19 Dec 2026. Title (approved, DIRECTIONS #88): "The Businessman Who Dug Through the Ruins of Troy". Ledger approved
(#89). The owner gives the thumbnail words (owner rule, 11 Dec 2026); Claude designs the layouts around them.

**House rules override the skill's "image prompts":** no AI images (DIRECTIONS #19, #24). Every element is drawn by
code from the film's own data: Copernicus Sentinel-2 (a small window read from the scene, a few MB), the Pleiades
position of Hisarlik, the Kayan 2023 shorelines (dashed), Schliemann's own numbers (T08-T08f) and the layer table
(T15-T16). So these are layout specs, not prompts.

Fixed identity (skill + channel): relief or satellite map, deep sea blue-teal, one deep-red accent (`#C83E3B`),
white condensed headline with black stroke on a red bar, mid-tone slate (never near-black) with a hairline light
edge, at most three main things, at most two labels, bottom-right 15% empty, readable at 168 px wide.

**Not the Tyre or Thermopylae layouts again.** Tyre: two panels side by side, a diagonal wipe. Thermopylae: zoom
circle on the gate, dated coastlines with an arrow, buried cross-section. Troy keeps the series look (palette, red
bar, satellite) and changes the cause: here the change is man-made, so **the trench is the red thing** in every
layout.

## Three layouts (for a thumbnail test under the one title)

**A. One huge object: "the cut through nine cities".** The mound as a giant cross-section filling the frame: nine
city layers as earthy bands (lighter at the top, darker below), and one deep wedge cut straight down through all of
them to the rock, filled with shadow and outlined thick in red. Inside the wedge, near the bottom, a small band is
marked **TROY II** (where he thought Homer's city lay); higher up, the band the wedge sliced through is marked
**TROY VI** (the age the stories describe). A thin row of our code-drawn workman figures on the wedge's floor gives
the scale. Labels: TROY II, TROY VI. Headline on a red bar, top-left.
Rests on: T07 (about 17 m deep), T08c, T10, T15-T18. Disclosure: the band thicknesses are illustrative (no published
section read yet); the depth is to scale.

**B. Zoom circle: "the scar on the hill".** Today's Sentinel-2 photo of the plain of Troy, wide, with the Bronze Age
bay painted back in deep teal up to the ridge (Kayan's line, dashed, crisp) and today's coast far out at the edge.
A large zoom circle on Hisarlik shows the hill from above, with the north-south trench drawn thick in red across it.
Cause: the trench (red) in the circle; the river Scamander (Karamenderes) in bright blue in the wide view.
Labels: "TROY" at the circle, "TODAY'S COAST" at the shore.
Rests on: T06, T07, T21-T24, coordinate table. Risk: the trench's width is not yet settled (T07), so it is drawn as
a line, not to a measured width.

**C. Before and after split: "the hill, then cut".** Two side views at the same scale, left and right: 1868, the
mound whole (about 31 m above the plain, T05), and 1873, the same profile with the trench cut into it, "98 feet
broad at the top" (about 30 m, T08c) and about 17 m deep (T07). The cut edge thick and red; the spoil heaps beside
it. Labels: "1868", "1873". Simple, strongest at 168 px, weakest on the map identity.
Rests on: T05, T07, T08a, T08c. Risk: the mound's size rests on one source (T05): the profile is drawn as
"about", with no number on screen.

## Words: the owner's to give. Claude's suggestions (each verified; none repeats the title's promise)
| Words | Rests on | Note |
|---|---|---|
| DUG TOO DEEP | T10, T17, T18 | A verdict; says what the film proves: he cut through the layers of the age he was looking for. Claude's pick |
| WRONG CITY | T17 | Two words; Troy II is about a thousand years older than the age of the stories. Must not claim which layer *was* Homer's Troy |
| 9 CITIES DEEP | T15 | A number; fits A best |
| 17 M DOWN | T07 | A number; fits A and C; "about" goes in the film |

Not allowed: "DESTROYED TROY" (much of it, not all: T10), "FOUND TROY" (Calvert identified it first: T02), any
treasure claim ("GOLD", "PRIAM'S"; the treasure is Troy II, T14), "ENGINEER" (D01).

## Render check (when rendered; Gate 4)
At 168 px wide and in grayscale: the red trench and the headline must differ clearly in brightness from their
background; the coast and the bay line must match the real map (overlay check against OSM); the cause (the trench)
must still read; bottom-right empty; numbers match the film.

**Layout lock, 19 Dec 2026 (owner: "DUG TOO DEEP all three"):** words **DUG TOO DEEP**, all three layouts A, B, C in a
thumbnail test under the one title (DIRECTIONS #90). Gate 4 pending the render check below and the owner's yes.

## Renders (19 Dec 2026, first drafts; `research/thumbnail_design.py`, previews/thumbs_168.png)
Data: Copernicus Sentinel-2 L2A (S2A_35TME_20250821, `research/fetch_s2.py`); the bay about 5000-4500 years ago
traced from Kayan 2023 Fig. 17 (`research/kayan_bay.py`: north-up, scale bar 71.5 px/km, anchored on Troy; checked
against the Beşik headland, Beşik beach and the Karamenderes bend, within about 0.3 km).
| | Reads at 168 px | Grayscale | Rules | Weak point |
|---|---|---|---|---|
| A | Words, the red cut and the bands read; the chips read as two small tags | Cut dark against light bands | Two labels; bottom-right is rock only | Layer thicknesses and floor width illustrative (17 m depth and 30 m top width to scale) |
| B | Words, the circle and the red trench read; the old bay reads as water | Old bay lighter than fields | Two labels; bottom-right fields only | The hill in the circle is a drawn plan; the river (the bay's filler) is not drawn; the bay line is Kayan's generalised map |
| C | Words and the notch read; the cut is the smallest of the three | Hill and cut hold | Two labels; bottom-right plain only | Heights exaggerated 2.5 times; mound shape and floor width illustrative |
Changes from the brief: B's second label sits on today's Aegean shore with a pointer (the strait coast was under the
headline); B has no river drawn (OpenStreetMap could not be reached for the Karamenderes course; the cause shown is the
trench).
**Gate 4 approved by the owner, 19 Dec 2026 ("Approve all three"; DIRECTIONS #91).**
