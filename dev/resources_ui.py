"""Read-only resource panels and a separate confirmation for a rescue grant."""

index = next(e for e in events if e["name"] == home)["choices"]
index.insert(-1, nav("Resource accounts", "자원 현황", "Ledger Resources"))
uses = [
    ("Food and leather", "식료품·피혁"),
    ("Food and clothing", "식료품·의류"),
    ("Food and leather", "식료품·피혁"),
    ("Food", "식료품"),
    ("Food and milling", "식료품·제분"),
    ("Construction", "건축 자재"),
    ("Food and fisheries", "식료품·수산"),
    ("Early farming", "산업화 전 농업"),
    ("Industrial iron", "산업철"),
    ("Industrial coal", "산업탄"),
    ("Refining", "정유"),
    ("Parts and cars", "부품·자동차"),
    ("Nuclear power", "원자력 발전"),
    ("Clothing and tailoring", "의류·양장"),
    ("Clothing", "의류"),
    ("Clothing and tailoring", "의류·양장"),
    ("Tailoring", "양장"),
    ("Canning", "식품 가공"),
    ("Canning", "식품 가공"),
    ("Food and canning", "식료품·가공"),
    ("Seafood", "수산"),
    ("Storage and canning", "비축·가공"),
    ("Canning", "식품 가공"),
    ("Crafts", "공예"),
    ("Crafts and electronics", "공예·전자"),
    ("Crafts and electronics", "공예·전자"),
    ("Crafts", "공예"),
    ("Luxury goods", "고급 소비재"),
    ("Luxury goods", "고급 소비재"),
    ("Furniture and crafts", "가구·공예"),
    ("Building and crafts", "건축·공예"),
    ("Pleasure goods", "기호품"),
    ("Pleasure goods", "기호품"),
    ("Power and electronics", "전력·전자"),
    ("Seafood", "수산"),
]
assert len(uses) == len(raw_names)
usage = dict(zip(raw_names, uses))
rawtabs = []
for en, kr, keys, names in raw_groups:
    pane = "Ledger " + en
    rawtabs.append(nav(en, kr, pane))
    lines = []
    for name in keys.split():
        n = name.replace("_", " ")
        for i in range(12):
            label = str(i) if i <= 10 else "11+"
            field = "Available " + n
            lines.append(
                nav(
                    f"{n} {label} · {usage[n][0]}",
                    f"{raw_names[n]} {label} · {usage[n][1]}",
                    "Ledger Resources",
                    between(field, i, i) if i <= 10 else high(field, 10),
                )
            )
    page(
        pane,
        en,
        kr,
        lines,
        "Ledger Resources",
        (
            "Worked improved tiles."
            if en == "Bonus resources"
            else "Available after trade and commitments."
        ),
        (
            "개발 후 시민이 작업하는 타일 수입니다."
            if en == "Bonus resources"
            else "교역 및 기존 사용분을 반영한 가용량입니다."
        ),
    )
rawtabs += series("Luxury Range", 22)
rawtabs += series("Import Reliance", 100, "%")
rawtabs += series("Distressed Industries", 24)
rawtabs += series("High Returns", 24)
page(
    "Ledger Resources",
    "Resource accounts",
    "자원 현황",
    rawtabs,
    home,
    "Net imports as a share of total market supply by volume.",
    "순수입 의존도는 모드 상품 총공급량에서 순수입량이 차지하는 비율입니다.",
)
for j, x in enumerate(goods):
    pane = "Ledger Details " + x
    rows = next(e for e in events if e["name"] == pane)["choices"]
    status = []
    has_site = high("[" + shops[j] + "] Buildings", 0)
    if j in (13, 20):
        has_site = high(x + " Active Facilities", 0)
    for limit, top, en, kr in [
        (0, 59, "Severe loss", "심각한 적자"),
        (60, 89, "Loss", "적자"),
        (90, 109, "Stable", "정상"),
        (110, 149, "Profit", "흑자"),
        (150, 300, "High profit", "고수익"),
    ]:
        status.append(
            nav(
                "Sector · " + en,
                "산업 · " + kr,
                pane,
                has_site + " " + between(x + " Return", limit, top),
            )
        )
    for field, en, kr in [
        (" Net Imports", "Imports", "순수입"),
        (" Exports", "Exports", "순수출"),
    ]:
        for n in range(1, 7):
            label = str(n) if n < 6 else "6+"
            status.append(
                nav(
                    en + " · " + label,
                    kr + " · " + label,
                    pane,
                    between(x + field, n, n) if n < 6 else high(x + field, 5),
                )
            )
    if j >= 8:
        target = "Ledger Rescue " + x
        status.append(
            nav(
                "Curtailment · Review aid",
                "감산 대상 · 지원 검토",
                target,
                high(x + " Loss", 2),
            )
        )
        status.append(
            nav("Receiving aid", "보조금 적용 중", pane, high(x + " Support", 0))
        )
        ok = nav(
            "Spend 20 private capital",
            "민간 자본 20 지출",
            pane,
            high("Private Capital", 19)
            + " "
            + high(x + " Loss", 2)
            + " "
            + low(x + " Support", 1),
        )
        ok["uniques"][1:1] = [
            "Instantly consumes [20] [Private Capital]",
            setstock(x + " Support", 6),
            setstock(x + " Loss", 0),
        ]
        page(
            target,
            "Rescue " + x,
            labels[j] + " 지원",
            [
                ok,
                nav(
                    "Insufficient capital",
                    "민간 자본 부족",
                    pane,
                    low("Private Capital", 20),
                ),
            ],
            pane,
            "Exempt this sector from curtailment for five settlements.",
            "향후 5회 결산 동안 이 산업의 감산을 면제합니다.",
        )
    rows[-2:-2] = status
