# content.py — Saturday 5 December 2026, stage 2 (update pass).
# Structured content for THE DAY'S WORLD, news-image-20261205.
# All facts verified against primary wires / official sources; the
# sourcing record lives in ../SOURCES.md (stage 1) plus the stage-2
# handover notes. Numbers below are the day's CLOSES and final
# outcomes, not stage 1's intraday figures.

PAPER_NAME = "THE DAY'S WORLD"
DATE_LINE = "SATURDAY 5 DECEMBER 2026"
SUBHEAD = ("Hostages executed at Reko Diq and the mine shut - a U.S. pilot "
           "safe as claims clash over his downed jet - the Army's first "
           "execution since 1961")

# THE DAY IN NUMBERS — (figure, caption, story number it belongs to)
NUMBERS = [
    ("16", "KILLED AT REKO DIQ, 8 OF THEM EXECUTED HOSTAGES", 1),
    ("$40,833", "BITCOIN'S SATURDAY LOW (CLOSED $43,018)", 4),
    ("$4.37BN", "CRYPTO LIQUIDATIONS ON SATURDAY", 4),
    ("3", "WORLD RECORDS IN BEIJING'S SHORT-COURSE FINALS", 8),
    ("65 YEARS", "SINCE THE LAST U.S. MILITARY EXECUTION", 3),
    ("55.6%", "BARROW'S SHARE OF GAMBIA'S COUNT SO FAR", 6),
]

# UTC TIMELINE — (time label, text, story number on the page)
TIMELINE = [
    ("05:49 UTC", "M6.1 QUAKE, E. PACIFIC RISE", 13),
    ("AFTERNOON", "3 WORLD RECORDS IN BEIJING", 8),
    ("17:00 GMT", "GAMBIA POLLS CLOSE", 6),
    ("19:17 UTC", "HASAN PRONOUNCED DEAD", 3),
    ("21:00 UTC", "SPACEX LAUNCHES NROL-132", 21),
    ("NIGHT", "REKO DIQ OPERATION ENDS", 1),
]

