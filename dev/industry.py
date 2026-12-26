"""Resource markets. Loaded by economy.py before the facility catalogue."""

raw_groups = [
    (
        "Bonus resources",
        "보너스 자원",
        "Cattle Sheep Deer Bananas Wheat Stone Fish",
        "소 양 사슴 바나나 밀 석재 물고기",
    ),
    (
        "Strategic resources",
        "전략 자원",
        "Horses Iron Coal Oil Aluminum Uranium",
        "말 철 석탄 석유 알루미늄 우라늄",
    ),
    (
        "Textiles and food",
        "섬유와 식품",
        "Furs Cotton Dyes Silk Spices Sugar Citrus Crab Salt Truffles",
        "모피 면화 염료 비단 향신료 설탕 감귤 게 소금 송로버섯",
    ),
    (
        "Valuables and crafts",
        "귀금속과 공예",
        "Gems Gold_Ore Silver Pearls Jewelry Porcelain Ivory Marble",
        "보석 금광 은 진주 장신구 도자기 상아 대리석",
    ),
    (
        "Other luxuries",
        "기타 사치 자원",
        "Incense Wine Copper Whales",
        "향 와인 구리 고래",
    ),
]
raw_names = {}
for group, local, keys, names in raw_groups:
    raw_names.update(zip([k.replace("_", " ") for k in keys.split()], names.split()))
assert len(raw_names) == 35
lux = list(raw_names)[13:]

branch(
    "Extraction Policy",
    "자원 개발법",
    "Classical",
    [
        ("Village Holdings", "전통적 자원 개발", dict(growth=5)),
        ("Private Concessions", "민간 자원 개발", dict(Gold=4)),
        ("Public Mining", "국가 주도 자원 개발", dict(Production=6, Gold=-4)),
        ("Nationalized Mines", "자원 국유화", dict(Gold=8, Production=-3)),
    ],
)
branch(
    "Luxury Duties",
    "사치품 과세법",
    "Medieval",
    [
        ("Duty Free Luxuries", "사치품 면세", dict(Culture=5)),
        ("Luxury Excise", "사치품 소비세", dict(Gold=5)),
        ("Progressive Duties", "누진적 사치세", dict(Gold=7, Culture=-3)),
        ("Sumptuary Code", "사치 금지령", dict(Production=5, Culture=-5)),
    ],
)
branch(
    "Reserve Policy",
    "전략 물자 관리법",
    "Industrial",
    [
        ("Free Circulation", "자유 유통", dict(Gold=4)),
        ("State Depots", "국가 비축", dict(Gold=-2)),
        ("Export Licensing", "전략 물자 수출 제한", dict(Production=4, Gold=-3)),
        ("War Rations", "전시 배급제", dict(Gold=-3)),
    ],
)

extra.extend(
    [
        (
            "Construction Materials",
            "건축 자재",
            "Brickworks",
            "벽돌 공장",
            "Masonry",
            {1: 1},
            16,
            3,
        ),
        (
            "Processed Food",
            "가공식품",
            "Cannery",
            "식품 가공소",
            "Economics",
            {0: 2},
            22,
            3,
        ),
        ("Fuel", "연료", "Oil Refinery", "정유 공장", "Biology", {}, 35, 5),
        (
            "Luxury Clothes",
            "고급 의류",
            "Tailor House",
            "고급 양장점",
            "Guilds",
            {6: 1},
            42,
            2,
        ),
        (
            "Pleasure Goods",
            "기호품",
            "Roastery",
            "기호품 가공소",
            "Currency",
            {0: 1},
            32,
            2,
        ),
        (
            "Luxury Goods",
            "고급 소비재",
            "Artisan Guild",
            "공예 조합",
            "Banking",
            {7: 1},
            65,
            2,
        ),
    ]
)
facilities = [
    (
        "Synthetic Fuel Works",
        "합성연료 공장",
        "Plastics",
        "Uses 2 industrial coal and 1 industrial chemicals for up to 2 fuel.",
        "산업탄 2와 화학제품 1로 연료를 최대 2 생산합니다.",
    ),
    (
        "Oil Generator",
        "석유 발전소",
        "Combustion",
        "Uses 2 fuel for up to 8 power.",
        "연료 2로 전력을 최대 8 생산합니다.",
    ),
    (
        "Fishing Pier",
        "수산 가공소",
        "Sailing",
        "Adds 1 foodstuff per worked fish, crab or whale up to 2 per pier.",
        "작업 중인 물고기·게·고래당 식료품 1을 추가합니다. 시설당 최대 2입니다.",
    ),
    (
        "Livestock Market",
        "축산 가공소",
        "Animal Husbandry",
        "Adds up to 2 foodstuffs from worked cattle and sheep.",
        "작업 중인 소·양에서 식료품을 최대 2 추가합니다.",
    ),
    (
        "Grain Mill",
        "제분소",
        "Engineering",
        "Adds up to 2 foodstuffs from worked wheat.",
        "작업 중인 밀에서 식료품을 최대 2 추가합니다.",
    ),
    (
        "Tannery",
        "피혁 가공소",
        "Trapping",
        "Adds up to 2 clothing from worked cattle and deer.",
        "작업 중인 소·사슴에서 의류를 최대 2 추가합니다.",
    ),
]


