"""Domestic network, city charters and industrial accounts."""

# A charter is a local building. No national stock is used as a city flag.
districts = [
    ("Farm District", "농업 특화구", 0, "Granary", "food", "식료품"),
    ("Ore District", "광업 특화구", 2, "Workshop", "industrial iron", "산업철"),
    ("Garment District", "경공업 특화구", 6, "Market", "clothing", "의류"),
    ("Metallurgy District", "중공업 특화구", 5, "Iron Foundry", "steel", "강재"),
    ("Ordnance District", "군수 특화구", 12, "Steel Mill", "ammunition", "탄약"),
    ("Grid District", "에너지 특화구", 13, "Factory", "electricity", "전력"),
    (
        "Finance District",
        "금융 특화구",
        "Bank",
        "Market",
        "private capital",
        "민간 자본",
    ),
    (
        "Shipping District",
        "무역 특화구",
        "Trade Exchange",
        "Harbor",
        "trade capacity",
        "무역 처리량",
    ),
    ("Academy District", "학술 특화구", "University", "Library", "science", "과학"),
]
district_goods = {j: name for name, _, j, *_ in districts if isinstance(j, int)}


def regional_buildings():
    for name, title, j, partner, product, local in districts:
        source = shops[j] if isinstance(j, int) else j
        ico = (
            source
            if isinstance(j, int)
            else {
                "Bank": "Investment Office",
                "Trade Exchange": "Freight Terminal",
                "University": "Research Fund",
            }[j]
        )
        icons[name] = "BuildingIcons/" + ico
        gain = 1 if isinstance(j, int) else 3
        extra = " while producing" if gain == 1 else ""
        suffix = " 생산 중" if gain == 1 else ""
        buildings.append(
            dict(
                name=tr(name, title),
                cost=85,
                maintenance=1,
                requiredTech="Currency",
                uniques=[
                    "Only available <in cities with a ["
                    + source
                    + "]> <in cities with a ["
                    + partner
                    + "]>"
                ]
                + [
                    "Unavailable <in cities with a [" + other + "]> <hidden from users>"
                    for other, *_ in districts
                    if other != name
                ]
                + [
                    comment(
                        f"One district per city. +{gain} {product}{extra}. Sell to change specialization.",
                        f"도시당 특화구 하나. {local}{suffix} +{gain}. 변경하려면 매각하세요.",
                    )
                ],
                **({"science": 3} if j == "University" else {}),
            )
        )
    for name, title, req, amount, cost, art in [
        ("Relay Station", "역참", "The Wheel", 2, 50, "Shared Logistics Network"),
        ("Goods Station", "화물 철도역", "Railroads", 6, 175, "Freight Terminal"),
    ]:
        buildings.append(
            dict(
                name=tr(name, title),
                requiredTech=req,
                cost=cost,
                maintenance=1,
                uniques=[
                    comment(
                        f"Domestic transport +{amount}.", f"국내 운송 서비스 +{amount}."
                    )
                ],
            )
        )
        icons[name] = "BuildingIcons/" + art


metric(
    "Linked Markets", "수도 연결 도시", "[[in all cities connected to capital] Cities]"
)
metric(
    "Transport Supply",
    "운송 서비스 공급",
    f"6+3*[Linked Markets]+2*{b('Relay Station')}+6*{b('Goods Station')}+4*{b('Harbor')}+5*{b('Freight Terminal')}+2*{b('Shared Logistics Network')}",
)
metric(
    "Transport Need",
    "운송 서비스 수요",
    f"2*[Cities]+floor({pop}/10)+floor(([Port Volume]+[Port Sales])/4)+{b('Factory')}+[Wartime]*[Cities]",
)
metric("Transit Gap", "운송 서비스 부족", "max(0,[Transport Need]-[Transport Supply])")
metric("Market Reach", "시장 접근성", "max(70,100-5*[Transit Gap])")
effects(high("Transit Gap", 0), Production=-3)
effects(high("Transit Gap", 3), Gold=-4)
stock("Mill Method", "제철 공정")
metric(
    "Electric Furnaces",
    "전기로 가동",
    f"{techflag('Electricity')}*{yes('[Mill Method]')}*{yes('[Steel Load]')}*{yes('[Electric Power Surplus]-1')}",
)
metric(
    "Steel Upgrade",
    "강재 공정 개선",
    f"[Electric Furnaces]*(1+{techflag('Computers')}*{isval('Mill Method',2)}*{yes('[Electric Power Surplus]-3')})",
)
stock("Army Contract", "평시 군수 계약")
metric(
    "Contract Batch",
    "계약 탄약 생산",
    f"(1-[Wartime])*{yes('[Ammunition Load]')}*{techflag(tech[12])}*min(max(0,100-[Supply Reserve]),2*[Army Contract])*{yes('[Gold]-19')}*{yes('[Steel Surplus]')}*{yes('[Industrial Chemicals Surplus]')}",
)
rules.append(
    "Triggers a [Army procurement] event <upon turn start> "
    + high("Cities", 0)
    + " <hidden from users>"
)