# Featured stories. scene kinds: blast, air, fort, chart, nightdam,
# split, sea, pool, rain, ballot, factory, clinic, quake.
# pin: (lon, lat, expect) with expect in {"land", "edge", "sea"}.
FEATURED = [
    dict(no=1, region="ASIA", category="ATTACK", certainty="REPORTED",
         headline="HOSTAGES EXECUTED AT REKO DIQ; MINE SHUT AS ARMY ENDS SIEGE",
         deck=("Militants executed 8 hostages - 5 Pakistani, 2 South African, "
               "1 Australian - before troops killed 7 attackers."),
         why=("WHY IT MATTERS: the rest were freed and 1,000+ evacuated, but "
              "Barrick has halted all work at the giant copper-gold project."),
         banner="16 DEAD - ALL HOSTAGES FREED",
         source="Reuters - Al Jazeera",
         scene="blast", base="light",
         pin=(62.4, 29.0, "land"),
         figs=["16", "8", "1,000+"]),
    dict(no=2, region="MIDDLE EAST", category="AIR CRASH", certainty="REPORTED",
         headline="PILOT SAFE AS U.S. AND IRAN TRADE CLAIMS OVER DOWNED F-16",
         deck=("CENTCOM confirms the pilot was rescued after Thursday's crash "
               "near Hormuz. Washington suspects an Iranian missile."),
         why=("WHY IT MATTERS: Tehran claims U.S. friendly fire and U.S. intel "
              "sees no Iranian attack sign - no account is verified."),
         banner="PILOT RESCUED - CAUSE DISPUTED",
         source="CENTCOM - Reuters - CNN",
         scene="air", base="light",
         pin=(56.3, 26.6, "edge"),
         figs=["F-16"]),
    dict(no=3, region="N. AMERICA", category="EXECUTION", certainty="OFFICIAL",
         headline="ARMY EXECUTES FORT HOOD GUNMAN; FIRST MILITARY EXECUTION SINCE 1961",
         deck=("A 14-soldier firing squad shot Nidal Hasan at 13:14 CST; he "
               "was pronounced dead at 13:17, with no last words."),
         why=("WHY IT MATTERS: Hasan killed 13 at the base in 2009; it is the "
              "first military execution in 65 years."),
         banner="FIRST FIRING SQUAD SINCE 1945",
         source="U.S. Army - AP",
         scene="fort", base="dark",
         pin=(-97.8, 31.1, "land"),
         figs=["1961", "13:17", "13"]),
    dict(no=4, region="WORLD", category="MARKETS", certainty="CONFIRMED",
         headline="BITCOIN DIVES TO $40,833, THEN CLAWS BACK TO $43,018",
         deck=("Lowest since January. Ether closed $1,328, -6.1%. "
               "Liquidations hit $4.37bn in a day."),
         why=None,
         banner="$4.37BN LIQUIDATED IN A DAY",
         source="CoinGecko - CoinGlass via AFP",
         scene="chart", base="light",
         pin=(-30.0, 32.0, "sea"),
         figs=["$40,833", "$43,018", "$4.37bn", "-6.1%"],
         chart=[("FRI EVE", 48234), ("SAT LOW", 40833), ("SAT CLOSE", 43018)],
         chart_unit="BTC, $"),
    dict(no=5, region="EUROPE", category="WAR", certainty="REPORTED",
         headline="RUSSIA'S NIGHT BARRAGE HITS KANIV DAM",
         deck=("5 dead, 40 hurt. Kyiv says all 25 cruise missiles were "
               "downed; 123 drones also flew. Kaniv dam hit."),
         why=None,
         banner="25 MISSILES - 123 DRONES",
         source="Reuters - Ukrainian officials",
         scene="nightdam", base="dark",
         pin=(31.5, 49.7, "land"),
         figs=["25", "123", "5"]),
    dict(no=6, region="AFRICA", category="ELECTION", certainty="OFFICIAL",
         headline="BARROW LEADS GAMBIA COUNT ON 21 OF 53 SHEETS",
         deck=("IEC sheets give Barrow 110,759 votes (55.6%) to Darboe's "
               "55,547 (27.9%); 32 still to come."),
         why=None,
         banner="55.6% BARROW - 21/53 DECLARED",
         source="IEC count - Reuters",
         scene="split", base="light",
         pin=(-16.6, 13.5, "land"),
         figs=["110,759", "55.6%", "55,547", "27.9%"],
         split=[("BARROW 55.6", 55.6), ("DARBOE 27.9", 27.9), ("OTHERS 16.5", 16.5)]),
    dict(no=7, region="MIDDLE EAST", category="SHIPPING", certainty="REPORTED",
         headline="TANKER ABLAZE AFTER PROJECTILE HIT OFF FUJAIRAH",
         deck=("UKMTO says a projectile hit the tanker Desh Viraat off "
               "Fujairah; all 33 crew safe."),
         why=None,
         banner="33 CREW SAFE - FIRE ABOARD",
         source="UKMTO - Reuters",
         scene="sea", base="light",
         pin=(56.3, 25.1, "land"),
         figs=["33"]),
    dict(no=8, region="ASIA", category="SWIMMING", certainty="OFFICIAL",
         headline="THREE WORLD RECORDS FALL IN BEIJING FINALS",
         deck=("Marchand's 400 medley in 3:52.23, Douglas's 50 freestyle in "
               "22.65 and a U.S. mixed relay in 3:24.88."),
         why=None,
         banner="3 WORLD RECORDS IN ONE NIGHT",
         source="World Aquatics - Reuters",
         scene="pool", base="light",
         pin=(116.4, 39.9, "land"),
         figs=["3:52.23", "22.65", "3:24.88"]),
    dict(no=9, region="MIDDLE EAST", category="DISASTER", certainty="REPORTED",
         headline="RAIN FLOODS 12 MORE GAZA TENT CAMPS",
         deck=("Overnight rain inundated 12 camps, Gaza officials say; the UN "
               "counts 2,800+ shelters damaged."),
         why=None,
         banner="12 CAMPS FLOODED OVERNIGHT",
         source="Gaza Media Office - UN via AP",
         scene="rain", base="dark",
         pin=(34.3, 31.4, "land"),
         figs=["12", "2,800+"]),
    dict(no=10, region="OCEANIA", category="ELECTION", certainty="OFFICIAL",
         headline="RECOUNT CONFIRMS LABOUR HOLDS WAIRARAPA",
         deck=("The judicial recount lifts McAnulty to 19,863 votes and "
               "confirms Labour's win, the Commission said."),
         why=None,
         banner="19,863 VOTES - LABOUR HOLDS",
         source="Electoral Commission via Reuters",
         scene="ballot", base="light",
         pin=(175.6, -41.0, "land"),
         figs=["19,863"]),
    dict(no=11, region="EUROPE", category="LABOUR", certainty="CONFIRMED",
         headline="MERCEDES DEAL SAVES GERMAN PLANTS",
         deck=("Closures avoided; over 7bn euros will be invested. Workers "
               "give 2.5 unpaid hours a week."),
         why=None,
         banner="NO CLOSURES - WEEKS OF STRIKES END",
         source="Reuters",
         scene="factory", base="light",
         pin=(9.2, 48.8, "land"),
         figs=["7bn"]),
    dict(no=12, region="LATIN AMERICA", category="HEALTH", certainty="OFFICIAL",
         headline="LULA'S SKIN-CANCER LESION REMOVED",
         deck=("Surgeons in Sao Paulo also operated on both lower eyelids. "
               "No complications; back at work Monday."),
         why=None,
         banner="NO COMPLICATIONS - BACK MONDAY",
         source="Reuters",
         scene="clinic", base="light",
         pin=(-46.6, -23.6, "land"),
         figs=[]),
    dict(no=13, region="WORLD", category="EARTHQUAKE", certainty="OFFICIAL",
         headline="M6.1 QUAKE ON THE EAST PACIFIC RISE",
         deck=("USGS puts it at 05:49 UTC, 10 km deep, on the remote "
               "southern East Pacific Rise. Green alert."),
         why=None,
         banner="M6.1 - 05:49 UTC - GREEN ALERT",
         source="USGS",
         scene="quake", base="dark",
         pin=(-108.0, -54.0, "sea"),
         figs=["M6.1", "05:49 UTC", "10 km"]),
]

