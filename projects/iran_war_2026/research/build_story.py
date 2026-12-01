#!/usr/bin/env python3
"""Writes projects/iran_war_2026/story.json from the research in FACTS.md.

The 2026 Iran war, day by day (28 Feb 2026 - 26 Nov 2026), with the June 2025 Twelve-Day War as the lead-in.
An air, missile and naval war: told with strike arrows, markers, stamps and callouts, not troop formations.
Casualty numbers are contested and stop in April, so every beat hides the running counter (`hide_losses`) and the
numbers appear in cards and narration with the name of whoever reported them (FACTS.md section 3).

Run from the studio folder:  .venv\\Scripts\\python.exe projects/iran_war_2026/research/build_story.py
Rerunning drops the narration timings the build writes into story.json; the next full build restores them.
"""
import json
import os
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

# ---------------------------------------------------------------------------------------------------------------
# Places: [lon, lat] from each place's Wikipedia coordinates (FACTS.md section 4). Snap to OpenStreetMap in Lock 2.
# ---------------------------------------------------------------------------------------------------------------
P = {
    "Tehran": [51.3897, 35.6889], "Karaj": [50.9675, 35.8292], "B1 bridge": [51.0367, 35.8287],
    "Qom": [50.8764, 34.6400], "Isfahan": [51.6703, 32.6653], "Natanz": [51.7250, 33.7250],
    "Fordow": [50.9981, 34.8845], "Parchin": [51.7778, 35.5272], "Arak heavy-water plant": [49.2408, 34.3734],
    "Ardakan": [54.0186, 32.3094], "Kermanshah": [47.0911, 34.3369], "Shiraz": [52.5425, 29.6100],
    "Bushehr": [50.8514, 28.9264], "Bushehr NPP": [50.8860, 28.8296], "Darkhovin NPP": [48.3800, 30.7078],
    "Kharg Island": [50.3100, 29.2450], "South Pars": [52.0680, 26.6191], "Asaluyeh": [52.6114, 27.4744],
    "Mahshahr": [49.1897, 30.5567], "Minab": [57.0781, 27.1350], "Lamerd": [53.1886, 27.3336],
    "Bandar Abbas": [56.2878, 27.1961], "Qeshm Island": [55.7725, 26.7675], "Sirik": [57.1017, 26.5164],
    "Strait of Hormuz": [56.5000, 26.6000], "Yasuj": [51.5797, 30.6672],
    "Fujairah": [56.3344, 25.1222], "Umm Al Quwain": [55.5475, 25.5533], "Dubai": [55.2708, 25.2047],
    "Abu Dhabi": [54.3667, 24.4667], "Muscat": [58.4083, 23.5889], "Doha": [51.5333, 25.2867],
    "Al Udeid Air Base": [51.3186, 25.1186], "Ras Laffan": [51.5389, 25.8575], "Mesaieed": [51.5500, 24.9800],
    "Manama": [50.5875, 26.2233], "Riffa": [50.5550, 26.1300], "Ras Tanura": [50.0528, 26.7064],
    "Riyadh": [46.7150, 24.6383], "Prince Sultan Air Base": [47.5636, 24.0553],
    "Kuwait City": [47.9783, 29.3697], "Kuwait International Airport": [47.9800, 29.2267],
    "Camp Arifjan": [48.1579, 28.8780], "Ali Al Salem Air Base": [47.5206, 29.3467],
    "Baghdad": [44.3661, 33.3153], "Erbil": [44.0092, 36.1912],
    "Amman": [35.9328, 31.9497], "Muwaffaq Salti Air Base": [36.7872, 31.8342],
    "Damascus": [36.3094, 33.5131], "Beirut": [35.5058, 33.8981], "Nabatieh": [35.4836, 33.3772],
    "Bint Jbeil": [35.4336, 33.1208], "Tyre": [35.1961, 33.2708], "Litani River": [35.2443, 33.3397],
    "Haifa": [34.9992, 32.8192], "Tel Aviv": [34.7800, 32.0800], "Ramat Gan": [34.8236, 32.0700],
    "Jerusalem": [35.2256, 31.7789], "Beit Shemesh": [34.9867, 31.7456], "Dimona": [35.1445, 31.0013],
    "Eilat": [34.9517, 29.5569], "Sanaa": [44.2064, 15.3483], "Nicosia": [33.3650, 35.1725],
    "RAF Akrotiri": [32.9878, 34.5903], "Dortyol": [36.2244, 36.8428], "Ankara": [32.8547, 39.9289],
    # Nominal start points for US and Israeli strike arrows (direction only; launch sites and routes not published)
    "Israel (nominal)": [34.95, 31.25], "Gulf of Oman (nominal)": [58.30, 24.60],
}

