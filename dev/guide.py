"""Report supply cards, war logistics, shifts and national history. Called by reports.py."""


def panel_data(name):
    return next(e for e in events if e["name"] == name)


def options(name):
    return panel_data(name)["choices"]


def line_action(en, kr, target, cond, *changes):
    entry = nav(en, kr, target, cond)
    entry["uniques"][1:1] = changes
    return entry


# Include both households and non-recipe consumers. Ordinary plant orders below
# come directly from recipes, so each recipe change also updates the reverse index.
sources = {
    0: (
        "Cities 3, worked farms 1, Granary and Shared Logistics Network 2 each. Worked wheat, cattle, sheep, deer, bananas and fish. Grain Mill, Livestock Market, Fishing Pier, fertilizer, early horses, crab, citrus and whales.",
        "도시 3, 작업 농장 1, 곡물창고·공동 물류망 각 2. 밀·소·양·사슴·바나나·물고기 작업, 제분소·축산 가공소·수산 가공소, 비료·산업화 전 말·게·감귤·고래로 추가 공급.",
    ),
    1: (
        "Cities, lumber mills, Freight Terminal and Shared Logistics Network.",
        "도시·작업 중인 제재소·화물 터미널·공동 물류망.",
    ),
    2: (
        "Worked mines and improved iron, available iron.",
        "작업 광산·개선한 철 작업·가용 철.",
    ),
    3: (
        "Workshop adds 1. Minimum 2 before staffing.",
        "작업장 1 추가. 인력 보정 전 기본 2.",
    ),
    4: (
        "Worked coal, available coal. Minimum 1 before staffing.",
        "개선한 석탄 작업·가용 석탄. 인력 보정 전 기본 1.",
    ),
    6: (
        "Cities, Market and Tannery. Sheep, cotton, furs and dyes.",
        "도시·시장·피혁 가공소. 양·면화·모피·염료.",
    ),
    7: ("Ivory. Minimum 1 before staffing.", "상아. 인력 보정 전 기본 1."),
    11: ("Aluminum.", "알루미늄."),
    13: (
        "Hydro 4, solar 5, nuclear 15. Oil Generator takes 2 fuel and 1 worker for up to 8. Copper and uranium.",
        "수력 4·태양광 5·원자력 15. 석유 발전소는 연료 2와 노동 1로 최대 8. 구리·우라늄.",
    ),
    14: (
        "Aluminum. Fuel shortages reduce output by up to half.",
        "알루미늄. 연료 부족 시 최대 절반 감산.",
    ),
    16: ("Copper, gold and silver.", "구리·금·은."),
    18: ("Stone and marble.", "석재·대리석."),
    19: (
        "Spices, sugar, salt, citrus and truffles.",
        "향신료·설탕·소금·감귤·송로버섯.",
    ),
    20: (
        "Synthetic Fuel Works needs 2 industrial coal, 1 industrial chemical and 2 workers for up to 2 fuel.",
        "합성연료 공장은 산업탄 2·화학제품 1·노동 2로 연료 최대 2.",
    ),
    21: ("Silk, furs and dyes.", "비단·모피·염료."),
    22: ("Wine and incense.", "와인·향."),
    23: (
        "Gold, silver, pearls, gems, ivory and marble. Jewelry and porcelain after Banking.",
        "금·은·진주·보석·상아·대리석. 은행업 이후 장신구·도자기.",
    ),
}
extra_orders = {
    1: ("Workshop 1", "작업장 1"),
    2: ("Factory 1", "공장 1"),
    3: ("Workshop and Factory 1 each", "작업장·공장 각 1"),
    4: ("Factory 1, Synthetic Fuel Works 2", "공장 1·합성연료 공장 2"),
    5: (
        "Factory, Hydro Plant and Shared Industrial Facilities 1 each",
        "공장·수력 발전소·공동 설비소 각 1",
    ),
    9: ("Synthetic Fuel Works 1", "합성연료 공장 1"),
    18: ("1 per city", "도시당 1"),
    20: (
        "Oil Generator 2, Motor Works 1. After Combustion, wartime armor, fleet and air orders, rationing cuts civilian demand by 1",
        "석유 발전소 2·자동차 공장 1. 연소 이후 전시 기갑·해군·공군 주문 합계 추가, 배급 시 민수 1 감소",
    ),
    21: (
        "Upper class plus 1 per 4 middle class, adjusted by law",
        "상류층 전원과 중산층 4명당 1, 법률 보정",
    ),
    22: (
        "Luxury clothes consumer base plus 1 per 3 middle class",
        "고급 의류와 같은 소비층에 중산층 3명당 1 추가",
    ),
    23: ("Same buyers as luxury clothes", "고급 의류와 동일 소비층"),
}
people = {
    0: 1,
    6: 2,
    7: 3,
    8: 5,
    10: 6,
    11: 8,
    13: 4,
    14: 8,
    15: 6,
    16: 5,
    17: 10,
    19: 5,
    20: 10,
}
catalog = []
for j, x in enumerate(goods):
    pane = "Ledger Details " + x
    manager = "Ledger Lines " + x
    catalog.append(nav(x + " · " + shops[j], labels[j] + " · " + ko[shops[j]], pane))
    cards = []
    for lang in (0, 1):
        product = labels if lang else goods
        facility = [ko[s] for s in shops] if lang else shops
        takes = [product[k] + " " + str(n) for k, n in recipes[j].items()]
        if j == 20:
            takes.append(("가용 석유" if lang else "available Oil") + " 1")
        if j == 14:
            takes.append(("연료" if lang else "Fuel") + " 1")
        takes.append(("노동 " if lang else "labor ") + str(labor[j]))
        buyers = [
            facility[k] + " " + str(rr[j]) for k, rr in enumerate(recipes) if j in rr
        ]
        if j in people:
            n = people[j]
            buyers.insert(0, f"인구 {n}명당 1" if lang else f"1 per {n} people")
        if j in extra_orders:
            buyers.append(extra_orders[j][lang])
        for group, local, types, k, n, penalty in arms:
            if j == k:
                buyers.append(
                    f"전시 {local} {n}기당 1 올림"
                    if lang
                    else f"war {group} 1 per {n} rounded up"
                )
        card = (
            ("공급 · " if lang else "Supply · ")
            + facility[j]
            + (" 라인당 기본 " if lang else " per line ")
            + str(volumes[j])
            + " ("
            + ", ".join(takes)
            + "). "
            + sources.get(j, ("", ""))[lang]
            + (" 수요 · " if lang else " Demand · ")
            + ", ".join(buyers)
            + "."
        )
        cards.append(card)
    obj = panel_data(pane)
    obj["text"] = tr(x + " — " + cards[0], labels[j] + " — " + cards[1])
    for target in [price(x), x + " Trade Quota", supply(x), demand(x)]:
        item = next(o for o in resources if o["name"] == target)
        item.setdefault("civilopediaText", []).append(dict(text=obj["text"]))
    next(o for o in buildings if o["name"] == shops[j]).setdefault(
        "civilopediaText", []
    ).append(dict(text=obj["text"]))
    more = [
        nav("Manage production lines", "생산 라인 관리", manager),
        nav("All suppliers", "전체 공급처 목록", "Ledger Directory"),
    ]
    more.append(
        nav(
            "Research required · " + tech[j],
            "해금 기술 · " + ko_tech[tech[j]],
            "Ledger Directory",
            low("[Researched [" + tech[j] + "] Technologies]", 1),
        )
    )
    for k, site in {13: "Oil Generator", 20: "Synthetic Fuel Works"}.items():
        if j == k:
            for source in ([20] if k == 13 else [4, 9]):
                more.append(
                    nav(
                        site + " · short of " + goods[source],
                        ko[site] + " · " + labels[source] + " 부족",
                        "Ledger Details " + goods[source],
                        high("[" + site + "] Buildings", 0)
                        + " "
                        + high(goods[source] + " Shortfall", 0),
                    )
                )
    for k in list(recipes[j]) + ([20] if j == 14 else []):
        more.append(
            nav(
                "Input short · " + goods[k],
                "원료 부족 · " + labels[k],
                "Ledger Details " + goods[k],
                high(goods[k] + " Shortfall", 0),
            )
        )
    if j == 20:
        more.append(
            nav(
                "No oil for refining",
                "정유용 석유 없음",
                "Ledger Resources",
                low("Available Oil", 1),
            )
        )
    more.append(
        nav(
            "Understaffed · labor market",
            "인력 미달 · 노동 시장",
            "Ledger Jobs",
            high("Labor Shortage", 0),
        )
    )
    if j in (5, 11, 12, 16, 20):
        more.append(nav("Military orders", "군수 주문", "Ledger War"))
    options(pane)[:0] = more
    count = x + " Shifts"
    slots = x + " Open Slots"
    open_cond = (
        high("[Researched [Industrialization] Technologies]", 0)
        + " "
        + high("[" + shops[j] + "] Buildings", 0)
    )
    rows = [
        line_action(
            "Add one line for 20 private capital",
            "추가 라인 1개 가동 · 민간 자본 20",
            manager,
            open_cond + " " + high(slots, 0) + " " + high("Private Capital", 19),
            "Instantly consumes [20] [Private Capital]",
            setstock(count, f"[{count}]+1"),
            setstock(slots, f"[{slots}]-1"),
        ),
        line_action(
            "Retire one extra line without refund",
            "추가 라인 1개 폐쇄 · 환급 없음",
            manager,
            high(count, 0),
            setstock(count, f"[{count}]-1"),
            setstock(slots, f"[{slots}]+1"),
        ),
        nav(
            "Requires Industrialization",
            "산업화 연구 필요",
            pane,
            low("[Researched [Industrialization] Technologies]", 1),
        ),
        nav(
            "Build " + shops[j],
            "먼저 건설 · " + ko[shops[j]],
            pane,
            low("[" + shops[j] + "] Buildings", 1),
        ),
        nav(
            "Need 20 private capital",
            "민간 자본 20 필요",
            pane,
            low("Private Capital", 20),
        ),
        nav(
            "No free slots this settlement",
            "이번 결산의 빈자리 없음",
            pane,
            open_cond + " " + low(slots, 1),
        ),
    ]
    page(
        manager,
        x + " lines",
        labels[j] + " 생산 라인",
        rows + series(count, 30, parent=manager) + series(slots, 30, parent=manager),
        pane,
        "Up to three extras per base site. Same workers and inputs. Changes apply next settlement. Lost sites remove excess lines.",
        "기본 시설당 3개까지 추가. 같은 노동과 원료가 필요합니다. 다음 결산에 적용하며 시설을 잃으면 초과 라인은 사라집니다.",
    )
