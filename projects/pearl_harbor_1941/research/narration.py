"""The narration, scene by scene: the owner's script (research/owner_script.md) with the fact fixes the owner
approved on 11 Dec 2026, split into the film's scenes. Used by build_story.py (story.json) and voice_script.py
(the AI Studio recording script). Words are the owner's; only the approved fixes below change them.

Approved fixes (FACTS.md, "Fixes to the owner's script"):
  F1  "George Elliot" -> "George Elliott" (NPS, Wikipedia: Pvt. George E. Elliott Jr.)
  F2  battleships "five sunk, three damaged" -> four sank, Nevada beached and settled, three damaged
  F3  civilians "Of the 68 civilians killed" -> at least 49 (NPS) and possibly 68 (other counts); scene 5 keeps the
      2,403 total, which counts 68 civilians, and says so
  F4  "expansion into the Dutch East Indies followed in January 1942" -> first landings there in January 1942,
      as its own sentence so the map can show it as a separate phase
  F5  "roughly 18 months of oil reserves" -> "perhaps 18 months to two years" (sources: less than two years;
      owner's choice, 11 Dec 2026)
  Kept: 64 Japanese dead (55 airmen + 9 midget-submarine crew); some counts give about 129-130 (disclosed in
      meta.loss_note; owner's choice, 11 Dec 2026)
"""

HOOK = (
    "On December 7, 1941, the United States suffered a devastating military surprise. "
    "At Pearl Harbor, Hawaii, American battleships were burning. Aircraft lay destroyed across military airfields. "
    "Sailors fought to escape damaged vessels while rescue crews searched for survivors. "
    "In total, the attack killed 2,403 Americans."
)