# Illustrative symbol positions (sourced events, positions not published; disclosed in meta.loss_note)
STRAIT_TANKERS = [([55.95, 26.55], 150), ([56.30, 26.62], 330), ([56.62, 26.42], 300), ([56.85, 26.15], 120),
                  ([57.05, 25.95], 300)]
BLOCKADE_SHIPS = [([56.80, 25.90], 200), ([57.05, 25.70], 200), ([57.30, 25.50], 200)]

# Camera views [lon0, lat0, lon1, lat1]; fit_aspect widens them to 16:9 without stretching the ground
REGION = [31.5, 12.5, 63.0, 40.0]
NORTH_FRONT = [33.0, 23.0, 54.0, 38.0]      # Israel, Iraq, Gulf and western Iran together
IRAN = [44.0, 25.0, 63.0, 39.8]
CENTRAL_IRAN = [49.0, 32.0, 53.6, 36.4]
TEHRAN = [50.3, 35.1, 52.3, 36.3]
GULF = [47.0, 23.2, 57.8, 30.6]
HORMUZ = [54.2, 25.0, 58.0, 27.7]
HORMOZGAN = [52.4, 26.2, 57.8, 28.2]
QATAR = [50.2, 24.5, 52.4, 26.6]
SOUTH_PARS = [50.6, 25.0, 53.6, 28.0]
KHARG = [49.5, 28.4, 51.4, 29.8]
KUWAIT = [47.0, 28.4, 48.9, 29.8]
SAUDI_CENTRE = [45.0, 22.8, 50.5, 26.5]
LEVANT = [33.6, 29.2, 37.6, 34.9]
LEBANON = [34.6, 32.3, 36.6, 34.3]          # reaches Haifa, where the 2 Mar arrow lands
ISRAEL_JORDAN = [33.9, 30.4, 37.6, 33.4]
ZAGROS = [49.6, 29.6, 53.2, 31.8]
LEAD_IN = [49.3, 31.2, 53.5, 36.3]          # Fordow to Isfahan, clear of the bottom card
RED_SEA = [32.0, 12.5, 50.0, 32.0]
UAE_EAST = [54.6, 24.6, 57.2, 26.4]

BLUE, RED = "primary", "tertiary"   # US and Israel / Iran and its allies (colours set in meta.palette)


def beat(dt, camera, narration, card, **kw):
    b = {"datetime": dt, "camera_bbox": camera, "narration_text": narration, "bottom_card": card,
         "sfx_cues": kw.pop("sfx", []), "mood": kw.pop("mood", "battle"), "hide_losses": True,
         "factions": [], "corps": [], "vectors": kw.pop("vectors", []), "markers": kw.pop("markers", []),
         "callouts": kw.pop("callouts", [])}
    b.update(kw)
    return b


def ev(header, body):
    return {"type": "event", "header": header, "body": body}


def quote(header, body, citation):
    return {"type": "quote", "header": header, "body": body, "citation": citation}


def vec(a, b, faction=RED, curve=0.15, label=None, icon=None, salvo=1):
    v = {"faction": faction, "coordinates": [P[a] if isinstance(a, str) else a, P[b] if isinstance(b, str) else b],
         "curve": curve}
    if label:
        v["label"] = label
    if icon:                          # war symbol riding the arrow (engine/war_icons.py)
        v["icon"] = icon
        if salvo > 1:
            v["salvo"] = salvo
    return v


def missiles(a, b, curve=0.15, salvo=3, faction=RED):
    return vec(a, b, faction=faction, curve=curve, icon="missile", salvo=salvo)


def drones(a, b, curve=0.15, salvo=2, faction=RED):
    return vec(a, b, faction=faction, curve=curve, icon="drone", salvo=salvo)


def jets(a, b, curve=0.12, salvo=2, faction=BLUE):
    return vec(a, b, faction=faction, curve=curve, icon="jet", salvo=salvo)


def ships(kind, spots, faction, drift=0.0, hit=False):
    return [{"type": kind, "coordinates": xy, "heading": h, "faction": faction, "drift": drift, **({"hit": True} if hit else {})}
            for xy, h in spots]


def mk(*names):
    return [{"coordinates": P[n]} for n in names]


def co(text, place, detail=None):
    c = {"text": text, "coordinates": P[place]}
    if detail:
        c["detail"] = detail
    return c


def stamp(name, place=None, detail=None):
    s = {"name": name, "coordinates": P[place or name]}
    if detail:
        s["detail"] = detail
    return s


