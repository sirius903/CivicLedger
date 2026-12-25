"""Report controls and a single atomic line purchase per AI settlement."""


def gated(item, guard):
    item["uniques"].insert(0, "Only available " + guard)
    return item


def switch(page_name, key, values, emergency=False):
    result = []
    for idx, (en, kr) in enumerate(values):
        result.append(nav("Active · " + en, "현재 · " + kr, page_name, match(key, idx)))
        action = line_action(en, kr, page_name, user, setstock(key, idx))
        action["uniques"].insert(0, "Unavailable " + match(key, idx))
        if emergency and idx == 4:
            gated(action, high("Emergency Authority", 0))
        result.append(action)
    return result


def link(parent, en, kr, child, guard=""):
    options(parent).insert(-2 if parent != home else -1, nav(en, kr, child, guard))


summary = "Ledger Outlook"
allocation = "Ledger Distribution"
link(home, "Overview and diagnosis", "경제 요약과 진단", summary)
link(home, "Distribution policy", "공급 방침", allocation)
page(
    allocation,
    "Distribution policy",
    "공급 방침",
    switch(allocation, "Distribution Plan", plans),
    home,
    "Next settlement. Reserve household orders (production −3%), prioritize factories (growth −4%), reserve wartime orders (gold −5%) or offer another export per eligible industry (gold +4%). Existing contracts stand.",
    "다음 결산에 적용합니다. 민생은 가계 물량 확보(생산력 −3%), 산업은 공장 우선(성장 −4%), 군수는 전시 주문 확보(금 −5%), 수출은 교역 가능 업종별 한도 +1(금 +4%). 기존 계약은 유지됩니다.",
)
summary_rows = [
    nav(
        "Early warning · GDP down over 4%",
        "조기 경보 · GDP 4% 초과 하락",
        "Ledger Finance",
        high("Crisis Watch", 0),
    ),
    nav("Law combinations", "법률 조합 안내", "Ledger Combinations"),
]
for key, limit in [
    ("Economic Progress", 100),
    ("GDP Index", 250),
    ("Business Confidence", 100),
    ("Social Unrest", 100),
    ("Shortage Count", 24),
    ("Distressed Industries", 24),
    ("Overtime Burden", 5),
]:
    summary_rows += series(
        key, limit, "%" if key == "Economic Progress" else "", summary
    )
for j, x in enumerate(goods):
    summary_rows.append(
        nav(
            "Shortage · " + x,
            "공급 부족 · " + labels[j],
            "Ledger Lines " + x,
            high(x + " Shortfall", 0),
        )
    )
for key in [
    "Easy Credit",
    "Safety Net",
    "Resource Autonomy",
    "War Economy",
    "Labor Accord",
]:
    summary_rows.append(
        nav(
            "Law combination · " + key,
            "법률 조합 · " + ko[key],
            "Ledger Laws",
            high(key, 0),
        )
    )
page(
    summary,
    "Overview and diagnosis",
    "경제 요약과 진단",
    summary_rows,
    home,
    "GDP and living standards are on the world bar. GDP index 100 means no change over ten turns. Select shortages for inputs and remedies.",
    "GDP와 생활 수준은 세계 화면 상단에 있습니다. GDP 지수 100은 10턴 전과 같은 값입니다. 부족 품목을 누르면 필요한 원료와 조치가 표시됩니다.",
)
mobilize = "Ledger Mobilization"
link("Ledger War", "Mobilization forecast", "전시 동원 예상", mobilize)
outlook = []
for key, kr, types, j, per, penalty in arms + [("Fuel", "연료", [], 20, 0, 10)]:
    detail = "Ledger Forecast " + key
    outlook.append(nav(key + " · " + goods[j], kr + " · " + labels[j], detail))
    info = []
    for field in [
        key + " Projection",
        key + " War Demand",
        goods[j] + " Supply",
        key + " War Gap",
    ]:
        info += series(field, 100, parent=detail)
    if j == 12:
        info += series("Supply Reserve", 100, parent=detail)
        info.append(
            nav(
                "No reserve draw", "비축 탄약 소모 없음", detail, low("Reserve Draw", 1)
            )
        )
        info += [
            gated(o, high("Reserve Draw", 0))
            for o in series("Reserve Endurance", 30, parent=detail)
        ]
    risk = high("Projected Fuel Crisis", 0) if j == 20 else high(key + " War Gap", 0)
    info.append(
        nav(
            f"Strength risk −{penalty}%",
            f"전투력 감소 예상 −{penalty}%",
            "Ledger Details " + goods[j],
            risk,
        )
    )
    outlook.append(nav("At risk · " + key, "동원 위험 · " + kr, detail, risk))
    info.append(nav(shops[j], ko[shops[j]], "Ledger Details " + goods[j]))
    page(
        detail,
        key + " forecast",
        kr + " 동원 예상",
        info,
        mobilize,
        "Current supply held constant. Check the separate fuel penalty too. Ammunition endurance assumes unchanged demand.",
        "현재 공급을 고정한 추정치입니다. 연료 감점은 따로 확인하세요. 탄약 지속 턴은 같은 수요에서 비축량으로 버티는 기간입니다.",
    )
