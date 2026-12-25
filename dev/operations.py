"""Production planning, allocation and settlement. Included from economy.py."""

bases = plants.copy()


def owns(name):
    return yes(b(name))


def isval(key, n):
    return yes(f"1-abs([{key}]-{n})")


stock("Distribution Plan", "공급 방침")
plans = [
    ("Balanced", "균등 분배"),
    ("Households first", "민생 우선"),
    ("Industry first", "산업 우선"),
    ("Military first", "군수 우선"),
    ("Exports first", "수출 우선"),
]
rates = [
    ("Normal 100%", "정상 100%"),
    ("Stop 0%", "정지 0%"),
    ("Reduce 50%", "감산 50%"),
    ("Overtime 125%", "추가 근무 125%"),
    ("Emergency 150%", "비상 생산 150%"),
]
for name, kr, a, bill in [
    ("Easy Credit", "민간 신용 확대", "Laissez Faire", "Credit Expansion"),
    ("Safety Net", "복지 재분배", "Graduated Income Tax", "Universal Welfare"),
    ("Resource Autonomy", "자원 자립", "Closed Markets", "Nationalized Mines"),
    ("War Economy", "전시 경제", "Mass Mobilization", "War Rations"),
    ("Labor Accord", "노사 합의", "Limited Hours", "Universal Welfare"),
]:
    metric(name, kr, law(a) + "*" + law(bill))
metric("Price Service", "시세 안정망", owns("Market Price Board"))
metric("Census Service", "인력 조사", owns("Household Census"))
metric("Forecast Service", "경기 예측", owns("Economic Observatory"))
metric("Investment Service", "투자 위임", owns("Investment Office"))

metric(
    "Emergency Authority",
    "비상 생산 허가",
    f"min(1,[Wartime]+{law('Central Planning')})*(1-[Labor Accord])",
)
metric(
    "Military Allocation", "군수 우선 적용", f"{isval('Distribution Plan',3)}*[Wartime]"
)
metric("Civil Allocation", "민생 우선 적용", isval("Distribution Plan", 1))
metric("Factory Allocation", "산업 우선 적용", isval("Distribution Plan", 2))
metric("Export Allocation", "수출 우선 적용", isval("Distribution Plan", 4))
effects(high("Export Allocation", 0), Gold=4)
effects(high("Civil Allocation", 0), Production=-3)
effects(high("Military Allocation", 0), Gold=-5)
effects(high("Factory Allocation", 0), growth=-4)
for j, x in enumerate(goods):
    stock(x + " Schedule", labels[j] + " 가동 방침")
    k = x + " Schedule"
    auto = x + " Director"
    stock(auto, labels[j] + " 자동 운영")
    for mode_id, expr in enumerate(
        [
            f"2*{yes('80-['+x+' Return]')}+3*{yes('['+x+' Return]-149')}",
            f"3*{yes('['+x+' Shortfall]')}+2*{yes('['+x+' Surplus]-2')}*{yes('1-['+x+' Shortfall]')}",
            "3*" + yes("[Spare Labor]-2"),
            "3+[Emergency Authority]",
        ],
        1,
    ):
        assign(k, expr, between(auto, mode_id, mode_id))
    stock(x + " Productivity", labels[j] + " 기업 생산성")
    assign(k, f"[{k}]*(1-{isval(k,4)}*(1-[Emergency Authority]))")
    rate = f"4-4*{isval(k,1)}-2*{isval(k,2)}+{isval(k,3)}+2*{isval(k,4)}"
    metric(x + " Load", labels[j] + " 가동량", f"{bases[j]}*({rate})")
    plants[j] = f"([{x} Load]/4)"
metric(
    "Overtime Burden",
    "초과 근무 부담",
    "min(5,"
    + "+".join(f"{yes('['+x+' Load]')}*max(0,[{x} Schedule]-2)" for x in goods)
    + ")",
)


def needs(j):
    return recipes[j] | ({20: 1} if j == 14 else {})


def start_cost(j, n):
    # Whole labor and commodity orders are rounded up once per sector.
    x = goods[j]
    return f"ceil({n}*{plants[j]})"


