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
    "Utah offshore": [-1.12, 49.50], "Omaha offshore": [-0.88, 49.46], "Gold offshore": [-0.57, 49.43],
    "Juno offshore": [-0.42, 49.42], "Sword offshore": [-0.31, 49.39],
    "Bombardment line": [-0.70, 49.47],
    "Cotentin west": [-1.95, 49.42],              # US troop carriers came in over the Cotentin from the west: approx.
    "Channel north": [-0.30, 49.70],              # bridge gliders' approach from the north: approx.
    "21st Panzer start": [-0.33, 49.17],          # 21st Panzer around Caen [W6]: approx.
    "Montebourg area": [-1.38, 49.48],            # 709th Division, Cotentin east coast [W1]: approx.
    "Omaha bluffs": [-0.86, 49.355], "Gold inland": [-0.60, 49.30], "Juno inland": [-0.41, 49.27],
    "Sword inland": [-0.32, 49.255], "Utah inland": [-1.225, 49.385], "352nd area": [-0.86, 49.32],
    "716th area": [-0.45, 49.30],
}
P.update(X)

# Camera views [lon0, lat0, lon1, lat1]
CHANNEL = [-4.6, 49.0, 2.2, 51.35]
SOUTH_ENGLAND = [-2.4, 50.35, -0.2, 51.05]
NORMANDY = [-1.55, 49.10, -0.05, 49.72]
COTENTIN = [-1.50, 49.28, -1.10, 49.50]
UTAH = [-1.30, 49.33, -1.05, 49.47]
OMAHA = [-1.02, 49.31, -0.78, 49.42]
HOC = [-1.06, 49.35, -0.92, 49.42]
GOLD = [-0.70, 49.27, -0.48, 49.38]
JUNO = [-0.52, 49.25, -0.33, 49.36]
SWORD_ORNE = [-0.40, 49.19, -0.14, 49.33]
SWORD = [-0.40, 49.23, -0.22, 49.33]
CAEN_FRONT = [-0.50, 49.14, -0.20, 49.34]
EAST = [-0.75, 49.14, -0.12, 49.42]
WEST = [-1.45, 49.25, -0.75, 49.50]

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


# Formations (FACTS §3, 1 figure = 2,000 men, rounded down; "about")
G709 = lambda p="Montebourg area": corps("g709", "709th Division", p, 6, RED)
G91 = lambda p="Saint-Côme-du-Mont": corps("g91", "6th Parachute Regt", p, 1, RED)
G352 = lambda p="352nd area": corps("g352", "352nd Division", p, 6, RED)
G716 = lambda p="716th area": corps("g716", "716th Division", p, 3, RED)
PZ21 = lambda p="21st Panzer start": corps("pz21", "21st Panzer Division", p, 8, RED)
AB6 = lambda p="Ranville": corps("ab6", "6th Airborne", p, 4)
AB101 = lambda p="Sainte-Marie-du-Mont": corps("ab101", "101st Airborne", p, 3)
AB82 = lambda p="Sainte-Mère-Église": corps("ab82", "82nd Airborne", p, 3)
UT = lambda p="Utah Beach": corps("utah", "4th Infantry Div", p, 10)
OM = lambda p="Omaha Beach": corps("omaha", "1st & 29th Infantry Div", p, 17)
GO = lambda p="Gold Beach": corps("gold", "50th Division", p, 12)
JU = lambda p="Juno Beach": corps("juno", "3rd Canadian Div", p, 11)
SW = lambda p="Sword Beach": corps("sword", "British 3rd Div", p, 14)
GERMANS = lambda: [G709(), G91(), G352(), G716(), PZ21()]

LOC = lambda wide=NORMANDY, country=None: ({"country": country, "wide": wide} if country else {"wide": wide})