page(
    mobilize,
    "Mobilization forecast",
    "전시 동원 예상",
    outlook,
    "Ledger War",
    "Current units and technology. Forecast excludes future trade losses and workforce changes.",
    "현재 병력·기술 기준입니다. 개전 후 무역 단절과 동원 인력 변화는 제외합니다.",
)
automated = []
fallback = []
for j in priority:
    x = goods[j]
    manager = "Ledger Lines " + x
    pane = "Ledger Details " + x
    slot = x + " Open Slots"
    schedule = x + " Schedule"
    items = options(manager)
    buy = next(
        row for row in items if row["text"] == "Add one line for 20 private capital"
    )
    gated(buy, constraints(j))
    buy["uniques"][-1:-1] = reserve(j)
    purchase = [
        u for u in buy["uniques"] if u.startswith(("Instantly consumes ", "Set ["))
    ]
    assert len(purchase) == 3 + len(checks(j))
    preview = []
    controls = "Ledger Schedule " + x
    for idx, (en, kr) in enumerate(rates):
        preview.append(
            nav(
                "Operating schedule · " + en,
                "가동률 조정 · " + kr,
                controls,
                match(schedule, idx),
            )
        )
    manual = switch(controls, schedule, rates, True)
    for row in manual[1::2]:
        row["uniques"].insert(-1, setstock(x + " Director", 0))
    page(
        controls,
        x + " schedule",
        labels[j] + " 가동률",
        manual,
        manager,
        "Next settlement, main production lines only. Labor and inputs round up. Overtime raises unrest. Emergency needs war or central planning without a labor accord. Return to normal before expanding.",
        "다음 결산부터 주 시설과 그 증설분에 적용합니다. 인력·원료는 올림 계산합니다. 초과 근무는 불만을 높입니다. 비상 생산은 전시 또는 계획경제에서 노사 합의가 없을 때만 가능합니다. 증설 전 정상 가동으로 전환하세요.",
    )
    preview.append(
        nav(
            "Restore normal schedule before expanding",
            "증설 전 정상 가동으로 전환",
            controls,
            high(schedule, 0),
        )
    )
    for key, n, target in checks(j):
        preview.append(
            nav(
                "Need " + str(n) + " · " + key,
                ko[key] + f" {n} 필요 · 확보처 보기",
                target,
                low(key, n),
            )
        )
    preview.append(
        nav(
            "Low staffing · check jobs",
            "인력 부족 · 노동 시장 확인",
            "Ledger Jobs",
            high("Labor Shortage", 0),
        )
    )
    preview.append(
        nav(
            "Selling below cost · reconsider expansion",
            "심각한 적자 · 증설 재검토",
            pane,
            high(x + " Loss", 0),
        )
    )
    preview.append(
        nav(
            "Excess output · consider reducing",
            "미판매 잉여 · 감산 검토",
            controls,
            high(x + " Waste", 0),
        )
    )
    if j == 20:
        preview.append(
            nav(
                "No crude · consider synthetic fuel",
                "석유 부족 · 합성연료 공장 검토",
                pane,
                low("Spare Crude", 1),
            )
        )
    if needs(j):
        confirm = "Ledger Advance " + x
        cost_guard = require(
            high(techflag("Industrialization"), 0),
            high(b(shops[j])[1:-1], 0),
            high(slot, 0),
            high(capital, 19),
            match(schedule, 0),
            high("Hiring Pool", labor[j] - 1),
        )
        for k, n in needs(j).items():
            preview.append(
                nav(
                    "Plan ahead despite shortage · " + goods[k],
                    "원료 부족 감수하고 선제 증설 · " + labels[k],
                    confirm,
                    require(cost_guard, low(goods[k] + " Budget", n)),
                )
            )
        page(
            confirm,
            "Advance expansion · " + x,
            "선제 증설 · " + labels[j],
            [
                line_action(
                    "Spend 20 anyway",
                    "위험 감수 · 민간 자본 20 지출",
                    manager,
                    require(user, cost_guard),
                    *purchase,
                )
            ],
            manager,
            "Output may be zero until raw materials arrive. No refund.",
            "원료 확보 전에는 생산량이 0일 수 있습니다. 환급은 없습니다.",
        )
    items[:0] = preview
    details = panel_data(manager)
    requirements = ", ".join(f"{key} {n}" for key, n, _ in checks(j))
    local = ", ".join(f"{ko[key]} {n}" for key, n, _ in checks(j))
    details["text"] = tr(
        f"{x} · One line at full staffing and inputs yields {volumes[j]} before bonuses. Needs {requirements}. Up to three extra lines per site. Applies next turn.",
        f"{labels[j]} · 정상 가동 및 원료 충족 시 추가 라인당 기본 생산 {volumes[j]}. 필요량은 {local}. 기본 시설당 3개까지, 다음 결산에 적용됩니다.",
    )
    actions = purchase + [setstock("Auto Line", j + 1)]
    guard = require(
        low(x + " Loss", 3),
        high(techflag("Industrialization"), 0),
        high(b(shops[j])[1:-1], 0),
        high(slot, 0),
        constraints(j),
    )
    automated.append(
        act(require(guard, high(capital, 39), high(x + " Shortfall", 1)), *actions)
    )
    fallback.append(
        act(
            require(guard, high(capital, 199), high(x + " Shortfall", 0)),
            *actions,
            setstock(build_wait, 8),
            setstock("Investment Result", 3),
        )
    )
    options(desk).insert(
        -2,
        nav(
            "Last automatic line · " + x,
            "최근 자동 증설 · " + labels[j],
            manager,
            match("Auto Line", j + 1),
        ),
    )