def split_orders():
    for j, x in enumerate(goods):
        mil = next(
            (f"[{group} Requisitions]" for group, _, _, idx, _, _ in arms if j == idx),
            "[Fuel Orders]" if j == 20 else "0",
        )
        metric(
            x + " Industry Orders",
            labels[j] + " 산업 주문",
            f"max(0,[{x} Demand]-({house[j]}))",
        )
        metric(
            x + " Reserved",
            labels[j] + " 우선 배정",
            f"[Civil Allocation]*max(0,({house[j]})-{mil})+[Military Allocation]*{mil}",
        )


def delivered(j):
    x = goods[j]
    return f"min(1,max(0,[{x} Supply]-[{x} Reserved])/max(1,[{x} Demand]-[{x} Reserved]-[Factory Allocation]*([{x} Demand]-[{x} Industry Orders])))"


def surplus_account(j, x):
    # Attribute imports to domestic use before valuing unsold domestic output.
    added = "max(0,100-[Supply Reserve])" if j == 12 else "0"
    if j in stored:
        added = f"max(0,[{x} Inventory]-[{x} Opening Stock]+[{x} Draw])"
    metric(
        x + " Stored Today",
        labels[j] + " 신규 입고",
        f"min([{x} Output],[{x} Surplus],{added})",
    )
    metric(
        x + " Waste",
        labels[j] + " 미판매 잉여",
        f"min(max(0,[{x} Output]-[{x} Stored Today]),max(0,[{x} Surplus]-[{x} Stored Today]))",
    )


def accounts():
    metric("Hiring Pool", "미배정 인력", "[Spare Labor]")
    metric("Spare Crude", "미배정 석유", f"max(0,[Available Oil]-{bases[20]})")
    for k in sorted(set(k for j in range(len(goods)) for k in needs(j))):
        metric(
            goods[k] + " Budget", labels[k] + " 미배정 잉여", f"[{goods[k]} Surplus]"
        )
    metric(
        "Shortage Count",
        "부족 품목 수",
        "+".join(yes(f"[{x} Shortfall]") for x in goods),
    )
    metric(
        "Unsold Value",
        "미판매 잉여액",
        "+".join(f"{weights[j]}*[{x} Waste]" for j, x in enumerate(goods)),
    )
    metric(
        "Stored Value",
        "신규 재고액",
        "+".join(
            f"{weights[j]}*[{goods[j]} Stored Today]" for j in sorted(stored | {12})
        ),
    )


def forecast():
    metric("Mobilization Priority", "동원 시 군수 우선", isval("Distribution Plan", 3))
    orders = []
    for group, kr, types, j, per, penalty in arms:
        x = goods[j]
        count = "+".join(f"[[{u}] Units]" for u in types)
        metric(
            group + " Projection",
            kr + " 동원 주문",
            f"{techflag(tech[j])}*ceil(({count})/{per})",
        )
        if j != 12:
            orders.append("[" + group + " Projection]")
        metric(
            group + " War Demand",
            kr + " 예상 총수요",
            f"[{x} Demand]-[{group} Requisitions]+[{group} Projection]",
        )
        metric(
            group + " War Gap",
            kr + " 예상 부족",
            f"min([{group} Projection],max(0,[{group} War Demand]-[Mobilization Priority]*([{group} War Demand]-[{group} Projection])-[{x} Supply]{'-[Supply Reserve]' if j==12 else ''}))",
        )
    metric(
        "Fuel Projection",
        "연료 동원 주문",
        techflag("Combustion") + "*(" + "+".join(orders) + ")",
    )
    metric(
        "Fuel War Demand",
        "연료 예상 총수요",
        "[Fuel Demand]-[Fuel Orders]+[Fuel Projection]-(1-[Wartime])*min(floor([Domestic Population]/10),"
        + law("War Rations")
        + "+[War Economy])*"
        + techflag("Combustion")
        + "",
    )
    metric("Fuel War Gap", "연료 예상 부족", "max(0,[Fuel War Demand]-[Fuel Supply])")
    metric(
        "Projected Fuel Crisis",
        "동원 시 연료 위기",
        yes("[Fuel Projection]") + "*" + yes("[Fuel War Demand]-2*[Fuel Supply]"),
    )
    metric(
        "Reserve Endurance",
        "탄약 지속 턴",
        "min(31,floor([Supply Reserve]/max(1,[Ground War Demand]-[Ammunition Supply])))",
    )
    metric(
        "Reserve Draw",
        "예상 탄약 소모",
        "max(0,[Ground War Demand]-[Ammunition Supply])",
    )