options(home).insert(
    -1, nav("Supply directory", "상품별 공급·수요 찾기", "Ledger Directory")
)
page(
    "Ledger Directory",
    "Supply directory",
    "공급·수요 찾기",
    catalog,
    home,
    "Select a product, including locked products. Demand counts each line. Population demand rounds down after unlock.",
    "미해금 상품도 조회할 수 있습니다. 생산시설 수요는 라인별로 합산하며 인구 수요는 해금 후 내림합니다. 상세 화면의 뒤로 가기는 해당 시장으로 이동합니다.",
)
war = panel_data("Ledger War")
war["text"] = tr(
    "War only. Round up each class separately after research. Deficit is total unmet demand capped at military orders. Tap a class for its supply chain.",
    "전시·해당 기술 연구 후 병과별로 올림합니다. 전체 미충족량 중 군수 주문 한도까지 보급 부족으로 잡힙니다. 병과를 눌러 공급망을 확인하세요.",
)
war_help = [
    (
        "Rifling · gunpowder, ranged gunpowder and siege. Reserve up to 100 rounds. Shortage also costs 8% production.",
        "강선 · 화약·원거리 화약·공성 합산. 여분 탄약 최대 100 비축. 부족 시 전국 생산력도 8% 감소.",
    ),
    (
        "Industrialization · armored units. Also check fuel.",
        "산업화 · 기갑. 연료도 확인하세요.",
    ),
    (
        "Industrialization · melee and ranged ships, carriers and submarines. Check fuel too.",
        "산업화 · 근접·원거리 수상함, 항모, 잠수함. 연료도 확인하세요.",
    ),
    (
        "Electronics · fighters, bombers and helicopters. Check fuel too.",
        "전자공학 · 전투기·폭격기·헬기. 연료도 확인하세요.",
    ),
]
links = []
for i, (group, local, types, j, n, penalty) in enumerate(arms):
    target = "Ledger Orders " + group
    war_help[i] = (
        war_help[i][0] + f" {goods[j]} 1 per {n}.",
        war_help[i][1] + f" {n}기당 {labels[j]} 1, 올림.",
    )
    links.append(
        nav(
            f"{group} · {goods[j]} 1 per {n}",
            f"{local} · {n}기당 {labels[j]} 1",
            target,
        )
    )
    page(
        target,
        group + " orders",
        local + " 보급",
        [
            nav(
                shops[j] + " · " + goods[j],
                ko[shops[j]] + " · " + labels[j],
                "Ledger Details " + goods[j],
            )
        ]
        + series(group + " Requisitions", 40, parent=target)
        + series(group + " Deficit", 40, parent=target)
        + series(supply(goods[j]), 80, parent=target)
        + series(demand(goods[j]), 80, parent=target),
        "Ledger War",
        war_help[i][0] + f" Strength −{penalty}% if short.",
        war_help[i][1] + f" 부족 시 전투력 −{penalty}%.",
    )
