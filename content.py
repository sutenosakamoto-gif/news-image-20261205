# content.py — the day's news as structured data.
# Saturday 5 December 2026, stage 1 (built ~09:00-10:30 UTC).
# Every story was verified against a primary wire or official source;
# the audit trail lives in SOURCES.md in the build workspace.

MASTHEAD = "THE WORLD IN ONE DAY"
MASTHEAD_R = "ONE PAGE - ONE DAY - SATURDAY EDITION"
DATE_LINE = "SATURDAY 5 DECEMBER 2026"
SUBHEAD = "Hostages at a Balochistan mine - Gambia votes - Fort Hood execution day"
REGION_LINE = ("21 STORIES - ASIA 5 - EUROPE 5 - MIDDLE EAST 2 - AFRICA 2 - "
               "OCEANIA 2 - N. AMERICA 1 - GLOBAL 3 - S. PACIFIC 1")

NUMBERS = [
    ("30", "HOSTAGES REPORTED AT REKO DIQ"),
    ("1.1M", "REGISTERED VOTERS IN GAMBIA"),
    ("65 YRS", "SINCE A US MILITARY EXECUTION"),
    ("$43,300", "BITCOIN'S SATURDAY LOW"),
    ("M6.1", "PACIFIC QUAKE, 05:49 UTC"),
    ("19,863", "VOTES IN THE NZ RECOUNT"),
]

TIMELINE = [
    ("OVERNIGHT", "Riyadh missile downed"),
    ("OVERNIGHT", "Reko Diq stormed"),
    ("05:49 UTC", "M6.1 quake"),
    ("08:00 GMT", "Gambia polls open"),
    ("17:00 GMT", "Gambia polls close"),
    ("19:00 UTC", "Fort Hood execution"),
]

# Featured stories 1-13. art kinds: scene_stat / scene / chart / split /
# kpi_bar. pin = (lon, lat) of the story; pin_at = where the pin is
# drawn when it is pushed off its spot over open sea (leader line back).
FEATURED = [
    dict(n=1, region="ASIA", cert="REPORTED", src="Al Jazeera - Reuters - CNN",
         headline="MILITANTS STORM REKO DIQ MINE, SEIZE HOSTAGES",
         deck=("BLF fighters blasted the camp gate in Balochistan. "
               "Officials say 5 are dead; a rescue operation is under way."),
         why="Reko Diq is one of the world's largest undeveloped copper-gold deposits.",
         caption="30 REPORTED HELD", art="scene_stat", preset="desert",
         stat=("30", "HOSTAGES REPORTED", "2+ AUSTRALIANS AMONG THEM"),
         pin=(65, 30)),
    dict(n=2, region="AFRICA", cert="OFFICIAL", src="Reuters - AP",
         headline="GAMBIA VOTES: BARROW BIDS FOR A THIRD TERM",
         deck=("Polls opened at 08:00 GMT in a seven-candidate race. "
               "Voters drop marbles into drums; results are due Sunday night."),
         why="Nearly a fifth of recent arrivals in the Canary Islands were Gambian.",
         caption="POLLS CLOSE 17:00 GMT", art="scene_stat", preset="day",
         stat=("1.1M", "REGISTERED VOTERS", "7 CANDIDATES"),
         pin=(-15, 13)),
    dict(n=3, region="N. AMERICA", cert="OFFICIAL", src="Reuters",
         headline="FORT HOOD SHOOTER FACES A FIRING SQUAD TODAY",
         deck=("The Army's first execution in 65 years is set for 13:00 "
               "Texas time, at the base where Hasan killed 13 in 2009."),
         why="No US soldier has been executed since 1961; victims' families are due to attend.",
         caption="SET FOR 19:00 UTC", art="scene_stat", preset="night",
         stat=("13", "KILLED IN 2009", "FIRST SINCE 1961"),
         pin=(-98, 31)),
    dict(n=4, region="MIDDLE EAST", cert="CONFIRMED", src="Reuters - Arab News",
         headline="MISSILE AND DRONE DOWNED OVER RIYADH",
         deck="Third night of attacks on the capital region; the alert was lifted.",
         caption="2 INTERCEPTED", art="scene", preset="night",
         scene="intercept", pin=(47, 25), pin_at=(38, 20)),
    dict(n=5, region="GLOBAL", cert="CONFIRMED", src="AFP - CoinGecko",
         headline="BITCOIN'S ROUT DEEPENS TO A $43,300 LOW",
         deck="$3.6bn of leveraged bets were liquidated in 24 hours.",
         caption="-14% IN 24 HOURS", art="chart",
         chart=[("THU WRAP", 59650), ("FRI EVE", 48234), ("SAT LOW", 43300)],
         pin=(-74, 41)),
    dict(n=6, region="OCEANIA", cert="OFFICIAL", src="Reuters",
         headline="RECOUNT CONFIRMS LABOUR WIN IN NZ SEAT",
         deck="McAnulty polls 19,863; National's path to power narrows.",
         caption="19,863 VOTES", art="split",
         split=[("RECOUNT", 19863), ("FIRST COUNT", 19688)],
         pin=(172, -41), pin_at=(166, -40)),
    dict(n=7, region="MIDDLE EAST", cert="REPORTED", src="Gaza Media Office - TRT World",
         headline="RAIN FLOODS 12 GAZA CAMPS OVERNIGHT",
         deck="1,000+ families hit as the winter storm soaks tent camps again.",
         caption="4,000+ PEOPLE HIT", art="scene", preset="sea_dusk",
         scene="rain", pin=(34, 31), pin_at=(18, 30)),
    dict(n=8, region="S. PACIFIC", cert="OFFICIAL", src="USGS",
         headline="M6.1 QUAKE ON THE EAST PACIFIC RISE",
         deck="05:49 UTC, 10 km deep; USGS green alert for a remote ocean ridge.",
         caption="M6.1 - 05:49 UTC", art="scene", preset="night",
         scene="seismic", pin=(-124, -56), pin_at=(-118, -50)),
    dict(n=9, region="EUROPE", cert="OFFICIAL", src="ECB - Reuters",
         headline="LAGARDE SAYS SHE WILL ACCEPT THE DAVOS CHAIR",
         deck="Her message to ECB staff confirms it; she starts in March.",
         caption="CHAIR FROM MARCH", art="scene", preset="chamber",
         scene="summit", pin=(10, 47)),
    dict(n=10, region="ASIA", cert="OFFICIAL", src="Supreme Court - ANI",
         headline="INDIA'S TOP COURT FORMS FIVE-JUDGE BENCH",
         deck="It will hear the challenge to the 2023 election law.",
         caption="HEARING 8 DEC", art="scene", preset="day",
         scene="court", pin=(77, 29), pin_at=(86, 21)),
    dict(n=11, region="GLOBAL", cert="CONFIRMED", src="CoinGecko - AFP",
         headline="ETHER SLIDES TO ABOUT $1,400",
         deck="Down almost 10% on Saturday as the crypto sell-off widens.",
         caption="-10% SATURDAY", art="kpi_bar", big="~$1,400",
         bars=[("THU", 1598), ("SAT", 1400)],
         pin=(103, 1)),
    dict(n=12, region="EUROPE", cert="OFFICIAL", src="FIDE",
         headline="GAME 10 TODAY: SINDAROV LEADS GUKESH 5.5-3.5",
         deck="Geneva, from 14:00 UTC; first to 7.5 points takes the world title.",
         caption="FIRST TO 7.5", art="scene", preset="chamber",
         scene="chess", pin=(6, 46), pin_at=(-22, 43)),
    dict(n=13, region="ASIA", cert="OFFICIAL", src="PHIVOLCS",
         headline="M4.5 QUAKE FELT IN DAVAO CITY",
         deck="02:53 local, off Davao Oriental; intensity IV in the city.",
         caption="M4.5 - INTENSITY IV", art="scene", preset="day",
         scene="seismic", pin=(126, 7)),
]