# ALSO briefs — (number, macro region, certainty, text, source)
BRIEFS = [
    (14, "ASIA", "REPORTED", "China coast guard water-cannons a Philippine patrol vessel in the South China Sea", "Reuters"),
    (15, "MIDDLE EAST", "REPORTED", "Hezbollah's Qassem calls protests in Lebanon; 80+ soldiers and police hurt", "Reuters"),
    (16, "MIDDLE EAST", "REPORTED", "Blasts rock Sanaa after Houthi strike on Farasan port; coalition downs drones", "Al Jazeera"),
    (17, "MIDDLE EAST", "CONFIRMED", "Coalition downs a Houthi missile and drone aimed at Riyadh early Saturday", "Reuters"),
    (18, "N. AMERICA", "REPORTED", "FAA ground-stop fallout: 5,900 U.S. flights cancelled Saturday, 7,000 delayed", "AP"),
    (19, "EUROPE", "REPORTED", "MI6 chief warns on AI at Doha; big tech backs the King's AI principles", "Reuters"),
    (20, "EUROPE", "REPORTED", "Putin to skip the Miami G20; Lavrov will lead Russia's delegation", "TASS"),
    (21, "WORLD", "OFFICIAL", "SpaceX launches the NROL-132 spy-satellite mission, 21:00 UTC", "SpaceX - NRO"),
    (22, "MIDDLE EAST", "OFFICIAL", "Hadjar takes his first F1 pole in Abu Dhabi qualifying; race Sunday", "Formula 1"),
    (23, "OCEANIA", "CONFIRMED", "Sydney Sixers win the WBBL final by one wicket, one ball to spare", "WBBL"),
    (24, "EUROPE", "CONFIRMED", "Chelsea 3-0 Liverpool; Man Utd 3-1 Coventry; Barcelona 4-1 Celta", "Reuters"),
    (25, "N. AMERICA", "OFFICIAL", "Canada's women beat Jamaica 3-1 to win the Concacaf title", "Concacaf"),
    (26, "N. AMERICA", "CONFIRMED", "Georgia beats Texas 34-17 in the SEC title game", "AP"),
    (27, "ASIA", "OFFICIAL", "Philippines ratifies the ASEAN extradition treaty, a founding-member first", "ASEAN Secretariat"),
    (28, "AFRICA", "OFFICIAL", "Botswana unveils the 1,098-carat 'Cullinan Star' diamond; Geneva sale in 2027", "Botswana govt"),
    (29, "EUROPE", "REPORTED", "Three people, incl. an 11-year-old girl, die in a Channel boat crossing", "AFP"),
    (30, "LATIN AMERICA", "REPORTED", "El Nino flooding in Ecuador leaves 1-2 dead and 3 missing", "AP"),
    (31, "LATIN AMERICA", "REPORTED", "Stones thrown at Machado's motorcade in Venezuela", "Al Jazeera"),
    (32, "LATIN AMERICA", "REPORTED", "Mayoral candidate shot dead in Guatemala", "AFP"),
    (33, "LATIN AMERICA", "REPORTED", "Bolsonaro discharged from hospital, moves to home detention", "Reuters"),
    (34, "ASIA", "OFFICIAL", "India's top court sets a five-judge bench on the election-commission law", "ANI"),
    (35, "EUROPE", "REPORTED", "Lagarde tells ECB staff she intends to accept the WEF chair", "Politico"),
    (36, "EUROPE", "OFFICIAL", "Chess title match rests Saturday; Game 10 Sunday, Sindarov leads 5.5-3.5", "FIDE"),
    (37, "EUROPE", "OFFICIAL", "Rome reopens a 2,000-year-old reservoir to the public", "AP"),
    (38, "OCEANIA", "OFFICIAL", "M4.9 quake 77 km ESE of Pangai, Tonga, at 04:15 UTC", "USGS"),
    (39, "AFRICA", "REPORTED", "Gambia has intercepted 8,500+ migrants this year, vs 2,706 in 2025", "Reuters"),
    (40, "MIDDLE EAST", "CLAIM", "IRGC claims five ships ablaze in Hormuz - unverified, none named", "IRGC claim"),
]