links.append(nav("Fuel · combined orders", "연료 · 합산 주문", "Ledger Orders Fuel"))
options("Ledger War")[:0] = links
page(
    "Ledger Orders Fuel",
    "Fuel orders",
    "연료 보급",
    [nav("Refining and synthesis", "정유·합성연료", "Ledger Details Fuel")]
    + series("Fuel Orders", 60, parent="Ledger Orders Fuel")
    + series("Fuel Coverage", 100, "%", parent="Ledger Orders Fuel"),
    "Ledger War",
    "After Combustion add armor, fleet and air orders. Under 50% coverage costs 5% production and, for wartime orders, 10% strength for armor, fighters, bombers and fleet.",
    "연소 이후 기갑·해군·공군 주문 수만큼 추가. 총 연료 충족률 50% 미만이면 생산력 −5%, 전시 군수 주문이 있으면 기갑·해군·전투기·폭격기 전투력 −10%. 헬기는 연료 전투력 감점 제외.",
)

# A dedicated national page shows both the eligibility rules and decisions taken.
for code, local, civ, lawrows, stories in nat_records:
    key = "Ledger History " + code
    options(home).insert(-1, nav("National economic history", "국가 경제사", key, civ))
    records = [nav(en, kr, key, guard) for en, kr, guard in lawrows]
    for i, (en, kr) in enumerate(stories):
        records.append(
            nav("Recorded · " + en, "기록 · " + kr, key, high("National Stage", i))
        )
    for k, choices in [
        (
            "Plan Path",
            [
                ("Industrial investment", "집중 투자"),
                ("Household relief", "민생 안정"),
                ("Local procurement", "국산화 지원"),
            ],
        ),
        (
            "Legacy Choice",
            [
                ("Large firms", "대기업"),
                ("Research", "기술 입국"),
                ("Shared growth", "동반 성장"),
            ],
        ),
        (
            "Rescue Path",
            [("Restructure", "구조조정"), ("Emergency support", "긴급 지원")],
        ),
        (
            "Reform Path",
            [("Restore trust", "신뢰 회복"), ("Restart business", "기업 재건")],
        ),
    ]:
        for n, (en, kr) in enumerate(choices, 1):
            records.append(nav(k + " · " + en, ko[k] + " · " + kr, key, match(k, n)))
    era = int(next(r[2] for r in nations if r[0] == code))
    start, goal = (2000, 6000) if code == "Korea" else (era * 400, era * 1000)
    era_en = ["", "Classical", "Medieval", "Renaissance", "Industrial"][era]
    era_kr = ["", "고전", "중세", "르네상스", "산업"][era]
    if code == "Korea":
        era_en += " and Industrialization"
        era_kr += " 및 산업화 연구"
    cities = 3 if era >= 3 else 2
    records += [
        nav(
            "Plan growth met · 50%",
            "계획 대비 50% 성장 달성",
            key,
            stage(1) + " " + high("National Growth", 0),
        ),
        nav(
            "Plan growth pending · 50%",
            "계획 대비 50% 성장 미달",
            key,
            stage(1) + " " + low("National Growth", 1),
        ),
    ]
    records += series("National Wait", 12, parent=key)
    page(
        key,
        code + " economic history",
        local + " 경제사",
        records,
        home,
        f"{stories[0][0]} · {era_en}, {cities} cities, GDP {start}. {stories[1][0]} · GDP {goal} and 50% growth from plan, living 55, confidence 65. Parliament and pending events go first.",
        f"{stories[0][1]} · {era_kr}, 도시 {cities}, GDP {start}. {stories[1][1]} · GDP {goal} 이상 및 계획 대비 50% 성장, 생활 55, 신뢰 65. 의회·기존 사건 우선.",
    )

