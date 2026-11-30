# The 2026 Iran War, day by day — beat outline (draft)

This is the plan for `research/build_story.py`. It is not `story.json`: the schema lives in the studio's engine and
earlier films, which this session could not read. The facts and their tags are in `FACTS.md`.

- **Format:** a timeline film (every beat has a `datetime`). Use date-only beats unless FACTS gives a documented hour, so the
  markers never show an invented time.
- **Map:** NASA satellite (`satellite_source: "nasa"`), as for 1971 and Kargil. `base_mosaic: false` plus a `minimap_bbox`,
  because the film runs from the whole region (Cyprus to Sri Lanka) down to the Strait of Hormuz.
- **Reference films:** `russia_ukraine_war` (whole war, ongoing) and `kargil_1999` (non-US satellite, portrait cards).
- **Length target:** about 9–10 min, 22 beats.
- **No troop formations:** this is an air, missile and naval war. It is told with strike vectors, battle `markers`,
  `stamps`, callouts and portrait cards. The one ground front (Lebanon) can use corps figures only if the IDF divisions and
  their positions are sourced (they are not yet in FACTS).
- **Counters:** HRANA's Iranian civilian count, labelled as HRANA's, up to beat 18 (8 Apr ceasefire; HRANA's count runs to 7 Apr), then `hide_losses`. Israel and
  US counters only with the dated figures in FACTS §3.
- **Bbox:** lon0, lat0, lon1, lat1, rough. Fit with `[Layout QA]`.

## Cold open (`meta.hook`)
The counter rolls up to **3,636**, "killed in Iran in the first 40 days (HRANA)", over a dark, soft view of Tehran. Red line:
"Then the ceasefire failed." The narration is one sentence on the war still running nine months later.
(Lock 2: the number must match beat 18's counter.)

## Opening (`meta.opening`)
Kicker "28 FEBRUARY 2026", title "The Iran War", subtitle "Day by day, from the first strike to now".

| # | datetime | Camera (rough bbox) | What happens on the map | Card / quote |
|---|---|---|---|---|
| 1 | 2025-06-13 | Region 32,12,64,40 | Lead-in: the 2025 Twelve-Day War in one beat. Arrows Israel→Natanz, Isfahan, Fordow, and the US strike on 22 Jun. Markers stay faint. | "June 2025: twelve days, then a ceasefire" |
| 2 | 2026-02-27 | Region | US buildup: carrier groups as stamps in the Arabian Sea. Trump authorises Epic Fury (3:38 p.m. EST). | Clock card: date only |
| 3 | 2026-02-28 | Iran 44,25,63,40 | Opening strike: 500 IAF targets, Tomahawks and bombers. Stamp **TEHRAN**: Khamenei killed. | Portrait card: Ali Khamenei (PD/official photo, check the licence) |
| 4 | 2026-02-28 | Hormozgan 53,26,58,28.5 | Minab school and Lamerd stamps. | Callout: "more than 150 killed (UN fact-finding mission)" + "US says it is investigating" |
| 5 | 2026-02-28 | Gulf 34,22,58,37 | True Promise IV: missiles at Tel Aviv, Haifa, Manama, Kuwait, Abu Dhabi, Riyadh, Erbil. US radars first. | |
| 6 | 2026-03-01 | Gulf + Hormuz | THAAD radars; 6 US soldiers killed near Camp Arifjan; Beit Shemesh (9 killed). Stamp **STRAIT OF HORMUZ**: 150 ships stalled. | Counters start |
| 7 | 2026-03-02 | Lebanon 34.8,32.8,36.6,34.7 | **Hezbollah opens the northern front.** Israel strikes Beirut and the Beqaa. | "an official declaration of war by Hezbollah" (IDF) |
| 8 | 2026-03-02 | Qatar 50.5,24.5,52,26.3 | Ras Laffan hit and Qatari gas shut down. Natanz struck (inset arrow). | |
| 9 | 2026-03-04 | Indian Ocean 70,0,90,15 | IRIS Dena sunk south of Galle, 104 killed. Long camera jump: the map-app fly-out. | |
| 10 | 2026-03-08 | Tehran | Mojtaba Khamenei named supreme leader. Fuel depots burning. | Portrait card: Mojtaba Khamenei |
| 11 | 2026-03-14 | Kharg Island | US strikes over 90 military sites on the island that carries 90% of Iran's oil exports. | |
| 12 | 2026-03-16 | Lebanon | Israeli ground operation into southern Lebanon; Litani bridges blown; Bint Jbeil. | Date pending Lock 2 (16 vs 17 Mar) |
| 13 | 2026-03-18 | Gulf | South Pars struck, then Iran hits Ras Laffan LNG. The energy war in one beat. | `climax: true` |
| 14 | 2026-03-21 | Israel + Iran | US bunker-busters on Natanz; Iran strikes Dimona (78 injured). | |
| 15 | 2026-03-28 | Yemen–Red Sea 32,12,56,32 | Houthis join the war, firing missiles at Israel and Eilat. | |
| 16 | 2026-04-03 | Zagros (Kohgiluyeh) | F-15E shot down; the crew rescued over two days. | |
| 17 | 2026-04-07 | Kharg + Asaluyeh | Oil and petrochemicals hit; "a whole civilization will die tonight". | Quote card (exact wording, attributed: Truth Social post) |
| 18 | 2026-04-08 | Region → Lebanon | **Ceasefire** (Pakistan-mediated), and the same day "Eternal Darkness" in Lebanon: 357 killed. Iranian counter stops here (HRANA to 7 Apr). | Counter: 3,636 (HRANA, to 7 Apr) |
| 19 | 2026-04-13 | Hormuz 54,24.5,58.5,27.5 | Islamabad Talks fail; **US blockade**; the "dual blockade". | Stamp ISLAMABAD on the minimap only |
| 20 | 2026-06-17 | Region | Islamabad Memorandum signed; blockade lifted 18 Jun; Lebanon truce 19 Jun. | |
| 21 | 2026-07-08 | Gulf + Jordan | Ceasefire collapses: three ships hit, 80 US strikes, 85 IRGC attacks, 3 US soldiers killed at Muwaffaq Salti. Blockade back. | `climax: true` |
| 22 | 2026-11-17 | Hormuz | Now: a war at sea. Tankers hit (Gem No. 2, Louise 1, Tara Gas), strikes on Qeshm, drones on Riffa. Shipping is about 65% below pre-war. | Closing frame |

## Closing (`meta.closing`) — draft
- stat: "about 65%" / stat_detail: "less shipping through Hormuz than before the war (mid-Nov 2026)"
- question: "Can a war fought over a strait end without a deal on the strait?" (tune it in the owner's voice)

## Shorts ideas (per CLAUDE.md, check `brand/STYLE_REFERENCE.md`)
- hook: from the cold open into beat 3 (decapitation strike), ending at "Iran answered within hours".
- moment: beat 13, South Pars → Ras Laffan, the energy war in 40 s.
- loop: Hormuz from closed to blockaded to "dual blockade" to reopened to closed again. It loops naturally.

## Sensitivities (write them into the narration plan)
- Name who reports every number. On the Minab school strike, give the UN mission's finding and the US response.
- Avoid loaded labels in on-screen text. Use the operation names as each side's own names.
- The midterm-election result and the social-media nicknames are politics, not map events. Keep them out of the film.