BRIEFS = [
    dict(n=14, region="OCEANIA", src="USGS", cert=None,
         text="M4.9 quake 77 km ESE of Pangai, Tonga, at 04:15 UTC"),
    dict(n=15, region="EUROPE", src="Guardian", cert=None,
         text="UK defence secretary backs a bigger NATO shield for Ukraine's neighbours"),
    dict(n=16, region="AFRICA", src="Reuters", cert=None,
         text="Gambia has intercepted 8,500+ would-be migrants this year, up from 2,706 in 2025"),
    dict(n=17, region="ASIA", src="Barrick", cert=None,
         text="Barrick slows Reko Diq development and extends its review to mid-2027"),
    dict(n=18, region="GLOBAL", src="CoinGecko", cert=None,
         text="Crypto's total market value falls to about $1.67tn, down 13% in a day"),
    dict(n=19, region="EUROPE", src="AP", cert="REPORTED",
         text="Vatican report details abuse of nuns and friars by superiors"),
    dict(n=20, region="EUROPE", src="AP", cert=None,
         text="A 2,000-year-old Roman engineering work reopens after restoration"),
    dict(n=21, region="ASIA", src="AFP", cert=None,
         text="Japanese court recognises an overseas same-sex marriage"),
]

DATE_CHECK = [
    ("EXCLUDED - Wed 3 Dec: Sarov blast kills 5 - US drone strike in Hormuz - "
     "Gonzalez returns to Venezuela - Horn of Africa famine warning"),
    ("Fri 4 Dec: Fujian fire (26 dead) - Papua toll 62 - Tunisia boat (23) - "
     "OECD outlook - shadow-fleet summit - Mercosur - Madagascar warrant - "
     "Choi life terms - payrolls + RBI rise (the 12/4 edition)"),
    ("NOT YET - Gambia's result (Sun night) - chess Game 10 result (14:00 UTC) - "
     "Beijing swim finals (tonight) - Saturday's football results"),
]

LEGEND = ("CONFIRMED = 2+ outlets - OFFICIAL = on the record - REPORTED = one "
          "outlet or officials' figures - CLAIM = one side's account. Scenes are "
          "drawn illustrations, not photographs. Pins mark the featured stories 1-13.")