# (key, narration). Keys name the scene in build_story.py; order is the film's order.
SCENES = [
    # SCENE 1 - THE SHOCK
    ("why", "But why did Japan choose to strike Pearl Harbor? What did its leaders hope to achieve? And how could an "
            "attack that inflicted such enormous damage ultimately fail to secure Japan's strategic objectives?"),
    ("answers", "The answers lie in Japan's struggle for resources, America's failure to prepare adequately, and a "
                "fundamental miscalculation about the war that would follow."),
    # SCENE 2 - JAPAN'S STRATEGIC GAMBLE
    ("china", "Japan had been fighting a prolonged war in China since 1937. Its military expansion placed enormous "
              "pressure on the country's access to fuel and industrial resources."),
    ("resources", "Southeast Asia offered what Japan needed: oil, rubber and other strategic materials. But expansion "
                  "into the region threatened the interests of Britain, the Netherlands and the United States."),
    ("indochina", "The crisis intensified in July 1941, when Japan occupied southern French Indochina. The United States "
                  "responded by freezing Japanese assets and imposing an oil embargo."),
    ("embargo", "Britain and the Dutch government-in-exile also joined the financial and economic restrictions, cutting "
                "off Japan's access to vital oil supplies."),
    ("reserves", "Japan had perhaps 18 months to two years of oil reserves. Its military faced a narrowing window to secure "
                 "alternative supplies before fuel shortages threatened its ability to continue the war."),
    ("yamamoto", "Admiral Isoroku Yamamoto, commander-in-chief of Japan's Combined Fleet, understood the danger of a "
                 "prolonged war against American industrial power."),
    ("strategy", "Japan's leadership therefore pursued a high-risk strategy. It intended to secure resource-rich "
                 "territories across Southeast Asia while weakening the military power that might prevent those "
                 "conquests."),
    ("calculation", "Pearl Harbor was central to that calculation. Japan hoped to damage the American Pacific Fleet "
                    "badly enough to delay effective American intervention."),
    ("assumption", "The plan depended on one enormous assumption: that a sudden military disaster would make the United "
                   "States less willing or less able to fight a long war."),
    # SCENE 3 - THE WARNING THAT WAS MISUNDERSTOOD
    ("warnings", "The United States had reasons to expect trouble with Japan. Diplomatic relations had deteriorated, "
                 "intelligence services had intercepted important Japanese diplomatic communications, and American "
                 "military leaders had received warnings that war was possible."),
    ("intercepts", "But those intercepted messages did not provide an explicit warning that Pearl Harbor was the "
                   "target. They were diplomatic communications, not Japanese naval operational orders."),
    ("sabotage", "On Oahu, preparations reflected competing fears. American commanders were concerned about sabotage, "
                 "so aircraft at several airfields were parked close together to make them easier to guard. That "
                 "arrangement created a serious vulnerability to an external attack."),
    ("radar", "There was also a warning from the island's radar network. Radar operators George Elliott and Joseph "
              "Lockard detected a large approaching aircraft formation."),
    ("tyler", "They reported what they saw to Lieutenant Kermit Tyler, who assumed the radar return represented an "
              "expected arrival of American B-17 bombers. The warning was therefore not treated as evidence of an "
              "imminent attack."),
    ("unprepared", "The radar operators had done their job. The failure came in interpreting and responding to the "
                   "information. The danger had been discussed. The warning signs existed. But the American forces at "
                   "Pearl Harbor were not prepared for what was about to happen."),
    # SCENE 4 - PEARL HARBOR UNDER ATTACK
    ("assault", "The Japanese assault was a large, coordinated carrier-based operation involving approximately 353 "
                "aircraft."),
    ("waves", "It was organized in two broad attack waves. The first inflicted catastrophic damage on the American "
              "fleet and air installations. The second added to the destruction while American defenses were becoming "
              "more active."),
    ("shallow", "The shallow waters of Pearl Harbor made the operation particularly challenging. Japanese planners had "
                "adapted their aerial torpedoes for use in a harbor where conventional torpedoes could sink too deeply. "
                "They also prepared armor-piercing bombs capable of penetrating the protective decks of major ships."),
    ("arizona", "At Battleship Row, the USS Arizona suffered a catastrophic explosion. Its forward ammunition magazines "
                "detonated, destroying much of the ship and killing 1,177 members of its crew."),
    ("oklahoma", "The USS Oklahoma capsized. Its overturned hull trapped sailors inside. A total of 429 sailors and "
                 "Marines died."),
    ("nevada", "The USS Nevada was the only American battleship to get underway during the attack. Its crew "
               "deliberately grounded the damaged ship to prevent it from blocking the harbor channel and to preserve "
               "the vessel from sinking in deeper water."),
    ("airfields", "The destruction extended beyond the battleships. American aircraft were destroyed or damaged across "
                  "Oahu's military airfields. Fires, wreckage and casualties overwhelmed the island's military "
                  "facilities."),
    ("civilians", "Civilians were also caught in the disaster. At least 49 civilians were killed, and possibly 68. Most "    # F3
                  "died from American anti-aircraft shells that failed to detonate properly and fell into Honolulu."),
    ("struck", "The attack had struck the fleet, the airfields and the people of Oahu with devastating consequences."),
    # SCENE 5 - THE HUMAN AND MILITARY COST
    ("toll", "The American death toll reached 2,403, a count that includes 68 civilians. Another 1,178 people were "     # F3
             "wounded."),
    ("losses", "The United States lost 188 aircraft, with another 159 damaged. Four battleships sank. A fifth, Nevada, "   # F2
               "was beached and settled in shallow water, and three more were damaged. Other vessels and military "
               "installations were also hit."),
    ("japan_losses", "Japan's losses were much smaller, but they were not negligible. Sixty-four Japanese personnel were "
                     "killed: 55 airmen and nine members of the midget-submarine crews. One submarine crewman, Ensign "
                     "Kazuo Sakamaki, was captured. Japan lost 29 aircraft and all five midget submarines."),
    ("balance", "The immediate military balance was unmistakable. Japan had inflicted far greater losses on the United "
                "States. But the figures alone did not reveal the full strategic outcome. Important facilities remained "
                "available, and the American capacity to rebuild had not disappeared."),
    # SCENE 6 - WHAT JAPAN LEFT BEHIND: WHAT SURVIVED
    ("carriers", "Several of America's most valuable naval assets were absent from Pearl Harbor. The aircraft carriers "
                 "USS Enterprise, USS Lexington and USS Saratoga were not in the harbor during the attack. Enterprise "
                 "and Lexington were involved in aircraft-ferrying missions in the Pacific, while Saratoga was on the "
                 "American West Coast."),
    ("carrier_age", "Their survival mattered enormously. Aircraft carriers were becoming central to modern naval warfare. "
                    "Their ability to project air power across vast ocean distances would shape the Pacific conflict."),
    ("infrastructure", "The attack had also left essential infrastructure intact. The naval shipyard, repair facilities, "
                       "submarine base and major fuel-storage installations survived. The tank farms held more than "
                       "four million barrels of fuel oil, preserving a vital logistical resource for the Pacific Fleet."),
    ("nagumo", "Japanese commander Vice Admiral Chuichi Nagumo faced a difficult decision about continuing the "
               "operation. The element of surprise had disappeared, American defenses were more active, and the "
               "location of the American carriers was uncertain."),
    ("withdrew", "Further operations could risk Japan's irreplaceable carriers against an unseen American counterstrike. "
                 "Nagumo withdrew. The surviving American infrastructure and carriers would become critical advantages "
                 "in the months ahead."),
    # SCENE 6 - THE FLEET RECOVERED
    ("recovered", "The battleships left behind in Pearl Harbor were not all permanent losses. Six of the eight American "
                  "battleships eventually returned to service."),
    ("salvaged", "The USS Nevada, after being deliberately grounded and later sunk in shallow water, was raised and "
                 "repaired. The USS California and USS West Virginia were also salvaged and restored. Pennsylvania, "
                 "Tennessee and Maryland returned to service after repairs."),
    ("lost_ships", "The USS Arizona and USS Oklahoma never returned to the fleet. Arizona remained a permanent wreck, "
                   "while Oklahoma was raised but not rebuilt. The former battleship USS Utah also remained a permanent "
                   "loss."),
    ("wallin", "Captain Homer N. Wallin became one of the leading figures in the salvage operation. His crews worked "
               "through hazardous conditions to inspect damaged hulls, remove wreckage, seal flooded compartments and "
               "prepare vessels for recovery."),
    ("rebuild", "This was an extraordinary engineering effort. The recovery could not bring back the dead. But it "
                "restored a substantial part of the American battleship force. Japan had damaged the fleet. It had not "
                "eliminated America's ability to rebuild it."),
    # SCENE 7 - THE GAMBLE THAT FAILED
    ("offensive", "Pearl Harbor was one part of a coordinated Japanese offensive across the Pacific and Southeast Asia. "
                  "Japanese forces immediately struck American and British positions."),
    ("dei", "Japan's first landings in the Dutch East Indies followed in January 1942."),                                   # F4
    ("opinion", "The attack on Hawaii transformed American public opinion. Before Pearl Harbor, the United States was "
                "divided over direct entry into the war. Afterward, the political situation changed dramatically."),
    ("congress", "President Franklin D. Roosevelt asked Congress to declare war on Japan. The declaration was approved on "
                 "December 8, 1941. Germany and Italy declared war on the United States three days later."),
    ("weakness", "Japan had achieved a devastating opening victory. But its strategy depended on preventing American "
                 "power from becoming decisive. That was the gamble's fatal weakness."),
    ("retained", "The United States retained its industrial capacity, important naval infrastructure and surviving "
                 "carriers. Its damaged battleships could be salvaged, its forces rebuilt, and its economy mobilized for "
                 "a prolonged conflict."),
    ("failed", "Yamamoto's gamble had bought Japan time. It had not removed the power that would eventually confront it. "
               "That calculation failed."),
]

# Scenes after which the narrator takes an extra breath (deaths, turning points)
HEAVY = {"arizona", "oklahoma", "civilians", "toll", "withdrew", "rebuild", "failed"}