BEATS = [
    # ---- 4-5 June: the decision ----
    beat("1944-06-04T21:30", SOUTH_ENGLAND,
         "On the evening of the fourth of June, at Southwick House near Portsmouth, the chief weather officer, Group "
         "Captain James Stagg, told General Eisenhower that a short break in the storm would come. The next suitable "
         "tides were two weeks away. After much discussion, Eisenhower decided: the invasion would go ahead on the "
         "sixth of June.",
         ev("4 June: the forecast", "Group Captain Stagg sees a break in the storm"),
         stamp=stamp("Southwick House"), locate={"country": "United Kingdom", "wide": CHANNEL}, mood="calm"),
    beat("1944-06-05T16:00", SOUTH_ENGLAND,
         "On the fifth, an Order of the Day went out to one hundred and seventy-five thousand men. That afternoon, "
         "Eisenhower also wrote a note in pencil, in case the landings failed. It was never needed. It ended with one "
         "line.",
         quote("Eisenhower · note written in pencil · 5 June 1944",
               "If any blame or fault attaches to the attempt, it is mine alone.",
               "\"In case of failure\" note, never issued; Eisenhower Presidential Library"),
         mood="calm", tts_pause_before=0.5),
    beat("1944-06-05T22:30", CHANNEL,
         "That night the fleet sailed: six thousand nine hundred and thirty-nine vessels, from warships to landing "
         "craft, gathering south of the Isle of Wight before turning south for Normandy. At half past ten, the first "
         "American troop carriers took off.",
         ev("The fleet sails", "6,939 vessels; minesweepers clear the lanes"),
         vectors=[vec("Piccadilly Circus", "West transport area", curve=0.06, icon="warship", route=True, label="Western Task Force"),
                  vec("Piccadilly Circus", "Sword offshore", curve=-0.06, icon="warship", route=True, label="Eastern Task Force"),
                  vec("Plymouth", "West transport area", curve=0.15, icon="warship")],
         icons=ships("warship", [("Piccadilly Circus", 270), ([-1.20, 50.55], 250), ([-0.85, 50.52], 290)], drift=25),
         corps=GERMANS(), mood="calm"),
    # ---- Night: the airborne assault ----
    beat("1944-06-06T00:16", SWORD_ORNE,
         "Sixteen minutes after midnight, the first glider landed beside the bridge over the Caen Canal. Major John "
         "Howard's men took it, and the bridge over the Orne, within fifteen minutes. It was the first Allied action of "
         "D-Day.",
         ev("00:16: Pegasus Bridge", "The first Allied action of D-Day"),
         vectors=[vec("Channel north", "Pegasus Bridge", curve=0.08, icon="glider", salvo=3, impact=False),
                  vec([-0.24, 49.70], "Horsa Bridge", curve=-0.05, icon="glider", salvo=2, impact=False)],
         stamp=stamp("Pegasus Bridge", detail="Caen Canal"), locate={"country": "France", "wide": NORMANDY},
         markers=mk("Pegasus Bridge"), corps=GERMANS() + [AB6("Pegasus Bridge")], climax=True),
    beat("1944-06-06T00:50", SWORD_ORNE,
         "Behind them, the main body of the British Sixth Airborne Division jumped east of the Orne, to hold the "
         "invasion's left flank. In all, about eight and a half thousand men of the division came by air.",
         ev("6th Airborne lands", "About 8,500 men east of the Orne"),
         vectors=[vec([-0.10, 49.62], "Ranville", curve=0.05, icon="plane", salvo=3, impact=False)],
         drops=[{"coordinates": P["Ranville"], "radius_km": 4.5, "count": 40}], corps=GERMANS() + [AB6()]),
    beat("1944-06-06T01:00", COTENTIN,
         "Fifty kilometres to the west, American paratroopers of the hundred-and-first Airborne were jumping behind "
         "Utah Beach: almost seven thousand men from over four hundred transport planes. Cloud and anti-aircraft fire "
         "scattered them across the countryside.",
         ev("101st Airborne drops", "6,928 men from 432 C-47s"),
         vectors=[vec("Cotentin west", "Sainte-Marie-du-Mont", curve=0.04, icon="plane", salvo=3, impact=False)],
         drops=[{"coordinates": P["Sainte-Marie-du-Mont"], "radius_km": 7, "count": 44}],
         corps=GERMANS() + [AB6(), AB101()], locate=LOC(NORMANDY)),
    beat("1944-06-06T01:51", COTENTIN,
         "Then the eighty-second Airborne, around Sainte-Mère-Église and the Merderet river. During the night, "
         "paratroopers killed the commander of the German 91st Division, returning to his headquarters.",
         ev("82nd Airborne drops", "6,420 men from 369 C-47s"),
         vectors=[vec("Cotentin west", "Sainte-Mère-Église", curve=-0.04, icon="plane", salvo=3, impact=False)],
         drops=[{"coordinates": P["Sainte-Mère-Église"], "radius_km": 7, "count": 44}],
         corps=GERMANS() + [AB6(), AB101(), AB82()], callouts=[co("Picauville", "Picauville", "91st Division HQ")]),
    beat("1944-06-06T04:30", SWORD_ORNE,
         "At half past four, Lieutenant-Colonel Terence Otway's 9th Parachute Battalion stormed the Merville battery, "
         "whose guns covered Sword Beach. Of about a hundred and fifty men, seventy-five were killed or wounded. The "
         "guns were put out of action.",
         ev("Merville battery", "Stormed at about 04:30; 75 of about 150 men lost"),
         stamp=stamp("Merville Battery"), markers=mk("Merville Battery"), locate=LOC(EAST),
         corps=GERMANS() + [AB6(), AB101(), AB82()]),
    beat("1944-06-06T04:30", COTENTIN,
         "Around the same time, men of the eighty-second took Sainte-Mère-Église, by some accounts at half past four, "
         "by others at five. It was one of the first French towns freed that day.",
         ev("Sainte-Mère-Église", "Taken before dawn by the 505th Parachute Infantry"),
         stamp=stamp("Sainte-Mère-Église"), markers=mk("Sainte-Mère-Église"), locate=LOC(NORMANDY),
         corps=GERMANS() + [AB6(), AB101(), AB82()]),
    # ---- Dawn: the bombardment ----
    beat("1944-06-06T05:45", NORMANDY,
         "At a quarter to six, the warships opened fire: five battleships, twenty cruisers and sixty-five destroyers "
         "along eighty kilometres of coast. Overhead, more than nine thousand Allied aircraft faced a few hundred "
         "German planes.",
         ev("05:45: the bombardment", "5 battleships, 20 cruisers, 65 destroyers"),
         vectors=[vec("Utah offshore", "Utah Beach", curve=0.2, icon="shell", salvo=3),
                  vec("Bombardment line", "Le Hamel", curve=0.2, icon="shell", salvo=3),
                  vec("Juno offshore", "Courseulles-sur-Mer", curve=-0.2, icon="shell", salvo=3),
                  vec("Sword offshore", "Ouistreham", curve=0.2, icon="shell", salvo=3)],
         icons=ships("warship", [("Utah offshore", 90), ("Omaha offshore", 90), ("Bombardment line", 90),
                                 ("Juno offshore", 90), ("Sword offshore", 90)], drift=6),
         corps=GERMANS() + [AB6(), AB101(), AB82()], sfx=["cannon_salvo"]),
    beat("1944-06-06T06:15", UTAH,
         "Just after six, about three hundred American medium bombers struck the defences behind Utah Beach from low "
         "altitude, and hit them hard. Over Omaha, the heavy bombers overshot: only three bombs fell near the beach.",
         ev("Bombers over Utah and Omaha", "Utah hit hard; at Omaha, 3 bombs near the beach"),
         vectors=[vec([-1.05, 49.60], "Utah Beach", curve=0.05, icon="plane", salvo=3)],
         corps=GERMANS() + [AB101(), AB82()], sfx=["cannon_salvo"]),
    # ---- H-hour: the American beaches ----
    beat("1944-06-06T06:30", UTAH,
         "H-hour, half past six. At Utah, the current carried the first wave about two thousand yards south of its "
         "target, to a stretch with only one, badly bombed, strongpoint. Brigadier General Theodore Roosevelt Junior "
         "decided to start the war from right there.",
         quote("Brig. Gen. Theodore Roosevelt Jr. · Utah Beach · 6 June 1944",
               "…start the war from right here.", "As reported; Wikipedia, \"Utah Beach\""),
         vectors=[vec("Utah offshore", "Utah Beach", curve=0.0, icon="landing_craft", salvo=3)],
         stamp=stamp("Utah Beach"), locate=LOC(NORMANDY), markers=mk("Utah Beach"),
         corps=GERMANS() + [AB101(), AB82(), UT()], climax=True),
    beat("1944-06-06T06:30", OMAHA,
         "At Omaha, everything went wrong at once. The bombs had missed. Most of the swimming tanks launched offshore "
         "sank in the heavy sea: twenty-seven of them. The German 352nd Division held the bluffs above the beach.",
         ev("06:30: Omaha Beach", "27 swimming tanks sink; the bluffs are untouched"),
         vectors=[vec("Omaha offshore", "Omaha Beach", curve=0.0, icon="landing_craft", salvo=3)],
         stamp=stamp("Omaha Beach"), locate=LOC(NORMANDY), markers=mk("Omaha Beach"),
         corps=GERMANS() + [AB101(), AB82(), UT(), OM()], climax=True),
    beat("1944-06-06T06:45", OMAHA,
         "On the western end, at Dog Green, one company of the 116th Infantry was cut to pieces within fifteen "
         "minutes: about a hundred and twenty casualties. Men sheltered behind the obstacles and the sea wall.",
         ev("Dog Green", "Company A, 116th Infantry: about 120 casualties in 15 minutes"),
         callouts=[co("Vierville", "Vierville-sur-Mer", "Dog Green")], markers=mk("Vierville-sur-Mer"),
         corps=GERMANS() + [AB101(), AB82(), UT(), OM()], mood="calm"),
    beat("1944-06-06T07:10", HOC,
         "At ten past seven, forty minutes late, Rangers under Lieutenant-Colonel James Rudder reached the foot of "
         "Pointe du Hoc and climbed the cliff. At the top, the gun positions were empty. They found the guns inland "
         "later that morning, and destroyed them.",
         ev("07:10: Pointe du Hoc", "2nd Ranger Battalion climbs the cliff"),
         stamp=stamp("Pointe du Hoc"), markers=mk("Pointe du Hoc"), locate=LOC(WEST),
         vectors=[vec([-1.00, 49.44], "Pointe du Hoc", curve=0.0, icon="landing_craft", salvo=2)],
         corps=GERMANS() + [AB101(), AB82(), UT(), OM()]),
    # ---- H-hour: the British and Canadian beaches ----
    beat("1944-06-06T07:25", GOLD,
         "An hour later on the British beaches, because of the tide. At Gold, at twenty-five past seven, the 50th "
         "Northumbrian Division landed between Le Hamel and La Rivière.",
         ev("07:25: Gold Beach", "British 50th Division"),
         vectors=[vec("Gold offshore", "Gold Beach", curve=0.0, icon="landing_craft", salvo=3)],
         stamp=stamp("Gold Beach"), locate=LOC(EAST), markers=mk("Le Hamel", "La Rivière"),
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT(), OM(), GO()]),
    beat("1944-06-06T07:25", SWORD,
         "At Sword, at the same hour, the British 3rd Division came ashore with swimming tanks, twenty-one of "
         "twenty-five reaching the beach, and commandos, among them a hundred and seventy-six Frenchmen under "
         "Philippe Kieffer, who fought their way into Ouistreham.",
         ev("07:25: Sword Beach", "British 3rd Division and commandos"),
         vectors=[vec("Sword offshore", "Sword Beach", curve=0.0, icon="landing_craft", salvo=3)],
         stamp=stamp("Sword Beach"), locate=LOC(EAST), callouts=[co("Ouistreham", "Ouistreham", "French commandos")],
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT(), OM(), GO(), SW()]),
    beat("1944-06-06T07:45", JUNO,
         "Rough seas delayed Juno by ten minutes. The 3rd Canadian Division landed in front of the strongpoints at "
         "Courseulles, Bernières and Saint-Aubin. From one craft, ten of the first eleven men were hit.",
         ev("About 07:45: Juno Beach", "3rd Canadian Division"),
         vectors=[vec("Juno offshore", "Juno Beach", curve=0.0, icon="landing_craft", salvo=3)],
         stamp=stamp("Juno Beach"), locate=LOC(EAST), markers=mk("Courseulles-sur-Mer", "Bernières-sur-Mer"),
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT(), OM(), GO(), SW(), JU()]),
    # ---- Morning: Omaha holds by a thread ----
    beat("1944-06-06T08:15", OMAHA,
         "Back at Omaha, Colonel George Taylor of the 16th Infantry landed at a quarter past eight, into men pinned "
         "on the sand.",
         quote("Col. George Taylor, 16th Infantry · to his men · Omaha Beach, 6 June 1944",
               "Two kinds of people are staying on this beach, the dead and those who are going to die – now let's get the hell out of here!",
               "As quoted in Wikipedia, \"Omaha Beach\""),
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT(), OM(), GO(), SW(), JU()], tts_pause_before=0.4),
    beat("1944-06-06T09:00", OMAHA,
         "Small groups began to climb the bluffs between the defended draws. Brigadier General Norman Cota led men "
         "off the western end. By nine, more than six hundred Americans were on the high ground. General Bradley, "
         "offshore, had at one stage considered pulling out.",
         ev("Omaha: up the bluffs", "More than 600 men on the high ground by 09:00"),
         corps=GERMANS()[:2] + [G352("352nd area"), G716(), PZ21(), AB6(), AB101(), AB82(), UT(),
                                OM("Omaha bluffs"), GO(), SW(), JU()],
         callouts=[co("Saint-Laurent", "Saint-Laurent-sur-Mer"), co("Colleville", "Colleville-sur-Mer")]),
    beat("1944-06-06T09:32", CHANNEL,
         "At nine thirty-two, the BBC announced that Allied armies had begun landing on the northern coast of France. "
         "Eisenhower's Order of the Day followed on the air.",
         quote("Eisenhower · Order of the Day · 6 June 1944",
               "You are about to embark upon the Great Crusade, toward which we have striven these many months.",
               "Printed leaflet, 5 June; broadcast after the BBC announcement, 6 June"),
         mood="calm", corps=GERMANS() + [AB6(), AB101(), AB82(), UT(), OM("Omaha bluffs"), GO(), SW(), JU()]),
    # ---- Midday ----
    beat("1944-06-06T12:00", UTAH,
         "By noon, Utah's landing area was secure. The 4th Division pushed inland along the causeways across the "
         "flooded fields and met the paratroopers near Pouppeville. Its casualties for the day: one hundred and "
         "ninety-seven.",
         ev("Utah: link-up", "4th Infantry Division: 197 casualties"),
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT("Utah inland"), OM("Omaha bluffs"), GO(), SW(), JU()]),
    beat("1944-06-06T13:00", SWORD_ORNE,
         "In the early afternoon, Lord Lovat's commandos, with the piper Bill Millin playing, reached the paratroopers "
         "holding the bridges.",
         ev("The bridges relieved", "Lord Lovat's commandos reach the 6th Airborne"),
         vectors=[vec("Sword Beach", "Pegasus Bridge", curve=0.05, route=True, label="1st Special Service Bde")],
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT("Utah inland"), OM("Omaha bluffs"), GO(), SW(), JU()]),
    beat("1944-06-06T14:00", JUNO,
         "The Canadians pushed inland past Bény-sur-Mer. Juno's casualties that day: nine hundred and sixty-one, of "
         "them three hundred and forty killed.",
         ev("Juno: inland", "961 casualties, 340 killed"),
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT("Utah inland"), OM("Omaha bluffs"), GO(), SW(),
                            JU("Bény-sur-Mer")],
         callouts=[co("Bény-sur-Mer", "Bény-sur-Mer")]),
    beat("1944-06-06T16:00", GOLD,
         "At Gold, the gun at Le Hamel was finally silenced at four, and in the late afternoon the Hampshires and "
         "Dorsets took Arromanches. Gold's casualties: about a thousand.",
         ev("Gold: Arromanches", "About 1,000-1,100 casualties"),
         corps=GERMANS() + [AB6(), AB101(), AB82(), UT("Utah inland"), OM("Omaha bluffs"), GO("Gold inland"), SW(),
                            JU("Bény-sur-Mer")],
         markers=mk("Arromanches"), callouts=[co("Arromanches", "Arromanches")]),
    # ---- The counter-attack ----
    beat("1944-06-06T16:00", CAEN_FRONT,
         "In the late afternoon came the only German armoured counter-attack of the day. The 21st Panzer Division "
         "drove north from Caen into the gap between Sword and Juno.",
         ev("21st Panzer counter-attacks", "Late afternoon, from Caen toward the coast"),
         vectors=[vec("21st Panzer start", "Lion-sur-Mer", faction=RED, curve=-0.1, label="21st Panzer")],
         icons=ships("tank", [([-0.345, 49.22], 80), ([-0.33, 49.205], 80), ([-0.36, 49.21], 80)], RED, drift=60),
         corps=GERMANS()[:4] + [PZ21([-0.34, 49.23]), AB6(), SW("Sword inland"), JU("Juno inland")], climax=True),
    beat("1944-06-06T20:00", CAEN_FRONT,
         "At eight in the evening, panzergrenadiers reached the coast at Lion-sur-Mer. Then, at nine, two hundred and "
         "twenty gliders brought the rest of the 6th Airborne in over their heads, east of the Orne, and the Germans "
         "pulled back.",
         ev("20:00: Lion-sur-Mer", "21st Panzer reaches the coast, then pulls back"),
         vectors=[vec([-0.15, 49.60], "Ranville", curve=0.05, icon="glider", salvo=3, impact=False)],
         corps=GERMANS()[:4] + [PZ21("Lion-sur-Mer"), AB6(), SW("Sword inland"), JU("Juno inland")],
         markers=mk("Lion-sur-Mer"), stamp=stamp("Lion-sur-Mer"), locate=LOC(EAST)),
    # ---- Midnight ----
    beat("1944-06-07T00:00", NORMANDY,
         "By midnight, all five beachheads were held. Only Gold and Juno had joined up. Omaha was two thin footholds. "
         "Caen, the British objective for the first day, was still in German hands; the nearest Canadians were about "
         "five kilometres away.",
         ev("Midnight", "Five beachheads; Caen still German"),
         corps=[G709(), G91(), G352("Bayeux"), G716("Caen"), PZ21("Caen"), AB6(), AB101(), AB82(),
                UT("Utah inland"), OM("Omaha bluffs"), GO("Gold inland"), SW("Sword inland"),
                JU("Villons-les-Buissons")],
         callouts=[co("Caen", "Caen", "not taken until July"), co("Bayeux", "Bayeux", "taken 7 June")],
         mood="calm", tts_pause_before=0.5),
    beat("1944-06-07T00:00", NORMANDY,
         "In one day, about a hundred and fifty-six thousand men had landed by sea and by air. The Allies lost at "
         "least ten thousand killed, wounded or missing, four thousand four hundred and fourteen of them confirmed "
         "dead. German losses are estimated at four to nine thousand. About three thousand French civilians died.",
         ev("The cost of one day", "Allies: at least 10,000 casualties, 4,414 confirmed dead"),
         corps=[G709(), G91(), G352("Bayeux"), G716("Caen"), PZ21("Caen"), AB6(), AB101(), AB82(),
                UT("Utah inland"), OM("Omaha bluffs"), GO("Gold inland"), SW("Sword inland"),
                JU("Villons-les-Buissons")],
         mood="calm", tts_pause_before=0.6),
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
            "loss_label": "KILLED, WOUNDED OR MISSING",
            "hook": {
                "kicker": "6 June 1944 · Normandy",
                "count_to": 156000,
                "count_label": "Allied soldiers landed by sea and air in one day",
                "line": "By midnight, Caen still stood.",
                "narration": "A hundred and fifty-six thousand. That is how many Allied soldiers reached Normandy, by "
                             "sea and by air, on a single day: the sixth of June, 1944. This is how that day unfolded, "
                             "hour by hour.",
            },
            "opening": {"kicker": "6 June 1944 · Normandy", "title": "D-DAY",
                        "subtitle": "Hour by hour, from the first glider to midnight"},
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
                "Sentinel data 2025)."),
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
