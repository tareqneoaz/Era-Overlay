#!/usr/bin/env python3
"""Writes projects/dday_1944/story.json from research/FACTS.md: "D-Day, Hour by Hour" (4-6 June 1944).

Times are British Double Summer Time (UTC+2), as the sources give them (FACTS §2). Soldier figures at 1 figure =
2,000 men (FACTS §3 "Suggested figure counts"); casualty numbers are given in cards and narration with who reports
them, and no running counter is shown (sources disagree by beach). The owner's rules applied throughout: locate
sequence on every place the film points to, war symbols animated in real seconds, phone-first scenes (one idea per
scene, close framing), no flags.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/dday_1944/research/build_story.py
Rerunning drops the narration timings the build writes into story.json; the next full build restores them.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

# Places [lon, lat] from FACTS §6 (Wikipedia coordinates; snap to OpenStreetMap in Lock 2)
P = {
    "Utah Beach": [-1.1764, 49.4181], "Omaha Beach": [-0.8686, 49.3689], "Gold Beach": [-0.5717, 49.3453],
    "Juno Beach": [-0.4153, 49.3353], "Sword Beach": [-0.3211, 49.3064],
    "Pegasus Bridge": [-0.2744, 49.2422], "Horsa Bridge": [-0.2667, 49.2403], "Merville Battery": [-0.1978, 49.2694],
    "Pointe du Hoc": [-0.9889, 49.3958], "Sainte-Mère-Église": [-1.3181, 49.4089], "Carentan": [-1.2500, 49.3000],
    "Bayeux": [-0.7028, 49.2794], "Caen": [-0.3636, 49.1814], "Arromanches": [-0.6211, 49.3400],
    "Ouistreham": [-0.2600, 49.2800], "Vierville-sur-Mer": [-0.9039, 49.3750], "Colleville-sur-Mer": [-0.8422, 49.3492],
    "Saint-Laurent-sur-Mer": [-0.8764, 49.3594], "Courseulles-sur-Mer": [-0.4564, 49.3336],
    "Bernières-sur-Mer": [-0.4206, 49.3331], "Le Hamel": [-0.5828, 49.3383], "La Rivière": [-0.5283, 49.3319],
    "Ranville": [-0.2564, 49.2319], "Hermanville-sur-Mer": [-0.3138, 49.2840], "Lion-sur-Mer": [-0.3175, 49.3019],
    "Biéville-Beuville": [-0.3258, 49.2364], "Bény-sur-Mer": [-0.4342, 49.2900], "Anguerny": [-0.3969, 49.2775],
    "Villons-les-Buissons": [-0.4081, 49.2411], "Creully": [-0.5394, 49.2844], "Ryes": [-0.6225, 49.3125],
    "Saint-Lô": [-1.0900, 49.1200], "Sainte-Marie-du-Mont": [-1.2250, 49.3792], "Saint-Côme-du-Mont": [-1.2711, 49.3367],
    "Picauville": [-1.4002, 49.3794], "Cherbourg": [-1.6200, 49.6300], "Le Havre": [0.1000, 49.4900],
    "Southwick House": [-1.1019, 50.8748], "Portsmouth": [-1.0872, 50.8058], "Isle of Wight": [-1.3000, 50.7000],
    "Plymouth": [-4.1422, 50.3714], "RAF Tarrant Rushton": [-2.0899, 50.8520], "Dover": [1.3089, 51.1295],
    "Calais": [1.8564, 50.9481],
}
# Illustrative points (sourced events, positions not published; disclosed in meta.loss_note, listed in FACTS)
X = {
    "Piccadilly Circus": [-1.05, 50.45],          # assembly area south-east of the Isle of Wight [W2] [W14]: approx.
    "West transport area": [-1.00, 49.56],        # Utah/Omaha lowering positions offshore: approx.
    "Utah offshore": [-1.12, 49.50], "Utah landing": [-1.19, 49.408],   # landing blocks: troops ashore, just inland of each beach: approx.
    "Omaha landing": [-0.8686, 49.362], "Gold landing": [-0.572, 49.338], "Juno landing": [-0.4153, 49.328],
    "Sword landing": [-0.3211, 49.299],
    "Omaha offshore": [-0.88, 49.46], "Gold offshore": [-0.57, 49.43],
    "Juno offshore": [-0.42, 49.42], "Sword offshore": [-0.31, 49.39],
    "Bombardment line": [-0.70, 49.47],
    "Cotentin west": [-1.95, 49.42],              # US troop carriers came in over the Cotentin from the west: approx.
    "Channel north": [-0.30, 49.70],              # bridge gliders' approach from the north: approx.
    "21st Panzer start": [-0.38, 49.20],          # 21st Panzer around Caen [W6]: approx.
    "Montebourg area": [-1.38, 49.48],            # 709th Division, Cotentin east coast [W1]: approx.
    "Omaha bluffs": [-0.86, 49.355], "Gold inland": [-0.60, 49.30], "Juno inland": [-0.41, 49.27],
    "Sword inland": [-0.31, 49.265], "Utah inland": [-1.20, 49.40], "352nd area": [-0.90, 49.335],
    "716th area": [-0.36, 49.285], "101st area": [-1.245, 49.36],      # 101st held the southern exits [W]: approx.
    "Panzer advance": [-0.37, 49.215],            # 21st Panzer driving north from Caen [W6]: approx.
    "German rear west": [-0.78, 49.24],            # 352nd Division falling back south of the beaches: approx.
}
P.update(X)

# Camera views [lon0, lat0, lon1, lat1]
CHANNEL = [-4.6, 49.0, 2.2, 51.35]
CHANNEL_LOW = [-4.6, 48.75, 2.2, 51.10]   # BBC beat: Normandy higher, clear of the quote card
SOUTH_ENGLAND = [-2.4, 50.35, -0.2, 51.05]
NORMANDY = [-1.55, 49.03, -0.05, 49.66]
COTENTIN = [-1.50, 49.28, -1.10, 49.50]
UTAH = [-1.36, 49.30, -1.06, 49.46]
OMAHA = [-1.02, 49.29, -0.78, 49.42]
HOC = [-1.06, 49.35, -0.92, 49.42]
GOLD = [-0.70, 49.27, -0.48, 49.38]
JUNO = [-0.48, 49.225, -0.28, 49.36]
SWORD_ORNE = [-0.40, 49.19, -0.14, 49.33]
SWORD = [-0.42, 49.20, -0.20, 49.33]
CAEN_FRONT = [-0.50, 49.14, -0.20, 49.34]
EAST = [-0.75, 49.14, -0.12, 49.42]
WEST = [-1.45, 49.25, -0.75, 49.50]
MIDNIGHT_VIEW = [-1.45, 49.06, 0.00, 49.58]   # the whole front, tight enough for the beachheads to read

BLUE, RED = "primary", "tertiary"   # Allies / Germans (colours set in meta.palette)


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


def vec(a, b, faction=BLUE, curve=0.12, icon=None, salvo=1, **kw):
    v = {"faction": faction, "coordinates": [P[a] if isinstance(a, str) else a, P[b] if isinstance(b, str) else b],
         "curve": curve}
    if icon:
        v["icon"] = icon
        if salvo > 1:
            v["salvo"] = salvo
    v.update(kw)
    return v


def mk(*names):
    return [{"coordinates": P[n]} for n in names]


def co(text, place, detail=None):
    c = {"text": text, "coordinates": P[place]}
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
    c = {"id": cid, "label": label, "faction": faction, "coordinates": P[place] if isinstance(place, str) else place,
         "active_squares": figures,
         "garrison_squares": 0, "lost_battle_squares": 0, "lost_sickness_squares": 0}
    c.update(kw)
    return c


def ships(kind, spots, faction=BLUE, drift=0.0):
    return [{"type": kind, "coordinates": P[s] if isinstance(s, str) else s, "heading": h, "faction": faction,
             "drift": drift} for s, h in spots]


# Rivers and canal named in the narration, traced from OpenStreetMap (research/osm/lines.json, fetched 5 Dec 2026
# with research/osm/q.txt; © OpenStreetMap contributors, ODbL): they draw themselves on as the narrator names them
with open(os.path.join(HERE, "osm", "lines.json"), encoding="utf-8") as _f:
    OSM = json.load(_f)


def river(osm_name, label):
    return {"line": OSM[osm_name], "label": label, "kind": "river"}


# Beach sectors (research/beach_sectors.py: the sector limits Wikipedia gives, along the shore traced from the
# film's Sentinel-2 image): each lands as a highlight when the story reaches that beach; Omaha, the scene the film
# dwells on, lifts off the map
with open(os.path.join(HERE, "osm", "beach_sectors.json"), encoding="utf-8") as _f:
    SECTORS = json.load(_f)


def sector(name, **kw):
    return dict({"area": SECTORS[name], "name": f"{name} Beach", "draw_sec": 2.2}, **kw)


# Portrait cards: public-domain photographs from Wikimedia Commons (sources and licences in FACTS §8), cropped
def portrait(img, name, role, anchor=None):
    pc = {"img": f"projects/dday_1944/portraits/{img}", "name": name, "role": role}
    if anchor:
        pc["anchor"] = P[anchor] if isinstance(anchor, str) else anchor
    return pc


# Formations (FACTS §3, 1 figure = 2,000 men, rounded down; "about")
G709 = lambda p="Montebourg area": corps("g709", "709th Division", p, 6, RED)
G91 = lambda p="Saint-Côme-du-Mont": corps("g91", "6th Parachute Regt", p, 1, RED)
G352 = lambda p="352nd area": corps("g352", "352nd Division", p, 6, RED)
G716 = lambda p="716th area": corps("g716", "716th Division", p, 3, RED)
PZ21 = lambda p="21st Panzer start": corps("pz21", "21st Panzer Division", p, 8, RED)
AB6 = lambda p="Ranville": corps("ab6", "6th Airborne", p, 4)
AB101 = lambda p="101st area": corps("ab101", "101st Airborne", p, 3)
AB82 = lambda p="Sainte-Mère-Église": corps("ab82", "82nd Airborne", p, 3)
UT = lambda p="Utah landing": corps("utah", "4th Infantry Div", p, 10)
OM = lambda p="Omaha landing": corps("omaha", "1st & 29th Infantry Div", p, 17)
GO = lambda p="Gold landing": corps("gold", "50th Division", p, 12)
JU = lambda p="Juno landing": corps("juno", "3rd Canadian Div", p, 11)
SW = lambda p="Sword landing": corps("sword", "British 3rd Div", p, 14)
GERMANS = lambda: [G709(), G91(), G352(), G716(), PZ21()]
NIGHT_W = lambda: [G709(), G91(), AB101(), AB82()]
# The wide midnight view: formations grouped by beachhead (figures summed), so the five beachheads read on a phone
MIDNIGHT = lambda: [corps("bh_utah", "Utah & US airborne", [-1.24, 49.37], 16),
                    corps("bh_omaha", "Omaha", "Omaha bluffs", 17),
                    corps("bh_goldjuno", "Gold & Juno", [-0.52, 49.29], 23),
                    corps("bh_sword", "Sword & 6th Airborne", [-0.28, 49.255], 18),
                    G352("German rear west"), PZ21([-0.45, 49.185])]

LOC = lambda wide=NORMANDY, country=None: ({"country": country, "wide": wide} if country else {"wide": wide})

BEATS = [
    # ---- 4-5 June: the decision ----
    beat("1944-06-04T21:30", SOUTH_ENGLAND,
         "On the evening of the fourth of June, at Southwick House near Portsmouth, the chief weather officer, Group "
         "Captain James Stagg, told General Eisenhower that a short break in the storm would come. The next suitable "
         "tides were two weeks away. After much discussion, Eisenhower chose the sixth of June; he gave the final "
         "order the next morning.",
         ev("4 June: the forecast", "Group Captain Stagg sees a break in the storm"),
         stamp=stamp("Southwick House"), locate={"country": "United Kingdom", "wide": CHANNEL}, mood="calm",
         sfx=["winter_wind"], portrait=portrait("stagg.jpg", "James Stagg", "Group Captain, chief meteorologist, SHAEF")),
    beat("1944-06-05T16:00", SOUTH_ENGLAND,
         "On the fifth, an Order of the Day went out to one hundred and seventy-five thousand men. That afternoon, "
         "Eisenhower also wrote a note in pencil, in case the landings failed. It was never needed. It ended: if any "
         "blame or fault attaches to the attempt, it is mine alone.",
         quote("Eisenhower · note written in pencil · 5 June 1944",
               "If any blame or fault attaches to the attempt, it is mine alone.",
               "\"In case of failure\" note, never issued; Eisenhower Presidential Library"),
         mood="calm", tts_pause_before=0.5,
         portrait=portrait("eisenhower.jpg", "Dwight D. Eisenhower", "General · with the 101st Airborne, 5 June 1944")),
    beat("1944-06-05T22:30", CHANNEL,
         "By that night the fleet was at sea: nearly seven thousand vessels, from warships to landing "
         "craft, gathering south-east of the Isle of Wight before turning south for Normandy. At half past ten, the first "
         "American troop carriers took off.",
         ev("The fleet sails", "About 7,000 vessels; minesweepers clear the lanes"),
         vectors=[vec("Piccadilly Circus", "West transport area", curve=0.06, icon="warship", route=True, label="Western Task Force"),
                  vec("Piccadilly Circus", "Sword offshore", curve=-0.06, icon="warship", route=True, label="Eastern Task Force"),
                  {"faction": BLUE, "coordinates": [[-4.15, 50.30], [-3.60, 50.15], [-1.40, 49.85], P["West transport area"]],
                   "curve": 0, "icon": "warship"}],
         icons=ships("warship", [("Piccadilly Circus", 270), ([-1.20, 50.55], 250), ([-0.85, 50.52], 290)], drift=25),
         corps=[], mood="calm"),
    # ---- Night: the airborne assault ----
    beat("1944-06-06T00:16", SWORD_ORNE,
         "Sixteen minutes after midnight, the first glider landed beside the bridge over the Caen Canal. Major John "
         "Howard's men took it, and the bridge over the Orne, within fifteen minutes. It was the first Allied action of "
         "D-Day.",
         ev("00:16: Pegasus Bridge", "The first Allied action of D-Day"),
         vectors=[vec("Channel north", "Pegasus Bridge", curve=0.08, icon="glider", salvo=3, impact=False),
                  vec([-0.24, 49.70], "Horsa Bridge", curve=-0.05, icon="glider", salvo=2, impact=False)],
         stamp=stamp("Pegasus Bridge", detail="Caen Canal"), locate={"country": "France", "wide": NORMANDY},
         markers=mk("Pegasus Bridge"), corps=[G716()], climax=True,
         trace=[dict(river("Canal de Caen à la Mer", "Caen Canal"), start=1.0, label_at=[-0.307, 49.222], label_side="left"),
                dict(river("L'Orne", "Orne"), start=2.2, label_at=[-0.234, 49.272])],
         portrait=portrait("howard.jpg", "Major John Howard", "Glider force at the bridges", anchor="Pegasus Bridge")),
    beat("1944-06-06T00:50", SWORD_ORNE,
         "Behind them, the main body of the British Sixth Airborne Division jumped east of the Orne, to hold the "
         "invasion's left flank. By the next day, about eight and a half thousand men of the division had come in.",
         ev("6th Airborne lands", "3rd and 5th Parachute Brigades jump"),
         vectors=[vec([-0.10, 49.62], "Ranville", curve=0.05, icon="plane", salvo=3, impact=False)],
         drops=[{"coordinates": P["Ranville"], "radius_km": 4.5, "count": 40}], corps=[G716(), AB6()]),
    beat("1944-06-06T01:00", COTENTIN,
         "Seventy kilometres to the west, American paratroopers of the hundred-and-first Airborne were jumping behind "
         "Utah Beach: almost seven thousand men from over four hundred transport planes. Cloud and anti-aircraft fire "
         "scattered them across the countryside.",
         ev("101st Airborne drops", "6,928 men from 432 C-47s"),
         vectors=[vec("Cotentin west", "Sainte-Marie-du-Mont", curve=0.04, icon="plane", salvo=3, impact=False)],
         drops=[{"coordinates": P["Sainte-Marie-du-Mont"], "radius_km": 7, "count": 44}],
         corps=[G709(), G91(), AB101()], locate=LOC(NORMANDY)),
    beat("1944-06-06T01:51", COTENTIN,
         "Then the eighty-second Airborne, around Sainte-Mère-Église and the Merderet river. During the night, "
         "paratroopers killed the commander of the German 91st Division, returning to his headquarters.",
         ev("82nd Airborne drops", "6,420 men from 369 C-47s"),
         vectors=[vec("Cotentin west", "Sainte-Mère-Église", curve=-0.04, icon="plane", salvo=3, impact=False)],
         drops=[{"coordinates": P["Sainte-Mère-Église"], "radius_km": 7, "count": 44}],
         corps=NIGHT_W(), callouts=[co("Picauville", "Picauville", "91st Div. HQ nearby")],
         trace=dict(river("Le Merderet", "Merderet"), start=1.5)),
    beat("1944-06-06T04:30", SWORD_ORNE,
         "At half past four, Lieutenant-Colonel Terence Otway's 9th Parachute Battalion stormed the Merville battery, "
         "whose guns covered Sword Beach. Of the hundred and fifty to hundred and sixty men who reached it, seventy-five were killed or wounded. The "
         "guns were put out of action.",
         ev("Merville battery", "Stormed about 04:30; 75 of 150-160 men hit"),
         stamp=stamp("Merville Battery"), markers=mk("Merville Battery"), locate=LOC(EAST),
         corps=[G716(), AB6()]),
    beat("1944-06-06T04:45", COTENTIN,
         "Around the same time, men of the eighty-second took Sainte-Mère-Église, by some accounts at half past four, "
         "by others at five. It was one of the first French towns freed that day.",
         ev("Sainte-Mère-Église", "Taken before dawn by the 505th Parachute Infantry"),
         stamp=stamp("Sainte-Mère-Église"), markers=mk("Sainte-Mère-Église"), locate=LOC(NORMANDY),
         corps=NIGHT_W()),
    # ---- Dawn: the bombardment ----
    beat("1944-06-06T05:30", NORMANDY,
         "From half past five, the warships opened fire: five battleships, twenty cruisers and sixty-five destroyers "
         "along eighty kilometres of coast. The Allies had more than nine thousand aircraft; the Luftwaffe had fewer "
         "than a thousand over Normandy.",
         ev("From 05:30: the bombardment", "5 battleships, 20 cruisers, 65 destroyers"),
         vectors=[vec("Utah offshore", "Utah Beach", curve=0.2, icon="shell", salvo=3),
                  vec("Bombardment line", "Le Hamel", curve=0.2, icon="shell", salvo=3),
                  vec("Juno offshore", "Courseulles-sur-Mer", curve=-0.2, icon="shell", salvo=3),
                  vec("Sword offshore", "Ouistreham", curve=0.2, icon="shell", salvo=3)],
         icons=ships("warship", [("Utah offshore", 90), ("Omaha offshore", 90), ("Bombardment line", 90),
                                 ("Juno offshore", 90), ("Sword offshore", 90)], drift=6),
         corps=[G352(), G716(), AB6(), AB101(), AB82()], sfx=["cannon_salvo"]),
    beat("1944-06-06T06:15", UTAH,
         "Just after six, about three hundred American medium bombers struck the beach defences at Utah from below "
         "the cloud, and hit them hard. Over Omaha, the heavy bombers overshot: only three bombs fell near the beach.",
         ev("Bombers over Utah and Omaha", "Utah hit hard; at Omaha, 3 bombs near the beach"),
         vectors=[vec([-1.05, 49.60], "Utah Beach", curve=0.05, icon="plane", salvo=3)],
         corps=NIGHT_W(), sfx=["cannon_salvo"]),
    # ---- H-hour: the American beaches ----
    beat("1944-06-06T06:30", UTAH,
         "H-hour, half past six. At Utah, the current carried the first wave about two thousand yards south of its "
         "target, to a stretch with only one, badly bombed, strongpoint. Brigadier General Theodore Roosevelt Junior "
         "decided to start the war from right there.",
         quote("Brig. Gen. Theodore Roosevelt Jr. · his decision, as reported",
               "…start the war from right here.", "As reported; Wikipedia, \"Utah Beach\""),
         vectors=[vec("Utah offshore", "Utah Beach", curve=0.0, icon="landing_craft", salvo=3)],
         icons=ships("warship", [([-1.10, 49.445], 120)], drift=12),
         stamp=stamp("Utah Beach"), locate=LOC(NORMANDY), markers=mk("Utah Beach"),
         corps=NIGHT_W() + [UT()], climax=True),
    beat("1944-06-06T06:30", OMAHA,
         "At Omaha, everything went wrong at once. The bombs had missed. Most of the swimming tanks launched offshore "
         "sank in the heavy sea: twenty-seven of them. The German 352nd Division held the bluffs above the beach.",
         ev("06:30: Omaha Beach", "27 swimming tanks sink; the bombs missed"),
         vectors=[vec("Omaha offshore", "Omaha Beach", curve=0.0, icon="landing_craft", salvo=3)],
         icons=ships("warship", [([-0.93, 49.405], 0)], drift=12),
         stamp=stamp("Omaha Beach"), locate=LOC(NORMANDY), markers=mk("Omaha Beach"),
         highlight=sector("Omaha", lift=True),
         corps=[G352(), OM()], climax=True),
    beat("1944-06-06T06:45", OMAHA,
         "On the western end, at Dog Green, one company of the 116th Infantry was cut to pieces within fifteen "
         "minutes: about a hundred and twenty casualties. Men sheltered behind the obstacles and the sea wall.",
         ev("Dog Green, the first 15 minutes", "Company A, 116th Infantry: about 120 casualties"),
         callouts=[co("Vierville", "Vierville-sur-Mer", "Dog Green")], markers=mk("Vierville-sur-Mer"),
         corps=[G352(), OM()], mood="calm"),
    beat("1944-06-06T07:10", HOC,
         "At ten past seven, forty minutes late, Rangers under Lieutenant-Colonel James Rudder reached the foot of "
         "Pointe du Hoc and climbed the cliff. At the top, the gun positions were empty. They found the guns inland "
         "later that morning, and destroyed them.",
         ev("07:10: Pointe du Hoc", "2nd Ranger Battalion climbs the cliff"),
         stamp=stamp("Pointe du Hoc"), markers=mk("Pointe du Hoc"), locate=LOC(WEST),
         vectors=[vec([-1.00, 49.44], "Pointe du Hoc", curve=0.0, icon="landing_craft", salvo=2)],
         portrait=portrait("rudder.jpg", "James Earl Rudder", "Lt-Col, 2nd Ranger Battalion (later photo)", anchor="Pointe du Hoc"),
         corps=[G352(), OM()]),
    # ---- H-hour: the British and Canadian beaches ----
    beat("1944-06-06T07:25", GOLD,
         "About an hour later on the British beaches, because of the tide. At Gold, at twenty-five past seven, the 50th "
         "Northumbrian Division landed between Le Hamel and La Rivière.",
         ev("07:25: Gold Beach", "British 50th Division"),
         vectors=[vec("Gold offshore", "Gold Beach", curve=0.0, icon="landing_craft", salvo=3)],
         icons=ships("warship", [([-0.64, 49.37], 0)], drift=12),
         stamp=stamp("Gold Beach"), locate=LOC(EAST), markers=mk("Le Hamel", "La Rivière"), highlight=sector("Gold"),
         corps=[G352(), G716(), GO()]),
    beat("1944-06-06T07:25", SWORD,
         "At Sword, at about the same time, the British 3rd Division came ashore with swimming tanks, twenty-one of "
         "twenty-five reaching the beach, and commandos, among them a hundred and seventy-six Frenchmen under "
         "Philippe Kieffer, who fought their way into Ouistreham.",
         ev("About 07:25: Sword Beach", "British 3rd Division and commandos"),
         vectors=[vec("Sword offshore", "Sword Beach", curve=0.0, icon="landing_craft", salvo=3)],
         icons=ships("warship", [([-0.37, 49.325], 0)], drift=12),
         stamp=stamp("Sword Beach"), locate=LOC(EAST), highlight=sector("Sword"), callouts=[co("Ouistreham", "Ouistreham", "French commandos")],
         corps=[G716(), AB6(), SW()]),
    beat("1944-06-06T07:45", JUNO,
         "Rough seas delayed Juno by ten minutes. The 3rd Canadian Division landed in front of the strongpoints at "
         "Courseulles, Bernières and Saint-Aubin. At Bernières, ten of the first eleven men off one Queen's Own Rifles craft were hit.",
         ev("About 07:45: Juno Beach", "3rd Canadian Division"),
         vectors=[vec("Juno offshore", "Juno Beach", curve=0.0, icon="landing_craft", salvo=3)],
         icons=ships("warship", [([-0.46, 49.35], 0)], drift=12),
         stamp=stamp("Juno Beach"), locate=LOC(EAST), markers=mk("Courseulles-sur-Mer"), highlight=sector("Juno"),
         corps=[G716(), SW(), JU()]),
    # ---- Morning: Omaha holds by a thread ----
    beat("1944-06-06T08:15", OMAHA,
         "Back at Omaha, Colonel George Taylor of the 16th Infantry landed at a quarter past eight, into men pinned "
         "on the sand. He told them: two kinds of people are staying on this beach, the dead and those who are "
         "going to die. Now let's get the hell out of here.",
         quote("Col. George Taylor · 16th Infantry · said to his men",
               "Two kinds of people are staying on this beach, the dead and those who are going to die – now let's get the hell out of here!",
               "As quoted in Wikipedia, \"Omaha Beach\""),
         corps=[G352(), OM()], tts_pause_before=0.4,
         portrait=portrait("taylor.jpg", "George A. Taylor", "Colonel, 16th Infantry (later photo)", anchor="Omaha Beach")),
    beat("1944-06-06T09:00", OMAHA,
         "Small groups began to climb the bluffs between the defended draws. Brigadier General Norman Cota led men "
         "off the western end. By mid-morning, about six hundred men were on the high ground. General "
         "Bradley at one stage considered evacuating Omaha.",
         ev("Omaha: up the bluffs", "About 600 men on the bluffs by mid-morning"),
         corps=[G352(), OM("Omaha bluffs")],
         callouts=[co("Saint-Laurent", "Saint-Laurent-sur-Mer"), co("Colleville", "Colleville-sur-Mer")]),
    beat("1944-06-06T09:32", CHANNEL_LOW,
         "At nine thirty-two, the BBC announced that Allied armies had begun landing on the northern coast of France. "
         "Eisenhower's Order of the Day followed on the air: you are about to embark upon the Great Crusade, toward "
         "which we have striven these many months.",
         quote("Eisenhower · Order of the Day · broadcast 6 June 1944",
               "You are about to embark upon the Great Crusade, toward which we have striven these many months.",
               "Printed leaflet, 5 June; broadcast after the BBC announcement, 6 June"),
         mood="calm", corps=[]),
    # ---- Midday ----
    beat("1944-06-06T12:00", UTAH,
         "By noon, Utah's landing area was secure. The 4th Division pushed inland along the causeways across the "
         "flooded fields and met the paratroopers near Pouppeville. The 4th Division lost one hundred and "
         "ninety-seven men; about seven hundred more were lost in attached units and sunk vessels.",
         ev("Utah: link-up", "4th Div: 197 casualties; about 700 more in attached units"),
         corps=NIGHT_W() + [UT("Utah inland")]),
    beat("1944-06-06T13:00", SWORD_ORNE,
         "In the early afternoon, Lord Lovat's commandos, with the piper Bill Millin playing, reached the paratroopers "
         "holding the bridges.",
         ev("The bridges relieved", "Lord Lovat's commandos reach the 6th Airborne"),
         vectors=[vec("Sword Beach", "Pegasus Bridge", curve=0.05, route=True, label="1st Special Service Bde")],
         trace=[dict(river("Canal de Caen à la Mer", "Caen Canal"), draw_sec=1.2, label_at=[-0.307, 49.222], label_side="left"),
                dict(river("L'Orne", "Orne"), draw_sec=1.2, label_at=[-0.234, 49.272])],
         corps=[G716(), AB6(), SW("Sword inland")]),
    beat("1944-06-06T14:00", JUNO,
         "The Canadians reached Bény-sur-Mer. Juno's casualties that day: nine hundred and sixty-one, of "
         "them three hundred and forty killed.",
         ev("Juno: inland", "961 casualties, 340 killed"),
         corps=[G716(), GO("Gold inland"), SW("Sword inland"), JU("Bény-sur-Mer")],
         callouts=[co("Bény-sur-Mer", "Bény-sur-Mer")]),
    beat("1944-06-06T16:00", GOLD,
         "At Gold, the gun at Le Hamel was finally silenced at four, and in the late afternoon the Hampshires and "
         "Dorsets took Arromanches. Gold's casualties: about a thousand.",
         ev("Gold: Arromanches", "About 1,000-1,100 casualties"),
         corps=[G352(), GO("Gold inland")],
         callouts=[co("Arromanches", "Arromanches", "taken late afternoon")]),
    # ---- The counter-attack ----
    beat("1944-06-06T16:30", CAEN_FRONT,
         "In the late afternoon came the only major German counter-attack of the day. The 21st Panzer Division "
         "drove north from Caen into the gap between Sword and Juno.",
         ev("21st Panzer counter-attacks", "Late afternoon, from Caen toward the coast"),
         vectors=[vec("21st Panzer start", "Lion-sur-Mer", faction=RED, curve=-0.1, label="21st Panzer")],
         icons=ships("tank", [([-0.375, 49.225], 80), ([-0.36, 49.21], 80), ([-0.39, 49.21], 80)], RED, drift=60),
         corps=[G716(), PZ21("Panzer advance"), AB6(), SW("Sword inland"), JU("Juno inland")], climax=True),
    beat("1944-06-06T20:00", CAEN_FRONT,
         "At eight in the evening, panzergrenadiers reached the coast at Lion-sur-Mer, by one account; others say "
         "they came close. The gap between Sword and Juno was still open.",
         ev("20:00: Lion-sur-Mer", "21st Panzer at or near the coast"),
         vectors=[vec("Panzer advance", "Lion-sur-Mer", faction=RED, curve=-0.08, label="192nd Panzergrenadiers")],
         corps=[PZ21("Panzer advance"), AB6(), SW("Sword inland"), JU("Juno inland")],
         markers=mk("Lion-sur-Mer"), stamp=stamp("Lion-sur-Mer"), locate=LOC(EAST)),
    beat("1944-06-06T21:00", CAEN_FRONT,
         "At nine, more than two hundred gliders brought the 6th Airlanding Brigade in over their heads, east of the "
         "Orne, and the Germans pulled back.",
         ev("21:00: Operation Mallard", "The 6th Airlanding Brigade lands by glider"),
         vectors=[vec([-0.15, 49.60], "Ranville", curve=0.05, icon="glider", salvo=3, impact=False)],
         corps=[PZ21("21st Panzer start"), AB6(), SW("Sword inland"), JU("Juno inland")]),
    # ---- Midnight ----
    beat("1944-06-07T00:00", MIDNIGHT_VIEW,
         "By midnight, all five beachheads were held. Only Gold and Juno had joined up. Omaha was two thin footholds. "
         "Caen, the British objective for the first day, was still in German hands; the nearest Canadians were about "
         "five kilometres away.",
         ev("Midnight", "Five beachheads; Caen still German"),
         corps=MIDNIGHT(),
         callouts=[co("Caen", "Caen", "not taken until July"), co("Bayeux", "Bayeux", "taken 7 June")],
         mood="calm", tts_pause_before=0.5),
    beat("1944-06-07T00:00", MIDNIGHT_VIEW,
         "In one day, about a hundred and fifty-six thousand men had landed by sea and by air. The Allies lost at "
         "least ten thousand killed, wounded, missing or captured, four thousand four hundred and fourteen of them confirmed "
         "dead. German losses are estimated at four to nine thousand. About three thousand French civilians died on D-Day and the day after.",
         ev("The cost of one day", "Allies: at least 10,000 casualties, 4,414 confirmed dead"),
         corps=MIDNIGHT(),
         mood="calm", tts_pause_before=0.6, sfx=["bell_toll"]),
]


def main():
    for i, b in enumerate(BEATS, 1):
        b["beat_id"] = i
    yt_path = os.path.join(HERE, "youtube.json")
    youtube = json.load(open(yt_path, encoding="utf-8")) if os.path.exists(yt_path) else {}
    story = {
        "meta": {
            "title": "D-Day, Hour by Hour (6 June 1944)",
            "unit_scale": 2000,
            "unit_label": "1 figure = about 2,000 men",
            "fps": 60,
            "master_bbox": CHANNEL,
            "map_style": "satellite",
            "satellite_source": "nasa",
            "satellite_grade": "natural",
            "base_mosaic": False,
            "satellite_tiles": [
                {"bbox": [-2.6, 50.2, 0.2, 51.1], "px": 5000},        # south coast of England
                {"bbox": [-1.65, 49.05, 0.05, 49.80], "px": 6000},    # Normandy
            ],
            "sentinel": {
                "year": 2025,
                "scenes": [{"path": "data/sentinel2/S2C_30UXV_20250619_TCI.tif", "epsg": 32630,
                            "transform": [10, 0, 600000, 0, -10, 5500020]}],
                "tiles": [{"bbox": [-1.50, 49.20, -0.80, 49.55], "res_deg": 0.00012},
                          {"bbox": [-0.80, 49.12, -0.13, 49.42], "res_deg": 0.00012}],
            },
            "region_label": "NORMANDY · MODERN BORDERS",
            "minimap_bbox": [-6.0, 47.5, 4.0, 52.5],
            "clock": "hours",
            "palette": {"faction_primary_navy": "#4D8DFF", "faction_tertiary_slate": "#F0473E"},
            "intro_zoom": 1.1,
            "sound_style": "punchy",
            "voice": "import",
            "loss_label": "KILLED, WOUNDED, MISSING OR CAPTURED",
            "extra_credit": "Orne, Caen Canal, Merderet © OpenStreetMap contributors (ODbL)",
            "hook": {
                "kicker": "6 June 1944 · Normandy",
                "count_to": 156000,
                "count_label": "Allied soldiers landed by sea and air in one day",
                "line": "By midnight, Caen was still in German hands.",
                "narration": "More than a hundred and fifty-six thousand. That is how many Allied soldiers reached Normandy, by "
                             "sea and by air, on a single day: the sixth of June, 1944. This is how that day unfolded, "
                             "hour by hour.",
            },
            "opening": {"kicker": "6 June 1944 · Normandy", "title": "D-DAY",
                        "subtitle": "Hour by hour, from the decision to midnight"},
            "closing": {
                "stat": "Over 156,000",
                "stat_detail": "Allied soldiers landed on 6 June 1944 (British official history)",
                "question": "Which beach should we map minute by minute next?",
                "prompt": "Tell us in the comments.",
                "cta": "History mapped on its real clock, on the real ground.",
                "tagline": "History mapped on its real clock, layer by layer.",
            },
            "pronunciations": {"Sainte-Mère-Église": "Sant Mair Ay-gleez", "Ouistreham": "Wee-streh-am",
                               "Caen": "Kahn", "Bayeux": "Bye-yuh", "Arromanches": "Arro-monsh",
                               "Courseulles": "Coor-sull", "Bernières": "Bair-nyair", "Merville": "Mair-veel",
                               "Pointe du Hoc": "Pwant doo Ock", "Bény-sur-Mer": "Bay-nee soor Mair"},
            "loss_note": (
                "Times are British Double Summer Time (UTC+2), as the sources give them; several are approximate and "
                "sources differ by 5-60 minutes (e.g. Sainte-Mère-Église 04:30 or 05:00; the 21st Panzer attack 16:00 or "
                "17:00; the commandos at the bridges between 12:00 and 13:53). Allied casualties on 6 June: at least "
                "10,000 killed, wounded, missing or captured, of whom 4,414 confirmed dead (Wikipedia, citing Whitmarsh "
                "2009); German casualties 4,000-9,000 (estimate); French civilians on 6-7 June about 3,000 (estimate). "
                "Beach figures differ by source (Omaha from about 2,000 to over 6,000; Gold 1,000-1,100), so the film "
                "shows no running casualty counter. Soldier figures: 1 figure = about 2,000 men, rounded; the Juno "
                "strength is the division's, not a landed total. Arrows show directions, not exact routes; the "
                "transport areas offshore, the fleet's assembly point, the ships, aircraft, landing craft and tanks "
                "are placed illustratively, and the parachute drops show the scattering schematically. Symbols show "
                "the kind of craft, not numbers or real size. Map: modern coastline and borders (Natural Earth); "
                "satellite imagery shows the modern landscape (NASA GIBS, public domain; contains modified Copernicus "
                "Sentinel data 2025). The clock times of the 4 June meeting (evening) and the 5 June note (afternoon) are "
                "approximate. US airborne drop times follow the USAF official history as summarised by Wikipedia (101st "
                "from 00:48, 82nd from 01:51); other accounts give about 01:30 and 02:30. Sources also differ on the "
                "bombardment start (05:30-06:00), Sword H-hour (07:25 or 07:30), Juno H-hour (07:35-07:55), the fleet "
                "(6,939 or 7,016 vessels), the Merville force (150 or 160), the men on the Omaha bluffs by mid-morning "
                "(about 600), the Mallard gliders (220 or 250) and whether the 21st Panzer reached the coast. Each "
                "beach's figures show the total landed by midnight from the moment it lands, not the numbers ashore at "
                "that hour; at midnight the formations are grouped by beachhead. Unit blocks are placed approximately; "
                "places are at Wikipedia coordinates. The Orne, the Caen Canal and the Merderet are traced from OpenStreetMap "
                "(© OpenStreetMap contributors, ODbL), modern courses. The highlighted beach sectors follow the limits the "
                "sources give (Omaha: Vierville to Sainte-Honorine-des-Pertes; Gold landings: Le Hamel to La Rivière; Juno: "
                "La Rivière to Saint-Aubin; Sword: Saint-Aubin to Ouistreham), drawn approximately along the modern shore "
                "traced from the satellite image. Portraits: public-domain photographs via Wikimedia "
                "Commons (US Army; Imperial War Museum / Crown copyright expired), cropped; the photos of Rudder and Taylor "
                "were taken after 1944."),
            "youtube": youtube,
        },
        "settlements": [
            {"name": n, "coordinates": P[n], "major": True} for n in ("Caen", "Bayeux", "Cherbourg", "Portsmouth")
        ] + [
            {"name": n, "coordinates": P[n], "major": False, "max_view": 1.6}
            for n in ("Carentan", "Saint-Lô", "Ouistreham", "Arromanches", "Courseulles-sur-Mer", "Ranville",
                      "Hermanville-sur-Mer", "Vierville-sur-Mer", "Colleville-sur-Mer", "Sainte-Marie-du-Mont")
        ] + [{"name": n, "coordinates": P[n], "major": False} for n in ("Plymouth", "Dover", "Calais", "Le Havre")],
        "roads": [],
        "thumbnails": {"frame_sec": 160, "focus": [960, 540], "zoom": 1.2, "a_big": "H-HOUR",
                       "a_banner": "D-DAY MAP", "a_small": "6 June 1944, hour by hour",
                       "b_date": "6 Jun 1944", "b_time": "06:30", "b_banner": "OMAHA BEACH"},
        "beats": BEATS,
    }
    out = os.path.join(PROJ, "story.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(story, f, indent=2, ensure_ascii=False)
    words = sum(len(b["narration_text"].split()) for b in BEATS) + len(story["meta"]["hook"]["narration"].split())
    print(f"[Story] {len(BEATS)} beats, {words} narration words (about {words / 145:.1f} min) -> {out}")


if __name__ == "__main__":
    main()