DATE_CHECK_LINES = [
    ("NOT 5 DEC:", "Vatican report (3 Dec) - Sarov blast (3 Dec) - Japan ruling (1 Dec) - Fujian fire, 26 dead (4 Dec) - Papua toll 62 (4 Dec) - U.S. payrolls, RBI hike (4 Dec) - Davao quake (4 Dec)"),
    ("CARRIED OVER:", "the Hormuz F-16 - crashed 4 Dec; CENTCOM confirmed the pilot's rescue on 5 Dec (story 2)"),
    ("NOT YET:", "Gambia's winner (Sun night) - chess Game 10 (Sun) - Abu Dhabi GP (Sun) - Mexico protests, Peru runoffs (Sun)"),
]

LEGEND = ("CONFIRMED = 2+ outlets - OFFICIAL = on the record - REPORTED = one outlet - "
          "CLAIM = one side's account - Scenes are drawn illustrations, not photographs")

MAP_PLACES = ("1 REKO DIQ - 2 HORMUZ - 3 FORT HOOD - 4 GLOBAL - 5 KANIV - 6 BANJUL - "
              "7 FUJAIRAH - 8 BEIJING - 9 GAZA - 10 WAIRARAPA - 11 STUTTGART - "
              "12 SAO PAULO - 13 E. PACIFIC RISE")

# Dotted world map: land spans per row of an 82 x 28 grid.
# Column c covers lon [-180 + 4.39c, -180 + 4.39(c+1)); row r covers
# lat (82 - 5r) down to (82 - 5(r+1)). Authored from the geography so
# the Arabia/Gulf coastline follows the same projection as the pins.
MAP_SPANS = {
    0:  [(6, 9), (11, 13), (21, 27), (44, 44), (47, 49), (51, 53), (58, 60), (64, 66), (70, 72), (76, 79)],
    1:  [(7, 16), (22, 28), (46, 56), (58, 68), (70, 80)],
    2:  [(0, 5), (8, 20), (23, 29), (43, 46), (47, 81)],
    3:  [(0, 6), (8, 22), (25, 28), (36, 37), (43, 47), (48, 81)],
    4:  [(1, 4), (9, 24), (26, 26), (40, 41), (44, 46), (48, 78), (79, 81)],
    5:  [(10, 25), (40, 47), (48, 77), (78, 80)],
    6:  [(11, 26), (39, 47), (48, 73)],
    7:  [(11, 25), (39, 46), (48, 52), (53, 74)],
    8:  [(11, 24), (39, 44), (45, 47), (48, 58), (59, 71), (73, 74)],
    9:  [(12, 23), (36, 45), (46, 49), (50, 55), (56, 59), (60, 72)],
    10: [(14, 22), (35, 46), (47, 54), (55, 58), (58, 61), (62, 71)],
    11: [(12, 15), (34, 47), (49, 54), (55, 58), (59, 63), (64, 66), (70, 70)],
    12: [(12, 13), (34, 48), (56, 57), (62, 65), (69, 70)],
    13: [(12, 12), (35, 48), (62, 64), (69, 69)],
    14: [(25, 30), (36, 47), (64, 66), (68, 71)],
    15: [(25, 31), (33, 33), (37, 46), (63, 66), (68, 72)],
    16: [(25, 33), (38, 45), (65, 69), (71, 74)],
    17: [(25, 32), (38, 45), (71, 75)],
    18: [(26, 32), (39, 45), (68, 71), (73, 74)],
    19: [(26, 32), (39, 45), (47, 47), (66, 75)],
    20: [(26, 31), (39, 44), (47, 47), (65, 75)],
    21: [(26, 30), (40, 44), (65, 74)],
    22: [(27, 30), (40, 43), (66, 73)],
    23: [(27, 29), (67, 72), (79, 80)],
    24: [(27, 28), (74, 75), (79, 81)],
    25: [(27, 27), (78, 79)],
    26: [(27, 27)],
    27: [(27, 27)],
}
