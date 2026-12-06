#!/usr/bin/env python3
"""Writes projects/six_day_war_1967/story.json from research/FACTS.md: "The Six-Day War, Day by Day" (5-10 June 1967).

Times are Israel time (UTC+2), as most sources give them (FACTS "Clock"); Egypt and Syria were an hour ahead. Events the
sources date but do not time use the beat key "hide_time" (the clock shows the date only). Soldier figures at 1 figure =
about 5,000 men (FACTS §3 "Suggested figure counts"), on the Golan 1 figure = 1 brigade (strengths in men not sourced).
Casualties are given as ranges in cards and narration, with no running counter (sources disagree widely).
Wording follows FACTS' neutrality note: the pre-emption question given both ways, attributed; "took control of" for
the military events, "occupied" only for the status the UN named.

Owner rules applied: locate sequence on stamped places, highlights (Gaza, East Jerusalem lifted, West Bank, Sinai,
Golan; border and tint only, no flags), traces as the narrator names lines, war symbols in real seconds (jets only to
sourced targets), phone-first scenes.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/six_day_war_1967/research/build_story.py
Rerunning drops the narration timings the build writes into story.json; the next full build restores them.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

# Places [lon, lat] from FACTS §6 (Wikipedia coordinates; OSM snapping pending, Overpass unreachable 6 Dec 2026)
P = {
    "Tel Aviv": [34.7800, 32.0800], "Jerusalem": [35.2256, 31.7789], "Cairo": [31.2358, 30.0444],
    "Amman": [35.9328, 31.9497], "Damascus": [36.3094, 33.5131], "Netanya": [34.8567, 32.3286],
    "Eilat": [34.9517, 29.5569], "Aqaba": [35.0056, 29.5319],
    "Rafah": [34.2586, 31.2725], "Khan Yunis": [34.3031, 31.3444], "Gaza City": [34.4597, 31.5075],
    "Sheikh Zuweid": [34.1106, 31.2119], "El Arish": [33.8034, 31.1321], "El Arish airfield": [33.8191, 31.0379],
    "Abu Ageila": [34.1177, 30.8431], "Um Katef": [34.2558, 30.8389], "Bir Gifgafa": [33.1542, 30.4072],
    "Kuntilla": [34.4281, 30.1861], "Nakhl": [33.7500, 29.9000], "Mitla Pass": [32.8834, 30.0146],
    "Gidi Pass": [33.1667, 30.2167], "Qantara": [32.3125, 30.8556], "Ismailia": [32.2667, 30.5833],
    "Suez": [32.5500, 29.9667], "Port Said": [32.3061, 31.2625], "Ras Sudar": [32.7056, 29.5917],
    "Sharm el-Sheikh": [34.3275, 27.9150], "Straits of Tiran": [34.4653, 28.0039], "Tiran Island": [34.5619, 27.9567],
    "USS Liberty": [33.3800, 31.3900], "Kibrit": [32.4900, 30.2458], "Hatzor": [34.7272, 31.7625],
    "Ramat David": [35.1833, 32.6667], "Mafraq": [36.2592, 32.3564],
    "Old City": [35.2342, 31.7767], "Ammunition Hill": [35.2281, 31.7994], "Mandelbaum Gate": [35.2268, 31.7875],
    "Augusta Victoria": [35.2492, 31.7867], "Mount Scopus": [35.2442, 31.7925], "Latrun": [34.9814, 31.8319],
    "Ramallah": [35.2044, 31.9050], "Jenin": [35.3000, 32.4611], "Nablus": [35.2608, 32.2211],
    "Hebron": [35.0969, 31.5286], "Bethlehem": [35.2064, 31.7044], "Jericho": [35.4600, 31.8561],
    "Allenby Bridge": [35.5408, 31.8742], "Damia Bridge": [35.5353, 32.1028], "Qalqilya": [34.9686, 32.1903],
    "Givat HaEm": [35.6586, 33.2117], "Kfar Szold": [35.6575, 33.1953], "Tel Faher": [35.6922, 33.2244],
    "Za'ura": [35.7099, 33.2188], "Banias": [35.6944, 33.2486], "Quneitra": [35.8239, 33.1256],
    "Mount Hermon": [35.8575, 33.4161], "Dan": [35.6531, 33.2403], "She'ar Yashuv": [35.6467, 33.2264],
    "Sea of Galilee": [35.5833, 32.8333],
}
# Illustrative points (sourced events, positions not published; disclosed in meta.loss_note)
X = {
    "Med near": [34.15, 32.00], "Med far": [33.20, 31.62], "Med west": [32.85, 31.70],   # low over the sea [W1]
    "Kissufim area": [34.40, 31.36],      # Tal's start, opposite Nahal Oz and south of Khan Yunis [W1]: approx.
    "Yoffe start": [34.47, 31.05], "Sharon start": [34.50, 30.88], "Mandler start": [34.56, 30.24],
    "Tal El Arish": [33.88, 31.12], "Yoffe Lahfan": [33.95, 30.98],
    "Jenin guns": [35.29, 32.42], "Qalqilya guns": [35.00, 32.16], "Tel Aviv suburbs": [34.88, 32.09],
    "East Jerusalem guns": [35.26, 31.79], "West Jerusalem": [35.205, 31.782],
    "Para start": [35.214, 31.792],       # paratroopers crossed near the Mandelbaum Gate [W1]: approx.
    "Golan guns N": [35.71, 33.20], "Golan guns S": [35.69, 33.05],
    "Hula west": [35.61, 33.12], "Golani start": [35.640, 33.205],
    "IAF Sinai": [34.10, 30.55],          # nominal start of strikes on the columns
}
P.update(X)

# Camera views [lon0, lat0, lon1, lat1]
THEATRE = [27.6, 27.4, 39.6, 34.0]
SINAI = [29.6, 27.5, 37.4, 31.75]
AIR = [30.4, 29.3, 35.8, 32.4]
NORTH_SINAI = [33.1, 30.55, 35.1, 31.65]
LEVANT = [33.0, 30.9, 38.0, 33.7]
WEST_BANK = [34.15, 31.2, 36.75, 32.75]
JER = [35.14, 31.735, 35.33, 31.83]
SHARM = [33.6, 27.45, 35.2, 28.45]
LIB = [32.7, 30.85, 34.3, 31.75]
GOLAN = [34.9, 32.6, 36.65, 33.58]
GOLAN_N = [35.53, 33.08, 35.95, 33.29]
CAIRO = [30.3, 29.45, 32.9, 30.95]
FRONTS = [32.0, 29.8, 37.6, 33.6]       # the three fronts on 4 June, one block each
RETREAT = [32.2, 29.5, 35.2, 31.2]      # central Sinai, the retreat order
PASSES = [32.4, 29.4, 34.6, 30.95]      # the Mitla and Gidi passes

BLUE, RED, NEUTRAL = "primary", "tertiary", "neutral"   # Israel / Egypt, Jordan, Syria (colours in meta.palette)
BRIGADE = "1 figure = 1 brigade"


def beat(dt, camera, narration, card, **kw):
    b = {"datetime": dt, "camera_bbox": camera, "narration_text": narration, "bottom_card": card,
         "sfx_cues": kw.pop("sfx", []), "mood": kw.pop("mood", "battle"), "hide_losses": True,
         "factions": [], "corps": kw.pop("corps", []), "vectors": kw.pop("vectors", []),
         "markers": kw.pop("markers", []), "callouts": kw.pop("callouts", [])}
    b.update(kw)
    return b


def ev(header, body):
    return {"type": "event", "header": header, "body": body}


def quote(header, body, citation):
    return {"type": "quote", "header": header, "body": body, "citation": citation}


def pt(p):
    return P[p] if isinstance(p, str) else p


def vec(*pts_, faction=BLUE, curve=0.12, icon=None, salvo=1, **kw):
    v = {"faction": faction, "coordinates": [pt(p) for p in pts_], "curve": curve}
    if icon:
        v["icon"] = icon
        if salvo > 1:
            v["salvo"] = salvo
    v.update(kw)
    return v


def mk(*names):
    return [{"coordinates": P[n]} for n in names]


def co(text, place, detail=None):
    c = {"text": text, "coordinates": pt(place)}
    if detail:
        c["detail"] = detail
    return c


def stamp(name, place=None, detail=None, approx=False):
    s = {"name": name, "coordinates": P[place or name]}
    if detail:
        s["detail"] = detail
    if approx:
        s["approx"] = True
    return s


def corps(cid, label, place, figures, faction=BLUE, **kw):
    c = {"id": cid, "label": label, "faction": faction, "coordinates": pt(place), "active_squares": figures,
         "garrison_squares": 0, "lost_battle_squares": 0, "lost_sickness_squares": 0}
    c.update(kw)
    return c


def icons(kind, spots, faction=BLUE, drift=0.0, **kw):
    return [dict({"type": kind, "coordinates": pt(s), "heading": h, "faction": faction, "drift": drift}, **kw)
            for s, h in spots]


# Areas and lines (research/build_areas.py from Natural Earth 10m, public domain; modern definitions, disclosed)
with open(os.path.join(HERE, "osm", "areas.json"), encoding="utf-8") as _f:
    AREAS = json.load(_f)


def area(key, name, **kw):
    return dict({"area": AREAS[key], "name": name, "draw_sec": 2.4}, **kw)


ARMISTICE_WB = max(AREAS["armistice_wb"], key=len)   # the long 1949 line; the short piece is the Mount Scopus edge


# Portrait cards: public-domain or CC BY photographs from Wikimedia Commons (FACTS §8), cropped
def portrait(img, name, role, anchor=None):
    pc = {"img": f"projects/six_day_war_1967/portraits/{img}", "name": name, "role": role}
    if anchor:
        pc["anchor"] = pt(anchor)
    return pc


NASSER = portrait("nasser.jpg", "Gamal Abdel Nasser", "President of Egypt (1968 photo)")
HUSSEIN = portrait("hussein.jpg", "King Hussein", "King of Jordan")
DAYAN = portrait("dayan.jpg", "Moshe Dayan", "Israeli Defence Minister from 1 June 1967")
AMER = portrait("amer.jpg", "Abdel Hakim Amer", "Field Marshal, Egypt's commander-in-chief (1955 photo)")
GUR = portrait("gur.jpg", "Mordechai Gur", "Colonel, 55th Paratroopers Brigade (1970 photo)")

# ---- Formations (FACTS §3; 1 figure = about 5,000 men, rounded down; splits within a front are illustrative) ----
# Egypt in Sinai: about 100,000 = 20 figures, placed by division where the sources name the sector
E7 = lambda p=[34.21, 31.24], n=4: corps("e7", "7th Infantry Div", p, n, RED)
E20 = lambda p=[34.43, 31.47], n=2: corps("e20", "20th PLA Div", p, n, RED)
E2 = lambda p=[34.19, 30.86], n=1: corps("e2", "2nd Infantry Div", p, n, RED)
E3 = lambda p=[33.80, 30.68], n=3: corps("e3", "3rd Infantry Div", p, n, RED)
E4 = lambda p=[33.25, 30.48], n=5: corps("e4", "4th Armored Div", p, n, RED)
E6 = lambda p=[34.05, 30.18], n=5: corps("e6", "6th Mech Div & Shazli Force", p, n, RED)
EGYPT = lambda: [E7(), E20(), E2(), E3(), E4(), E6()]
# Israel in Sinai: about 70,000 = 14 figures (Sharon's ~14,000 = 2; Tal/Yoffe split illustrative)
TAL = lambda p="Kissufim area": corps("tal", "Tal: 84th Armored Div", p, 6)
YOFFE = lambda p="Yoffe start": corps("yoffe", "Yoffe: 31st Div", p, 5)
SHARON = lambda p="Sharon start": corps("sharon", "Sharon: 38th Div", p, 2)
M8 = lambda p="Mandler start": corps("m8", "8th Armored Bde", p, 1)
ISRAEL_S = lambda: [TAL(), YOFFE(), SHARON(), M8()]
# Jordan in the West Bank: 45,000 = 9 figures; Israel against Jordan: about 40,000 = 8 figures
JO_JER = lambda p=[35.32, 31.74], n=4: corps("jo_jer", "Jordanian Army, Jerusalem–Hebron", p, n, RED)
JO_N = lambda p=[35.27, 32.32], n=3: corps("jo_n", "Jordanian Army, north", p, n, RED)
JO_ARM = lambda p=[35.50, 32.05], n=2: corps("jo_arm", "Armored brigades", p, n, RED)
JORDAN = lambda: [JO_JER(), JO_N(), JO_ARM()]
IS_JER = lambda p=[35.12, 31.79], n=2: corps("is_jer", "Jerusalem Bde & paratroopers", p, n)
IS_PELED = lambda p=[35.22, 32.56], n=3: corps("is_peled", "Peled's division", p, n)
IS_C = lambda p=[34.93, 32.03], n=3: corps("is_c", "Central Command", p, n)
ISRAEL_E = lambda: [IS_JER(), IS_PELED(), IS_C()]
# Golan (1 figure = 1 brigade): Syria nine brigades [W1 §Golan]; Israel 4 on 9 June, 8 by dawn 10 June [W1]
SY_N = lambda p=[35.75, 33.19], n=3: corps("sy_n", "Syrian brigades, north", p, n, RED)
SY_C = lambda p=[35.78, 33.03], n=3: corps("sy_c", "Syrian brigades, centre", p, n, RED)
SY_S = lambda p=[35.74, 32.86], n=3: corps("sy_s", "Syrian brigades, south", p, n, RED)
SYRIA = lambda: [SY_N(), SY_C(), SY_S()]
IS_8 = lambda p="Kfar Szold": corps("is_8", "8th Armored Bde", p, 1)
IS_GOL = lambda p="Golani start": corps("is_gol", "Golani Bde", p, 1)
IS_NO = lambda p="Hula west", n=2: corps("is_no", "Other Israeli brigades", p, n)

LOC = lambda wide, country=None: ({"country": country, "wide": wide} if country else {"wide": wide})

BEATS = [
    # ---- The crisis: May 1967 ----
    beat("1967-05-22", SINAI,
         "In mid-May 1967, after Soviet reports, later shown to be false, that Israel was massing troops on the Syrian border, Egypt moved its army into Sinai and asked "
         "the UN peacekeepers there to leave. On the twenty-second, President Nasser announced that the Straits of "
         "Tiran would be closed to Israeli shipping.",
         ev("22 May: the Straits of Tiran", "Closure announced 22 May, in force 23 May"),
         corps=[corps("eg_all", "Egyptian Army, Sinai", [33.75, 30.55], 20, RED)], mood="calm", sfx=["marching_drums"],
         vectors=[vec([32.45, 30.55], [33.55, 30.55], faction=RED, curve=0.05),
                  vec([32.40, 30.92], [33.90, 31.00], faction=RED, curve=-0.05)],
         callouts=[co("Straits of Tiran", "Straits of Tiran", "closed 22–23 May")],
         locate=LOC(THEATRE, "Egypt")),
    beat("1967-05-30", LEVANT,
         "On the twenty-sixth, Nasser said in a speech that if Israel attacked Syria or Egypt, the battle would be a "
         "general one, and its basic objective would be to destroy Israel. On the thirtieth, King Hussein of Jordan flew to Cairo and signed a "
         "defence pact with Egypt. The next day, Iraqi troops began moving into Jordan.",
         quote("Nasser · public speech · 26 May 1967",
               "The battle will be a general one and our basic objective will be to destroy Israel.",
               "As quoted in Wikipedia, \"Waiting period (Six-Day War)\""),
         corps=JORDAN(), mood="calm", portrait=NASSER, tts_pause_before=0.4),
    beat("1967-06-04", FRONTS,
         "In Israel, on the first of June, a national unity government was formed, with Moshe Dayan as Defence "
         "Minister. On Sunday, the fourth of June, the cabinet decided to go to war. Its forces faced Egypt in the "
         "south, Jordan in the east and Syria in the north.",
         ev("4 June: the decision", "Israel's cabinet decides to go to war"),
         # one block per front (1 figure = about 10,000 men, rounded down; FACTS §3): Egypt ~100,000 in Sinai, Israel
         # ~70,000 v Egypt and ~40,000 v Jordan, Jordan 45,000 in the West Bank, Syria 75,000
         corps=[corps("f_eg", "Egypt, Sinai", [33.55, 30.65], 10, RED), corps("f_is_s", "Israel v Egypt", [34.75, 31.05], 7),
                corps("f_is_e", "Israel v Jordan", [34.97, 31.86], 4), corps("f_jo", "Jordan", [35.42, 32.18], 4, RED),
                corps("f_sy", "Syria", [36.05, 33.05], 7, RED)],
         unit_label="1 figure = about 10,000 men", mood="calm", portrait=DAYAN),
    # ---- Day 1: Monday 5 June ----
    beat("1967-06-05T07:45", AIR,
         "At a quarter to eight on Monday, the fifth of June, Israel's air force struck. All but twelve of its nearly "
         "two hundred operational jets flew out low, most of them over the Mediterranean, under Egyptian radar, and hit "
         "Egypt's airfields at the same moment, among them Bir Gifgafa in Sinai.",
         ev("07:45: Operation Focus", "Israeli jets strike Egypt's airfields"),
         vectors=[vec("Hatzor", "Med near", "Med far", "Bir Gifgafa", curve=0.0, icon="jet", salvo=3)],
         stamp=stamp("Bir Gifgafa", detail="air base, Sinai"), locate=LOC(THEATRE, "Egypt"),
         markers=mk("Bir Gifgafa"), climax=True, sfx=["cannon_salvo"]),
    beat("1967-06-05T07:50", NORTH_SINAI,
         "Five minutes later, Israel's tanks crossed into Gaza and Sinai. In the north, Israel Tal's division, led by "
         "the 7th Armored Brigade, attacked Rafah and Khan Yunis. Avraham Yoffe's two reserve brigades advanced in the "
         "centre, and to the south, Ariel Sharon's division moved on the fortified position at Um Katef.",
         ev("07:50: into Sinai", "Egypt: about 100,000 men in Sinai"),
         vectors=[vec("Kissufim area", "Rafah", curve=0.1, route=True, icon="tank"),
                  vec("Yoffe start", [34.20, 31.02], curve=-0.08),
                  vec("Sharon start", [34.30, 30.85], curve=0.06)],
         corps=EGYPT() + ISRAEL_S(), callouts=[co("Khan Yunis", "Khan Yunis")]),
    beat("1967-06-05T09:30", AIR,
         "At half past nine a second wave went in. Most of Egypt's air force was destroyed on the ground, its runways "
         "cratered. Israel later acknowledged it had struck first and called it a pre-emptive move; the Arab view was "
         "that it was unjustified. Historians still disagree: some call it a preventive war, others a war of "
         "aggression.",
         ev("09:30: the second wave", "Egypt's air force destroyed, most of it on the ground"),
         markers=mk("Bir Gifgafa", "Kibrit"), callouts=[co("Kibrit", "Kibrit", "air base, struck in 1967")]),
    beat("1967-06-05T11:15", WEST_BANK,
         "On the Jordanian front, shortly before nine, Field Marshal Amer cabled Jordan's Egyptian commander, General "
         "Abdul Munim Riad, claiming success and ordering him to attack. At ten, Jordanian guns opened fire on the "
         "suburbs of Tel Aviv and an Israeli air base. Israel's prime minister sent King Hussein a message through the "
         "UN. His reply: the die was cast. At a quarter past eleven, about six thousand shells fell on West Jerusalem, across the armistice line of 1949.",
         ev("11:15: Jerusalem shelled", "About 6,000 shells on West Jerusalem"),
         vectors=[vec("Jenin guns", "Ramat David", faction=RED, curve=0.2, icon="shell", salvo=3),
                  vec("Qalqilya guns", "Tel Aviv suburbs", faction=RED, curve=-0.2, icon="shell", salvo=3),
                  vec("East Jerusalem guns", "West Jerusalem", faction=RED, curve=0.25, icon="shell", salvo=3)],
         trace={"line": ARMISTICE_WB, "label": "1949 armistice line", "kind": "border", "start": 2.0,
                "label_at": [34.95, 32.35], "label_side": "left"},
         callouts=[co("Jerusalem", "Jerusalem", "about 6,000 shells")],
         corps=JORDAN() + ISRAEL_E(), portrait=HUSSEIN, sfx=["cannon_salvo"]),
    beat("1967-06-05T12:30", LEVANT,
         "Shortly before half past twelve, Israeli jets struck Jordan's air bases and destroyed its Hunter fighters, "
         "most of them on the ground. That evening they struck Syria's airfields. By the end of the first day, the air forces of "
         "Egypt and Jordan, and much of Syria's, had been destroyed, most of their planes on the ground.",
         ev("Day 1: the air war", "Jordan's Hunters destroyed; Syria loses about two-thirds of its air force"),
         vectors=[vec("Ramat David", "Mafraq", curve=0.1, icon="jet", salvo=2)],
         markers=mk("Mafraq"), callouts=[co("Mafraq", "Mafraq", "air base")],
         sfx=["cannon_salvo"]),
    beat("1967-06-05T23:00", NORTH_SINAI,
         "In northern Sinai, Tal's tanks broke through at Rafah after heavy fighting, and pushed on through the Jiradi "
         "pass toward El Arish. That night Sharon attacked Um Katef: some six thousand shells in under twenty minutes, "
         "infantry into the trenches, and paratroopers flown in by helicopter.",
         ev("Night of 5–6 June: Um Katef", "Sharon's night assault"),
         vectors=[vec("Rafah", "Sheikh Zuweid", "Tal El Arish", curve=0.05, route=True, icon="tank"),
                  vec([34.36, 30.80], "Um Katef", curve=0.1),
                  vec([34.30, 30.96], [34.24, 30.87], curve=0.0, label="Paratroopers (helicopters)")],
         stamp=stamp("Um Katef", detail="Egyptian fortified position", approx=True), locate=LOC(SINAI),
         markers=mk("Um Katef"), hide_time=True, climax=True,
         corps=[E7([34.15, 31.22], 3), E20(), E2(), TAL("Tal El Arish"), YOFFE([34.25, 31.02]), SHARON([34.33, 30.83])],
         sfx=["cannon_salvo"]),
    # ---- Day 2: Tuesday 6 June ----
    beat("1967-06-06T06:30", JER,
         "In Jerusalem, at half past two in the morning, Israeli paratroopers attacked the Police Academy and Ammunition Hill, a fortified Jordanian position north of the Old City. The fighting in the "
         "trenches was hand to hand. By half past six the hill had fallen: thirty-six Israeli and seventy-one "
         "Jordanian soldiers were killed there.",
         ev("06:30: Ammunition Hill", "36 Israeli and 71 Jordanian soldiers killed"),
         vectors=[vec("Para start", "Ammunition Hill", curve=0.15, label="55th Paratroopers")],
         stamp=stamp("Ammunition Hill", approx=True), locate=LOC(WEST_BANK), markers=mk("Ammunition Hill"),
         corps=[IS_JER([35.200, 31.788]), JO_JER([35.255, 31.80], 2)], callouts=[co("Old City", "Old City")], climax=True),
    beat("1967-06-06T12:00", NORTH_SINAI,
         "In Sinai, Tal's tanks took El Arish airfield at ten to eight and entered the town at eight. Around noon, "
         "Sharon's division held the road junction at Abu Ageila, on the central road across Sinai. The Gaza Strip fell "
         "in the course of the day.",
         ev("6 June: El Arish and Abu Ageila", "The Gaza Strip taken during the day"),
         markers=mk("El Arish", "Abu Ageila"), highlight=area("gaza", "Gaza Strip", persist=True),
         vectors=[vec("Um Katef", "Abu Ageila", curve=0.0)],
         corps=[E7([33.70, 31.05], 2), E20([34.40, 31.44], 1), E2([34.02, 30.80], 1), TAL("El Arish"),
                YOFFE([34.08, 30.99]), SHARON("Abu Ageila"), M8("Kuntilla")]),
    beat("1967-06-06T12:30", WEST_BANK,
         "At midday, General Riad reported to Nasser that the situation on the West Bank was rapidly deteriorating. "
         "After consulting King Hussein, he set out the choices: a ceasefire imposed from outside, leaving the West Bank that night, or one more day of fighting "
         "and the loss of the whole Jordanian army.",
         quote("Gen. Abdul Munim Riad · report to Nasser · 6 June 1967",
               "The situation on the West Bank is rapidly deteriorating. A concentrated attack has been launched on all axes, together with heavy fire, day and night.",
               "Mutawi 2002 p. 138, as cited by Wikipedia"),
         corps=[IS_JER([35.17, 31.84]), IS_PELED("Jenin"), IS_C("Latrun"),
                JO_JER([35.33, 31.72]), JO_N([35.30, 32.25], 3), JO_ARM()],
         hide_time=True, tts_pause_before=0.4, mood="calm"),
    beat("1967-06-06T20:00", RETREAT,
         "That day, hearing that Abu Ageila had fallen, Field Marshal Abdel Hakim Amer, Egypt's commander-in-chief, "
         "ordered every unit in Sinai to retreat. The withdrawal became a rout. The UN Security Council called for a "
         "ceasefire, and Egypt closed the Suez Canal.",
         ev("6 June: the retreat order", "Amer orders all Sinai units back"),
         vectors=[vec([33.80, 30.62], "Gidi Pass", faction=RED, curve=0.1),
                  vec([34.00, 30.15], "Mitla Pass", faction=RED, curve=-0.1),
                  vec([33.25, 30.48], [32.55, 30.55], faction=RED, curve=0.05)],
         corps=[E3(), E4(), E6(), E2([34.00, 30.80], 1)], portrait=AMER, hide_time=True),
    # ---- Day 3: Wednesday 7 June ----
    beat("1967-06-07T10:00", JER,
         "On the seventh, told that a UN ceasefire was near, Moshe Dayan decided, without the cabinet's approval, to "
         "take the Old City. Paratroopers took the Augusta Victoria ridge and broke into the walled city, meeting "
         "little resistance. Over the army radio network, their commander, Colonel Motta Gur, reported: The Temple Mount is in "
         "our hands.",
         quote("Col. Mordechai Gur · over the army radio network · 7 June 1967",
               "The Temple Mount is in our hands!", "Recorded on the army radio network; Wikipedia, \"Mordechai Gur\""),
         vectors=[vec("Mount Scopus", "Augusta Victoria", "Old City", curve=0.1, label="55th Paratroopers")],
         stamp=stamp("Old City", detail="Jerusalem"), locate=LOC(WEST_BANK),
         highlight=area("east_jerusalem", "East Jerusalem", lift=True),
         corps=[IS_JER([35.228, 31.795]), JO_JER([35.29, 31.80], 1)], portrait=GUR, hide_time=True, climax=True),
    beat("1967-06-07T12:15", SHARM,
         "Far to the south, Israeli missile boats fired on Sharm el-Sheikh at dawn; the town, largely abandoned the "
         "day before, was taken that morning. At a quarter past twelve, Dayan declared the Straits of Tiran open to all "
         "ships.",
         ev("12:15: the Straits of Tiran", "Declared open to all ships"),
         icons=icons("warship", [([34.42, 27.83], 135), ([34.47, 27.88], 150), ([34.40, 27.78], 120)], drift=10),
         stamp=stamp("Sharm el-Sheikh"), locate=LOC(SINAI, "Egypt"),
         callouts=[co("Straits of Tiran", "Straits of Tiran")], mood="calm"),
    beat("1967-06-07T15:00", WEST_BANK,
         "On the West Bank, Israeli forces took Bethlehem, Nablus by three in the afternoon, and Hebron. Israeli "
         "sappers blew up the Abdullah and Allenby bridges over the Jordan River. By evening Israel held almost all of the West Bank, and "
         "Jordan's army had withdrawn across the river.",
         ev("7 June: the West Bank", "Jordan's army withdraws across the river"),
         vectors=[vec("Jenin", "Nablus", curve=0.05),
                  vec("Bethlehem", "Hebron", curve=-0.05),
                  vec([35.36, 32.10], "Damia Bridge", [35.72, 32.08], faction=RED, curve=0.0),
                  vec([35.36, 31.84], "Allenby Bridge", [35.72, 31.89], faction=RED, curve=0.0)],
         highlight=area("west_bank", "West Bank", persist=True),
         trace={"river": "Jordan", "label": "Jordan River", "kind": "river", "start": 1.5},
         markers=mk("Nablus", "Allenby Bridge"),
         corps=[IS_JER("Bethlehem"), IS_PELED("Nablus"), IS_C([35.10, 31.56]),
                JO_N([35.78, 32.10], 4), JO_ARM([35.80, 31.90], 4)]),
    # ---- Day 4: Thursday 8 June ----
    beat("1967-06-08T09:00", PASSES,
         "In Sinai, Egypt's army streamed west toward the Mitla and Gidi passes, the roads back to the canal, under "
         "Israeli air attack. Israeli divisions raced to block the passes; at Nakhl, "
         "retreating Egyptian units were driven into an ambush laid by Sharon's division.",
         ev("7–8 June: the passes", "Retreating columns attacked from the air"),
         vectors=[vec("IAF Sinai", "Mitla Pass", curve=0.1, icon="jet", salvo=2),
                  vec("Bir Gifgafa", "Gidi Pass", curve=0.05),
                  vec("Abu Ageila", "Nakhl", "Mitla Pass", curve=0.05, route=True),
                  vec([33.90, 30.40], [33.05, 30.15], faction=RED, curve=0.05)],
         callouts=[co("Mitla Pass", "Mitla Pass"), co("Gidi Pass", "Gidi Pass")], markers=mk("Nakhl"),
         corps=[E4([33.00, 30.20], 3), E6([33.28, 29.97], 3), TAL("Bir Gifgafa"), YOFFE([33.50, 30.18]),
                SHARON("Nakhl"), M8([33.95, 30.05])], hide_time=True),
    beat("1967-06-08T14:35", LIB,
         "Shortly after two that afternoon, off the coast of Sinai, Israeli jets attacked the USS Liberty, an American "
         "intelligence ship; at twenty-five to three, a torpedo from an Israeli boat hit it. Thirty-four of its crew "
         "were killed and a hundred and seventy-one wounded. Israel and the US government concluded it was a case of "
         "mistaken identity; some American officials and survivors maintain it was deliberate.",
         ev("14:35: torpedo hits USS Liberty", "34 crew killed, 171 wounded"),
         vectors=[vec([34.15, 31.55], "USS Liberty", curve=0.1, icon="jet", salvo=2),
                  vec([33.85, 31.22], [33.48, 31.36], curve=0.05, icon="warship")],
         icons=icons("warship", [("USS Liberty", 285)], NEUTRAL, drift=4, hit=True),
         stamp=stamp("USS Liberty", detail="position approximate", approx=True), locate=LOC(NORTH_SINAI),
         mood="calm", tts_pause_before=0.4),
    beat("1967-06-08T20:00", SINAI,
         "By the end of the fourth day, Israeli forces stood on the Suez Canal, from Qantara to the Ismailia sector, and "
         "at Ras Sudar on the Gulf of Suez. Israel had taken the whole Sinai Peninsula. That day, Egypt accepted the "
         "ceasefire.",
         ev("8 June: the Suez Canal", "All of Sinai in Israeli hands"),
         vectors=[vec("El Arish", [33.20, 30.95], [32.34, 30.86], curve=0.0, route=True),
                  vec("Gidi Pass", [32.42, 30.45], curve=0.05),
                  vec("Mitla Pass", "Ras Sudar", curve=-0.05)],
         highlight=area("sinai", "Sinai Peninsula", persist=True),
         trace={"river": "Suez Canal", "label": "Suez Canal", "kind": "river", "start": 1.0, "label_side": "left"},
         corps=[TAL([32.58, 30.95]), YOFFE([32.66, 30.47]), SHARON([33.02, 30.02])],
         hide_time=True, callouts=[co("Qantara", "Qantara")]),
    # ---- Day 5: Friday 9 June ----
    beat("1967-06-09T06:00", GOLAN,
         "For four days, Syrian guns on the Golan Heights had shelled Israeli villages in the valley below, while "
         "Israel's leaders argued over attacking. At three in the morning on the ninth, Syria announced it accepted the "
         "ceasefire. Early that morning, Dayan called the northern commander, David Elazar: "
         "Can you attack? Then attack.",
         quote("Moshe Dayan · by telephone to Gen. David Elazar · 9 June 1967", "Can you attack? Then attack.",
               "Wikipedia, \"Battle of Tel Faher\" (06:00); \"Six-Day War\" times the order 07:00"),
         vectors=[vec("Golan guns N", "She'ar Yashuv", faction=RED, curve=0.25, icon="shell", salvo=3),
                  vec("Golan guns S", [35.62, 33.06], faction=RED, curve=-0.25, icon="shell", salvo=3)],
         corps=SYRIA() + [IS_8(), IS_GOL(), IS_NO()], unit_label=BRIGADE, portrait=DAYAN,
         locate=LOC(LEVANT, "Syria"), hide_time=True, tts_pause_before=0.3),
    beat("1967-06-09T12:00", GOLAN_N,
         "After hours of air strikes, the 8th Armored Brigade began to climb the escarpment from Givat HaEm, with "
         "bulldozers clearing the way under fire; five of the eight were hit. Behind them, the Golani Brigade attacked "
         "Tel Faher, a position a Syrian officer later called one of their most fortified.",
         ev("9 June: up the escarpment", "8th Armored and Golani Brigades attack"),
         vectors=[vec("Givat HaEm", "Za'ura", curve=0.15, icon="tank", route=True),
                  vec("Golani start", "Tel Faher", curve=-0.1)],
         locate=LOC(GOLAN), callouts=[co("Givat HaEm", "Givat HaEm")],
         corps=[SY_N(), IS_8([35.67, 33.212]), IS_GOL()], unit_label=BRIGADE, hide_time=True, climax=True),
    beat("1967-06-09T16:00", GOLAN_N,
         "The fight for Tel Faher lasted hours, much of it hand to hand: between thirty-one and thirty-four Israelis and "
         "sixty-two Syrians were killed. Albert Mandler, whose 8th Armored Brigade fought nearby, said later: the "
         "Syrians fought well and bloodied us.",
         quote("Col. Albert Mandler · 8th Armored Brigade · later recollection",
               "The Syrians fought well and bloodied us.", "Oren 2002 pp. 281–282, as cited by Wikipedia"),
         markers=mk("Tel Faher"), stamp=stamp("Tel Faher", detail="Syrian fortified position", approx=True),
         corps=[SY_N([35.76, 33.18], 2), IS_8("Za'ura"), IS_GOL("Tel Faher")], unit_label=BRIGADE,
         hide_time=True, tts_pause_before=0.3),
    beat("1967-06-09T20:00", CAIRO,
         "On the ninth, in Cairo, Nasser spoke on television. We cannot hide from ourselves, he said, the fact that we "
         "have met with a grave setback in the last few days. He announced his resignation. Crowds filled the streets "
         "calling on him to stay, and the next day he withdrew it.",
         quote("Nasser · televised address · 9 June 1967",
               "We cannot hide from ourselves the fact that we have met with a grave setback in the last few days.",
               "As printed by Wikipedia, \"Gamal Abdel Nasser\" (Aburish 2004 p. 262)"),
         callouts=[co("Cairo", "Cairo")], portrait=NASSER, hide_time=True, mood="calm", tts_pause_before=0.5),
    # ---- Day 6: Saturday 10 June ----
    beat("1967-06-10T08:45", GOLAN,
         "Overnight, more Israeli brigades climbed onto the plateau; by dawn there were eight. Syrian units began "
         "blowing up their bunkers and pulling back. That morning, Syrian radio announced that Quneitra had "
         "fallen. It had not. A Syrian brigade commander recalled: I retreated before I ever saw an enemy soldier.",
         quote("Ibrahim Isma'il Khahya · Syrian 8th Brigade · later account",
               "I retreated before I ever saw an enemy soldier.", "Oren 2002 p. 301, as cited by Wikipedia, \"Quneitra\""),
         vectors=[vec([35.80, 33.10], [36.05, 33.20], faction=RED, curve=0.1),
                  vec([35.78, 32.90], [36.02, 32.95], faction=RED, curve=-0.1)],
         corps=[SY_N([35.85, 33.17], 2), SY_C([35.86, 33.00], 2), SY_S([35.82, 32.85], 2), IS_8("Za'ura"),
                IS_GOL("Tel Faher"), IS_NO([35.66, 33.00], 6)], unit_label=BRIGADE, hide_time=True),
    beat("1967-06-10T14:30", GOLAN,
         "At half past two, Mandler's armoured brigade drove into Quneitra and found it deserted. The Golani Brigade "
         "took Banias, in the north.",
         ev("14:30: Quneitra", "Found deserted"),
         vectors=[vec("Za'ura", "Quneitra", curve=0.1, route=True, icon="tank"),
                  vec("Tel Faher", "Banias", curve=0.1)],
         stamp=stamp("Quneitra"), locate=LOC(LEVANT, "Syria"),
         corps=[SY_N([36.02, 33.18], 2), SY_C([36.00, 33.00], 2), SY_S([35.95, 32.84], 2), IS_8("Quneitra"),
                IS_GOL("Banias"), IS_NO([35.76, 32.95], 6)], unit_label=BRIGADE),
    beat("1967-06-10T18:30", GOLAN,
         "At half past six that evening, the ceasefire took hold. In some places, Israeli troops kept advancing after "
         "it. The line where the armies stopped on the Golan became known as the Purple Line. The fighting was over.",
         ev("18:30: ceasefire", "The war ends on its sixth day"),
         highlight=area("golan", "Golan Heights", persist=True),
         corps=[SY_N([36.02, 33.18], 2), SY_C([36.00, 33.00], 2), SY_S([35.95, 32.84], 2), IS_8("Quneitra"),
                IS_GOL("Banias"), IS_NO([35.76, 32.95], 6)], unit_label=BRIGADE, mood="calm", troop_opacity=0.6),
    # ---- Afterwards ----
    beat("1967-06-11", THEATRE,
         "In six days, Israel had taken the Sinai Peninsula from Egypt and the Gaza Strip, which Egypt held; the West "
         "Bank and East Jerusalem, held by Jordan; and the Golan Heights from Syria: about seventy thousand square "
         "kilometres.",
         ev("11 June: ceasefire signed", "About 70,000 km² under Israeli control"),
         mood="calm", tts_pause_before=0.5),
    beat("1967-06-11", THEATRE,
         "The cost, as the sources give it: between seven hundred and seventy-six and nine hundred and eighty-three "
         "Israelis killed. Egypt, between nine thousand eight hundred and fifteen thousand killed or missing. Jordan, "
         "about seven hundred killed; Syria, between one thousand and two and a half thousand. Between two hundred and "
         "eighty thousand and four hundred and thirteen thousand Palestinians were displaced, by different counts, and "
         "between eighty and a hundred and thirty thousand Syrians fled the Golan.",
         ev("Killed, as the sources give it", "Israel 776–983 · Jordan ~700 · Syria 1,000–2,500 · Egypt 9,800–15,000 killed or missing"),
         mood="calm", sfx=["bell_toll"], tts_pause_before=0.6),
    beat("1967-11-22", THEATRE,
         "On the nineteenth of June, Israel's cabinet voted to offer Sinai and the Golan back in return for peace "
         "agreements. In September, the Arab summit at Khartoum adopted its resolution: no peace, no recognition, no "
         "negotiation. In "
         "November, the UN's Resolution 242 called for withdrawal from territories occupied in the war. The lines "
         "drawn in those six days still shape the region today.",
         ev("22 November 1967: Resolution 242", "Withdrawal from territories occupied in the conflict"),
         mood="calm", tts_pause_before=0.5),
]


# Portrait credit: only the cards whose image is in portraits/ are drawn (the renderer skips missing ones)
_PORTRAITS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "portraits")
if all(os.path.exists(os.path.join(_PORTRAITS_DIR, f)) for f in ("hussein.jpg", "dayan.jpg", "amer.jpg", "gur.jpg")):
    PORTRAIT_CREDIT = ("Portraits: public-domain photographs (Israel GPO; Egypt and Jordan, expired copyright) and "
                       "Mordechai Gur by Boris Carmi / Meitar Collection / National Library of Israel (CC BY 4.0), "
                       "cropped; several were taken before or after 1967.")
else:
    PORTRAIT_CREDIT = "Portrait: Gamal Abdel Nasser, 1968, public domain (Egypt), cropped."


def main():
    for i, b in enumerate(BEATS, 1):
        b["beat_id"] = i
    yt_path = os.path.join(HERE, "youtube.json")
    youtube = json.load(open(yt_path, encoding="utf-8")) if os.path.exists(yt_path) else {}
    story = {
        "meta": {
            "title": "The Six-Day War, Day by Day (5–10 June 1967)",
            "unit_scale": 5000,
            "unit_label": "1 figure = about 5,000 men",
            "fps": 60,
            "master_bbox": THEATRE,
            "map_style": "satellite",
            "satellite_source": "nasa",
            "satellite_grade": "natural",
            "base_mosaic": False,
            "satellite_tiles": [
                {"bbox": [30.2, 29.3, 32.4, 31.6], "px": 2500},       # Nile delta, Cairo, the canal
                {"bbox": [31.6, 27.4, 36.2, 31.8], "px": 6000},       # Sinai and Gaza
                {"bbox": [34.2, 31.2, 36.8, 33.6], "px": 5000},       # Israel, the West Bank, the Golan
                {"bbox": [35.45, 33.0, 36.05, 33.35], "px": 3500},    # Golan escarpment and Quneitra
                {"bbox": [35.10, 31.70, 35.37, 31.86], "px": 2600},   # Jerusalem
            ],
            "sentinel": {
                "year": 2025,
                "scenes": [{"path": "data/sentinel2/S2A_36SYA_20250819_TCI.tif", "epsg": 32636,
                            "transform": [10, 0, 699960, 0, -10, 3600000]},
                           {"path": "data/sentinel2/S2A_36SYB_20250928_TCI.tif", "epsg": 32636,
                            "transform": [10, 0, 699960, 0, -10, 3700020]}],
                "tiles": [{"bbox": [35.12, 31.70, 35.37, 31.86], "res_deg": 0.00009},     # Jerusalem
                          {"bbox": [35.45, 33.00, 36.05, 33.35], "res_deg": 0.00012}],    # Golan escarpment, Quneitra
            },
            "region_label": "MIDDLE EAST · MODERN BORDERS",
            "minimap_bbox": [26.0, 25.0, 42.0, 36.0],
            "clock": "hours",
            "clock_suffix": "Israel time",
            "palette": {"faction_primary_navy": "#4D8DFF", "faction_tertiary_slate": "#F0473E"},
            "intro_zoom": 1.1,
            "sound_style": "punchy",
            "voice": "import",
            "loss_label": "KILLED OR MISSING",
            "extra_credit": "Areas and 1949 lines: Natural Earth (public domain), modern definitions",
            "hook": {
                "kicker": "5–10 June 1967 · Middle East",
                "count_to": 70000,
                "count_label": "square kilometres, approximately, taken by Israel in six days",
                "line": "It began at 07:45 on a Monday morning.",
                "narration": "About seventy thousand square kilometres. That is how much ground Israel took control of in "
                             "six days in June 1967: Sinai and Gaza, the West Bank and East Jerusalem, and the Golan "
                             "Heights. This is how the Six-Day War unfolded, day by day, on three fronts.",
            },
            "opening": {"kicker": "5–10 June 1967", "title": "THE SIX-DAY WAR",
                        "subtitle": "Day by day, on three fronts"},
            "closing": {
                "stat": "About 70,000 km²",
                "stat_detail": "taken by Israel in six days (Wikipedia, citing Arnold 2016)",
                "question": "Which day of the war should we map hour by hour next?",
                "prompt": "Tell us in the comments.",
                "cta": "History mapped on its real clock, on the real ground.",
                "tagline": "History mapped on its real clock, layer by layer.",
            },
            "pronunciations": {"Ageila": "Ah-gay-la", "Quneitra": "Koo-nay-tra", "Gifgafa": "Gif-gaa-fa",
                               "Faher": "Fah-her", "Kibrit": "Kib-reet", "Givat HaEm": "Giv-aat Ha-em",
                               "Khahya": "Kah-ya", "Nakhl": "Nakh-el"},
            "loss_note": (
                "Times are Israel time (UTC+2), as most sources give them; Egypt and Syria were one hour ahead (UTC+3). "
                "Where the sources date an event but give no hour, or disagree on it (the Um Katef assault, 22:00 or midnight; the Old "
                "City; Amer's retreat order; Riad's report, midday; the passes; the canal; Dayan's Golan order, 06:00 or "
                "07:00; Tel Faher; Nasser's broadcast; Syrian radio's announcement on Quneitra, given as 08:45 on an "
                "unstated clock) the clock shows the date only. Egypt's and Syria's UTC+3 comes from the IANA time-zone "
                "database, not a period source. Displacement: 280,000-325,000 Palestinians (413,000 per UNRWA as cited by "
                "Bowen) and 80,000-110,000 Syrians (130,000 per Haaretz research), as cited by Wikipedia. War totals are ranges from Wikipedia's cited sources: Israel 776-983 "
                "killed and 4,517 wounded; Egypt 9,800-15,000 killed or missing and 4,338 captured; Jordan about 700 "
                "killed and 2,500 wounded; Syria 1,000-2,500 killed. Arab losses are estimates and differ widely; the "
                "film shows no running casualty counter. Tel Faher: 31 dead (Oren) or 34 (Mann). Soldier figures: 1 "
                "figure = about 5,000 men, rounded down; in the 4 June overview 1 figure = about 10,000 men (one block per "
                "front: Egypt in Sinai, Israel facing Egypt, Israel facing Jordan, Jordan, Syria); on the Golan 1 figure = "
                "1 brigade. The split of each front "
                "between formations, Egypt's divisions in Sinai and the positions of the blocks are illustrative, and blocks "
                "that shrink or disappear after a battle show withdrawals and losses schematically, not counted losses; "
                "Arrows show directions, not exact routes; the "
                "jets' routes over the sea, their start points, the artillery positions and the boats are drawn "
                "illustratively, and symbols show the kind of weapon reported, not numbers or real size. Only targets the "
                "sources name are drawn: Bir Gifgafa (struck 07:45), Mafraq, Kibrit (struck in 1967, marked only) and the "
                "retreating columns at the passes, which the sources say were attacked from the air; the second wave's "
                "targets are not named. The USS Liberty was "
                "attacked by Israeli aircraft and torpedo boats on 8 June; 34 crew were killed and 171 wounded; Israel "
                "and the US government concluded it was a case of mistaken identity, while some US officials and "
                "survivors maintain it was deliberate; its position is approximate. Highlighted areas use Natural "
                "Earth's modern outlines (public domain): Gaza, the West Bank with East Jerusalem and the 1949 "
                "no-man's-land areas (which follow the 1949 armistice lines), an approximate Sinai (Egypt east of the "
                "Suez Canal and the Gulf of Suez) and an approximate Golan (today's Golan Heights and UNDOF zone; the "
                "1967 ceasefire line differs). Places are at Wikipedia coordinates. Map: modern coastline and borders "
                "(Natural Earth); satellite imagery shows the modern landscape (NASA GIBS, public domain; contains modified Copernicus "
                "Sentinel data 2025). " + PORTRAIT_CREDIT),
            "youtube": youtube,
        },
        "settlements": [
            {"name": n, "coordinates": P[n], "major": True} for n in ("Cairo", "Tel Aviv", "Jerusalem", "Amman", "Damascus")
        ] + [
            {"name": n, "coordinates": P[n], "major": False, "max_view": 3.2}
            for n in ("Gaza City", "Rafah", "El Arish", "Ismailia", "Suez", "Port Said", "Qantara", "Nablus", "Jenin",
                      "Hebron", "Bethlehem", "Jericho", "Ramallah", "Quneitra", "Eilat", "Netanya", "Sharm el-Sheikh",
                      "Abu Ageila", "Nakhl", "Banias")
        ],
        "roads": [],
        "thumbnails": {"frame_sec": 120, "focus": [960, 540], "zoom": 1.2, "a_big": "6 DAYS",
                       "a_banner": "SIX-DAY WAR MAP", "a_small": "5–10 June 1967, day by day",
                       "b_date": "5 Jun 1967", "b_time": "07:45", "b_banner": "OPERATION FOCUS"},
        "beats": BEATS,
    }
    out = os.path.join(PROJ, "story.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(story, f, indent=2, ensure_ascii=False)
    words = sum(len(b["narration_text"].split()) for b in BEATS) + len(story["meta"]["hook"]["narration"].split())
    print(f"[Story] {len(BEATS)} beats, {words} narration words (about {words / 145:.1f} min) -> {out}")


if __name__ == "__main__":
    main()
