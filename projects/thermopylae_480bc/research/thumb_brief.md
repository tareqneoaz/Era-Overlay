# Thermopylae: thumbnail brief (era-overlay-engine THUMB; layout lock, then Gate 4 after the render check)

**Words changed by the owner, 18 Dec 2026 (DIRECTIONS #69): "THE SEA WAS HERE"** replaces "SEA TO FIELDS" on all
three layouts (A, B, C unchanged otherwise; the words shrink to fit the width). Rebuilt with
`research/thumbnail_design.py`; the 168 px check (colour and grayscale) reads.

**Layout lock, 18 Dec 2026 (owner: "SEA TO FIELDS all three"):** words **SEA TO FIELDS**, all three layouts A, B, C
in a thumbnail test under the one title (DIRECTIONS #64). Gate 4 pending the render check.

18 Dec 2026. Title (Gate 3): "Battle of Thermopylae on the Map: Where Did the Sea Go?". The owner gives the
thumbnail words (owner rule, 11 Dec 2026); Claude designs the layouts around them.

**House rules override the skill's "image prompts":** no AI images (DIRECTIONS #19, #24). Every element is drawn by
code from the film's own data: NASA/Sentinel-2 satellite, the 480 BC shoreline traced from Kraft et al. 1987 (via
Rapp, Figs. 4 and 6), OpenStreetMap coast and roads. So these are layout specs, not prompts.

Fixed identity (skill + channel): relief or satellite map, deep sea blue-teal, one deep-red accent (`#C83E3B`),
white condensed headline with black stroke on a red bar, mid-tone slate (never near-black) with a hairline light
edge, at most three main things, at most two labels, bottom-right 15% empty, readable at 168 px wide.

**Not the Tyre layouts again** (Tyre used: two panels side by side, the old sea painted over today's photo, a
diagonal wipe). The series look carries over (same palette, red bar, satellite); the layouts change.

## Three layouts (for a thumbnail test under the one title)

**A. Zoom circle: "the sea at the wall".** Today's satellite photo of the Malian plain, wide, with the 480 BC
gulf painted back in deep teal up to the foot of the cliff (traced line, crisp edge) and today's coast visible far
out. A large zoom circle on the middle gate shows the strip: the cliff, the Phocian wall as a thick red line, a
sliver of beach, then water. Cause: the Sperchios drawn thick in bright blue running into the plain. Labels:
"480 BC" on the old sea, "TODAY" on the real coast. Headline on a red bar, top-left.
Rests on: T01, T46, T05, T28, T41, T48.

**B. Movement arrow: "the coast walking away".** Same satellite base, closer. The dated shorelines from the
Kraft map (480 BC, 1800, 1876, today) as thick, outlined lines stepping out from the cliff across the plain, older
lines warmer, today's white; one big red arrow from the pass to today's coast. Cause: the Sperchios delta in thick
blue, the arrow following it. Labels: "480 BC" at the cliff, "TODAY" at the coast.
Rests on: T28, T41, T48, D03.

**C. One huge object: "the buried pass".** A giant cross-section through the middle gate, redrawn from Kraft's
cores (Rapp Fig. 1): the cliff on the left, today's plain and road on top, up to 20 m of travertine and silt in
earthy bands, and at the bottom the 480 BC surface at the old sea level with a thin row of our code-drawn hoplite
figures and the sea to the right. Cause: the travertine and silt layers, thick and outlined. Labels: "480 BC",
"TODAY". Distinct from every map thumbnail; weaker on "where did the sea go", stronger on surprise.
Rests on: T11, T12, T46, T47. Risk: a section must read at 168 px; keep it to three bands.

## Words: the owner's to give. Claude's suggestions (each verified; none repeats the title's question)
| Words | Rests on | Note |
|---|---|---|
| SEA TO FIELDS | T10, T48, D03 | Series echo of Tyre's "SEA TO SAND"; shows the change, not the how |
| NOW FIELDS | T48 | Two words, a verdict; fits A and B |
| ~5 KM INLAND | T28 | A number; the "~" keeps it true ("about 5 km") and must match the film |
| UP TO 20 M DOWN | T12 | For C only; four words, over the skill's three. "20 M DOWN" alone overstates |

Not allowed: "300", "ONE CART WIDE", "VANISHED", "LOST", any Persian number (T03, T21, T22, hook notes).

## Render check (when rendered; Gate 4)
At 168 px wide and in grayscale: the old-sea shape and the headline must differ clearly in brightness from their
background; the traced coast must match the real map (overlay check against OSM); the cause (river or layers) must
still read; bottom-right empty; numbers match the film.

## Renders (18 Dec 2026, first drafts; `research/thumbnail_design.py`, previews/thumbs_168.png)
Data: Copernicus Sentinel-2 L2A (26 Jul and 30 Aug 2025), Copernicus DEM, the traced Kraft shorelines.
Render check at 168 px and in grayscale:
| | Reads at 168 px | Grayscale | Rules | Weak point |
|---|---|---|---|---|
| A | Words, the old gulf and the circle read | The old sea is darker than the fields | Two labels; bottom-right empty | The circle is a drawing, not a photo |
| B | Words and the arrow read; the 480 BC line reads with its white casing | Arrow and line hold | Two labels; bottom-right empty | The two unlabelled 19th-century lines need the film to explain them; the river (the cause) is only implied by the delta |
| C | Words and the buried wedge read; the men on the old shore do not (to scale) | Wedge light, rock dark | Two labels | Vertical scale exaggerated about 9 times, as in the source figure; the water depth is illustrative |
**Gate 4 approved by the owner, 18 Dec 2026 ("Approve all three"; DIRECTIONS #65).**
