# Six-Day War, Day by Day (5–10 June 1967): FACTS (Lock 1)

Status: **draft research, not yet fact-checked (Lock 2 not run).** Compiled 6 Dec 2026 in a cloud session.
Read `brand/FILM_LOG.md` (standing decisions) before building the story. Layout follows
`projects/dday_1944/research/FACTS.md`.

**Wording (sensitive subject).** Keep the narration neutral and attributed. Use the place and state names of 1967 with
"modern borders" on any modern map layer. For the territories taken, the sources use "captured", "conquered" and "occupied";
the UN's own formula is "territories occupied" (Resolution 242) `[W1 §Peace and diplomacy]`. Say "Israel took control of …" or
"captured …" for the military event and "occupied" for the status that followed. Whether the opening strike was pre-emptive or
aggression is disputed: "Israel later … acknowledg[ed] Israel had struck first and call[ed] the attack a preemptive move";
"The Arab view was that it was unjustified"; "Many scholars consider the war a case of preventative war … Others have assessed
it as a war of aggression" `[W1 §Preemptive war or war of aggression]`. Give both, attributed, never as the narrator's verdict.

**Clock.** Use **Israel time, UTC+2 (no daylight saving in 1967)**. Israel kept no summer time between 1957 and 1974 in the IANA
tz database `[TZ]`, and W1 states the opening strike as "7:45 Israeli time" `[W1 §Initial attack]`. **The other capitals were not
on the same clock:** Egypt and Syria were on summer time, **UTC+3**, one hour ahead; Jordan was UTC+2, the same as Israel `[TZ]`.
So 07:45 in Israel was 08:45 in Cairo and Damascus (derived from `[TZ]`, not stated in our sources). Most times below come from
Israeli-side accounts (Oren, IAF, IDF) and are taken as Israel time. **Times from Arab-side or US records are flagged** where the
source does not say which clock it uses (e.g. the 08:45 Syrian radio announcement on Quneitra). The USS *Liberty* times are
"local" = UTC+2 (the article gives 12:35Z = 14:35 local) `[W7]`. UN resolutions use GMT (UTC) `[W20]` `[W22]`. The film clock
should say "Israel time".

---

## 1. Source key

All Wikipedia articles were read as plain-text extracts (plus wikitext for citations) through the MediaWiki API on
**6 Dec 2026**; the revision timestamp of each is kept in the session cache. Tags carry the section, e.g. `[W1 §Initial attack]`.
Where W cites a book page, it is written "W1 · Oren 2002 p. 172": **that is Wikipedia's citation, not our check.**