BEATS = [
    # ---- Lead-in: the Twelve-Day War, June 2025 [W5 lead] ----
    beat("2025-06-13", LEAD_IN,
         "In June 2025, Israel and Iran fought for twelve days. On the twenty-second, the United States bombed three of "
         "Iran's nuclear sites. Under American pressure, a ceasefire followed on the twenty-fourth.",
         ev("June 2025: the Twelve-Day War", "US and Israeli strikes damaged Natanz, Isfahan and Fordow"),
         # Callouts only: markers stay for the rest of the film, and 2025 markers would read as 2026 strikes
         callouts=[co("Natanz", "Natanz", "June 2025"), co("Fordow", "Fordow", "June 2025"),
                   co("Isfahan", "Isfahan", "June 2025")], mood="calm"),
    # ---- Eve of the war [W1 lead, First three days] ----
    beat("2026-02-27", REGION,
         "Eight months later, the United States had built up its largest force in the region since the invasion of Iraq "
         "in 2003. Talks on Iran's nuclear programme were still going on. On the twenty-seventh of February, aboard Air "
         "Force One, President Trump authorised Operation Epic Fury.",
         ev("27 February 2026", "Trump authorises Operation Epic Fury"), mood="calm", tts_pause_before=0.4),
    # ---- Day 1 ----
    beat("2026-02-28", TEHRAN,
         "The next morning, during the month of Ramadan, American and Israeli strikes hit Iran. In Tehran, an Israeli "
         "air attack on his compound killed the Supreme Leader, Ali Khamenei. Israeli strikes also killed the defence "
         "minister and the commander of the Revolutionary Guards.",
         ev("Day 1: the Supreme Leader is killed", "Three gatherings of leaders hit within half a minute"),
         stamp=stamp("Tehran"), markers=mk("Tehran"), climax=True, sfx=["cannon_salvo"],
         locate={"country": "Iran", "wide": IRAN},
         vectors=[jets("Israel (nominal)", "Tehran", curve=0.05)]),
    beat("2026-02-28", IRAN,
         "Israel called it Operation Roaring Lion. Its air force said it struck five hundred targets, in the largest "
         "combat sortie in its history. American warships fired Tomahawk missiles, and bombers struck missile bases. "
         "Cyberattacks cut Iran's internet to about one percent of normal.",
         ev("Operation Roaring Lion", "Israel: 500 targets on the first day"),
         markers=mk("Isfahan", "Qom", "Kermanshah", "Karaj"),
         callouts=[co("Qom", "Qom"), co("Kermanshah", "Kermanshah")], sfx=["cannon_salvo"],
         vectors=[jets("Israel (nominal)", "Kermanshah", curve=0.05),
                  missiles("Gulf of Oman (nominal)", "Isfahan", curve=-0.12, faction=BLUE)]),
    beat("2026-02-28", HORMOZGAN,
         "In the south, a missile hit a girls' elementary school in Minab. A United Nations fact-finding mission later "
         "found that a US Tomahawk had killed more than one hundred and fifty people there, about one hundred and twenty "
         "of them children. The White House rejected the finding, and US Central Command said it was investigating. In "
         "Lamerd, witnesses and Iranian state media said at least eighteen civilians were killed in a sports hall; US "
         "Central Command denied responsibility.",
         ev("Minab: more than 150 killed", "UN fact-finding mission; the US rejects its finding"),
         callouts=[co("Minab", "Minab", "girls' elementary school"), co("Lamerd", "Lamerd", "sports hall")],
         mood="calm", tts_pause_before=0.6),
    beat("2026-02-28", NORTH_FRONT,
         "Within hours, Iran answered with Operation True Promise Four. Missiles and drones flew at American radars, "
         "at Tel Aviv and Haifa, and at cities across the Gulf: Manama, Kuwait, Abu Dhabi and Riyadh, and Erbil in "
         "Iraq.",
         ev("Iran strikes back", "Operation True Promise IV"),
         vectors=[missiles("Kermanshah", "Tel Aviv", curve=0.2), missiles("Kermanshah", "Haifa", curve=0.25, salvo=2),
                  drones("Kermanshah", "Erbil", curve=0.1), drones("Bushehr", "Kuwait International Airport", curve=-0.15),
                  missiles("Bushehr", "Manama", curve=0.1, salvo=2), missiles("Bushehr", "Riyadh", curve=0.15, salvo=2),
                  drones("Bandar Abbas", "Abu Dhabi", curve=0.15)],
         climax=True, sfx=["cannon_salvo"]),
    # ---- Day 2 ----
    beat("2026-03-01", KUWAIT,
         "On day two, an Iranian drone attack near Camp Arifjan in Kuwait killed six American soldiers. Radars for the "
         "American THAAD missile defence were hit in Jordan, the Emirates and Saudi Arabia.",
         ev("Six US soldiers killed", "near Camp Arifjan, Kuwait, 1 March"),
         markers=mk("Camp Arifjan"), callouts=[co("Camp Arifjan", "Camp Arifjan")],
         vectors=[drones("Bushehr", "Camp Arifjan", curve=-0.1, salvo=1)]),
    beat("2026-03-01", HORMUZ,
         "Tankers were struck off Oman, and shipping through the Strait of Hormuz came to a standstill: one hundred and "
         "fifty freight ships, oil tankers among them, stopped where they were.",
         ev("Hormuz stops", "150 freight ships stalled"),
         stamp=stamp("Strait of Hormuz"), mood="calm", icons=ships("tanker", STRAIT_TANKERS, "neutral"),
         locate={"country": ["Iran", "Oman"], "wide": GULF}),
    beat("2026-03-01", ISRAEL_JORDAN,
         "In Israel, a missile hit a synagogue and homes in Beit Shemesh, killing nine people.",
         ev("Beit Shemesh: 9 killed", "1 March"), markers=mk("Beit Shemesh"),
         vectors=[missiles("Kermanshah", "Beit Shemesh", curve=0.1, salvo=2)],
         callouts=[co("Beit Shemesh", "Beit Shemesh")]),
    # ---- Day 3: Lebanon opens ----
    beat("2026-03-02", LEBANON,
         "On the second of March, Hezbollah fired on northern Israel for the first time since the 2024 ceasefire. "
         "Israel struck back across southern Lebanon, Beirut and the "
         "Bekaa Valley. Lebanon's own government banned Hezbollah's military activity.",
         quote("IDF spokesperson · statement · 2 Mar 2026", "…an official declaration of war by Hezbollah.",
               "IDF spokesperson, statement of 2 March 2026, as reported by Wikipedia"),
         vectors=[missiles("Nabatieh", "Haifa", curve=0.1)], markers=mk("Beirut"), highlight={"country": "Lebanon"},
         callouts=[co("Haifa", "Haifa"), co("Beirut", "Beirut")]),
    beat("2026-03-02", QATAR,
         "Iranian drones struck Qatar's Ras Laffan and Mesaieed industrial areas, and Qatar's gas production "
         "shut down. Qatari air defences shot down two Iranian bombers.",
         ev("Qatar's gas stops", "Ras Laffan and Mesaieed struck by drones"),
         markers=mk("Ras Laffan", "Mesaieed"),
         callouts=[co("Ras Laffan", "Ras Laffan"), co("Mesaieed", "Mesaieed")],
         vectors=[drones("Bushehr", "Ras Laffan", curve=0.1), drones("Bushehr", "Mesaieed", curve=-0.1, salvo=1)]),
    # ---- Week 1 ----
    beat("2026-03-04", NORTH_FRONT,
         "On day five, Iran struck the Al Udeid air base in Qatar and the Ras Tanura refinery in Saudi Arabia. A "
         "missile heading into Turkey was shot down by NATO air defences. Far away, off Sri Lanka, an American "
         "submarine sank the Iranian frigate Dena. One hundred and four sailors died.",
         ev("Day 5: the war widens", "Al Udeid, Ras Tanura, Turkey; the frigate Dena sunk off Sri Lanka"),
         vectors=[missiles("Bushehr", "Al Udeid Air Base", curve=0.1), missiles("Bushehr", "Ras Tanura", curve=0.1, salvo=2)],
         markers=mk("Al Udeid Air Base", "Ras Tanura"),
         callouts=[co("Missile intercepted over Turkey", "Dortyol", "lands at Dörtyol, 4 March")]),
    beat("2026-03-08", TEHRAN,
         "Strikes on fuel depots near Tehran sent what was described as a river of fire through the streets. "
         "Within days, Khamenei's son Mojtaba was named Iran's new Supreme Leader.",
         ev("A new Supreme Leader", "Mojtaba Khamenei, named 8–9 March"), markers=mk("Tehran"), mood="calm"),
    # ---- Weeks 2-3 ----
    beat("2026-03-13", KHARG,
         "On the thirteenth of March, the United States struck more than ninety military sites on Kharg Island, the terminal "
         "for about ninety percent of Iran's oil exports. For now, the oil itself was left alone.",
         ev("Kharg Island", "90 military sites struck; oil spared, for now"),
         stamp=stamp("Kharg Island", detail="about 90% of Iran's oil exports"),
         locate={"country": "Iran", "wide": GULF},
         vectors=[jets("Gulf of Oman (nominal)", "Kharg Island", curve=-0.05)]),
    beat("2026-03-16", LEBANON,
         "On the sixteenth of March, Israel announced a ground operation in southern Lebanon, and the next day sent in a "
         "second division. Over the following weeks it blew up the bridges over the Litani River, and Bint Jbeil became "
         "the main site of ground fighting.",
         ev("Israel's ground operation in Lebanon", "Announced 16 March; a second division 17 March"),
         markers=mk("Bint Jbeil"), callouts=[co("Bint Jbeil", "Bint Jbeil"), co("Litani River", "Litani River")],
         icons=ships("tank", [([35.40, 33.10], 90), ([35.47, 33.09], 90), ([35.54, 33.10], 90)], "primary", drift=30)),
    beat("2026-03-17", ISRAEL_JORDAN,
         "On the seventeenth, an Israeli strike killed Ali Larijani, secretary of Iran's Supreme National Security Council. "
         "Iran's answer was a barrage with cluster warheads; in Ramat Gan, two residents in their seventies were "
         "killed.",
         ev("Larijani killed", "Two killed in Ramat Gan the same day"),
         vectors=[missiles("Kermanshah", "Ramat Gan", curve=0.2)], markers=mk("Ramat Gan"),
         callouts=[co("Ramat Gan", "Ramat Gan")]),
    beat("2026-03-18", SOUTH_PARS,
         "Then the war turned to energy. Israel struck the South Pars gas field and its refineries. Iran hit back at the "
         "world's largest LNG plant, at Ras Laffan in Qatar, across the water.",
         ev("The energy war", "South Pars struck; Iran hits Ras Laffan"),
         vectors=[jets("Israel (nominal)", "South Pars", curve=0.05), missiles("Asaluyeh", "Ras Laffan", curve=0.15)],
         markers=mk("South Pars", "Ras Laffan"), locate={"country": ["Iran", "Qatar"], "wide": GULF},
         stamp=stamp("South Pars"), climax=True, sfx=["cannon_salvo"]),
    beat("2026-03-19", HORMUZ,
         "The United States began an air campaign against Iranian boats and drones in the Strait of Hormuz, to force "
         "it open to shipping.",
         ev("Fighting for the strait", "US air campaign begins, 19 March"), markers=mk("Strait of Hormuz"),
         vectors=[jets("Gulf of Oman (nominal)", "Strait of Hormuz", curve=0.1)]),
    beat("2026-03-21", NORTH_FRONT,
         "American bunker-busters hit Natanz again. Iran fired at Dimona, home of Israel's nuclear research centre, "
         "and at least seventy-eight people were injured.",
         ev("Natanz and Dimona", "21 March"),
         vectors=[jets("Gulf of Oman (nominal)", "Natanz", curve=0.1), missiles("Kermanshah", "Dimona", curve=0.2, salvo=2)],
         markers=mk("Natanz", "Dimona"),
         callouts=[co("Natanz", "Natanz"), co("Negev Nuclear Research Center", "Dimona", "Iran's stated target")]),
    beat("2026-03-27", SAUDI_CENTRE,
         "On the twenty-seventh, Iranian missiles and drones hit Prince Sultan Air Base in Saudi Arabia, damaging "
         "American tanker planes and an airborne radar plane, and injuring at least fifteen soldiers.",
         ev("Prince Sultan Air Base", "US tankers and an E-3 damaged; at least 15 injured"),
         vectors=[missiles("Bushehr", "Prince Sultan Air Base", curve=0.1), drones("Bushehr", "Prince Sultan Air Base", curve=-0.1)],
         markers=mk("Prince Sultan Air Base")),
    beat("2026-03-28", RED_SEA,
         "A day later, the Houthis in Yemen joined the war, firing ballistic missiles at Israel and at Eilat.",
         ev("The Houthis join", "28 March"), vectors=[missiles("Sanaa", "Eilat", curve=0.1, salvo=2)],
         highlight={"country": "Yemen"},
         callouts=[co("Eilat", "Eilat")]),
    # ---- Weeks 5-6 ----
    beat("2026-04-02", TEHRAN,
         "On the second of April, two American strikes brought down the B1 bridge between Tehran and Karaj, as families "
         "gathered in the parks beneath it for a spring holiday. Eight people were reported killed.",
         ev("The B1 bridge", "8 reported killed, 95 wounded"),
         markers=mk("B1 bridge"), callouts=[co("B1 bridge", "B1 bridge", "Tehran–Karaj")], mood="calm",
         vectors=[jets("Gulf of Oman (nominal)", "B1 bridge", curve=0.05)]),
    beat("2026-04-03", ZAGROS,
         "The next day, Iran shot down an American F-15E over the province of Kohgiluyeh and Boyer-Ahmad. "
         "The pilot was rescued that day; the second crew member, two days later.",
         ev("F-15E shot down", "Kohgiluyeh and Boyer-Ahmad province"),
         callouts=[co("Yasuj", "Yasuj", "provincial capital")],
         icons=[{"type": "jet", "coordinates": P["Yasuj"], "heading": 40, "faction": "primary", "hit": True}]),
    beat("2026-04-06", SOUTH_PARS,
         "Israel struck the petrochemical plants at Asaluyeh. Its air force said eighty-five percent of Iran's "
         "petrochemical exports were now offline.",
         ev("Asaluyeh", "Israel: 85% of petrochemical exports offline"), markers=mk("Asaluyeh"),
         vectors=[jets("Israel (nominal)", "Asaluyeh", curve=0.05)]),
    beat("2026-04-07", KHARG,
         "On the seventh of April, American strikes began on Kharg Island itself. That day, President Trump wrote "
         "that a whole civilization would die that night. Iran said its restraint toward the region's oil was over.",
         quote("Donald Trump · Truth Social post · 7 Apr 2026",
               "A whole civilization will die tonight, never to be brought back again.", "Truth Social, 7 April 2026"),
         markers=mk("Kharg Island"), climax=True, tts_pause_before=0.5,
         vectors=[jets("Gulf of Oman (nominal)", "Kharg Island", curve=-0.05, salvo=3)]),
    # ---- Ceasefire, dual blockade, memorandum ----
    beat("2026-04-08", REGION,
         "Then, a pause. With Pakistan as mediator, the United States, Israel and Iran agreed to a two-week ceasefire, "
         "and Iran was to reopen the strait. By then, the human-rights group HRANA had documented three thousand, six "
         "hundred and thirty-six deaths in Iran.",
         ev("Ceasefire, 8 April", "HRANA: 3,636 deaths in Iran documented by 7 April"), mood="calm",
         tts_pause_before=0.8),
    beat("2026-04-08", LEBANON,
         "But Israel and the United States said Lebanon was not included; Pakistan's mediators and Iran said it was. "
         "The same day, its strikes across Lebanon killed at least three "
         "hundred and fifty-seven people, ninety-two of them in Beirut. Iran stopped traffic in the strait again.",
         ev("Lebanon: at least 357 killed", "8 April; 92 in Beirut"),
         stamp=stamp("Beirut"), markers=mk("Beirut", "Tyre"), locate={"country": "Lebanon", "wide": LEVANT}),
    beat("2026-04-13", HORMUZ,
         "Talks in Islamabad, the highest-level meeting between the two countries since 1979, ran for twenty-one hours "
         "and ended without a deal. On the thirteenth of April, the US Navy began blockading ships bound to and from "
         "Iranian ports, while Iran kept the strait closed: a dual blockade.",
         ev("The dual blockade", "US blockade of Iranian ports from 13 April"),
         callouts=[co("Bandar Abbas", "Bandar Abbas"), co("Strait of Hormuz", "Strait of Hormuz")],
         icons=ships("warship", BLOCKADE_SHIPS, "primary", drift=20) + ships("tanker", STRAIT_TANKERS[:3], "neutral")),
    beat("2026-04-21", REGION,
         "Israel and Lebanon agreed to a ten-day truce, and on the twenty-first of April the United States declared the "
         "ceasefire with Iran indefinite. The blockades stayed.",
         ev("An indefinite ceasefire", "21 April; the blockades remain"), mood="calm"),
    beat("2026-06-07", LEVANT,
         "In June, after an Israeli strike near Beirut, Iran fired missiles at northern Israel. Israel struck back, "
         "then stopped at President Trump's request.",
         ev("A flare-up", "7-8 June"), vectors=[missiles("Kermanshah", "Haifa", curve=0.2, salvo=2)], markers=mk("Haifa")),
    beat("2026-06-17", REGION,
         "After a deal agreed in mid-June, Trump and Iran's president, Masoud Pezeshkian, signed the Islamabad "
         "Memorandum on the seventeenth of June to end the war. The American blockade was lifted the next day, and a truce between Israel and Hezbollah "
         "began on the nineteenth.",
         ev("The Islamabad Memorandum", "Signed 17 June; blockade lifted 18 June"), mood="calm",
         tts_pause_before=0.5),
    # ---- Collapse ----
    beat("2026-07-08", HORMUZ,
         "It did not last. On the eighth of July, Iran attacked three commercial ships in the Strait of "
         "Hormuz, and President Trump declared the agreement over.",
         ev("The ceasefire collapses", "8 July: three ships attacked"), markers=mk("Strait of Hormuz"),
         icons=ships("tanker", STRAIT_TANKERS[1:4], "neutral", hit=True),
         climax=True, sfx=["cannon_salvo"]),
    beat("2026-07-08", NORTH_FRONT,
         "US Central Command struck eighty targets across Iran, including the Darkhovin nuclear power plant. The "
         "Revolutionary Guards answered with eighty-five attacks; in Jordan, three American soldiers were killed at "
         "Muwaffaq Salti Air Base. The blockade of Iran's ports was reimposed.",
         ev("War again", "80 US strikes; 3 US soldiers killed in Jordan"),
         vectors=[jets("Gulf of Oman (nominal)", "Darkhovin NPP", curve=0.1, salvo=3),
                  missiles("Kermanshah", "Muwaffaq Salti Air Base", curve=0.15)],
         markers=mk("Darkhovin NPP", "Muwaffaq Salti Air Base"),
         callouts=[co("Darkhovin", "Darkhovin NPP"), co("Muwaffaq Salti", "Muwaffaq Salti Air Base")]),
    # ---- The war at sea, Sep-Nov ----
    beat("2026-10-09", UAE_EAST,
         "After a quieter August, the United States and Iran resumed trading attacks in September. In one "
         "week alone, the Revolutionary Guards made at least twelve attacks on tankers. On the ninth of October, a projectile hit the tanker Gem Number Two "
         "off the Emirates; its oil spread over more than seven hundred and fifty square kilometres.",
         ev("The war at sea", "Gem No. 2: a slick of over 750 km²"),
         callouts=[co("Umm Al Quwain", "Umm Al Quwain", "beaches closed")],
         icons=[{"type": "tanker", "coordinates": [55.40, 25.72], "heading": 300, "faction": "neutral", "hit": True}]),
    beat("2026-11-26", GULF,
         "In November, small American strikes hit Qeshm Island, and Iranian drones went for an American radar in "
         "Bahrain, again and again. On the twenty-sixth, debris from intercepted drones killed two Italian technicians "
         "in Kuwait. Kuwait and Italy blamed Iran, which denied it.",
         ev("November", "Strikes on Qeshm; drones on Riffa and Kuwait"),
         vectors=[drones("Bushehr", "Riffa", curve=0.15), jets("Gulf of Oman (nominal)", "Qeshm Island", curve=0.1, salvo=1)],
         markers=mk("Qeshm Island", "Riffa"),
         callouts=[co("Qeshm Island", "Qeshm Island"), co("Riffa", "Riffa", "US radar")]),
    beat("2026-11-26", HORMUZ,
         "By mid-November, shipping through the Strait of Hormuz was still about sixty-five percent below its pre-war "
         "level. Nine months after the first strike, the war is not over.",
         ev("Where it stands", "Hormuz shipping about 65% below pre-war"),
         stamp=stamp("Strait of Hormuz"), mood="calm", tts_pause_before=0.6,
         locate={"country": ["Iran", "Oman"], "wide": GULF},
         icons=ships("tanker", STRAIT_TANKERS[:2], "neutral", drift=12) + ships("warship", BLOCKADE_SHIPS[:1], "primary", drift=12)),
]