def local_output(j, expr):
    x = goods[j]
    if j in district_goods:
        expr = (
            f"({expr})+min({b(district_goods[j])},floor([{x} Load]/4),max(0,({expr})))"
        )
    if j >= 8 or j in (3, 5, 6, 7):
        expr = f"floor((({expr})*[Market Reach]+50)/100)"
    if j == 5:
        expr = f"({expr})+[Steel Upgrade]*{yes('('+expr+')')}"
    return expr


def local_accounts():
    metric(
        "Wage Gauge",
        "명목 임금 지수",
        f"max(60,min(145,100+min(18,2*[Labor Shortage])-min(18,3*[Displaced Workers])+6*{law('Collective Bargaining')}-4*{law('Factory Discipline')}-10*{yes('[Depression Turns]')}))",
    )
    metric(
        "Real Pay",
        "실질 구매력",
        f"min(200,floor(400*([Wage Gauge]+5*{law('Light Taxation')}-5*{law('Heavy Taxation')}-3*{law('Consumption Levy')})/max(160,2*[Foodstuffs Price]+[Clothing Price]+[Furniture Price])))",
    )
    metric(
        "Food Substitution",
        "가공식품 대체분",
        "min([Foodstuffs Shortfall],max(0,[Processed Food Surplus]))",
    )
    metric(
        "Clothing Substitution",
        "고급 의류 대체분",
        "min([Clothing Shortfall],floor(4*[Luxury Clothes Surplus]/5))",
    )
    metric(
        "War Burn", "전시 탄약 순소모", "max(0,[Ground War Demand]-[Ammunition Output])"
    )
    metric(
        "War Endurance",
        "자급 전시 지속 턴",
        "min(100,floor([Supply Reserve]/max(1,[War Burn])))",
    )
    for j, x in enumerate(goods):
        # Five successive flow observations, including turns without imports.
        for kind, title, value in [
            ("Imports", "수입량", f"[{x} Net Imports]"),
            (
                "Receipts",
                "유입량",
                f"[{x} Net Imports]+max(0,[{x} Output]-[{x} Exports])",
            ),
        ]:
            for lag in range(4, -1, -1):
                metric(
                    f"{x} {kind} Lag {lag}",
                    f"{labels[j]} {title} {lag}턴 전",
                    f"[{x} {kind} Lag {lag-1}]" if lag else value,
                )
        totals = lambda kind: "+".join(f"[{x} {kind} Lag {i}]" for i in range(5))
        metric(
            x + " Reliance",
            labels[j] + " 수입 의존도",
            f"floor(100*({totals('Imports')})/max(1,{totals('Receipts')}))",
        )
        metric(
            x + " World Share",
            labels[j] + " 세계 생산 점유율",
            f"min(100,floor(100*[{x} Output]/max(1,[[{x} Output] resource of [Major] Civilizations])))",
        )