| Tag | Source (English Wikipedia unless stated) | Revision read |
|---|---|---|
| `[W1]` | "Six-Day War" | 26 Nov 2026 |
| `[W2]` | "Operation Focus" | 30 Aug 2026 |
| `[W3]` | "Battle of Abu-Ageila" (Um Katef) | 21 Aug 2026 |
| `[W4]` | "Battle of Ammunition Hill" | 21 Aug 2026 |
| `[W5]` | "Jordanian campaign (1967)" (**short, weakly sourced; its narrative order is wrong in places; used only where flagged**) | 22 Aug 2026 |
| `[W6]` | "Battle of Tel Faher" | 12 Sep 2026 |
| `[W7]` | "USS Liberty incident" | 5 Dec 2026 |
| `[W8]` | "Mitla Pass" (only the location; the article covers 1956 and 1973, not 1967) | 7 Jul 2026 |
| `[W9]` | "Straits of Tiran" | 16 Nov 2026 |
| `[W10]` | "United Nations Emergency Force" | 30 Sep 2026 |
| `[W11]` | "Origins of the Six-Day War" | read 6 Dec 2026 |
| `[W12]` | "Six-Day War order of battle" (**a list with no inline citations**) | 6 Nov 2026 |
| `[W13]` | "Mordechai Gur" | 6 Sep 2026 |
| `[W14]` | "Abdel Hakim Amer" | 22 Nov 2026 |
| `[W15]` | "Gamal Abdel Nasser" | read 6 Dec 2026 |
| `[W16]` | "Quneitra" | read 6 Dec 2026 |
| `[W17]` | "Golan Heights" | read 6 Dec 2026 |
| `[W18]` | "Waiting period (Six-Day War)" | 7 Aug 2026 |
| `[W19]` | "United Nations Security Council Resolution 233" | 28 Feb 2026 |
| `[W20]` | "United Nations Security Council Resolution 234" | 11 Feb 2025 |
| `[W21]` | "United Nations Security Council Resolution 235" | 11 Feb 2025 |
| `[W22]` | "United Nations Security Council Resolution 236" | 11 Feb 2025 |
| `[W23]` | "Moshe Dayan" | read 6 Dec 2026 |
| `[W24]` | "Hussein of Jordan" | read 6 Dec 2026 |
| `[W25]` | "Western Wall" | read 6 Dec 2026 |
| `[W26]` | "Temple Mount" | read 6 Dec 2026 |
| `[W27]` | "Purple Line (ceasefire line)" | 17 Nov 2026 |
| `[W28]` | "Green Line (Israel)" | read 6 Dec 2026 |
| `[W29]` | "Bardawil International Airport" (the article on **Bir Gifgafa / Bir Jifjafa / Refidim** airfield) | 26 Nov 2026 |
| `[W30]` | "Golani Brigade" | read 6 Dec 2026 |
| `[W31]` | "Banias" | read 6 Dec 2026 |
| `[W32]` | "Avraham Yoffe" | read 6 Dec 2026 |
| `[W33]` | "Ariel Sharon" | read 6 Dec 2026 |
| `[W34]` | "Albert Mandler" | 27 Jun 2026 |
| `[W35]` | "Uzi Narkiss" | read 6 Dec 2026 |
| `[W36]` | "Closure of the Suez Canal (1967–1975)" | 7 Oct 2026 |
| `[W37]` | "Kibrit Air Base" | read 6 Dec 2026 |
| `[W38]` | "King Hussein Air Base" (Mafraq) | read 6 Dec 2026 |
| `[W39]` | "Mount Scopus" | read 6 Dec 2026 |
| `[W40]` | "Latrun" | read 6 Dec 2026 |
| `[W41]` | "Jerusalem Day" | read 6 Dec 2026 |
| `[W42]` | "Shmuel Gonen" | read 6 Dec 2026 |
| `[W43]` | "Sharm El Sheikh" | read 6 Dec 2026 |
| `[WC]` | Wikipedia coordinates (MediaWiki API `prop=coordinates`, or the `{{coord}}` template in the article's wikitext) | 6 Dec 2026 |
| `[TZ]` | IANA time zone database, tzdata **2026e** (local copy). Rules for Asia/Jerusalem, Africa/Cairo, Asia/Amman, Asia/Damascus. Pre-1970 tz entries are "best effort" by the tz maintainers: Lock 2 should confirm with one period source. | |
| `[NE]` | Natural Earth 10m cultural v**5.1.1**: `ne_10m_admin_0_disputed_areas`, `ne_10m_admin_0_boundary_lines_land` (public domain), downloaded and inspected 6 Dec 2026 | |
| `[CM]` | Wikimedia Commons file pages: licence templates read from each file's wikitext through the API, 6 Dec 2026 | |
| `[B]` | Encyclopaedia Britannica, "Six-Day War" (https://www.britannica.com/event/Six-Day-War). **Not read: HTTP 403 to curl and to WebFetch on 6 Dec 2026.** A web-search tool's summary of the page gave Egyptian casualties "more than 11,000", Jordanian "about 6,000", Syrian "1,000", Israeli "roughly 700" and noted other Britannica pages differ (Egypt article: "an estimated 10,000" Egyptian dead). **This is a search summary, not our reading; no line below relies on it alone.** Such lines are tagged `[B?]`. Lock 2 must read the page in a normal browser. |

**Primary and academic works: none could be opened in this session** (archive.org, history.state.gov, un.org, Wikidata,
Wikisource, he.wikipedia and all OpenStreetMap services were refused by the session's network proxy). **No page number in this
file has been verified by us.** The works below are the ones Wikipedia cites for the numbers we use; the code is used in the
tags as "W1 · OR p. 172".

| Code | Work (as cited by W1/W3/W15/W16/W29) | Pages cited for our lines |
|---|---|---|
| `OR` | Michael B. Oren, *Six Days of War: June 1967 and the Making of the Modern Middle East* (Oxford University Press, 2002; Ballantine ed. also cited) | 158, 172, 175–176, 178, 180–181, 187–188, 191–192, 201–203, 212, 222, 248, 281–283, 295, 301 |
| `PO` | Kenneth M. Pollack, *Arabs at War: Military Effectiveness, 1948–1991* (University of Nebraska Press, 2004) | 59, 294; (2005 ed.) 474 |
| `MU` | Samir A. Mutawi, *Jordan in the 1967 War* (Cambridge University Press, 2002) | 42, 138, 139 |
| `SH` | Avi Shlaim, *The Iron Wall* (Norton, 2000) pp. 243–244; *Lion of Jordan* (Vintage, 2007) pp. 244, 246; (2009 ed. cited in W24) pp. 226–245 | |
| `GA` | George W. Gawrych, *The Albatross of Decisive Victory* (Greenwood, 2000) p. 3; and *Key to the Sinai: The Battles for Abu-Ageila in the 1956 and 1967 Arab-Israeli Wars* (US Army Combat Studies Institute; cited by W3 without page) | |
| `HE` | Chaim Herzog, *The Arab-Israeli Wars* (Arms & Armour Press, 1982) p. 165; revised ed. (Vintage, 1984) p. 149 | |
| `SE` | Tom Segev, *1967: Israel, the War, and the Year that Transformed the Middle East* (Metropolitan, 2007): in W1's bibliography, **no line below cites it**. Samuel Segev, *A Red Sheet: the Six Day War* (1967) pp. 82, 175–191 is cited for Jordanian strength. | |
| other | Jeremy Bowen, *Six Days* (2003) pp. 99, 304; Simon Dunstan, *The Six Day War 1967: Sinai* (2012) p. 125 (**W1 flags this page as doubtful**) and *Jordan and Syria* (2013) pp. 65, 88; Eric Hammel, *Six Days in June* (1992) p. 239; El Gamasy (1993) p. 79; Said K. Aburish, *Nasser* (2004) pp. 262, 268–269; Robin Bidwell (1998) p. 276; Howard Sachar (1976) pp. 642, 660; Churchill & Churchill (1967) pp. 52, 77, 189; Spencer Tucker (2010) p. 1198; Benny Morris, *Righteous Victims* (2001) p. 318; Moshe Gat, *Israel Affairs* 14:4 (2005); Sharon Weill, *International Review of the Red Cross* 89:866 (2007) p. 401; Israel Ministry of Foreign Affairs pages (2004, 2008) | |

Official documents named in the sources (not read here): UN Security Council Resolutions 233, 234, 235, 236 and 242 (texts at
undocs.org); UN Secretary-General's report on the UNEF withdrawal, 16 May–17 June 1967 (un.org/unispal, cited by W1); US Naval
Court of Inquiry and NSA history "Attack on a SIGINT Collector, the USS Liberty" (Gerhard & Millington 1981, cited by W1); IDF
Ram Ron (June 1967) and Yerushalmi (July 1967) reports on the *Liberty* `[W7]`; Israeli "Proclamation Regarding Law and
Administration (The West Bank Area) (No. 2)—1967" `[W1 §The West Bank]`.

---

## 2. Chronology (Israel time, UTC+2, unless stated)

### Prelude (April – 4 June 1967)
| Date / time | Event | Source | Disagreement |
|---|---|---|---|
| Apr 1967 | Israel–Syria border incident becomes an air battle; six Syrian jets shot down | `[W1 lead]` | |
| Nov 1966 | Egypt–Syria mutual defence agreement | `[W1 §Background]` | |
| 13 May | Nasser receives a Soviet report that Israel is massing on the Syrian border; the reports were false | `[W18]` `[W1 §Background]` | |
| 14 May / 16 May | Egyptian troops into Sinai: deployed 14 May `[W18]` `[W15]`; massing on the border "16 May" `[W1 §Background]` `[W11]` | | 14 vs 16 May: show "mid-May" |
| **16 May, 22:00** | UNEF commander Maj-Gen Indar Jit Rikhye is handed Gen. Mohammed Fawzy's letter asking UN troops to withdraw from the observation posts on the border (timezone not stated; Egypt was UTC+3) | `[W11]` | |
| 18 May | Egyptian Foreign Minister tells UNEF contributor states the mission is terminated; U Thant had demanded "all-or-nothing" | `[W11]` `[W9]` | |
| **19 May** | UNEF commander ordered to begin withdrawal; Egypt takes over UNEF positions incl. Sharm el-Sheikh | `[W11]` `[W1 §Background]` | W10: Egypt "ordered all United Nations forces … out of Sinai" on 16 May |
| **22–23 May** | Straits of Tiran closed to Israeli shipping: announced 22 May (Nasser at Bir Gifgafa airfield, see §5), "with effect from May 23" | `[W11]` `[W29]` `[W1 §Background]` | W9: "blockaded the straits on May 22"; W18: "on 23 May closed". Show "22–23 May" |
| 23 May | Rabin meets Ben-Gurion; takes to his bed for 36 hours ("nicotine poisoning") | `[W18]` | |
| 26 May | Nasser's speech: "our basic objective will be to destroy Israel" (see §5) | `[W1 lead]` `[W18]` | |
| 27 May | "Egypt canceled a planned attack on Israel at the last minute" | `[W18]` (**no citation shown**) | Lock 2: confirm before use |
| 28 May (evening) | Eshkol's radio address, the "stammer address" | `[W18]` | |
| **30 May** | Hussein flies to Cairo and signs the Egypt–Jordan defence pact | `[W1]` `[W24]` | |
| 31 May | Iraqi troops and armour begin deploying in Jordan; last Canadian UNEF contingent evacuated by air | `[W1]` `[W10]` | |
| 1 Jun | Israeli National Unity Government; Dayan becomes Defence Minister; Egyptian Gen. Abdul Munim Riad arrives in Amman to command Jordanian forces | `[W1]` `[W18]` | |
| **4 Jun** | Israeli cabinet decides to go to war | `[W1 · OR p. 158]` `[W18]` | |

### 5 June (Monday): the air strike, Sinai and Jerusalem
| Time | Event | Source | Disagreement |
|---|---|---|---|
| 07:14 | First IAF formation (four Ouragans, Capt. Ran Alon) takes off from Hatzor for Bir Gifgafa | `[W29]` (cites IAF website) | |
| **07:45** | **Operation Focus (Moked)**: "All but 12 of its nearly 200 operational jets" attack Egypt's airfields; most fly out low over the Mediterranean, others over the Red Sea | `[W1 §Initial attack · OR p. 172; Bowen p. 99]` `[W2]` `[W18]` | = 08:45 Egyptian time `[TZ]` |
| 07:45 | Bir Gifgafa struck; runway hit; one MiG-21 downed just after take-off | `[W29]` | |
| first wave | 183 IAF aircraft, 101 sorties, **11 airfields**; 197 Egyptian aircraft and 8 radar stations destroyed; 5 IAF pilots killed, 5 captured | `[W2 §Totals by waves]` | |
| 07:45 | Field Marshal Amer and Lt-Gen Sidqi Mahmoud airborne from Almaza to Bir Tamada; Egyptian air defences held fire | `[W1]` `[W2]` | |
| **07:50** | **Tal's division crosses the border** opposite Nahal Oz and south of Khan Yunis; 7th Armored Bde (Col. Shmuel Gonen) leads | `[W1 §Northern (El Arish) Israeli division]` | |
| 08:15 | Sharon's independent tank battalion attacks Um Katef; halted by an unknown minefield (7 Centurions lost) | `[W3 §Battle]` | |
| "shortly before 9:00" | Amer cables Riad in Amman claiming success and ordering attack | `[W1 §Egyptian control of Jordanian forces]` | |
| 09:05 | First wave concluded | `[W29]` | |
| 09:30 | Second wave: 164 sorties; 107 Egyptian aircraft destroyed | `[W2]` | |
| 09:30 | Machine-gun exchanges begin in Jerusalem | `[W1 §Initial attack (West Bank)]` | |
| 10:00 | Jordanian shelling of Israel begins: 155 mm "Long Toms" fire on Tel Aviv suburbs and Ramat David airbase | `[W1]` | |
| 10:30 | Eshkol's message to Hussein via UN Gen. Odd Bull; Hussein replies "the die was cast" | `[W1 · SH 2000 pp. 243–244]` | |
| **11:15** | Jordanian 6,000-shell barrage on Israeli (West) Jerusalem | `[W1]` | |
| around midday | Iraqi Hunters attack Kfar Sirkin airfield; Jordanian Hunters hit Netanya (1 civilian killed) | `[W1]` | |
| 12:15 | Third IAF wave: 85 sorties v Egypt, 48 v Jordan, 67 v Syria, 1 v H-3 (Iraq) | `[W2]` | |
| "shortly before 12:30" | IAF strikes Jordan's two airbases: "all 21" Hunters, 6 transports, 2 helicopters destroyed | `[W1 · OR pp. 187–188]` | W2 says Jordan's air force destroyed "by the end of the third day" |
| 12:30 | 14th Armored Bde frontal attack at Um Katef, halted | `[W3]` | |
| ~noon (derived) | Tal's force reaches the Khan Yunis railway junction "in a little over four hours" | `[W1]` | derived time; say "by midday" |
| afternoon | Jordanian battalion occupies Government House (UN HQ) ridge; Israeli Jerusalem Brigade Battalion 161 (Lt-Col Asher Dreizin) retakes it; Jordanians fall back to Bethlehem | `[W1 §Jordanian battalion at Government House · OR pp. 191–192]` | **W1 says "By 6:30 am"**, impossible for an action that began after 11:15: a typo for p.m.? Lock 2 |
| afternoon | Rafah bypassed; Sheikh Zuweid attacked; by nightfall resistance mopped up | `[W1]` | |
| late afternoon | 79th Armored Bn charges through the Jiradi defile toward El Arish | `[W1 · OR p. 181]` | |
| late afternoon / night | Israeli offensive to encircle Jerusalem begins | `[W1 §Israeli invasion]` | |
| 16:00 / 18:00 | Sharon's tank battalion engaged in the dunes (16:00), reaches positions near Abu Ageila and Ruafa Dam (18:00) | `[W3]` | |
| by nightfall | Mandler's 8th Armored Bde takes Kuntilla | `[W1 · OR p. 202]` | |
| by sunset | Gaza: 11th Mech. Bde (Col. Yehuda Reshef) takes Ali Muntar ridge, beaten back from Gaza City | `[W1]` | |
| evening | IAF strikes Syrian airfields: Syria loses about two-thirds of its fighting strength | `[W1 §Syrian front 5–8 June]` | |
| **22:00** | **Um Katef**: barrage of "some 6,000 shells in less than 20 minutes"; infantry on the trenches, Col. Danny Matt's paratroopers by helicopter | `[W1 · Dunstan 2012 p. 125 (W1 flags the page); Stein 2013 p. 181]` | **W3: barrage 23:30–00:00, attack at 00:00** (W3 writes "5 June, at 00:00", meaning the night of 5–6 June). Show "night of 5–6 June" |
| night | Egyptian radio claims 70 Israeli planes shot down | `[W1]` | false claim, attributed |
| 5–8 Jun | Syrian artillery shells Galilee settlements; 12 Syrian jets attack, 3 shot down; 2 Lebanese Hunters, 1 shot down | `[W1 · Sachar 1976 p. 642; OR p. 237]` | |

### 6 June (Tuesday): breakthrough; Ammunition Hill; the retreat order
| Time | Event | Source | Disagreement |
|---|---|---|---|
| **02:30** | Paratroopers (3rd Coy, 66th Bn, 55th Para Bde) attack the Police Academy and **Ammunition Hill** | `[W4]` | W1: "four hours of heavy fighting" |
| 02:30 | Um Katef: one-third of the trenches cleared | `[W3]` | |
| 04:00 | Minefield gap cleared at Um Katef | `[W3]` | **W1: "After IDF engineers had cleared a path by 4:00 pm"**: 12 h apart |
| **06:30** | Ammunition Hill taken | `[W4]` | Givat HaMivtar holds out until the afternoon `[W4]` `[W1]` |
| 07:00 | Two-sided tank attack at Ruafa Dam (Centurions from the east, Super Shermans from the west) | `[W3]` | |
| **07:50 / 08:00** | **El Arish**: airport captured 07:50, city entered 08:00 | `[W1 · OR p. 202]` | |
| 10:00 | Egyptian command orders Jordanian forces back across the Jordan; afternoon, Hussein hears of UNSC Res. 233 and decides to hold | `[W1 · MU p. 139]` | |
| ~12:00 | **Abu Ageila road junction in Israeli hands** | `[W3]` | |
| midday | Riad's situation report to Nasser (quote §5) | `[W1 · MU p. 138]` | |
| day | Gaza City and the whole Strip taken (with 35th Para Bde, Col. Rafael Eitan) | `[W1]` (**"citation needed"**) | W12 lists Eitan with the 202nd Para Bde and Aharon Davidi with the 35th: Lock 2 |
| day | Paratroopers fight down Nablus Road; 71st Bn reaches Wadi Joz; Rockefeller Museum taken; 66th Bn links up with Mount Scopus | `[W1]` | |
| day | Harel Brigade: Tel al-Ful tank battle; Jordanian tanks retreat toward Jericho | `[W1]` | |
| day | Syrian probes at Tel Dan, Dan and She'ar Yashuv repulsed (20 soldiers and 7 tanks lost) | `[W1]` `[W6]` | |
| day | Jenin taken "after fierce fighting" after a dawn bombardment | `[W1 · OR p. 203]` | Day ambiguous in W1 (fight begins 5 June; "after sunrise") |
| **6 Jun** | **UNSC Resolution 233** calls for an immediate cessation of military activity | `[W19]` | |
| 6 Jun | Egypt closes the Suez Canal (until 5 June 1975) | `[W36]` | |
| **6 Jun** (hour not found) | **Amer orders all Sinai units to retreat** after hearing Abu-Ageila has fallen ("within a single day" `[W3]`; Nasser and Amer: "general retreat from the Sinai within 24 hours" `[W1 · Al-Ahram 2007]`) | `[W1]` `[W3]` `[W14]` `[W15]` | Hour not in our sources |
| before midnight | Yoffe's two reserve brigades take Bir Lahfan; Egyptian armoured counter-attack fought until morning | `[W1]` | W1 also credits Yoffe with "Abu Ageila … and Arish": overlaps Sharon and Tal |

### 7 June (Wednesday): Old City, Sharm el-Sheikh, West Bank
| Time | Event | Source | Disagreement |
|---|---|---|---|
| ~04:30 | Three Israeli missile boats fire on Egyptian shore batteries at Sharm el-Sheikh; airborne force diverted from al-Tur | `[W1 · OR p. 248]` | |
| morning | **Sharm el-Sheikh taken** (20 Egyptian soldiers killed, 8 captured); town "largely abandoned the day before" | `[W1 · OR p. 248]` | |
| **12:15** | Dayan announces the Straits of Tiran are an international waterway open to all ships | `[W1 · OR p. 248]` | |
| morning (hour not found) | **Old City of Jerusalem**: Dayan, told a UN ceasefire is near, decides without cabinet clearance to take it; paratroopers take Augusta Victoria; Gur's battalion breaks in; "little resistance"; no armour used | `[W1 · SH 2007 p. 244]` `[W26]` | **Hour of entry and of Gur's message not in our sources** (see §5.1) |
| 7 Jun | Bir Gifgafa airfield taken by Tal's 84th Division | `[W29]` | |
| 7 Jun | Bethlehem taken after a brief battle (~40 Jordanian soldiers killed) | `[W1]` `[W5]` | |
| by 15:00 | **Nablus** captured (Golani units with armour) | `[W30]` | W1: "one of Peled's brigades seized Nablus" |
| 7 Jun | Hebron taken "with no resistance" | `[W1]` | Day implied (after the Old City); Lock 2 |
| 7 Jun | Abdullah and Hussein (Allenby) bridges blown by Israeli sappers | `[W1]` `[W24]` | Day implied |
| **7 Jun** | **UNSC Resolution 234** demands a ceasefire by **20:00 GMT (22:00 Israel time)**; "Jordan, Israel, the United Arab Republic also accepted … on the condition of reciprocity" | `[W20]` `[TZ]` | W1 lead: "Egypt and Jordan agreed to a ceasefire on 8 June" |
| 7 Jun | Israeli Military Proclamation No. 2 sets up the military government of the West Bank | `[W1 · Weill 2007 p. 401]` | |
| by nightfall | Jordanian withdrawal across the river complete; "near total control of the West Bank by the evening of 7 June" | `[W1 §The West Bank]` | |
| 6–7 Jun | Israeli divisions race west to the Sinai passes; IAF attacks retreating columns (napalm used) | `[W1 §Next fighting days]` `[W2]` | |

### 8 June (Thursday): Suez Canal, USS *Liberty*
| Time | Event | Source | Disagreement |
|---|---|---|---|
| 8 Jun | Mandler's brigade pushes "elements of the Shazli Force and the Egyptian 6th Division straight into an ambush laid by Arik Sharon" at **Nakhl** | `[W34]` | |
| 8 Jun | Tal's division reaches **Qantara** on the canal and moves south; main force from Bir Gifgafa to the canal in the Ismailia sector | `[W32]` | |
| 6–8 Jun | Sharon via Nakhl to the **Mitla Pass**, joined by part of Yoffe's division; other units block the **Gidi Pass**; only Gidi was reached before the Egyptians | `[W1 §Next fighting days]` | Date of reaching each pass not stated |
| 8 Jun | Infantry sent to Ras Sudar: Israel "completed the capture of the Sinai" | `[W1]` | W1 lead: "by the fourth day … the entire Sinai Peninsula" |
| 12:05 | Israeli torpedo-boat Division 914 ordered toward El Arish after reports of shelling | `[W7]` | |
| 13:48 | Israeli navy requests fighter aircraft | `[W7]` | |
| ~14:00 | Two Mirage IIIs reach USS *Liberty*; chief air controller clears them to attack (W7 prints 13:57) | `[W7]` | W7's own sequence (13:57 clearance, ~14:00 arrival) |
| 14:20 | Israeli cease-fire order on the ship | `[W7]` | |
| **14:35** | Torpedo hits *Liberty* (12:35Z) | `[W7]` | CIA report: attack began 15:05 `[W7]` |
| ~16:00 | Israel informs the US embassy it had attacked a US ship by mistake | `[W7]` | |
| 16:40 | Israeli offer of help refused | `[W7]` | Ship's log: offer at 15:03 `[W7]` |
| 19:10 | Eshkol again tries to overcome Dayan's objections to a Golan attack | `[W6]` | |
| 8 Jun | IAF bombards Syrian positions on the Golan all day | `[W6]` | |
| 8 Jun (hour not found) | Egypt accepts the ceasefire | `[W1 lead]` | Lock 2: find the hour |

### 9 June (Friday): the Golan assault
| Time | Event | Source | Disagreement |
|---|---|---|---|
| **03:00** | Syria announces acceptance of the ceasefire | `[W1 · Lenczowski 1990]` | |
| 06:00 / 07:00 | Dayan orders the attack on Syria: 06:00 phone call to Elazar ("Can you attack? Then attack.") `[W6]`; "at 7 a.m. 'gave the order to go into action against Syria'" `[W1]` | | 1 h: show "early morning" |
| morning | IAF sorties "from Mount Hermon to Tawfiq" (about 400 tons of ordnance `[W6]`) | `[W1]` `[W6]` | |
| ~2 h after strikes (planned 11:30 `[W6]`) | **8th Armored Bde (Mandler) climbs from Givat HaEm**, sappers and 8 bulldozers ahead (5 hit) | `[W1]` `[W6]` | |
| ~3 h after the 8th Bde | **Golani Brigade** crosses at the same place to attack **Tel Faher** and Tel Azaziat | `[W6]` | |
| day | Qala, Za'ura, 'Ein Fit captured; Dardara and Tel Hillal (181st Bn) in the centre | `[W1 · OR pp. 281–283]` | |
| day | **Tel Faher**: "seven-hour battle" `[W1]`; "more than three hours" `[W6]` | | Show "hours" |
| 9 Jun | **UNSC Resolution 235**; Syria and Israel accept the same day | `[W21]` | |
| **9 Jun** | **Nasser on television: announces his resignation** (quote §5) | `[W15 · Aburish p. 262; Bidwell p. 276]` | Hour not found |
| evening | Four Israeli brigades on the plateau; Hermon/Banias and the Tawfiq–Customs House sector still Syrian | `[W1]` | |

### 10 June (Saturday): Quneitra, ceasefire
| Time | Event | Source | Disagreement |
|---|---|---|---|
| night 9–10 | Jalabina holds the 65th Para Bn for four hours; 8th Bde moves 6 mi to Wasit; at Banias, mortar fire after a minefield kills 16 Israeli soldiers | `[W1]` | |
| dawn | Eight Israeli brigades in the sector | `[W1]` | |
| 08:30 | Syrian units begin blowing up their bunkers and retreating | `[W1 · OR p. 295]` | |
| **08:45** (clock not stated) | **Syrian radio announces Quneitra has fallen**; a correction follows two hours later | `[W16 · Beattie & Pepper 2001 p. 146]` | Time magazine: "three hours before it actually capitulated" `[W1]` `[W16]` |
| **14:30** | Mandler's armoured brigade enters Quneitra, finds it deserted | `[W16]` | |
| 10 Jun | Golani Brigade captures Banias village | `[W31]` | |
| afternoon | Ceasefire agreed "later in the afternoon" | `[W16]` | |
| **16:30 GMT = 18:30 Israel time** | The time after which forward moves must be reversed (UNSC Res. 236, adopted 11 June) | `[W22]` `[TZ]` | Use as "ceasefire 18:30"; W1: "In some locations, Israeli troops advanced after an agreed-upon ceasefire" |
| 10 Jun | Photograph: Eshkol, Dayan and Elazar on the Golan, "last day of the Six Days War" | `[CM]` (GPO D327-056) | |
| **11 Jun** | Ceasefire signed; UNSC Res. 236 condemns violations | `[W1 lead]` `[W22]` `[W41]` | |

### Afterwards (for the closing)
- 10 Jun: Nasser retracts his resignation after mass demonstrations ("We are your soldiers, Gamal!") `[W15 · Aburish pp. 268–269]`.
- 17 Jun: last UNEF peacekeeper leaves `[W10]`; Amer relieved of all duties `[W14]`.
- 19 Jun: Israeli cabinet votes to return Sinai and the Golan for peace agreements `[W1 · HE]`. Sept.: Khartoum summit "no peace, no
  recognition and no negotiation" `[W1]`. 22 Nov: UNSC Resolution 242 `[W1]`.
- ~28 Jun: Rabin's Mount Scopus speech, "three weeks after the war ended" `[W1]`; Commons photo metadata dates it 28 June 1967 `[CM]`.

---

## 3. Strength and losses

### Totals, said who
| What | Figure | Who reports it | Tag |
|---|---|---|---|
| Israel, army strength incl. reserves | **264,000** | W1 cites Stone 2004 p. 217 | `[W1]` |
| " | "some 250,000 men" on full mobilisation, 25 brigades in six *ugdas* | W12 (uncited) | `[W12]` |
| Israel, aircraft | "nearly 200 operational jets" (all but 12 used) | W1 · OR p. 172 | `[W1]` |
| " | 250 combat aircraft | W2; infobox 250–300 (OR p. 171; Tucker 2015) | `[W2]` `[W1]` |
| Israel, tanks | 800 | W1 infobox (Tucker 2004 p. 176) | `[W1]` |
| Egypt, army | 160,000, of whom **~100,000 in Sinai**, 7 divisions, 950 tanks, 1,100 APCs, >1,000 guns | W1 · PO p. 59 | `[W1 §Armies]` |
| " | 210,000 official strength; ~100,000 in Sinai, ~50,000 in Yemen; 930 tanks | W12 (uncited) | `[W12]` |
| Egypt, aircraft | "about 420 combat aircraft" | W1 · OR p. 176 | `[W1]` |
| " | "nearly 500 combat aircraft" | W2 | `[W2]` |
| Jordan | 55,000 (11 brigades); **45,000 in the West Bank (9 brigades)**, 270 tanks, 200 guns; 24 Hunters | W1 · MU p. 42; Samuel Segev 1967 | `[W1 §Armies]` |
| Syria | **75,000** | W1 (Ehteshami & Hinnebusch 1997 p. 76) | `[W1]` |
| " | 63,000 | W12 (uncited) | `[W12]` |
| Iraq (in Jordan) | an infantry division and 100 tanks "readied near the Jordanian border" | W1 | `[W1]` |
| Israel v Jordan | "about 40,000 troops and 200 tanks (eight brigades)" | W1 · PO p. 294 | `[W1]` |
| Israel v Egypt | "around 70,000 men and 700 tanks" in three armoured divisions | W1 (**citation needed**) | `[W1]` |
| Territory taken | 70,000 km² | W1 infobox (Arnold 2016 p. 299) | `[W1]` |

### Casualties of the whole war (ranges as the sources give them)
| Side | Killed | Wounded | Captured | Aircraft lost | Tag |
|---|---|---|---|---|---|
| **Israel** | **776–983** | **4,517** | **15** | **46** `[W1 §Casualties]` `[W2]`; infobox 36–48; 19 of them on 5 June `[W1 · Long 1984 p. 19]` `[W2]` | `[W1 · GA 2000 p. 3; Israel MFA 2008]`; "roughly 700" `[B?]` |
| **Egypt** | **9,800–15,000 "killed or missing"** | not given | **4,338** | **338** `[W2]` (range **282–350**: OR p. 176 "282 out of 420"; Morris p. 318 "304 out of 419"; Tessler p. 396 "over 350") ; 100 pilots killed `[W1 · PO 2005 p. 474]` | `[W1 · El Gamasy 1993 p. 79; HE 1982 p. 165; Israel MFA 2004]`; "more than 11,000" casualties `[B?]` |
| **Jordan** | **696–700** | **2,500** | **533** | **21** (17 military, 1 helicopter, 3 passenger `[W1 §Casualties]`; 21 Hunters `[W2]`) | `[W1 · GA 2000 p. 3; Israel MFA 2004]`; "about 6,000" casualties `[B?]` (what is counted unknown) |
| **Syria** | **1,000–2,500** | not given | **367–591** | **61** `[W2]`; "close to 60" `[W1]`; "approximately 100 combat aircraft" by 10 June `[W2 §6–10 June]` | `[W1 · Churchill p. 189; Tucker 2010 p. 1198; Woolf 2012 p. 27]` |
| Iraq | 10 (Jordan front) | 30 | | 23 `[W2]` vs 9 `[W1 §Casualties]` | `[W5]` `[W2]` |
| Lebanon | | | | 1 | `[W1]` `[W2]` |
| All Arab air forces | | | | **452** destroyed, 79 in air combat `[W2]`; "about 450 … by noon" `[W2 lead]` | `[W2]` |

Other losses:
- Israeli civilians: **20 killed, over 1,000 wounded** in Jerusalem `[W1 · OR p. 187]`; 2 killed by Syrian shelling in the north `[W1]` (16
  wounded `[W6]`); 1 killed in Netanya `[W1]`.
- UNEF: **15 killed** (1 Brazilian, 14 Indian) and 17 wounded in three episodes of Israeli fire `[W10]` `[W1]` (UN report cited).
  W1 §Gaza also says "Twelve members of UNEF were also killed" on 5 June in Gaza (subset; uncited).
- USS *Liberty*: **34 killed, 171 wounded** `[W7]` `[W1]` (W23 says 174 wounded).
- Tanks: Israel 400 destroyed `[W1 · Zaloga 1981]` (infobox 100–400); Egypt "700 according to President Nasser" `[W1 · Dunstan 2009 p. 88]`
  vs "509" claimed by Israeli officials `[W1 · Aloni 2019 p. 92]`.
- Soviet marines: "According to some accounts" 17 dead, 34 wounded near Port Said `[W1]` (Ginor & Remez; **disputed**, do not use).
- Displacement: 280,000–325,000 Palestinians displaced from the West Bank and Gaza `[W1 lead]` (413,000 per UNRWA via Bowen, W1 infobox);
  80,000–110,000 Syrians fled the Golan `[W1 §Exodus]` ("over 100,000" `[W1 lead]`; 130,000 per Haaretz research `[W1]`).
- The front-by-front Israeli totals are **not in our sources**, except W5's "550 Israelis had been killed, and 2,400 wounded" on the Jordan
  front (**weak source**) and the 182 olive trees on Ammunition Hill "commemorating the 182 Israeli soldiers who died in the battle for
  Jerusalem" `[W4]`.

### Israeli formations
| Front | Formation | Commander(s) | Strength | Losses (battle figures) | Tags |
|---|---|---|---|---|---|
| Sinai (south command) | Southern Command | Brig. Gen. Yeshayahu Gavish | ~70,000 men, 700 tanks, 3 divisions | | `[W12]` `[W1]` |
| North Sinai / Rafah–El Arish | **84th Armored Division** (7th Armored Bde, Col. Shmuel Gonen; 60th Armored Bde, Col. Menachem Aviram; paratroop bde; Granit task force) | Maj. Gen. Israel Tal | **not found** ("three brigades" `[W1]`) | Jiradi: **66 dead, 93 wounded, 28 tanks** `[W1 · OR p. 181]`; Bir Gafgafa: 3 tanks, 8 half-tracks, 20 killed `[W1]` | `[W1]` `[W12]` |
| Centre Sinai | **31st Armored Division** (200th Bde, Col. Yissacher Shadmi; 520th Bde, Col. Elhanan Sela) | Brig. Gen. Avraham Yoffe | two reserve brigades, "each equipped with 100 tanks" | not given | `[W1]` `[W12]` |
| Abu-Ageila / Um Katef | **38th Armored Division** (14th Armored Bde, Col. Mordechai Zippori; 99th Infantry Bde, Col. Yekutiel Adam; 80th Para Bde, Col. Danny Matt) | Maj. Gen. **Ariel Sharon** | **about 14,000**, 150 tanks `[W1]` (citation needed) `[W3 · GA Key to the Sinai]` | **42 dead, 140 wounded** `[W1 · OR p. 201; Hammel p. 239]`; **40 KIA, 19 tanks** `[W3]` (Sharon biography site: "40 dead, and about 120 wounded"). Range **40–42 killed** | `[W1]` `[W3]` · **W33 calls it the "319th Division"** |
| Kuntilla / Nakhl | 8th Armored Bde | Col. Albert Mandler | not found | | `[W1]` `[W34]` |
| Gaza | 11th Mechanized Bde; 35th Para Bde from 6 June | Col. Yehuda Reshef; Col. Rafael Eitan (W1) | not found | "Some 70 Israelis were killed" (5 June) and "nearly half of all Israeli casualties on the southern front" `[W1]` (citation needed) | `[W1]` |
| Jerusalem / West Bank (Central Command) | Jerusalem (16th) Bde; Harel Mech. Bde (Col. Uri Ben-Ari); **55th Paratroopers Bde (Col. Mordechai "Motta" Gur)**; 4th Bde; 10th Armored Bde | Brig. Gen. **Uzi Narkiss** | part of ~40,000 v Jordan | **Ammunition Hill 36 killed** `[W1 · OR p. 222]` `[W4]`; Government House: all but 10 of Dreizin's soldiers casualties `[W1]`; Nablus Road ~30 casualties `[W1]`; Har Adar 2 dead `[W1]` | `[W1]` `[W12]` `[W35]` |
| Northern West Bank | Peled's division (three brigades) | Maj. Gen. Elad Peled | part of ~40,000 | not given | `[W1]` |
| Golan (Northern Command) | **8th Armored Bde** (Mandler; "only 33 serviceable" Shermans `[W6]`), **Golani Bde** (Col. Yonah Efrat), Peled's brigade, others; 4 brigades on 9 June, 8 by dawn 10 June | Brig. Gen. **David Elazar** | not found | **Tel Faher: 31 dead, 82 wounded** `[W1 · OR p. 283]` vs **34 killed, 113 wounded of 260** `[W6 · Shlomo Mann p. 26]`; Lt-Col Moshe "Musa" Klein (battalion cdr) **killed** at Tel Faher `[W6]` `[W1]`; Banias minefield 16 killed, 4 wounded `[W1]` | `[W1]` `[W6]` `[W12]` |
| Air force | IAF | Maj. Gen. Mordechai Hod | ~200–250 combat aircraft | 46 aircraft, 24 pilots killed `[W2]` | `[W2]` |

Command: Defence Minister Moshe Dayan; Chief of Staff Lt-Gen Yitzhak Rabin; PM Levi Eshkol `[W1]` `[W12]`.

### Egyptian formations (Sinai Front Command, Gen. Abd el-Mohsen Murtagi; field commander Lt-Gen Salah el-Din Mohsen `[W12]`)
| Formation | Commander | Sector | Strength | Losses (battle figures) | Tags |
|---|---|---|---|---|---|
| Whole Sinai force | C-in-C Field Marshal **Abdel Hakim Amer** (ordered the retreat 6 June; relieved 17 June) | Sinai | **~100,000**, 7 divisions + 4 indep. inf. + 4 indep. armoured bdes (W1 §Armies) vs "four armored, two infantry, and one mechanized" (W1 §Gaza and Sinai: internal disagreement) | 9,800–15,000 killed or missing (whole war) | `[W1]` `[W14]` |
| 7th Infantry Division | Maj. Gen. Abd el-Aziz Soliman | Rafah (W12) | not found | Rafah–Khan Yunis fight: "some 2,000 casualties and lost 40 tanks" `[W1 · OR p. 180]` | `[W12]` |
| 112th Infantry Bde | | Jiradi defile | | "heavy casualties and tank losses" | `[W1]` |
| **2nd Infantry Division** (12th Inf. Bde at Um Katef; 10th at Kusseima; 6th Tank Rgt, 66 T-34/85; 22 SU-100) | Maj. Gen. Sa'adi Naguib ("actually absent" `[W1]`) | Abu-Ageila / Um Katef | **~16,000** `[W1]` (citation needed) vs **~8,000** `[W3 · GA Key to the Sinai]`; 90 T-34s `[W1]` vs 66 `[W3]` | **"about 2,000 casualties"** `[W1 · OR p. 201]` vs **"2,000 killed and 60 tanks lost"** `[W3]`; tank fight: 40 Egyptian tanks `[W1]` | `[W1]` `[W3]` |
| 3rd Inf. Div.; 4th Armored Div. (Maj. Gen. Sidki el-Ghoul); 6th Mech. Div. (Maj. Gen. Abd el-Kader Hassan); Task Force Shazli (Maj. Gen. Saad el-Shazly) | as listed | central/southern Sinai; 4th Armored near Bir Gifgafa `[W29]` | not found | Riad (diplomat) quoted: "10,000 men were killed in a day" in the passes `[W1]` (attributed claim) | `[W12]` `[W29]` `[W34]` |
| 20th PLA Division | Maj. Gen. Mohammed Abd el-Moneim Hasni | Gaza | not found | not found | `[W12]` |
| Sharm el-Sheikh garrison | | | | 20 killed, 8 captured `[W1 · OR p. 248]` | |
| Egyptian commandos in the West Bank | | toward Ramla and Hatzor | 600 | "Some 450" killed `[W1 · OR p. 203]` | |

### Jordanian formations (Western Command; Chief of Staff Amer Khammash; under Egyptian Gen. Abdul Munim Riad from 1 June)
| Formation | Sector | Strength | Losses | Tags |
|---|---|---|---|---|
| Nine brigades in the West Bank (incl. 40th and 60th Armored; 25th, 27th "Imam Ali", 29th "Hittin") | West Bank | 45,000, 270 tanks | 696–700 killed, 2,500 wounded, 533 captured (whole war) | `[W1]` `[W12]` |
| Company of El-Hussein Regt (No. 2) | Ammunition Hill | 150 | **71 killed** `[W1 · OR p. 222]` `[W4]` | `[W4]` |
| Battalion at Government House | Jerusalem south | 1 bn | ~100 casualties | `[W1]` |
| Nablus Road defenders | Jerusalem | | 45 dead, 142 wounded | `[W1]` |
| 12th Armored Bn; 25th Inf. Bde | Jenin | | 12 tanks destroyed `[W1 · OR p. 203]`; 10 dead, 250 wounded | `[W1]` |
| 40th Armored Bde | from Damia Bridge south | | "Dozens of tanks" hit from the air | `[W1]` |
| Bethlehem defenders | | | ~40 dead | `[W1]` `[W5]` |

### Syrian formations (Defence Minister Hafez al-Assad; Chief of Staff Ahmad Suwaydani `[W12]`)
| Formation | Sector | Strength | Losses | Tags |
|---|---|---|---|---|
| 12th, 35th, 42nd "Group Brigades" (8 brigades on the lines + 4 reserve bdes) | Golan | 75,000 `[W1]` / 63,000 `[W12]`; "about 75,000 men grouped in nine brigades" `[W1 §Golan]` | 1,000–2,500 killed, 367–591 captured (whole war) | `[W1]` `[W12]` |
| Company of 187th Inf. Bn | Tel Faher | 1 coy | **62 dead, 20 captured** `[W1]` `[W6]` | |
| 8th Brigade (cdr Ibrahim Isma'il Khahya) | north of Quneitra | | retreated after the radio announcement (quote §5) | `[W16 · OR p. 301]` |

### Suggested figure counts (**1 figure = 5,000 men**; all "about", rounded down)
Why 5,000: the war has 465,000 soldiers on all sides (W1 infobox · HE 1984 p. 149) and the film's busiest wide shot shows Egypt's
~100,000 in Sinai against ~70,000 Israelis. At 2,000 that would be 85 figures in one frame (fails the phone rule); at 10,000 Sharon's
division (~14,000) becomes 1 figure and Jordan's front only 4. At 5,000 the Sinai shot is 34 figures and each front stays readable.
Brigade-sized fights (Ammunition Hill, Tel Faher, Government House) are below the scale: show them with callouts and markers, not
figures. Alternative for the Jerusalem and Golan close-ups: `meta.unit_label` "1 figure = 1 brigade" (as used in Kargil).

| Formation | Basis | Figures |
|---|---|---|
| Egypt, Sinai (all) | ~100,000 `[W1 · PO p. 59]` | 20 (split per division **not sourced**: draw as one block or mark illustrative) |
| Egypt, 2nd Inf. Div. at Um Katef | 8,000–16,000 `[W3]` `[W1]` | 1–3 → use **1** (lower figure, rounded down) or show without count |
| Israel, Sinai (three divisions + brigades) | ~70,000 `[W1]` (citation needed) | 14 |
| of which Sharon's 38th Div. | ~14,000 `[W1]` `[W3]` | 2 |
| Tal's 84th and Yoffe's 31st | **no sourced strength**; remainder of 70,000 ≈ 56,000 | 11 together, **illustrative** split 6 / 5 |
| Jordan, West Bank | 45,000 `[W1]` | 9 |
| Israel v Jordan (Central + Northern Command) | ~40,000 `[W1 · PO p. 294]` | 8 |
| Iraq in Jordan | not given in men | 0 (callout only) |
| Syria, Golan | 63,000–75,000 `[W12]` `[W1]` | **12** (lower figure) |
| Israel, Golan | 4 → 8 brigades `[W1]`; men not given | **not sourced**: use "1 figure = 1 brigade" in Golan beats, or no count |

Losses at this scale: Egypt 9,800–15,000 killed or missing = 1–3 figures; Israel 776–983 = 0; Jordan ~700 = 0; Syria 1,000–2,500 = 0.
Use `hide_losses` on most beats and a per-country counter only with ranges (see §9).

---

## 4. Key moments by front (one line each, for captions)

**Air (5 June)**
- 07:45: nearly 200 Israeli jets hit Egypt's airfields at once, low over the sea under the radar `[W1]` `[W2]`.
- Runway-cratering bombs strand surviving aircraft; El Arish runway spared for later Israeli use `[W1]` `[W2]`.
- By the end of 5 June: Egyptian, Jordanian and much of the Syrian air force destroyed, "most of them on the ground" `[W1]` `[W2]`.

**Egypt / Sinai / Gaza**
- Rafah Gap: Tal's 7th Armored Brigade breaks through at Rafah and Khan Yunis `[W1]`.
- Jiradi defile: the pass changes hands several times before Israeli tanks reach El Arish `[W1]`.
- Um Katef: night assault with flashlights coloured per battalion, 6,000-shell barrage, paratroopers by helicopter `[W1]` `[W3]`.
- Gaza: Ali Muntar ridge on 5 June, Gaza City on 6 June `[W1]`.
- Amer's retreat order (6 June) turns withdrawal into rout; columns caught in the Mitla and Gidi passes `[W1]` `[W3]` `[W14]`.
- Sharm el-Sheikh taken 7 June; Straits of Tiran declared open 12:15 `[W1]`.
- 8 June: Israeli forces on the Suez Canal from Qantara to the Ismailia sector; Ras Sudar `[W1]` `[W32]`.

**Jordan / West Bank / Jerusalem**
- 5 June 11:15: Jordanian barrage on West Jerusalem; Government House ridge fought over `[W1]`.
- Night 5–6 June: paratroopers cross near the Mandelbaum Gate; Ammunition Hill falls at 06:30 after hand-to-hand trench fighting `[W1]` `[W4]`.
- Mount Scopus enclave relieved; Old City encircled; Latrun taken `[W1]`.
- 7 June: paratroopers enter the Old City; the Western Wall reached `[W1]` `[W13]` `[W25]`.
- 7 June: Bethlehem, Nablus, Hebron; Jordan's army back across the river by nightfall `[W1]` `[W30]`.

**Syria / Golan**
- 5–8 June: Syrian guns shell Galilee settlements; Israeli leaders debate attacking `[W1]` `[W6]`.
- 9 June: tanks and bulldozers climb the escarpment from Givat HaEm under fire `[W1]` `[W6]`.
- Tel Faher: Golani infantry take the fortified hill hand-to-hand `[W1]` `[W6]`.
- 10 June: Syrian radio announces Quneitra's fall before it happens; the army withdraws `[W16]`.
- 10 June: Quneitra entered at 14:30; Banias taken; the line later called the Purple Line `[W16]` `[W31]` `[W27]`.

**At sea**
- 8 June: USS *Liberty* attacked by Israeli aircraft and torpedo boats off Sinai; 34 killed (see §5 and §9 for both positions) `[W7]`.

---

## 5. Quotes (verbatim as the sources print them)

1. **Col. Mordechai "Motta" Gur, 55th Paratroopers Brigade** (said, over the army radio network, 7 June 1967, after his paratroopers
   reached the Temple Mount): **"The Temple Mount is in our hands!"** (Hebrew: הר הבית בידינו, *Har HaBayit BeYadeinu*) `[W13]`.
   W13 describes it as "Gur's audio recording in the communication networks". **Not in our sources: the exact hour, and to whom the
   transmission was addressed.** W25 lists an external recording, "Historic Live Broadcast on Voice of Israel Radio, June 7th, 1967"
   (not opened). Lock 2: confirm the hour and recipient from Oren 2002 or the IDF archive before captioning a time.
2. **Gamal Abdel Nasser** (said, televised address to Egypt, 9 June 1967, announcing his resignation; English translation as printed
   by W15): "We cannot hide from ourselves the fact that we have met with a grave setback [naksa] in the last few days" `[W15 · Aburish
   2004 p. 262; Bidwell 1998 p. 276 (for the broadcast)]`. W15 gives no citation for the translation itself.
3. **Nasser** (said, public speech, 26 May 1967; as quoted in W18): "If Israel embarks on, an aggression against Syria or Egypt, the battle
   against Israel will be a general one and not confined to one spot on the Syrian or Egyptian borders. The battle will be a general one
   and our basic objective will be to destroy Israel." `[W18]` (W1 lead prints a shorter, differently worded version: Lock 2 pick one
   and source it.)
4. **Nasser** (said, press conference with Egyptian Air Force officers at Bir Gifgafa, 22 May 1967): "We are now on the verge of a
   confrontation with Israel", and "If the Jews threaten us war? I say to them "Welcome, we are ready for war!"" `[W29 · Gat 2005]`.
5. **King Hussein to PM Eshkol** (reply to Eshkol's message passed via UN Gen. Odd Bull, 5 June 1967, after 10:30; fragment): "the die
   was cast" `[W1 · SH 2000 pp. 243–244]`.
6. **Gen. Abdul Munim Riad to Nasser** (wrote, situation report sent at Nasser's request, midday 6 June 1967) `[W1 · MU p. 138]`:
   > "The situation on the West Bank is rapidly deteriorating. A concentrated attack has been launched on all axes, together with heavy
   > fire, day and night. Jordanian, Syrian and Iraqi air forces in position H3 have been virtually destroyed. Upon consultation with
   > King Hussein I have been asked to convey to you the following choices: 1. A political decision to cease fighting to be imposed by a
   > third party (the USA, the Soviet Union or the Security Council). 2. To vacate the West Bank tonight. 3. To go on fighting for one
   > more day, resulting in the isolation and destruction of the entire Jordanian Army. King Hussein has asked me to refer this matter to
   > you for an immediate reply."
7. **Col. Shmuel Gonen, 7th Armored Brigade** (said, "later telling reporters"; date not given): "we left many of our dead soldiers in
   Rafah and many burnt-out tanks." `[W1 · OR p. 180]`
8. **Yossi Peled, company commander** (said; **later recollection**, date not given), on El Arish, 6 June: "Al-Arish was totally quiet,
   desolate. Suddenly, the city turned into a madhouse. Shots came at us from every alley, every corner, every window and house."
   `[W1 · OR p. 202]`
9. **Moshe Dayan to Brig. Gen. David Elazar** (said, by telephone, 06:00 on 9 June 1967): "Can you attack? Then attack." `[W6]`
   (W6 gives no inline page; W1 has the order at 07:00 instead. Lock 2.)
10. **Col. Albert Mandler, 8th Armored Brigade** (said; **later recollection**) on the Golan, 9 June: "the Syrians fought well and
    bloodied us. We beat them only by crushing them under our treads and by blasting them with our cannons at very short range, from
    100 to 500 meters." `[W1 · OR pp. 281–282]`
11. **Syrian voices.** Capt. Ahmad Khalili (Syrian officer at Tel Faher; **later recollection**): "It was one of our most fortified
    positions. It placed the Israelis directly in our crosshairs." `[W6]` (no page given). Post-war Syrian army report (wrote): "Our
    forces did not go on the offensive either because they did not arrive or were not wholly prepared or because they could not find
    shelter from the enemy's aircraft. The reserves could not withstand the air attacks; they dispersed after their morale plummeted."
    `[W1 · OR, section "Damascus and Jerusalem"]`. Syrian 8th Brigade commander Ibrahim Isma'il Khahya (said; **later account**), 10 June:
    "We received orders to block the roads leading to Quneitra. But then the fall of the city was announced and that caused many of my
    soldiers to leave the front and run back to Syria while the roads were still open. They piled onto vehicles. It further crushed our
    morale. I retreated before I ever saw an enemy soldier." `[W16 · OR p. 301]`
12. **Gen. Uzi Narkiss, Central Command** (said or wrote; **later recollection**, date not given) `[W1 · SH 2007 p. 246]`: "First, the
    Israeli government had no intention of capturing the West Bank. On the contrary, it was opposed to it. Second, there was not any
    provocation on the part of the IDF. Third, the rein was only loosened when a real threat to Jerusalem's security emerged. This is
    truly how things happened on June 5, although it is difficult to believe. The result was something that no one had planned."
13. **Yitzhak Rabin** (said, accepting an honorary degree from the Hebrew University on Mount Scopus, "three weeks after the war ended";
    28 June 1967 per Commons photo metadata, not verified) `[W1 · Sachar 1976 p. 660]`: "Our airmen, who struck the enemies' planes so
    accurately that no one in the world understands how it was done and people seek technological explanations or secret weapons; our
    armoured troops who beat the enemy even when their equipment was inferior to his; …" (W1 prints a longer passage with two "…" cuts).
14. **Rabin** (said, address to the Knesset, 29 May 1995: **a recollection 28 years later**) on the paratroopers at the Western Wall:
    "There was one moment in the Six-Day War which symbolized the great victory: that was the moment in which the first paratroopers—under
    Gur's command—reached the stones of the Western Wall, feeling the emotion of the place; there never was, and never will be, another
    moment like it. …" `[W25 · Israel MFA]`
15. **President Lyndon B. Johnson** (said, address to the State Department's Foreign Policy Conference for Educators, 19 June 1967):
    "If a single act of folly was more responsible for this explosion than any other, it was the arbitrary and dangerous announced decision
    that the Straits of Tiran would be closed. The right of innocent, maritime passage must be preserved for all nations." `[W1]` `[W9]`
16. ***Time* magazine** (wrote, 1 September 1967) on Quneitra: "In an effort to pressure the United Nations into enforcing a ceasefire,
    Damascus Radio undercut its own army by broadcasting the fall of the city of Quneitra three hours before it actually capitulated."
    `[W1]` `[W16]` (W16 prints "El Quneitra").

Do not use: Dayan's "What is this? The Vatican?" (W23: "In one recollection", sourced to 2014/2017 newspapers); the 10,000-a-day figure
for the passes except as Mahmoud Riad's attributed claim `[W1]`; Egyptian radio's "70 planes" except as a false claim `[W1]`.

---

## 6. Coordinate table (`[lon, lat]`)

All points are **Wikipedia coordinates `[WC]`, not yet snapped to OpenStreetMap**: Overpass, Nominatim and Photon were unreachable from
this session (proxy refusal). Lock 2 must snap each one in OSM. "coarse" = the source gives 2 decimals or fewer (±1 km or worse).
"approx." = caption point, not the exact feature. "(battle art.)" = the point of the battle article, not of a settlement.

**Cities and capitals**
| Place | [lon, lat] | Note |
|---|---|---|
| Tel Aviv | [34.7800, 32.0800] | coarse |
| Jerusalem (city) | [35.2256, 31.7789] | |
| Cairo | [31.2358, 30.0444] | |
| Amman | [35.9328, 31.9497] | |
| Damascus | [36.3094, 33.5131] | |
| Netanya | [34.8567, 32.3286] | Jordanian Hunter strike 5 June |
| Afula | [35.2881, 32.6064] | |
| Eilat | [34.9517, 29.5569] | |
| Aqaba | [35.0056, 29.5319] | |

**Sinai and Gaza**
| Place | [lon, lat] | Note |
|---|---|---|
| Rafah | [34.2586, 31.2725] | |
| Khan Yunis | [34.3031, 31.3444] | |
| Gaza City | [34.4597, 31.5075] | |
| Nahal Oz (kibbutz) | [34.4972, 31.4725] | Tal's crossing point `[W1]` |
| Kissufim | [34.3994, 31.3742] | |
| Nirim | [34.3958, 31.3350] | |
| Sheikh Zuweid | [34.1106, 31.2119] | from `{{coord|31|12|43|N|34|6|38|E}}` |
| El Arish (town) | [33.8034, 31.1321] | |
| El Arish airfield | [33.8191, 31.0379] | |
| Jiradi defile | not placed | between Sheikh Zuweid and El Arish `[W1]`; no coordinate in our sources |
| Abu Ageila (village/junction) | [34.1177, 30.8431] | |
| Um Katef (Battle of Abu-Ageila point) | [34.2558, 30.8389] | (battle art.) **approx.**: ~13 km east of Abu Ageila, consistent with "Um-Katef plateau … east of Abu-Ageila" `[W3]` |
| Kusseima | not placed | |
| Bir Lahfan | not placed | |
| Jebel Libni | not placed | |
| Bir Gifgafa airfield (Refidim; today "Bardawil International Airport") | [33.1542, 30.4072] | `[W29]` |
| Bir Tamada | not placed | Amer's destination 5 June `[W1]` |
| Bir Hasana | [33.7800, 30.4670] | **approx.**, coarse (point of a WWI raid article) |
| Kuntilla | [34.4281, 30.1861] | **approx.**: point of Kuntillet Ajrud archaeological site, near the border post |
| Nakhl (Nekhel) | [33.7500, 29.9000] | coarse |
| Mitla Pass | [32.8834, 30.0146] | |
| Gidi Pass | [33.1667, 30.2167] | coarse |
| El Qantara | [32.3125, 30.8556] | |
| Ismailia | [32.2667, 30.5833] | coarse |
| Suez | [32.5500, 29.9667] | coarse |
| Port Said | [32.3061, 31.2625] | |
| Port Fuad | [32.3167, 31.2500] | coarse |
| Ras Sudar | [32.7056, 29.5917] | |
| El Tor (al-Tur) | [33.6222, 28.2417] | |
| Sharm el-Sheikh | [34.3275, 27.9150] | |
| Straits of Tiran (label) | [34.4653, 28.0039] | |
| Tiran Island | [34.5619, 27.9567] | |
| USS *Liberty* attack position | [33.3800, 31.3900] | coarse: W7 point; W1 "13 nautical miles … off Arish" vs W7 "about 25.5 nautical miles … northwest" of Arish. **approx.** |
| Suez Canal (label) | [32.3442, 30.7050] | |
| Gulf of Aqaba (label) | [34.7500, 28.7500] | coarse |

**Egyptian airfields** (our sources **name only Bir Gifgafa, El Arish, Almaza, Bir Tamada and Kibrit as struck or used on 5 June**; W2
says 11 airfields in the first wave and 18 disabled overall without naming them. The brief's list (Cairo West, Inshas, Abu Suweir, Fayid,
Beni Suef, Luxor …) is **not confirmed by any source we read**: Lock 2 must source each before it is drawn as a target.)
| Airfield | [lon, lat] | Note |
|---|---|---|
| Bir Gifgafa | [33.1542, 30.4072] | struck 07:45 `[W29]` |
| El Arish | [33.8191, 31.0379] | runway spared `[W1]` |
| Almaza | [31.3597, 30.0944] | Amer's departure `[W1]` |
| Kibrit (Kabrit) | [32.4900, 30.2458] | "attacked by the Israeli Air Force" in 1967 `[W37]` |
| Cairo West | [30.9167, 30.1167] | coarse; **target not sourced** |
| Inshas (town) | [31.4583, 30.3811] | **approx.** (town, not the airbase); target not sourced |
| Abu Suweir | [32.0958, 30.5722] | target not sourced |
| Fayid | [32.2697, 30.3303] | target not sourced |
| Beni Suef | [31.0158, 29.2119] | target not sourced |
| Luxor airport | [32.7064, 25.6708] | from `{{coord|25|40|15|N|32|42|23|E}}`; target not sourced |
| Hurghada airport | [33.7992, 27.1781] | target not sourced |
| Mansoura (air battle article point) | [31.3839, 31.0408] | **approx.**; target not sourced |
| Bilbeis (town) | [31.5667, 30.4167] | **approx.**, coarse; target not sourced |

**Israeli airbases**
| Airbase | [lon, lat] | Note |
|---|---|---|
| Hatzor | [34.7272, 31.7625] | first formation took off here 07:14 `[W29]` |
| Tel Nof (Ekron) | [34.8218, 31.8395] | |
| Ramat David | [35.1833, 32.6667] | coarse; shelled from Jenin area `[W1]` |
| Hatzerim | [34.6626, 31.2334] | |
| Kfar Sirkin (village) | [34.9236, 32.0767] | **approx.** (village point); Iraqi Hunter attack `[W1]` |
| Sde Dov | [34.7794, 32.1108] | from `{{coord}}` |
| Megiddo airfield | [35.2288, 32.5973] | Iraqi Tu-16 shot down near it `[W1]` |
| Negev Nuclear Research Center | [35.1445, 31.0013] | Israeli jet shot down by own Hawk `[W1]` |

**Jordanian, Syrian and Iraqi airfields**
| Airbase | [lon, lat] | Note |
|---|---|---|
| Mafraq (King Hussein Air Base) | [36.2592, 32.3564] | attacked 1967 `[W38]` |
| Amman (Marka) airport | [35.9914, 31.9725] | W1: "Jordan's two airbases" unnamed: **Lock 2 confirm Mafraq + Amman** |
| H-3 (Iraq) | [39.7439, 32.9294] | raided 5, 6, 7 June `[W1]` |
| Mezzeh (Damascus) | [36.2233, 33.4778] | Syrian targets not named in our sources |
| Al-Dumayr | [36.7489, 33.6097] | not named in our sources |
| Ajloun radar | [35.7517, 32.3325] | **approx.** (town); radar destroyed `[W1]` |

**Jerusalem**
| Place | [lon, lat] | Note |
|---|---|---|
| Old City | [35.2342, 31.7767] | |
| Temple Mount | [35.2358, 31.7781] | |
| Western Wall | [35.2345, 31.7767] | |
| Lions' Gate | [35.2369, 31.7808] | |
| Ammunition Hill | [35.2281, 31.7994] | (battle art.) |
| Givat HaMivtar | [35.2313, 31.8031] | |
| Mandelbaum Gate | [35.2268, 31.7875] | |
| Rockefeller Museum | [35.2361, 31.7842] | |
| Augusta Victoria | [35.2492, 31.7867] | |
| Mount Scopus | [35.2442, 31.7925] | Israeli enclave 1949–67 `[W39]` |
| Government House (Armon HaNatziv) | [35.2350, 31.7500] | **approx.**, coarse: point of the East Talpiot article; the building itself not placed |
| Ramat Rachel | [35.2189, 31.7400] | |
| Abu Tor | [35.2326, 31.7636] | |

**West Bank**
| Place | [lon, lat] | Note |
|---|---|---|
| Latrun | [34.9814, 31.8319] | |
| Ramallah | [35.2044, 31.9050] | **approx.**: the Ramallah article has no coordinate; point of an article located in the city |
| Beit Horon | [35.1286, 31.8767] | |
| Jenin | [35.3000, 32.4611] | |
| Nablus | [35.2608, 32.2211] | |
| Qalqilya | [34.9686, 32.1903] | |
| Tulkarm | [35.0267, 32.3125] | |
| Hebron | [35.0969, 31.5286] | |
| Bethlehem | [35.2064, 31.7044] | |
| Gush Etzion | [35.1208, 31.6578] | |
| Jericho | [35.4600, 31.8561] | |
| Allenby (King Hussein) Bridge | [35.5408, 31.8742] | blown 7 June `[W1]` |
| Damia Bridge | [35.5353, 32.1028] | 40th Armored Bde route `[W1]` |
| Tel al-Ful | not placed | |

**Golan and the north**
| Place | [lon, lat] | Note |
|---|---|---|
| Givat HaEm | [35.6586, 33.2117] | 8th Bde start line `[W1]` |
| Kfar Szold | [35.6575, 33.1953] | 8th Bde assembly `[W6]` |
| Tel Faher | [35.6922, 33.2244] | (battle art.) |
| Tel Azaziat | [35.6669, 33.2256] | |
| Za'ura | [35.7099, 33.2188] | |
| 'Ein Fit | [35.7042, 33.2239] | |
| Banias | [35.6944, 33.2486] | |
| Mas'ade | [35.7575, 33.2331] | |
| Quneitra | [35.8239, 33.1256] | |
| Mount Hermon (summit) | [35.8575, 33.4161] | |
| Dan (kibbutz) | [35.6531, 33.2403] | Syrian probe 6 June |
| She'ar Yashuv | [35.6467, 33.2264] | Syrian probe 6 June |
| Gadot | [35.6172, 33.0181] | "Customs House road (opposite Gadot)" `[W6]` |
| Bnot Ya'akov Bridge | [35.6286, 33.0142] | |
| Sea of Galilee (label) | [35.5833, 32.8333] | coarse |
| Jordan River (label) | [35.6194, 33.1875] | approx.: article point; place the label on the OSM river |
| Qala, Sir al-Dib, Dardara, Tel Hillal, Jalabina, Wasit, Mansura, Tawfiq, Darbashiya | not placed | named in W1/W6; no coordinates found |

Not placed (no coordinates in our sources): Bir Lahfan, Jebel Libni, Bir Tamada, Kusseima, Jiradi, Ruafa Dam, Ali Muntar ridge, Tel al-Ful,
Government House building, the Golan strongpoints above, Wasit, Customs House. Take these from OSM in Lock 2 or leave them off the map.

---

## 7. Lines and areas (only with a source)

**Pre-war lines.** The 1949 Armistice Demarcation Lines ("Green Line", named for the green ink of the armistice maps) were "the de facto
borders of the State of Israel from 1949 until the Six-Day War" `[W28]`. Mount Scopus was "an internationally protected exclave of
Israel within Jordan" `[W39]`; Latrun was Jordanian "at the edge of a no man's land" `[W40]`.

**Natural Earth check `[NE]` (v5.1.1, 10m).** `admin_0_disputed_areas` has these polygons in the region (modern definitions):
| NE polygon | Area (km², equal-area) | Use for 1967? |
|---|---|---|
| Gaza | 339 | **Yes**, with "modern borders": its outline is the 1949 line, which is also the pre-war Egyptian-held strip. |
| West Bank | 5,735 | **Yes, but merge** with "East Jerusalem" (67 km²), "No Man's Land (Fort Latrun)" (51) and "No Man's Land (Jerusalem)" (3): together 5,855 km² = the area east of the 1949 line. Exclude NE's separate "Mount Scopus" polygon, which **was Israeli-held in 1967**. |
| East Jerusalem | 67 | Use for the Old City/East Jerusalem highlight (Ammunition Hill and the Old City fall inside it). |
| Golan Heights | 1,194 | **Only approximately.** This is the area Israel holds since the **1974** disengagement, not the 1967 conquest: Quneitra and the area returned in 1974 lie in NE's separate "UNDOF Zone" (265 km²). Golan Heights + UNDOF Zone = 1,459 km² approximates the 1967 Purple Line area. **NE has no 1967 Purple Line**; its Syria–Israel line is "Ceasefire Lines 1974". Disclose as approximate. |
| Shebaa Farms | 18 | Do not use (not part of the 1967 narrative in our sources). |

Natural Earth has **no Sinai polygon** distinct from Egypt: the Sinai highlight must be a sourced area (e.g. Egypt east of the Suez Canal
and the Gulf of Suez, from NE coast/land) disclosed as "Sinai Peninsula, approximate". NE `boundary_lines_land` gives the modern
Israel–Egypt, Israel–Jordan and Israel–Lebanon lines and the West Bank/Gaza lines (feature class "Disputed (please verify)").

**Held ground at the end of each day (words only; draw only what is named).**
- **5 June:** Israeli forces at Rafah and the Khan Yunis junction, through the Jiradi defile to the outskirts of El Arish `[W1]`; Kuntilla
  `[W1]`; Ali Muntar ridge above Gaza City, not the city `[W1]`; Um Katef under assault `[W1]` `[W3]`. Jerusalem: Government House ridge
  retaken by Israel `[W1]`. Air: Egyptian and Jordanian air forces destroyed; Syria lost about two-thirds `[W1]`.
- **6 June:** El Arish, the Gaza Strip, the Abu Ageila junction (~12:00) and Bir Lahfan taken `[W1]` `[W3]`. Jerusalem: Police Academy,
  Ammunition Hill, link to Mount Scopus, American Colony, Rockefeller Museum, Abu Tor; Old City cut off, not entered `[W1]`. Latrun and
  Jenin taken; Harel reaches Ramallah "by the evening" `[W1]` (day of Ramallah and Latrun ambiguous in W1: Lock 2).
- **7 June:** Old City, Bethlehem, Nablus, Hebron; "near total control of the West Bank by the evening of 7 June"; Jordan River bridges
  blown `[W1]` `[W30]`. Sinai: Sharm el-Sheikh and Bir Gifgafa taken; Israeli divisions moving on the passes `[W1]` `[W29]`.
- **8 June:** Suez Canal reached at Qantara and the Ismailia sector; Ras Sudar; "completed the capture of the Sinai" `[W1]` `[W32]`.
- **9 June:** Golan bridgehead "five mile wide … between Zaura and Qela", "no deeper than 8 miles" `[W6]`; Hermon, Banias and the
  Tawfiq–Customs House sector still Syrian `[W1]`.
- **10 June (18:30):** Quneitra and Banias taken; the line "later became the ceasefire line known as the 'Purple Line'" `[W1]` `[W27]`
  `[W16]` `[W31]`.

**Water features.** Suez Canal, Gulf of Aqaba, Gulf of Suez, Jordan River, Sea of Galilee, Dead Sea: from Natural Earth / OSM
(modern courses). The Jordan is the line Jordan's army withdrew across on 7 June `[W1]`.

**Roads (named in sources; geometry still to trace from OSM or a period map).** Northern Sinai coast road Rafah–El Arish–Qantara ("the
shortest of three main routes" `[W1]`); central route through Abu Ageila `[W3]`; Nakhl–Mitla route `[W1]`; Jerusalem–Ramallah road
`[W1]`; Nablus Road and Salah al-Din Street (Jerusalem) `[W1]`; Quneitra–Damascus road `[W16]`; Customs House road (Golan) `[W1]` `[W6]`.
No geometry is drawn yet.

---

## 8. Images and licences (final picks at the end of the table notes; licence = the template on the Commons file page, read 6 Dec 2026 `[CM]`)

Usable on a monetised channel only if PD, CC0, CC BY, or a PD template with a stated basis. **Excluded: CC BY-SA** (most IDF Spokesperson's
Unit uploads, many GPO Flickr uploads, the National Photo Collection items uploaded as CC BY-SA 4.0), NC, unknown, AI, colourised.

| Person | Candidate file (Commons) | Licence as stated | Basis / note |
|---|---|---|---|
| Moshe Dayan | `File:Moshe Dayan and Richard Nixon.jpg` (22 Jun 1967, Ilan Bruner, GPO) | **PD-Israel** (+ GPO Israel-image) | Israeli photo older than 50 years. Crop to Dayan. |
| Moshe Dayan | `File:Moshe Dayan 1967.jpg` (with Maj. J. Thomas Pearlman, 1967) | **PD-US-no notice** (OTRS ticket) | fallback |
| Moshe Dayan, Levi Eshkol, David Elazar | `File:אשכול דיין ודדו ב-10 ביוני 1967.jpg` (GPO D327-056, Eli Nissan, 10 Jun 1967, on the Golan) | **PD-Israel** | Good for the Golan beat |
| Yitzhak Rabin | `File:Yitzhak Rabin meets George T. Washington from Liberia (cropped).jpg` (14 May 1967, Moshe Milner, GPO) | **PD-Israel** | |
| Yitzhak Rabin | `File:Yitzhak Rabin and Danny Kaye (1967 - D809-119).jpg` (27 Jul 1967, Ilan Bruner) | **PD-Israel** | fallback |
| Gamal Abdel Nasser | `File:Official Portrait - Gamal Abdel Nasser.jpg` (1964) | **PD-EG** | source given as a Pinterest pin: weak provenance, Lock 2 |
| Gamal Abdel Nasser | `File:Nasser portrait2.jpg` (1968, Bibliotheca Alexandrina / Nasser Archive) | **PD-Egypt** | better provenance |
| Nasser, Hussein, Amer | `File:Nasser, Hussein and Amer before signing Egyptian-Jordanian defense pact.jpg` (30 May 1967) | **PD-Egypt** | for the 30 May beat |
| King Hussein | `File:King-Hussein-bin-Talal-al-Hashemi-of-Jordan-during-a-press-conference-352047190422.jpg` (Amman, June 1967) | **PD-Jordan** | source "IMS Vintage Photos" (a dealer): Lock 2 check the PD-Jordan basis |
| King Hussein | `File:King Hussein in uniform in 1965.jpg` (Royal Hashemite Court) | **PD-Jordan** + PD-1996 | small (253×330) |
| Abdel Hakim Amer | `File:Abdel Hakim Amer, 1955.jpg` (Bibliotheca Alexandrina) | **PD-Egypt** | |
| Mordechai Gur | `File:Mordechai Gur (997009327010205171).jpg` (Boris Carmi, 1970, National Library of Israel, Meitar collection) | **CC BY 4.0** | credit "Boris Carmi / Meitar Collection / National Library of Israel, CC BY 4.0"; note any crop/greyscale in the credit. Both other Gur portraits are CC BY-SA (excluded). |
| Ariel Sharon (with Begin and Yoffe) | `File:D705-051 Begin, Sharon. Yoffe.jpg` (1967, Moshe Milner, GPO) | **PD-Israel** | 1967 Sinai |
| Levi Eshkol | `File:Levi Eshko portrait 1964.jpg` (Fritz Cohen, GPO) | **PD-Israel** | or `File:John Lyng & Levi Eshkol.jpg` (10 Apr 1967), PD-Israel |

Excluded on sight: `File:Moshe Dayan, Chief of General Staff.jpg` (CC BY-SA 3.0); `File:Mordechai Gur, Chief of General Staff.jpg` (CC BY-SA
3.0); the GPO "Dayan, Rabin, Narkiss in the Old City, 7 June 1967" Flickr upload (CC BY-SA 3.0); the GPO Rabin Mount Scopus photo (CC BY-SA
4.0); David Rubinger's paratroopers at the Western Wall (not checked; assume restricted). Record the final choice per portrait here
before use. "PD-Israel" relies on Israeli law for photographs taken before 2008 (50 years from creation): Lock 2 re-read the template text.

**Final picks (6 Dec 2026).** Used: Nasser = `File:Nasser portrait2.jpg` (PD-Egypt, Commons extmetadata "Public domain", 1968), cropped square to `portraits/nasser.jpg`. **Not downloaded:** Hussein, Dayan, Amer, Gur: Wikimedia's servers refused the cloud session's downloads under their robot policy, so these cards are left out of the build (the renderer skips a card whose file is missing). If the owner saves the files above into `portraits/` (`hussein.jpg`, `dayan.jpg`, `amer.jpg`, `gur.jpg`), the cards return on the next build of those beats.

**Map data.** Natural Earth (public domain): coasts, `admin_0_boundary_lines_land`, `admin_0_disputed_areas` (modern borders); OSM (ODbL,
"© OpenStreetMap contributors"). Satellite: outside NAIP, so NASA GIBS (public domain) or Copernicus Sentinel-2 with "contains modified
Copernicus Sentinel data <year>"; **never EOX Sentinel-2 cloudless**.

---

## 9. Draft `meta.loss_note` points
- Times are Israel time (UTC+2), as most sources give them; Egypt and Syria were one hour ahead (UTC+3). Several times are approximate and
  sources differ (e.g. the Um Katef assault 22:00 or midnight; Dayan's Golan order 06:00 or 07:00; Tel Faher "seven hours" or "more than
  three").
- War totals are ranges from Wikipedia's cited sources: Israel 776–983 killed and 4,517 wounded; Egypt 9,800–15,000 killed or missing and
  4,338 captured; Jordan about 700 killed and 2,500 wounded; Syria 1,000–2,500 killed. Arab losses are estimates and differ widely between
  sources.
- Aircraft destroyed: Egypt 338 (other estimates 282–350); all Arab air forces about 450; Israel 46 in the war, 19 on the first day.
- Soldier figures: 1 figure = about 5,000 men, rounded down; the split between Israel's Sinai divisions other than Sharon's, and the Syrian
  and Israeli strengths on the Golan, are illustrative.
- Arrows show the direction of moves, not exact routes; airfield strike arrows start from nominal points.
- The USS *Liberty* was attacked by Israeli aircraft and torpedo boats on 8 June; 34 crew were killed. Israel and the US government
  concluded it was a case of mistaken identity; some US officials and survivors maintain it was deliberate.
- The Syrian radio time for the premature Quneitra announcement (08:45) may be Syrian time.
- Territory shading uses Natural Earth's modern outlines of Gaza, the West Bank and East Jerusalem (which follow the 1949 lines) and an
  approximate Golan area; the 1967 ceasefire line on the Golan differs from today's line.
- Map: modern coastline and borders (Natural Earth, OpenStreetMap); satellite imagery shows the modern landscape (credit the imagery).

## 10. Open questions for Lock 2
1. **Britannica not read** (HTTP 403). Read "Six-Day War" in a browser and tag the totals; the search summary's "Jordan about 6,000" and
   "Egypt more than 11,000" must be checked for what they count.
2. **No primary or academic page verified** (archive.org, un.org, history.state.gov blocked). Check at least Oren 2002 (times: 07:45, Old
   City entry and Gur's message, Ammunition Hill, Golan), Pollack 2004 (strengths), Mutawi 2002 (Jordanian side), and the UN SG UNEF report.
3. **Gur's "The Temple Mount is in our hands"**: exact hour and recipient (Narkiss? the brigade net?), and whether "broadcast" or recorded.
4. **Old City entry time** on 7 June; Hebron and Jericho dates; whether Latrun and Ramallah fell on 5–6 or 6 June.
5. **Ceasefire acceptance hours**: Jordan (7 June, Res. 234 at 20:00 GMT) vs W1 lead "8 June"; Egypt's acceptance hour on 8 June; Syria
   accepted 03:00 9 June (W1) yet the war ran to 18:30 on 10 June (Res. 236 16:30 GMT). Show both acceptance and effective times.
6. Government House battle: W1 "By 6:30 am" (impossible order of events). Find the real time.
7. Um Katef: 22:00 barrage (W1) vs 23:30–00:00 (W3); minefield gap 04:00 (W3) vs 16:00 (W1); Egyptian strength 16,000 (W1, uncited) vs 8,000
   (W3, Gawrych); Israeli losses 40 vs 42 killed; Egyptian "2,000 casualties" (W1) vs "2,000 killed" (W3).
8. Sharon's division number: 38th (W3, W12) vs 319th (W33). Eitan's brigade: 35th (W1) vs 202nd (W12).
9. Tel Faher: 31 dead + 82 wounded (W1 · Oren) vs 34 killed + 113 wounded of 260 (W6 · Mann).
10. Egyptian divisions: "four infantry, two armored and one mechanized" vs "four armored, two infantry, and one mechanized" (both in W1).
11. Amer's withdrawal order: hour on 6 June; whether Nasser shared it (W1 says "decided together").
12. Iraqi aircraft lost: 23 (W2) vs 9 (W1). Syrian aircraft: 61 vs "approximately 100".
13. Egyptian airfields struck on 5 June: only Bir Gifgafa, El Arish, Kibrit named in our sources (plus Almaza and Bir Tamada as Amer's
    route). Source the rest (Cairo West, Inshas, Abu Suweir, Fayid, Beni Suef, Luxor …) before drawing strikes on them. Name Jordan's
    "two airbases" (Mafraq and Amman?).
14. Snap every coordinate to OSM (OSM services were unreachable here); place Bir Lahfan, Jebel Libni, Bir Tamada, Kusseima, Jiradi, Ruafa Dam,
    Government House, Tel al-Ful and the Golan strongpoints, or leave them off.
15. *Liberty* position: 13 nmi (W1) vs 25.5 nmi (W7) from El Arish; use W7's point as approximate.
16. W5 ("Jordanian campaign") puts the Jordan front after the Sinai and gives 550 Israeli killed on that front: not supported elsewhere;
    do not use without a second source.
17. Re-read each portrait's licence template text (PD-Israel, PD-Egypt, PD-Jordan bases) and record the final picks in §8.
18. Pre-1970 time-zone data: confirm Egypt and Syria on UTC+3 in June 1967 from a period source before saying so on screen.