def day_number(iso, one="2026-02-28"):
    return (date.fromisoformat(iso[:10]) - date.fromisoformat(one)).days + 1


def main():
    for i, b in enumerate(BEATS, 1):
        b["beat_id"] = i
    last_day = day_number(BEATS[-1]["datetime"])
    with open(os.path.join(HERE, "youtube.json"), encoding="utf-8") as f:
        youtube = json.load(f)
    story = {
        "meta": {
            "title": "The 2026 Iran War, Day by Day (28 February - 26 November 2026)",
            "unit_scale": 1,
            "unit_label": "Red crosses: reported strikes",
            "fps": 60,
            "master_bbox": REGION,
            "map_style": "satellite",
            "satellite_source": "nasa",
            "satellite_grade": "natural",
            "base_mosaic": False,
            "satellite_tiles": [
                {"bbox": [49.0, 32.0, 53.6, 36.4], "px": 5000},     # central Iran, Tehran
                {"bbox": [47.0, 23.2, 57.8, 30.6], "px": 6500},     # the Gulf
                {"bbox": [54.2, 25.0, 58.0, 27.7], "px": 5000},     # Strait of Hormuz
                {"bbox": [33.6, 29.2, 37.6, 34.9], "px": 5000},     # Israel, Lebanon, Jordan
            ],
            "region_label": "MIDDLE EAST · MODERN BORDERS",
            "minimap_bbox": [26.0, 10.0, 68.0, 42.0],
            "clock": "days",
            "day_label": "Day {n} of the war",
            "day_one": "2026-02-28",
            "day_zero_label": "Before the war",
            "palette": {"faction_primary_navy": "#4D8DFF", "faction_tertiary_slate": "#F0473E"},
            "intro_zoom": 1.15,
            "sound_style": "punchy",
            "voice": "import",          # the owner's own AI Studio recording, cut into audio/import/ (split_voice.py)
            "hook": {
                "kicker": "28 February 2026 · Iran",
                "count_to": 3636,
                "count_label": "deaths in Iran documented by HRANA, to 7 April 2026",
                "line": "Then the ceasefire broke.",
                "narration": "Three thousand, six hundred and thirty-six. That is how many deaths in Iran one "
                             "human-rights group had documented by the seventh of April, 2026, five weeks into a war "
                             "that is still not over. This is how it unfolded, day by day.",
            },
            "opening": {"kicker": "28 February – 26 November 2026", "title": "IRAN",
                        "subtitle": "The war, day by day"},
            "closing": {
                "stat": "About 65%",
                "stat_detail": "less shipping through the Strait of Hormuz than before the war (mid-November 2026)",
                "question": "Which front of this war should we map next?",
                "prompt": "Tell us in the comments.",
                "cta": "History mapped on its real clock, on the real ground.",
                "tagline": "History mapped on its real clock, layer by layer.",
            },
            "pronunciations": {"Khamenei": "Hah-meh-nay", "Mojtaba": "Moj-tah-bah", "Larijani": "Lah-ree-jah-nee",
                               "Pezeshkian": "Peh-zesh-kee-ahn", "Asaluyeh": "Ah-sah-loo-yeh",
                               "Natanz": "Nah-tahnz", "Fordow": "For-doh", "Minab": "Mee-nahb",
                               "Lamerd": "Lah-merd", "Muwaffaq Salti": "Moo-waf-fak Sal-tee"},
            "loss_note": (
                "Casualty figures are as reported by the sources named in the narration. Iranian deaths: HRANA (a "
                "US-based human-rights NGO) documented 3,636 deaths in Iran by 7 April 2026; counts of Iranian military "
                "dead differ widely between sources (from about 1,200 to over 6,600), so the film shows no running "
                "counter. Strike arrows show reported targets and the direction of fire from nominal points in Iran, "
                "Lebanon or Yemen, and US and Israeli strike arrows from nominal points in Israel or the Gulf of Oman, not launch "
                "sites or flight paths. Missile, drone, jet, ship and tank symbols show the kind of weapon reported, not "
                "numbers or real size; the tankers and warships in the strait and the tank column in Lebanon are placed "
                "illustratively. Place coordinates come from Wikipedia; the F-15E "
                "caption sits on Yasuj, the provincial capital, because the crash site was not published. The "
                "satellite imagery (NASA GIBS, public domain) shows the modern landscape. The war is ongoing: the film "
                "covers events up to 26 November 2026, and figures will change."),
            "youtube": youtube,
        },
        "settlements": [
            {"name": n, "coordinates": P[n], "major": True}
            for n in ("Tehran", "Baghdad", "Riyadh", "Kuwait City", "Doha", "Manama", "Abu Dhabi", "Muscat",
                      "Beirut", "Damascus", "Amman", "Jerusalem", "Sanaa", "Nicosia", "Ankara")
        ] + [
            {"name": n, "coordinates": P[n], "major": False}
            for n in ("Isfahan", "Shiraz", "Bushehr", "Bandar Abbas", "Karaj", "Qom", "Kermanshah", "Dubai",
                      "Haifa", "Tel Aviv", "Erbil", "Eilat")
        ],
        "roads": [],
        "thumbnails": {"frame_sec": 140, "focus": [900, 560], "zoom": 1.2, "a_big": "DAY 1",
                       "a_banner": "IRAN WAR MAP", "a_small": "The war, day by day",
                       "b_date": "26 Nov 2026", "b_time": f"DAY {last_day}", "b_banner": "STILL NOT OVER"},
        "beats": BEATS,
    }
    out = os.path.join(PROJ, "story.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(story, f, indent=2, ensure_ascii=False)
    print(f"[Story] {len(BEATS)} beats, last day {last_day} -> {out}")


if __name__ == "__main__":
    main()