def qty(*names):
    return "(" + "+".join("[Available " + n + "]" for n in names) + ")"


def land():
    for i, (n, kr) in enumerate(raw_names.items()):
        expr = t("{" + n + "} {improved}") if i < 7 else f"max(0,[{n}])"
        if n == "Oil":
            expr += "+[Charter Crude]"
        metric("Available " + n, kr + (" 작업" if i < 7 else " 가용"), expr)
    metric("Luxury Range", "사치 자원 종류", "+".join(yes(qty(n)) for n in lux))
    for name, kr, steps in [
        ("Basic Variety", "기초 소비 다양성", [0, 1, 2, 3, 4]),
        ("Middle Variety", "중산층 소비 다양성", [1, 3, 5, 7, 9]),
        ("Elite Variety", "상류층 소비 다양성", [2, 5, 8, 11, 15]),
    ]:
        metric(
            name,
            kr,
            "+".join(
                f"{a-bb}*{yes('[Luxury Range]-'+str(z))}"
                for a, bb, z in zip(steps, [0] + steps, [0, 2, 5, 8, 12])
            ),
        )
    metric(
        "Ore Bonus",
        "광업 증산",
        f"1+[Resource Autonomy]+{law('Public Mining')}+{law('Private Concessions')}",
    )
    metric("Fuel Relief", "연료 긴급 지원", "max(0,[Fuel Relief]-1)")
    metric("Mine Closure", "광산 복구 기간", "max(0,[Mine Closure]-1)")
    metric(
        "Rationing", "전시 배급", "(" + law("War Rations") + "+[War Economy])*[Wartime]"
    )
    metric(
        "Elite Demand",
        "고급품 소비층",
        f"max(0,[Upper Households]+floor([Middle Households]/4)+{law('Duty Free Luxuries')}-{law('Sumptuary Code')})",
    )
    metric(
        "Fuel Orders",
        "연료 군수 주문",
        f"{techflag('Combustion')}*[Wartime]*([Armor Requisitions]+[Fleet Requisitions]+[Air Requisitions])",
    )


def extend_orders():
    house.extend(
        [
            techflag("Masonry") + "*[Cities]",
            techflag("Economics") + "*floor([Domestic Population]/5)",
            "[Fuel Orders]+"
            + techflag("Combustion")
            + "*max(0,floor([Domestic Population]/10)-[Rationing])",
            techflag("Guilds") + "*[Elite Demand]",
            techflag("Currency") + "*([Elite Demand]+floor([Middle Households]/3))",
            techflag("Banking") + "*[Elite Demand]",
        ]
    )
    base[4] += "+2*" + b("Synthetic Fuel Works")
    base[9] += "+" + b("Synthetic Fuel Works")
    base[20] = f"2*{b('Oil Generator')}+{b('Motor Works')}"


def production():
    other[0] += (
        f"+{qty('Cattle','Sheep','Deer','Wheat')}+2*{qty('Bananas','Fish')}+min(2,{qty('Crab','Citrus','Whales')})"
        f"+min(2*{b('Fishing Pier')},{qty('Fish')}+{t('{Crab} {improved}')}+{t('{Whales} {improved}')})"
        f"+min(2*{b('Livestock Market')},{qty('Cattle','Sheep')})+min(2*{b('Grain Mill')},{qty('Wheat')})"
        f"+min({qty('Wheat')},max(0,[Farm Fertilizer Supply]-{t('Farm')}))+min({qty('Horses')},[Cities])*(1-{techflag('Industrialization')})"
    )
    other[2] = (
        f"max(0,floor({t('Mine')}/2)+2*{t('{Iron} {improved}')}+min(3,{qty('Iron')})*[Ore Bonus]-{yes('[Mine Closure]')})"
    )
    other[4] = (
        f"max(0,2*{t('{Coal} {improved}')}+min(3,{qty('Coal')})*[Ore Bonus]-{yes('[Mine Closure]')})"
    )
    other[6] += f"+min(2*{b('Tannery')},{qty('Cattle','Deer')})"
    other[13] = (
        f"4*{b('Hydro Plant')}+5*{b('Solar Plant')}+15*{b('Nuclear Plant')}+min(2,{qty('Uranium')})*{techflag('Nuclear Fission')}+floor(8*{b('Oil Generator')}*{delivered(20)}*[Output Efficiency]/100)"
    )
    other[20] = (
        f"floor(0.5+2*{b('Synthetic Fuel Works')}*min(1,[Industrial Coal Supply]/max(1,[Industrial Coal Demand]),[Industrial Chemicals Supply]/max(1,[Industrial Chemicals Demand]))*[Output Efficiency]/100)+{yes('[Fuel Relief]')}"
    )
    other[23] = f"min(2,{qty('Jewelry','Porcelain')})*{techflag('Banking')}"