# Native resources are map inputs, not additional consumable batches.
raw_products = [
    [0, 6],
    [0, 6],
    [0, 6],
    [0],
    [0],
    [18],
    [0],
    [0],
    [2],
    [4],
    [20],
    [11, 14],
    [13],
    [6, 21],
    [6],
    [6, 21],
    [21],
    [19],
    [19],
    [0, 19],
    [0],
    [0, 19],
    [19],
    [23],
    [16, 23],
    [16, 23],
    [23],
    [23],
    [23],
    [7, 23],
    [18, 23],
    [22],
    [22],
    [13, 16],
    [0],
]
assert len(raw_products) == len(raw_names)
for i, (name, kr) in enumerate(raw_names.items()):
    group = next(
        "Ledger " + cat
        for cat, _, names, _ in raw_groups
        if name.replace(" ", "_") in names.split()
    )
    key = "Ledger Deposit " + name
    for row in options(group):
        if row["text"].startswith(name + " "):
            row["uniques"][-1] = call(key)
    source = (
        "Improve the tile and assign a citizen. No consumption by the mod."
        if i < 7
        else "Connect the resource or import it. The mod uses available copies without consuming extra units."
    )
    local = (
        "타일을 개발하고 시민을 배치하세요. 모드에서 별도로 소모하지 않습니다."
        if i < 7
        else "자원을 연결하거나 수입하세요. 교역·기존 사용 후 가용량을 보며 모드에서 추가 소모하지 않습니다."
    )
    if name == "Salt":
        source += " Adds food storage."
        local += " 식료품 저장 한도도 증가합니다."
    if name == "Horses":
        source += " Before Industrialization only."
        local += " 산업화 전까지만 농업에 기여합니다."
    if i >= 13:
        source += " Counts towards luxury variety."
        local += " 사치품 다양성에 포함됩니다."
    page(
        key,
        name,
        kr,
        [
            nav(
                "View · " + goods[j],
                "관련 상품 · " + labels[j],
                "Ledger Details " + goods[j],
            )
            for j in raw_products[i]
        ],
        group,
        source,
        local,
    )
