"""National legislatures and four-stage event chains. Executed after assembly.py.
Nation | Korean | starting era | primary/advanced goods | milestone | crisis | two local laws.
Each row is game design, not a claim about actual statutes.
"""

region_data = """Korea|한국|4|5|16|Miracle on the Han River|한강의 기적|Foreign Exchange Crisis|외환 위기|Heavy Industry Drive|중화학 공업 육성법|Semiconductor Promotion Act|반도체 산업 육성법
Japan|일본|4|11|14|High Growth Era|고도경제성장|Asset Bubble Collapse|버블 붕괴|Industrial Promotion|식산흥업 정책|Keiretsu Investment|계열기업 투자법
China|중국|3|6|16|Reform and Opening|개혁개방|Property Slump|부동산 침체|Textile Clusters|방직 산업 집적법|Special Economic Zones|경제특구법
India|인도|2|0|17|Green Revolution|녹색 혁명|Urban Overcrowding|도시 과밀화|Agricultural Extension|농업 보급법|Software Parks|소프트웨어 단지법
Mongolia|몽골|1|0|6|Pax Mongolica|팍스 몽골리카|Caravan Disruption|대상로 단절|Pasture Rights|초원 방목법|Relay Network|역참제
Siam|시암|2|0|19|Royal Modernization|왕실 근대화|Rice Market Panic|쌀 시장 혼란|Rice Irrigation|벼농사 관개법|Rice Export Act|쌀 수출 진흥법
England|영국|3|4|5|Industrial Revolution|산업혁명|Factory Slums|산업도시 빈곤|Colliery Act|탄광 진흥법|Steam Foundries|증기 제철소법
France|프랑스|2|6|23|Thirty Glorious Years|영광의 30년|Treasury Shortfall|재정 위기|Royal Manufactories|왕립 제조업 육성령|Luxury Workshops|사치품 공방법
Germany|독일|3|5|11|Rhine Miracle|라인강의 기적|Currency Spiral|화폐가치 폭락|Customs Union|관세동맹|Social Market Economy|사회적 시장경제
The Netherlands|네덜란드|2|1|23|Dutch Golden Age|네덜란드 황금시대|Tulip Crash|튤립 투기 붕괴|Shipyard Timber Act|조선용 목재법|Chartered Companies|특허회사제도
Austria|오스트리아|2|0|23|Vienna Flourishes|빈의 번영|Banking Network Crisis|금융망 위기|Imperial Customs|제국 관세법|Danube Market|도나우 공동시장법
Spain|스페인|2|2|23|Silver Fleets|은 수송선단|Price Revolution|가격 혁명|Royal Mines|왕실 광산령|Bullion Act|귀금속 관리법
Sweden|스웨덴|3|2|11|The People's Home|국민의 집|Welfare Budget Strain|복지 재정 압박|Iron Guilds|철광 조합법|Solidarity Wages|연대임금제
Denmark|덴마크|2|0|19|Cooperative Movement|농업협동조합 운동|Farm Price Crash|농산물 폭락|Dairy Cooperatives|낙농 협동조합법|Meat Export Board|축산 수출법
Celts|켈트|1|1|6|Monastic Crafts|수도원 장인 경제|Failed Harvest|흉작|Common Land|공동토지법|Weavers Charter|직조 장인 보호법
Rome|로마|1|0|2|Pax Romana|팍스 로마나|Debased Coinage|화폐 가치 하락|Grain Dole|곡물배급법|Imperial Roads|제국 도로법
Greece|그리스|1|1|23|Aegean Market|에게해 상업권|Polis Rivalry|폴리스 분쟁|Maritime League|해상 동맹법|Polis Trade Charter|도시 교역법
Egypt|이집트|1|0|6|Gift of the Nile|나일강의 선물|Low Flood|나일강 가뭄|Canal Decree|관개 사업법|Royal Linen|왕실 아마포법
Babylon|바빌론|1|0|8|Royal Archives|왕실 기록관|Debt Crisis|채무 위기|Irrigation Code|수로 관리법|Scribes Charter|서기관 육성법
Persia|페르시아|1|0|23|Royal Road|왕의 길|Provincial Default|지방 재정 이탈|Satrapal Granaries|속주 곡물창고령|Royal Caravanserais|왕립 대상 숙소법
Carthage|카르타고|1|1|23|Mediterranean Trade|지중해 무역 패권|Port Blockade|해상 봉쇄|Naval Timber|함선 목재법|Merchant Council|상인 평의회법
Byzantium|비잔티움|1|6|23|Golden Horn|금각만의 번영|Lost Trade Routes|교역로 상실|Silk Monopoly|견직물 독점법|Solidus Standard|금화본위제
The Ottomans|오스만|2|0|23|Grand Bazaar|제국의 대시장|Fiscal Dependence|재정 종속|Timar System|티마르제|Tanzimat Reform|탄지마트 개혁
The Huns|훈족|1|0|2|Steppe Tribute|초원 조공 경제|Tribute Shortfall|조공 부족|Herd Division|가축 분배법|Spoils Code|전리품 분배법
America|미국|4|5|14|Roaring Twenties|광란의 20년대|Wall Street Crash|월스트리트 대폭락|Railway Trusts|철도 기업법|Assembly Lines|대량생산법
Iroquois|이로쿼이|1|1|6|Forest Trade|숲의 교역망|Forest Depletion|산림 고갈|Woodland Stewardship|산림관리법|Fur Exchange|모피 교환법
Aztecs|아즈텍|1|0|23|Market of Tenochtitlan|테노치티틀란 대시장|Tribute Revolt|조공 반란|Chinampa Farming|치남파 농업법|Tribute Registry|조공 등록제
Inca|잉카|1|0|1|Andean Roads|안데스 도로망|Mountain Pass Failure|산길 붕괴|Terrace Storage|계단식 농지 창고법|Mita Works|미타제
The Maya|마야|1|0|8|City League Prosperity|도시동맹의 번영|Long Drought|장기 가뭄|Calendar Farming|천문 농업법|Codex Workshops|기록 공방법
Russia|러시아|3|2|5|Transcontinental Railway|시베리아 횡단철도|Consumer Shortage|소비재 부족|Frontier Mines|변경 광산법|Five Year Industrial Plan|중공업 5개년 계획
Arabia|아라비아|2|23|20|Caravan Golden Age|대상 무역 황금기|Commodity Dependence|자원 의존 위기|Caravan Protection|대상 보호법|Oil Nationalization|석유 국유화법
Ethiopia|에티오피아|1|0|19|Coffee Trade|커피 교역의 번영|Export Price Crash|수출 가격 폭락|Highland Tenure|고원 토지개혁법|Coffee Export Act|커피 수출법
Songhai|송가이|1|0|23|Trans Saharan Trade|사하라 횡단 무역|Caravan Decline|대상 교역 쇠퇴|River Granaries|강변 곡물창고법|Salt Exchange|소금 교역법
Polynesia|폴리네시아|1|0|1|Ocean Exchange|대양 교역망|Island Isolation|도서 공급망 단절|Shared Fisheries|공동 어장법|Voyaging Canoes|항해 전승법"""
nations = [s.split("|") for s in region_data.splitlines()]
assert len({r[0] for r in nations}) == len(nations) == 34
for key, label in [
    ("National Sector", "국가 특화 산업"),
    ("National Welfare", "국가 복지 지원"),
    ("National Path", "국가 발전법"),
    ("National Charter", "국가 사회법"),
    ("National Stage", "국가 경제사 단계"),
    ("Plan GDP", "계획 시작 GDP"),
    ("Plan Path", "개발 방침"),
    ("Legacy Choice", "전성기 유산"),
    ("Rescue Path", "위기 대응"),
    ("Reform Path", "재건 방침"),
]:
    stock(key, label)