def regional_pages():
    regional_buildings()
    # The contract buys a reserve batch. Input orders draw down current supplies.
    silent(
        "Army procurement",
        [
            act(
                high("Contract Batch", 0),
                setstock(
                    "Supply Reserve", "min(100,[Supply Reserve]+[Contract Batch])"
                ),
                *[
                    f"Gain [-{5*n}] [Gold] " + match("Contract Batch", n)
                    for n in range(1, 5)
                ],
            )
        ],
    )
    panel = "Ledger Network"
    link(home, "Domestic network and procurement", "국내 물류와 조달", panel)
    tab = "Ledger Bottlenecks"
    link("Ledger Outlook", "Find bottlenecks", "경제 병목 진단", tab)
    rows = [nav("Find bottlenecks", "경제 병목 진단", tab)]
    for key, n in [
        ("Linked Markets", 20),
        ("Transport Supply", 60),
        ("Transport Need", 60),
        ("Transit Gap", 20),
        ("Market Reach", 100),
        ("Wage Gauge", 145),
        ("Real Pay", 200),
        ("Food Substitution", 20),
        ("Clothing Substitution", 20),
        ("Contract Batch", 4),
        ("Steel Upgrade", 2),
    ]:
        rows += series(key, n, parent=panel)
    rows += [
        nav(
            "Ammunition is sustainable",
            "탄약 국내 생산으로 유지 가능",
            panel,
            low("War Burn", 1),
        )
    ]
    for n in range(101):
        label = str(n) + ("+" if n == 100 else "")
        rows.append(
            nav(
                "Ammunition lasts · " + label,
                "수입 단절 시 탄약 지속 · " + label + "턴",
                panel,
                require(high("War Burn", 0), match("War Endurance", n)),
            )
        )
    for key, title, kr, opts, hint, kor in [
        (
            "Army Contract",
            "Peacetime procurement",
            "평시 군수 계약",
            [
                ("No procurement", "계약 없음"),
                ("Order two", "2개 조달"),
                ("Order four", "4개 조달"),
            ],
            "Reserve only. Requires Rifling, active munitions, 20 gold and previous steel and chemical surplus. Each batch uses one steel and one chemical. Five gold per unit.",
            "비축 전용. 강선·군수 공장 가동·20금·직전 강재와 화학제품 잉여 필요. 한 번에 강재와 화학제품 각 1 소비, 탄약당 5금.",
        ),
        (
            "Mill Method",
            "Steel process",
            "제철 공정",
            [
                ("Conventional", "기존 공정"),
                ("Electric furnace", "전기로"),
                ("Computer control", "컴퓨터 제어"),
            ],
            "Electricity and two spare power permit one extra steel. Computers and four spare power permit two. Uses two power per step.",
            "전기 연구와 전력 잉여 2면 강재 +1. 컴퓨터 연구와 잉여 4면 +2. 단계당 전력 2 소모. 전력 부족 시 자동 하향.",
        ),
    ]:
        child = "Regional " + key
        rows.append(nav(title, kr, child))
        page(child, title, kr, switch(child, key, opts), panel, hint, kor)
    page(
        panel,
        "Domestic network and procurement",
        "국내 물류와 조달",
        rows,
        home,
        "Last settlement. Link cities to the capital or build relay stations. War estimates hold output constant.",
        "직전 결산 기준. 수도 연결 또는 역참으로 운송력을 늘리세요. 탄약은 현재 생산량 유지 가정입니다.",
    )
    link("Ledger War", "Ammunition and contracts", "탄약 지속 기간과 계약", panel)
    rows = []
    for en, kr, target, guard in [
        (
            "Transport gap · connect cities",
            "운송 부족 · 수도 연결 또는 역참 건설",
            panel,
            high("Transit Gap", 0),
        ),
        (
            "Hiring gap · reduce shifts",
            "인력 부족 · 가동률 조정",
            "Ledger Jobs",
            high("Labor Shortage", 0),
        ),
        (
            "Weak real pay · review taxes",
            "구매력 저조 · 조세 검토",
            "Ledger Laws",
            low("Real Pay", 80),
        ),
        (
            "Investment blocked · capital below 200",
            "투자 제약 · 민간 자본 200 미만",
            "Ledger Investment",
            low("Private Capital", 200),
        ),
        (
            "Private construction paused",
            "민간 건설 중지 상태",
            "Ledger Investment",
            match("Builder Mandate", 2),
        ),
        (
            "Waiting for construction cooldown",
            "민간 건설 대기 중",
            "Ledger Investment",
            high("Builder Cooldown", 0),
        ),
        (
            "No viable site or inputs",
            "투자 부지·원료·연구 요건 확인",
            "Ledger Investment",
            require(
                high("Private Capital", 199),
                low("Builder Cooldown", 1),
                low("Best Opportunity", 1),
                low("Builder Mandate", 2),
            ),
        ),
        (
            "Short war reserve · less than five turns",
            "탄약 비축 5턴 미만 · 조달 검토",
            panel,
            require(high("War Burn", 0), low("War Endurance", 5)),
        ),
        (
            "No foreign partners",
            "개방 국경 상대 없음",
            "Ledger Exchange",
            require(high("[Trade Exchange] Buildings", 0), low("Foreign Partners", 1)),
        ),
    ]:
        rows.append(nav(en, kr, target, guard))
    for j, x in enumerate(goods):
        label = labels[j]
        detail = "Ledger Details " + x
        rows += [
            nav(
                x + " · no plant",
                label + " · 생산 시설 없음",
                detail,
                require(
                    high(x + " Shortfall", 0), low("[" + shops[j] + "] Buildings", 1)
                ),
            ),
            nav(
                x + " · heavy import reliance",
                label + " · 수입 의존 60% 이상",
                detail,
                high(x + " Reliance", 59),
            ),
            nav(
                x + " · orders waiting",
                label + " · 무역 미체결",
                "Exchange order " + x,
                require(
                    high(x + " Wait Age", 1), high("[Trade Exchange] Buildings", 0)
                ),
            ),
        ]
        for i in needs(j):
            rows.append(
                nav(
                    x + " · missing " + goods[i],
                    label + " · " + labels[i] + " 부족",
                    "Ledger Details " + goods[i],
                    require(
                        high(x + " Shortfall", 0), high(goods[i] + " Shortfall", 0)
                    ),
                )
            )
        for suffix, en, kr in [
            (" Reliance", "Five-turn imports", "5턴 수입 의존도"),
            (" World Share", "World output share", "세계 생산 점유율"),
        ]:
            for a, z in [(0, 0), (1, 19), (20, 39), (40, 59), (60, 79), (80, 100)]:
                pct = f" {a}–{z}%" if z else " 0%"
                link(detail, en + pct, kr + pct, tab, between(x + suffix, a, z))
        link(
            detail,
            "Investment front-runner",
            "최우선 투자 후보",
            tab,
            match("Private Project", j + 1),
        )
    page(
        tab,
        "Find bottlenecks",
        "경제 병목 진단",
        rows,
        "Ledger Outlook",
        "Select a warning to inspect the relevant sector. Shares reflect the latest available turns.",
        "항목을 눌러 해당 분야로 이동합니다. 세계 점유율은 각국 최근 결산 기준입니다.",
    )
