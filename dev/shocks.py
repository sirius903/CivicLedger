"""Only one resource story may enter a free national event slot."""

metric("Trade Memory", "직전 순수입 의존도", "[Last Reliance]")
metric("Last Reliance", "최근 순수입 의존도", "[Import Reliance]")
metric(
    "Glut Duration",
    "농업 불황 기간",
    f"min(8,([Glut Duration]+1)*{yes('51-[Foodstuffs Price]')})",
)
metric("Commodity Cooldown", "자원 사건 유예", "max(0,[Commodity Cooldown]-1)")


def story(i, en, kr, body, local, *opts):
    for choice in opts:
        choice["uniques"].append(setstock("Commodity Cooldown", 36))
        if i == 60:
            choice["uniques"].append(setstock("Rush History", 1))
    event(i, en, kr, body, local, *opts)


stock("Rush History", "골드러시 이력")
roots = {
    60: yes("[Available Gold Ore]") + "*" + yes("1-[Rush History]"),
    61: yes("[Glut Duration]-2") + "*" + yes("6-[Glut Duration]"),
    62: yes("[Glut Duration]-5"),
    63: yes("[Fuel Crisis]"),
    64: yes("[Electric Power Demand]")
    + "*"
    + yes("50-[Electric Power Coverage]")
    + "*[Fuel Crisis]",
    65: yes("[Upper Households]-1")
    + "*"
    + yes("[Business Confidence]-74")
    + "*"
    + yes("[Premium Consumption]-1"),
    66: yes("[Luxury Duties Statute]-1") + "*" + yes("[Luxury Goods Shortfall]"),
    67: yes("[Industrial Iron Exports]+[Industrial Coal Exports]+[Fuel Exports]-1"),
    68: yes(t("Mine") + "-5") + "*" + yes("[Labor Shortage]"),
    69: yes("[Trade Memory]-[Import Reliance]-19")
    + "*"
    + yes("[Distressed Industries]"),
    70: yes("[Industrial Iron Output]+[Industrial Coal Output]-12")
    + "*"
    + yes("2-[Steel Output]")
    + "*"
    + techflag("Industrialization"),
}
metric(
    "Resource Story",
    "자원 사건 번호",
    "max(" + ",".join(f"{n}*({cond})" for n, cond in roots.items()) + ")",
)
assign(
    "Incident Roll",
    "[Incident Roll]+"
    + yes("1-[Incident Roll]")
    + "*"
    + yes("1-[Commodity Cooldown]")
    + "*[Resource Story]",
)
story(
    60,
    "Gold Rush",
    "골드러시",
    "Gold has drawn prospectors to the new market.",
    "금광을 보고 투자자들이 몰려옵니다.",
    opt("Issue licenses", "채굴권 판매", 0, dict(Gold=10, growth=-3)),
    opt("Fund surveys", "탐사 지원", 0, dict(Gold=-5, Production=9)),
)
story(
    61,
    "Bumper Harvest",
    "풍년",
    "Food prices have bottomed out for three turns.",
    "식료품 가격이 3턴 연속 바닥입니다.",
    opt("Distribute the surplus", "무료 급식", 0, dict(growth=10, Gold=-4)),
    opt("Sell the harvest", "잉여 식량 판매", 0, dict(Gold=6)),
)
story(
    62,
    "Farm Slump",
    "농업 불황",
    "Farm incomes have collapsed.",
    "장기 공급 과잉으로 농가 소득이 급감합니다.",
    opt("Guarantee farm incomes", "농가 소득 보전", 0, dict(Gold=-7, growth=8)),
    opt("Allow consolidation", "농지 통합 허용", 0, dict(growth=-6, Production=6)),
)
story(
    63,
    "Oil Shock",
    "석유 파동",
    "Fuel coverage is below half. Emergency imports supply one unit for four turns.",
    "연료 충족률이 절반 미만입니다. 긴급 수입은 4턴간 연료를 1씩 공급합니다.",
    opt(
        "Buy emergency fuel", "연료 긴급 수입", 0, dict(Gold=-10), 4, {"Fuel Relief": 5}
    ),
    opt("Cap pump prices", "연료 가격 통제", 71, dict(Production=-4)),
    opt("Convert coal plants", "석탄 설비 전환", 72, dict(Gold=-6)),
)
story(
    64,
    "Power Emergency",
    "에너지 위기",
    "Fuel and electricity are both scarce.",
    "연료와 전력이 모두 부족합니다.",
    opt("Import generators", "발전기 수입", 0, dict(Gold=-12, Production=6)),
    opt("Rotate outages", "순환 정전", 0, dict(Production=-8, Science=-4)),
)
story(
    65,
    "Luxury Craze",
    "사치품 열풍",
    "Affluent households are buying premium goods.",
    "부유층의 고급품 구매가 활발합니다.",
    opt("Promote exhibitions", "산업 박람회 개최", 0, dict(Culture=12, Gold=-4)),
    opt("Collect duties", "특별 관세 징수", 0, dict(Gold=8)),
)
story(
    66,
    "Smuggling Ring",
    "밀수 시장",
    "Luxury duties and shortages have opened a black market.",
    "과세와 고급품 부족으로 밀수가 늘어납니다.",
    opt("Inspect warehouses", "창고 단속", 0, dict(Gold=-4, Production=-2)),
    opt("Tolerate smugglers", "밀수 묵인", 71, dict(Gold=5)),
)
story(
    67,
    "Resource Nationalism",
    "자원 민족주의",
    "Exporters face pressure to reserve supplies.",
    "전략 물자를 국내에 우선 공급하라는 요구가 커집니다.",
    opt("Buy domestic reserves", "비축 물자 매입", 0, dict(Production=7, Gold=-6)),
    opt("Keep contracts", "계약 유지", 0, dict(Gold=7, Culture=-3)),
)
story(
    68,
    "Mine Collapse",
    "광산 붕괴",
    "Overworked miners call for rescue. Iron and coal each lose one unit during repairs.",
    "과로로 광산이 무너졌습니다. 복구 중 산업철과 산업탄이 각각 1 감소합니다.",
    opt(
        "Send rescue teams",
        "구조대 파견 · 복구 2턴",
        0,
        dict(Gold=-6),
        3,
        {"Mine Closure": 3},
    ),
    opt(
        "Leave repairs to owners",
        "민간 복구 · 복구 5턴",
        0,
        dict(growth=-4),
        5,
        {"Mine Closure": 6},
    ),
)
story(
    69,
    "Broken Supply Chains",
    "공급망 붕괴",
    "Net import reliance fell by at least twenty points amid industrial distress.",
    "장기 적자 산업이 있는 가운데 순수입 의존도가 20%p 이상 하락했습니다.",
    opt("Secure new routes", "대체 수입선 확보", 0, dict(Gold=-8, Production=7)),
    opt("Substitute locally", "국산화 연구", 0, dict(Production=-6, Science=8)),
)
story(
    70,
    "Resource Trap",
    "자원의 저주",
    "Extraction has outpaced manufacturing.",
    "광업에 비해 철강 산업이 부진합니다.",
    opt("Diversify exports", "산업 다각화", 0, dict(Science=10, Gold=-5)),
    opt("Sell raw ore", "원료 판매 확대", 0, dict(Gold=9, Production=-5)),
)
story(
    71,
    "Shadow Dealers",
    "암시장 확산",
    "Illicit dealers have entered the distribution network.",
    "암시장 상인이 유통망에 침투했습니다.",
    opt("Audit merchants", "상인 감사", 0, dict(Gold=-7)),
    opt("Amnesty for dealers", "조건부 사면", 0, dict(Culture=-6)),
)
story(
    72,
    "Coal Diversion",
    "석탄 전용",
    "Converting coal to fuel competes with power plants.",
    "석탄을 연료로 돌리면 발전소에 부담이 갑니다.",
    opt(
        "Prioritize fuel",
        "연료 우선 · 4턴간 연료 1",
        0,
        dict(Production=-6),
        4,
        {"Fuel Relief": 5},
    ),
    opt("Protect power plants", "발전 우선", 0, dict(Gold=-4, Production=4)),
)