metric("National Wait", "국가 사건 대기", "max(0,[National Wait]-1)")


def efind(k):
    return next(e for e in events if e["name"] == k)


def natrow(en, kr, cond, *us):
    return dict(
        text=tr(en, kr),
        uniques=(["Only available " + cond + " <hidden from users>"] if cond else [])
        + list(us),
    )


def national_link(en, kr, t, cond=""):
    return natrow(en, kr, cond, f"Triggers a [{t}] event <hidden from users>")


def match(k, i):
    return between(k, i, i)


def plus(k, n, limit=100):
    return setstock(k, f"max(0,min({limit},[{k}]+({n})))")


def limited(stat, n, turns):
    return bonus(stat, n) + f" <for [{turns}] turns>"


def stage(n):
    return match("National Stage", n)


def progress(n, wait):
    return [setstock("National Stage", n), setstock("National Wait", wait)]


effects(match("Legacy Choice", 1), Production=5, Gold=3)
effects(match("Legacy Choice", 2), Science=7)
effects(match("Legacy Choice", 3), Culture=4, Gold=-3)
effects(match("National Path", 2), Production=6, Gold=-3)
effects(match("National Path", 3), Gold=6, Production=-2)
effects(match("National Charter", 1), growth=6, Gold=-2)
effects(match("National Charter", 2), Culture=5, Science=3, Gold=-3)
effects(match("National Charter", 3), Science=6, Production=-3)
effects(match("National Charter", 4), Gold=4, Culture=3)
# Common event chains, crisis alerts and parliament have priority.
eligible = " ".join(
    [
        high("Cities", 0),
        low("National Wait", 1),
        low("Next Incident", 1),
        low("Agenda Conflict", 1),
        low("Depression Turns", 1),
    ]
)
# Event Delay suppresses ordinary incident rolls. National stories have their
# own cooldown; reserved follow-ups and actual conflicts still block them.
# National events may use the ordinary gap between sessions, even with spare power.
ko_tech = {
    "Pottery": "도예",
    "Animal Husbandry": "목축업",
    "Mining": "채광",
    "Sailing": "항해",
    "Writing": "문자",
    "Trapping": "수렵",
    "Masonry": "석조 기술",
    "Philosophy": "철학",
    "Construction": "건설",
    "Iron Working": "철제 기술",
    "Currency": "화폐",
    "Engineering": "공학",
    "Metal Casting": "주조",
    "Education": "교육",
    "Machinery": "기계장치",
    "Banking": "은행",
    "Economics": "경제학",
    "Chemistry": "화학",
    "Fertilizer": "비료",
    "Rifling": "강선",
    "Biology": "생물학",
    "Electricity": "전기",
    "Railroads": "철도",
    "Combustion": "연소",
    "Pharmaceuticals": "페니실린",
    "Plastics": "플라스틱",
    "Electronics": "전자공학",
    "Computers": "컴퓨터",
    "Guilds": "길드",
    "Industrialization": "산업화",
}
metric("National Growth", "계획 성장 충족", yes("2*[Real GDP]-3*[Plan GDP]+1"))
metric(
    "National Risk",
    "국가 경제 위기",
    yes("36-[Business Confidence]") + "*" + yes("max([Speculation]-69,90-[GDP Index])"),
)
# Compute a single deterministic opening window before event selection.
metric(
    "National Window",
    "국가 사건 가능",
    f"min(1,{yes('30-[Political Power]')}+{yes('[Recess]')})",
)
eligible += " " + high("National Window", 0)
nat_records = []
stock("National Identity", "문명 번호")
for (
    code,
    local,
    era,
    primary,
    advanced,
    peak,
    peakkr,
    shock,
    shockkr,
    first,
    firstkr,
    special,
    specialkr,
) in nations:
    era = int(era)
    a, z = int(primary), int(advanced)
    identity = len(nat_records) + 1
    assign("National Identity", identity, f"<for [{code}] Civilizations>")
    civ = match("National Identity", identity)
    is_k = code == "Korea"
    nation = code + " Legislature"
    session = efind("Legislative Session")["choices"]
    session.insert(
        -1,
        national_link(
            "National legislation",
            "국가 고유 법률",
            nation,
            civ + " " + high("Era number", era - 1),
        ),
    )
    lawrows = []
    categories = []
    for field, slot in enumerate(["National Path", "National Charter"]):
        title = code + " " + slot
        titlekr = local + " " + ko[slot]
        categories.append(national_link(title, titlekr, title, civ))
        # Shared alternatives keep opportunity costs comparable across nations.
        if not field:
            names = [
                (first, firstkr, goods[a] + " +20%", labels[a] + " +20%"),
                (
                    "Industrial estates",
                    "산업 단지",
                    "Production +6%, gold −3%",
                    "생산력 +6%, 금 −3%",
                ),
                (
                    "Export credit",
                    "수출 금융",
                    "Gold +6%, production −2%",
                    "금 +6%, 생산력 −2%",
                ),
                (special, specialkr, goods[z] + " +20%", labels[z] + " +20%"),
            ]
        else:
            names = [
                (
                    "Family grants",
                    "가계 지원",
                    "Growth +6%, gold −2%",
                    "성장 +6%, 금 −2%",
                ),
                (
                    "Public institutes",
                    "공공 연구원",
                    "Culture +5%, science +3%, gold −3%",
                    "문화 +5%, 과학 +3%, 금 −3%",
                ),
                (
                    "Technical schools",
                    "기술 학교",
                    "Science +6%, production −3%",
                    "과학 +6%, 생산력 −3%",
                ),
                (
                    "Financial transparency" if is_k else shock + " safeguards",
                    "금융실명제" if is_k else shockkr + " 방지법",
                    "Gold +4%, culture +3%, speculation −15 once",
                    "금 +4%, 문화 +3%, 제정 시 투기 −15",
                ),
            ]
        itemlist = []
        lawrows.append((title + " · No law", titlekr + " · 미제정", low(slot, 1)))
        for pos, (lawname, lawkr, desc, desc_kr) in enumerate(names, 1):
            cost = 60 if pos == 4 else (45 if pos == 1 and not field else 30)
            lock = high("National Stage", 1) if pos == 4 else ""
            if pos == 4 and not field:
                lock += " " + high("[Researched [" + tech[z] + "] Technologies]", 0)
            ttl = code + " · " + lawname
            kr = local + " · " + lawkr
            lawrows.append((ttl, kr, match(slot, pos)))
            actions = [
                f"Instantly consumes [{cost}] [Political Power] <hidden from users>",
                setstock(
                    "Social Unrest", f"min(100,[Social Unrest]+5*min(1,[{slot}]))"
                ),
                setstock(slot, pos),
                setstock("Recess", 15 if pos == 4 else 10),
            ]
            if not field:
                actions.append(
                    setstock("National Sector", {1: a + 1, 4: z + 1}.get(pos, 0))
                )
            elif pos == 4:
                actions.append(plus("Speculation", -15))
            cond = " ".join([civ, high("Political Power", cost - 1), lock])
            row = natrow(f"{ttl} · {cost}", f"{kr} · 정치력 {cost}", cond, *actions)
            row["uniques"].insert(
                1, "Unavailable " + match(slot, pos) + " <hidden from users>"
            )
            row["civilopediaText"] = [dict(text=tr(desc, desc_kr))]
            itemlist.append(row)
            for condition, caption, captionkr in [
                (match(slot, pos), "In force", "시행 중"),
                (low("Political Power", cost), "Needs power", "정치력 부족"),
            ]:
                back = national_link(
                    f"{caption} · {ttl} · {cost}",
                    f"{captionkr} · {kr} · {cost}",
                    "" + title,
                    "<for [Human player] Civilizations> "
                    + condition
                    + (" " + lock if caption == "Needs power" else ""),
                )
                if caption == "Needs power":
                    back["uniques"].insert(
                        1, "Unavailable " + match(slot, pos) + " <hidden from users>"
                    )
                back["civilopediaText"] = row["civilopediaText"]
                itemlist.append(back)
            if pos == 4:
                for guard, hint, hintkr in [
                    (low("National Stage", 2), peak, peakkr)
                ] + (
                    []
                    if field
                    else [
                        (
                            high("National Stage", 1)
                            + " "
                            + low("[Researched [" + tech[z] + "] Technologies]", 1),
                            tech[z],
                            ko_tech[tech[z]],
                        )
                    ]
                ):
                    itemlist.append(
                        national_link(
                            ttl + " · Requires " + hint,
                            kr + " · 필요 " + hintkr,
                            title,
                            "<for [Human player] Civilizations> " + guard,
                        )
                    )
        itemlist.append(assembly_back("Back to fields", "분야 목록으로", nation))
        menu(
            title,
            titlekr,
            title
            + " · Replacement adds 5 unrest. Special acts start a 15-turn recess.",
            titlekr + " · 개정 시 불만 +5. 특별법은 15턴, 일반법은 10턴 휴회합니다.",
            itemlist,
        )
    menu(
        nation,
        local + " 의회",
        code + " · National legislation",
        local + " · 국가 고유 법률",
        categories
        + [assembly_back("Back to agendas", "의제 목록으로", "Legislative Session")],
    )
    plan = "Five Year Development Plan" if is_k else code + " · " + first + " program"
    plankr = "경제개발 5개년 계획" if is_k else local + " · " + firstkr + " 계획"
    end = "Gold Collection Campaign" if is_k else code + " · Recovery after " + shock
    endkr = "금 모으기 운동" if is_k else local + " · " + shockkr + " 이후 재건"
    nat_records.append(
        (
            code,
            local,
            civ,
            lawrows,
            [(plan, plankr), (peak, peakkr), (shock, shockkr), (end, endkr)],
        )
    )

    def history_event(i, cond, english, korean, choices):
        en, kr = nat_records[-1][-1][i]
        menu(en, kr, en + " · " + english, kr + " · " + korean, choices)
        rules.append(
            f"Triggers a [{en}] event <upon turn end> {civ} {eligible} {stage(i)} {cond} <hidden from users>"
        )

    baseline = 2000 if is_k else era * 400
    minimum = 6000 if is_k else era * 1000
    plan_cond = (
        high("Era number", era - 1)
        + " "
        + high("Real GDP", baseline - 1)
        + " "
        + high("Cities", 2 if era >= 3 else 1)
    )
    if is_k:
        plan_cond += " " + high("[Researched [Industrialization] Technologies]", 0)
    begin = progress(1, 10) + [setstock("Plan GDP", "[Real GDP]")]
    history_event(
        0,
        plan_cond,
        "Invest in "
        + goods[a]
        + " or raise living standards. Growth is measured from today.",
        labels[a]
        + " 산업의 성장과 민생 중 어디에 우선 투자할까요? 오늘의 GDP를 기준으로 성장률을 기록합니다.",
        [
            natrow(
                "Industrial drive · production +10% for 12 turns, unrest +6",
                "집중 투자 · 12턴 생산력 +10%, 불만 +6",
                "",
                *begin,
                setstock("Plan Path", 1),
                limited("Production", 10, 12),
                plus("Social Unrest", 6),
            ),
            natrow(
                "Household relief · growth +8% for 12 turns, unrest −6",
                "민생 안정 · 12턴 성장 +8%, 불만 −6",
                "",
                *begin,
                setstock("Plan Path", 2),
                limited("growth", 8, 12),
                plus("Social Unrest", -6),
            ),
            natrow(
                "Local procurement · 40 private capital, confidence +8",
                "국산화 지원 · 민간 자본 +40, 신뢰 +8",
                match("National Path", 1),
                *begin,
                setstock("Plan Path", 3),
                plus("Private Capital", 40, 999),
                plus("Business Confidence", 8),
            ),
        ],
    )
    history_event(
        1,
        high("Real GDP", minimum - 1)
        + " "
        + high("National Growth", 0)
        + " "
        + high("Standard of Living", 54)
        + " "
        + high("Business Confidence", 64),
        "Choose a permanent legacy. Special legislation is now available.",
        labels[a]
        + " 중심의 발전이 결실을 맺었습니다. 특별법을 해금하고 영구 효과를 하나 고르세요.",
        [
            natrow(
                "Large firms · production +5%, gold +3%, speculation +15 now",
                "대기업 · 생산력 +5%, 금 +3%, 즉시 투기 +15",
                "",
                *progress(2, 12),
                setstock("Legacy Choice", 1),
                plus("Speculation", 15),
            ),
            natrow(
                "Research · science +7%",
                "기술 입국 · 과학 +7%",
                "",
                *progress(2, 12),
                setstock("Legacy Choice", 2),
            ),
            natrow(
                "Shared growth · living target +3, culture +4%, gold −3%",
                "동반 성장 · 생활 목표 +3, 문화 +4%, 금 −3%",
                "",
                *progress(2, 12),
                setstock("Legacy Choice", 3),
                setstock("National Welfare", 1),
            ),
        ],
    )
    # Crisis exposure varies by sector.
    risk = high("National Risk", 0)
    if code in (
        "Egypt",
        "The Maya",
        "Denmark",
        "Aztecs",
        "Ethiopia",
        "Inca",
        "Siam",
        "Celts",
    ):
        risk = high("Foodstuffs Price", 124) + " " + low("Standard of Living", 50)
    if code in ("The Netherlands", "Japan", "America", "Korea", "Germany"):
        risk = high("Speculation", 69) + " " + low("Business Confidence", 36)
    if code in ("Carthage", "Polynesia", "Persia", "Byzantium", "Mongolia", "Arabia"):
        risk = high("Import Reliance", 19) + " " + low("GDP Index", 90)
    if code == "Korea":
        risk += " " + low("GDP Index", 90)
    history_event(
        2,
        risk,
        "A disruption threatens the economy. Protect households or rebuild industry?",
        labels[z] + " 산업까지 충격이 퍼지고 있습니다. 어떤 비용을 감수하시겠습니까?",
        [
            natrow(
                "Restructure · 8 turns production −10%, speculation −25",
                "구조조정 · 8턴 생산력 −10%, 투기 −25",
                "",
                *progress(3, 8),
                setstock("Rescue Path", 1),
                limited("Production", -10, 8),
                plus("Speculation", -25),
            ),
            natrow(
                "Emergency support · 8 turns gold −12%, confidence +10",
                "긴급 지원 · 8턴 금 −12%, 신뢰 +10",
                "",
                *progress(3, 8),
                setstock("Rescue Path", 2),
                limited("Gold", -12, 8),
                plus("Business Confidence", 10),
            ),
        ],
    )
    history_event(
        3,
        "",
        "Direct recovery funds to households or firms.",
        "위기를 수습한 뒤 모인 자금을 어디에 먼저 투입할까요?",
        [
            natrow(
                "Restore trust · confidence +8, unrest −5",
                "신뢰 회복 · 신뢰 +8, 불만 −5",
                "",
                *progress(4, 0),
                setstock("Reform Path", 1),
                plus("Business Confidence", 8),
                plus("Social Unrest", -5),
            ),
            natrow(
                "Restart business · 15 private capital",
                "기업 재건 · 민간 자본 +15",
                "",
                *progress(4, 0),
                setstock("Reform Path", 2),
                plus("Private Capital", 15, 999),
            ),
        ],
    )