silent("AI line purchase", automated)
silent("Private line fallback", fallback)
rules.append(
    invoke(
        "AI line purchase",
        require(
            "<upon turn end>",
            "<for [AI player] Civilizations>",
            high("Cities", 0),
            low(project, 1),
            low(build_wait, 1),
        ),
    )
)
rules.append(
    invoke(
        "Private line fallback",
        require(
            "<upon turn end>",
            free,
            user,
            match(mode, 1),
            low(project, 1),
            low(build_wait, 1),
            high(capital, 199),
        ),
    )
)

for name, en, kr in [
    (
        "Investment Office",
        "Private facility cost 50 instead of 60 from the next settlement. Extra lines still cost 20.",
        "다음 결산부터 민간 신설 비용 60 → 50. 추가 라인은 20 유지.",
    ),
    (
        "Household Census",
        "One extra worker per office, capped at population divided by ten. Reduces unrest from displacement by one nationwide.",
        "조사국당 노동 1 추가, 전국 인구 10명당 1명 한도. 실직 발생 시 전국 불만 증가량 1 완화, 중복 불가.",
    ),
    (
        "Market Price Board",
        "One board moves prices 5% closer to 100 nationwide, rounded down. Does not stack.",
        "전국 시세와 기준가 100의 차이를 5% 완화한 후 내림. 중복 불가.",
    ),
    (
        "Economic Observatory",
        "At confidence below 50, recovery pressure +1. Warn of a GDP decline above 4% in the overview. Does not stack.",
        "신뢰 50 미만일 때 회복 압력 +1. 경제 요약에서 GDP 4% 초과 하락 조기 경보. 중복 불가.",
    ),
]:
    next(o for o in buildings if o["name"] == name)["uniques"].append(comment(en, kr))

page(
    "Ledger Combinations",
    "Law combinations",
    "법률 조합 안내",
    [
        nav(
            "Laissez Faire + Credit Expansion · capital +2, speculation +2",
            "자유방임주의 + 신용 팽창 · 자본 +2, 투기 +2",
            "Ledger Laws",
        ),
        nav(
            "Graduated Income Tax + Universal Welfare · living target +3, workers +5",
            "누진 소득세 + 보편 복지 · 생활 목표 +3, 하류층 +5",
            "Ledger Laws",
        ),
        nav(
            "Closed Markets + Nationalized Mines · extra iron and coal",
            "시장 봉쇄 + 자원 국유화 · 철·석탄 추가 산출",
            "Ledger Laws",
        ),
        nav(
            "Mass Mobilization + War Rations · civilian fuel demand −1 more at war",
            "총동원령 + 전시 배급제 · 전시 민간 연료 수요 1 추가 감소",
            "Ledger Laws",
        ),
        nav(
            "Limited Hours + Universal Welfare · unrest −1, no emergency shifts",
            "노동시간 제한 + 보편 복지 · 불만 −1, 비상 생산 불가",
            "Ledger Laws",
        ),
    ],
    summary,
    "Active combinations appear on the overview.",
    "적용 중인 조합은 경제 요약에서 확인합니다.",
)