def adjust_batch(j, expr, fraction):
    inputs = {
        6: ["Sheep", "Cotton", "Furs", "Dyes"],
        7: ["Ivory"],
        11: ["Aluminum"],
        13: ["Copper"],
        14: ["Aluminum"],
        16: ["Copper", "Gold Ore", "Silver"],
        18: ["Stone", "Marble"],
        19: ["Spices", "Sugar", "Salt", "Citrus", "Truffles"],
        21: ["Silk", "Furs", "Dyes"],
        22: ["Wine", "Incense"],
        23: ["Gold Ore", "Silver", "Pearls", "Gems", "Ivory", "Marble"],
    }
    if j == 20:
        return (
            f"{other[j]}+floor(5*min({plants[j]},{qty('Oil')})*[Output Efficiency]/100)"
        )
    if j in inputs:
        expr += f"+floor(min(2*{plants[j]},{qty(*inputs[j])})*{fraction}*[Output Efficiency]/100)"
    if j == 14:
        expr = f"floor(({expr})*(0.5+0.5*{delivered(20)}))"
    return expr


def earnings(j, x):
    # Sales in base-price units. Deduct input costs at market prices, payroll and upkeep.
    kr = labels[j]
    cost_terms = [f"{labor[j]*10+5}"] + [
        f"{n*weights[k]}*[{price(goods[k])}]/100" for k, n in recipes[j].items()
    ]
    if j == 14:
        cost_terms.append("35*[Fuel Price]/100")
    if j == 20:
        cost_terms.append("55")
    sold = f"min([{x} Output],[{x} Demand]+[{x} Exports])"
    sites = plants[j]
    costs = f"{sites}*({'+'.join(cost_terms)})"
    if j == 20:
        sites = f"({sites}+{b('Synthetic Fuel Works')})"
        costs += f"+{b('Synthetic Fuel Works')}*(25+50*[Industrial Coal Price]/100+40*[Industrial Chemicals Price]/100)"
    if j == 13:
        sites = f"({sites}+{b('Oil Generator')})"
        costs += f"+{b('Oil Generator')}*(15+70*[Fuel Price]/100)"
    costs += f"+2*[{x} Stored Today]"
    if j in (13, 20):
        metric(x + " Active Facilities", kr + " 가동 시설", sites)
    metric(
        x + " Return",
        kr + " 수익률",
        f"min(300,floor({weights[j]}*[{price(x)}]*{sold}/max(1,({costs})*(1-0.15*{yes('['+x+' Support]')}))))*{yes(sites)}",
    )
    metric(
        x + " Loss",
        kr + " 연속 적자",
        f"min(3,([{x} Loss]+1)*{yes('60-['+x+' Return]')}*{yes(sites)}*{yes('1-['+x+' Support]')})",
    )


def market_results():
    imports = "+".join(f"min([{x} Net Imports],[{x} Supply])" for x in goods)
    available = "+".join(f"[{x} Supply]" for x in goods)
    metric(
        "Import Reliance",
        "순수입 의존도",
        f"min(100,floor(100*({imports})/max(1,{available})))",
    )
    metric(
        "High Returns",
        "고수익 산업 수",
        "+".join(yes(f"[{x} Return]-149") for x in goods),
    )
    metric(
        "Distressed Industries",
        "장기 적자 산업 수",
        "+".join(yes(f"[{x} Loss]-2") for x in goods),
    )
    metric(
        "Fuel Crisis",
        "연료 위기",
        f"{yes('[Fuel Demand]')}*{yes('50-[Fuel Coverage]')}",
    )
    effects(high("Fuel Crisis", 0), Production=-5)
    for kind in [
        "Armored",
        "Fighter",
        "Bomber",
        "Melee Water",
        "Ranged Water",
        "Submarine",
        "Aircraft Carrier",
    ]:
        rules.append(
            f"[-10]% Strength <for [{kind}] units> <when at war> "
            + high("Fuel Crisis", 0)
            + " "
            + high("Fuel Orders", 0)
        )
    effects(
        high("Construction Materials Supply", 0)
        + " "
        + high("Construction Materials Coverage", 74),
        Production=5,
    )
    effects(high("Distressed Industries", 3), Gold=-3)
    metric(
        "Premium Consumption",
        "고급품 충족 수",
        "+".join(
            f"{yes('['+demand(goods[j])+']')}*{yes('['+goods[j]+' Coverage]-74')}"
            for j in (21, 22, 23)
        ),
    )
    metric(
        "Food Benefit",
        "가공식품 혜택",
        "min(3,[Processed Food Supply],[Processed Food Demand])",
    )
