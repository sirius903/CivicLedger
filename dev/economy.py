"""CivicLedger 0.11.0. Executed by build.py after the original facility definitions."""

translations = d / "translations/Korean.properties"
ko = dict(
    line.split(" = ", 1)
    for line in translations.read_text().splitlines()
    if " = " in line
)


def tr(en, kr):
    ko[en] = kr
    return en


tr(
    "The heart shows living standards, the coins show private capital and the graph shows real GDP.",
    "하트는 생활 수준, 동전은 민간 자본, 그래프는 실질 GDP입니다.",
)
tr(
    "Each citizen and each Shared Industrial Facilities building provide 2 labor before laws and mobilization.",
    "법률과 동원 효과 적용 전 인구와 공동 설비소는 각각 노동 2를 공급합니다.",
)


def comment(en, kr):
    return "Comment [" + tr(en, kr) + "]"


def stock(name, kr, board=False):
    tr(name, kr)
    u = ["Stockpiled", "Cannot be traded"]
    if board:
        u.append(
            "Not shown on world screen " + low("[Economic Observatory] Buildings", 1)
        )
    else:
        u.extend(["Not shown on world screen", "Will not be displayed in Civilopedia"])
    resources.append(dict(name=name, resourceType="Strategic", uniques=u))


def assign(name, expr, cond=""):
    rules.append(
        f"Set [{name}] to [{expr}] <upon turn start> {high('Cities',0)} {cond} <hidden from users>"
    )


def metric(name, kr, expr, board=False):
    stock(name, kr, board)
    assign(name, expr)


def yes(expr):
    return f"min(1,max(0,{expr}))"


def law(x):
    key, n = law_ids[x]
    return yes(f"1-abs([{key}]-{n})")


def techflag(x):
    return f"[Researched [{x}] Technologies]"


def bonus(stat, n):
    tag = stat if stat in ("growth", "Great Person generation") else f"[{stat}]"
    return f"[{n:+}]% {tag} [in all cities]"


def effects(cond, **values):
    for stat, n in values.items():
        rules.append(bonus(stat.replace("_", " "), n) + " " + cond)


# Enacted laws are saved as one numeric resource per field. No policy or culture mutations.
branches = []
law_ids = {}


def branch(name, kr, era, options):
    key = name + " Statute"
    stock(key, kr + " 법률 번호")
    era_id = ["Ancient", "Classical", "Medieval", "Renaissance", "Industrial"].index(
        era
    )
    branches.append((tr(name, kr), key, era_id, options))
    for i, (title, label, stats) in enumerate(options, 1):
        law_ids[tr(title, label)] = (key, i)
        effects(between(key, i, i), **stats)


branch(
    "Economic Order",
    "경제 체제",
    "Classical",
    [
        ("Agrarian Economy", "농본주의", dict(growth=10, Production=-4)),
        ("Commercial Economy", "중상주의", dict(Gold=9, Science=-3)),
        ("State Intervention", "국가 개입주의", dict(Production=8, Gold=-4)),
        ("Laissez Faire", "자유방임주의", dict(Gold=12, growth=-5)),
        ("Central Planning", "계획경제", dict(Production=12, Gold=-8)),
        ("Cooperative Economy", "협동조합 경제", dict(growth=6, Culture=6, Gold=-4)),
    ],
)
branch(
    "Revenue Code",
    "과세 방식",
    "Classical",
    [
        ("Land Levy", "토지세", dict(Gold=6, growth=-2)),
        ("Consumption Levy", "소비세", dict(Gold=10, growth=-5)),
        ("Graduated Income Tax", "누진 소득세", dict(Gold=5, Culture=3, Production=-3)),
    ],
)
branch(
    "Tax Burden",
    "세율",
    "Medieval",
    [
        ("Light Taxation", "저세율", dict(Gold=-8, growth=8)),
        ("Moderate Taxation", "중간 세율", dict(Gold=3)),
        ("Heavy Taxation", "고세율", dict(Gold=15, growth=-8)),
    ],
)
branch(
    "Trade Law",
    "무역법",
    "Medieval",
    [
        ("Closed Markets", "시장 봉쇄", dict(Production=6, Gold=-6)),
        ("Protective Tariffs", "보호 관세", dict(Production=4, Gold=2)),
        ("Open Markets", "자유 무역", dict(Gold=9, Production=-3)),
    ],
)
branch(
    "Banking Law",
    "금융법",
    "Renaissance",
    [
        ("Reserve Banking", "지급준비제", dict(Gold=2)),
        ("Credit Expansion", "신용 팽창", dict(Gold=10)),
        ("Public Banking", "공영 은행", dict(Production=5, Gold=-2)),
    ],
)
branch(
    "Labor Code",
    "노동법",
    "Industrial",
    [
        ("Factory Discipline", "공장 규율", dict(Production=12, growth=-5)),
        ("Limited Hours", "노동시간 제한", dict(Production=-3, growth=6)),
        ("Collective Bargaining", "단체교섭권", dict(Culture=6, Gold=-3)),
    ],
)
branch(
    "Social Insurance",
    "복지법",
    "Industrial",
    [
        ("Private Charity", "민간 자선", dict(Gold=4)),
        ("Poor Relief", "빈민 구제", dict(Gold=-4, growth=6)),
        ("Universal Welfare", "보편 복지", dict(Gold=-10, growth=10, Culture=5)),
    ],
)
branch(
    "School Law",
    "교육법",
    "Renaissance",
    [
        ("Apprenticeships", "도제 교육", dict(Production=5)),
        ("Parish Schools", "교구 학교", dict(Culture=5, Science=2)),
        ("Public Schools Act", "공교육법", dict(Science=12, Gold=-6)),
    ],
)
branch(
    "Health Law",
    "보건법",
    "Industrial",
    [
        ("Private Clinics", "민간 의료", dict(Gold=3, growth=2)),
        ("Local Hospitals", "지역 의료", dict(growth=8, Gold=-3)),
        ("National Health Service", "국민 보건 제도", dict(growth=14, Gold=-8)),
    ],
)
branch(
    "Child Labor Law",
    "아동 노동법",
    "Industrial",
    [
        ("Child Employment", "아동 고용 허용", dict(Production=7, Science=-6)),
        ("Restricted Child Labor", "아동 노동 제한", dict(Production=2, Science=2)),
        ("Compulsory Schooling", "의무 교육", dict(Science=10, Production=-4)),
    ],
)
branch(
    "Rights of Women",
    "여성 권리",
    "Renaissance",
    [
        ("Property Rights", "여성 재산권", dict(Gold=5)),
        ("Equal Employment", "고용 평등", dict(Production=5)),
        ("Equal Suffrage", "평등 참정권", dict(Culture=8, Science=3)),
    ],
)
branch(
    "Land Tenure",
    "토지법",
    "Classical",
    [
        ("Tenant Farming", "소작제", dict(Gold=6, growth=-3)),
        ("Smallholdings", "자영농제", dict(growth=7)),
        ("Land Reform", "토지 개혁", dict(Culture=4, growth=6, Gold=-3)),
    ],
)
branch(
    "Migration Law",
    "이민법",
    "Renaissance",
    [
        ("Border Controls", "국경 통제", dict(Culture=5)),
        ("Skilled Migration", "숙련 이민", dict(Science=5)),
        ("Open Immigration", "이민 개방", dict(growth=10, Gold=-4)),
    ],
)
branch(
    "Mobilization Law",
    "동원법",
    "Industrial",
    [
        ("Volunteer Service", "지원병제", dict(Gold=4)),
        ("Reserve Duty", "예비군제", dict(Production=4)),
        ("Mass Mobilization", "총동원령", dict(Production=9, growth=-7)),
    ],
)
save("Policies", [])
# Base volumes, fixed prices and industrial inputs per plant.
labels = "식료품 목재 산업철 공구 산업탄 강재 의류 가구".split()
weights = [10, 15, 20, 40, 25, 60, 25, 45]
labor = [1, 1, 1, 2, 2, 3, 1, 2]
recipes = [{}, {}, {}, {1: 1, 2: 1}, {3: 1}, {2: 2, 4: 2}, {}, {1: 2, 3: 1}]
volumes = [5, 4, 3, 3, 4, 4, 4, 4]
# Technology, inputs, base price and quantity
extra = [
    ("Paper Goods", "종이", "Paper Mill", "제지소", "Education", {1: 1}, 25, 4),
    (
        "Industrial Chemicals",
        "화학제품",
        "Chemical Works",
        "화학 공장",
        "Chemistry",
        {4: 1},
        40,
        4,
    ),
    (
        "Farm Fertilizer",
        "비료",
        "Fertilizer Works",
        "비료 공장",
        "Fertilizer",
        {9: 1},
        35,
        4,
    ),
    (
        "Machinery Parts",
        "기계 부품",
        "Machine Works",
        "기계 공장",
        "Industrialization",
        {5: 1, 3: 1},
        65,
        4,
    ),
    (
        "Ammunition",
        "탄약",
        "Munitions Works",
        "군수 공장",
        "Rifling",
        {5: 1, 9: 1},
        55,
        4,
    ),
    ("Electric Power", "전력", "Power Station", "발전소", "Electricity", {4: 2}, 45, 6),
    (
        "Motor Vehicles",
        "자동차",
        "Motor Works",
        "자동차 공장",
        "Combustion",
        {11: 1, 5: 1},
        90,
        4,
    ),
    (
        "Medical Supplies",
        "의약품",
        "Medical Laboratory",
        "의약품 연구소",
        "Pharmaceuticals",
        {9: 1, 8: 1},
        65,
        4,
    ),
    (
        "Consumer Electronics",
        "전자제품",
        "Electronics Plant",
        "전자제품 공장",
        "Electronics",
        {13: 2, 11: 1},
        85,
        4,
    ),
    (
        "Computing Equipment",
        "컴퓨터",
        "Computer Plant",
        "컴퓨터 공장",
        "Computers",
        {16: 1, 13: 1},
        120,
        3,
    ),
]
exec(Path(__file__).with_name("industry.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("enterprise_laws.py").read_text(encoding="utf-8"))
for x, kr, shop, sk, req, recipe, weight, volume in extra:
    goods.append(x)
    labels.append(kr)
    shops.append(tr(shop, sk))
    tech.append(req)
    weights.append(weight)
    recipes.append(recipe)
    labor.append(2)
    volumes.append(volume)
    en = ", ".join(str(n) + " " + goods[i] for i, n in recipe.items())
    local = ", ".join(labels[i] + " " + str(n) for i, n in recipe.items())
    if x == "Fuel":
        en, local = "1 available Oil", "가용 석유 1"
    buildings.append(
        dict(
            name=shop,
            requiredTech=req,
            cost=110 + 5 * len(goods),
            maintenance=1,
            production=2,
            uniques=[
                comment(
                    f"Needs {en} and 2 labor. Base capacity: {volume} {x}.",
                    f"{local}, 노동 2 필요. {kr} 기본 생산 한도 {volume}.",
                ),
                effect("+2 Gold", high(price(x), 119)),
                effect("+1 Gold", between(price(x), 66, 119)),
                effect("-1 Gold", high("Labor Shortage", 0)),
            ]
            + [effect("-1 Gold", high(price(goods[i]), 149)) for i in recipe],
        )
    )
buildings.append(
    dict(
        name=tr("Economic Observatory", "경제 통계청"),
        cost=60,
        requiredTech="Currency",
        gold=1,
        uniques=[
            comment(
                "Shows labor, confidence, unrest, war reserves and advanced prices. Sell all observatories to hide them.",
                "노동·신뢰·불만·전쟁 비축량과 추가 상품 시세를 표시합니다. 모두 매각하면 숨깁니다.",
            )
        ],
    )
)
# Optional projects use private capital on construction, with verifiable domestic effects.
buildings.extend(
    [
        dict(
            name=tr("Freight Terminal", "화물 터미널"),
            cost=140,
            requiredTech="Railroads",
            production=2,
            uniques=[
                "Costs [40] [Private Capital]",
                comment(
                    "Adds 2 labor, 1 timber and 5 storage per staple (maximum 30).",
                    "노동 2, 목재 공급 1과 식료품·산업철·공구·산업탄·강재 재고 한도 각 5를 추가합니다. 품목별 상한은 30입니다.",
                ),
            ],
        ),
        dict(
            name=tr("Housing Trust", "주택 공사"),
            cost=90,
            requiredTech="Banking",
            food=1,
            uniques=[
                "Costs [20] [Private Capital]",
                comment(
                    "Raises the national living target by 2 per building, up to 8.",
                    "건물당 전국 생활 수준 목표 2 증가, 최대 8.",
                ),
            ],
        ),
        dict(
            name=tr("Research Fund", "연구 기금"),
            cost=200,
            requiredTech="Computers",
            science=2,
            uniques=[
                "Costs [50] [Private Capital]",
                effect("+4 Science", high("Computing Equipment Supply", 0)),
                comment(
                    "Adds 4 more Science if computers are available.",
                    "컴퓨터 공급 시 과학 4 추가.",
                ),
            ],
        ),
    ]
)
for title, kr, req, en, local in facilities:
    buildings.append(
        dict(
            name=tr(title, kr),
            requiredTech=req,
            cost=160 if req in ("Combustion", "Plastics") else 75,
            maintenance=1,
            uniques=[comment(en, local)],
        )
    )
plants = []
for j, shop in enumerate(shops):
    if j >= 8:
        plants.append(b(shop))
        continue
    upgrade = tr(shop + " Expansion", ko[shop] + " 증설")
    buildings.append(
        dict(
            name=upgrade,
            requiredTech="Industrialization",
            requiredBuilding=shop,
            cost=135,
            maintenance=1,
            production=1,
            uniques=[
                "Costs [25] [Private Capital]",
                comment(
                    "Adds a second production line with the same labor and input needs. No extra trade quota.",
                    "동일한 노동과 원료가 필요한 생산 라인 하나를 추가합니다. 교역분은 늘지 않습니다.",
                ),
            ],
        )
    )
    plants.append(f"({b(shop)}+{b(upgrade)})")
for j, x in enumerate(goods):
    for suf, local in [
        (" Price", " 시세"),
        (" Demand", " 수요"),
        (" Supply", " 공급"),
        (" Trade Quota", " 교역분"),
        (" Output", " 생산량"),
    ]:
        tr(x + suf, labels[j] + local)
    resources.append(
        dict(
            name=x + " Trade Quota",
            resourceType="Strategic",
            uniques=[
                "Not shown on world screen",
                "AI will buy at [12] Gold " + high(price(x), 119),
                "AI will buy at [1] Gold " + low(price(x), 120),
                "AI will sell at [18] Gold " + low(price(x), 100),
                "AI will sell at [55] Gold " + high(price(x), 99),
            ],
        )
    )
# Additional shifts use real inputs and labor. Capacity tracks surviving sites.
for j, x in enumerate(goods):
    for suffix, label in [(" Shifts", " 추가 라인"), (" Open Slots", " 증설 여유")]:
        stock(x + suffix, labels[j] + label)
    assign(
        x + " Shifts",
        f"min([{x} Shifts],floor(3*{b(shops[j])}*(100+[Charter Lines])/100))",
    )
    assign(
        x + " Open Slots",
        f"floor(3*{b(shops[j])}*(100+[Charter Lines])/100)-[{x} Shifts]",
    )
    plants[j] = f"({plants[j]}+[{x} Shifts])"
for k, kr in [
    ("Trade Partners", "평화 교역 상대국"),
    ("Port Percent", "거래 한도 비율"),
    ("Route Percent", "거래 상대 비율"),
    ("Charter Service", "특화 서비스 부가가치"),
    ("Charter Receipts", "별도 판매 평가액"),
    ("Charter Prestige", "명품 품질 지원"),
    ("Charter Lines", "도시국가 증설 비율"),
    ("Charter Staff", "추가 인력 비율"),
    ("Charter Crude", "탐사 공급"),
    ("Charter Pelts", "원피 재고"),
    ("Charter Cloth", "원피 의류"),
    ("Charter Tailor", "원피 고급 의류"),
    ("Charter Cold", "냉장 저장량"),
]:
    stock(k, kr)
stock("Auto Line", "최근 자동 증설")
pop = "[Domestic Population]"
setval("Domestic Population", "[[Population] in [in all cities] Cities]")
metric("Previous War", "직전 전시 상태", "[Wartime]")
metric("Wartime", "전시 상태", "0")
assign("Wartime", "1", "<when at war>")
metric(
    "War Fatigue",
    "전쟁 피로도",
    f"min(100,max(0,[War Fatigue]-4+[Wartime]*(7+{law('Mass Mobilization')}-{law('Volunteer Service')})))",
    True,
)
metric(
    "Demobilization",
    "전후 전환 기간",
    "max(0,[Demobilization]-1,12*max(0,[Previous War]-[Wartime])*"
    + yes("[War Fatigue]-15")
    + ")*(1-[Wartime])",
)
exec(Path(__file__).with_name("operations.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("regional.py").read_text(encoding="utf-8"))
metric(
    "Labor Demand",
    "노동 수요",
    "+".join(start_cost(j, n) for j, n in enumerate(labor))
    + "+2*"
    + b("Synthetic Fuel Works")
    + "+"
    + b("Oil Generator")
    + "+[Company Jobs]-[Labor Savings]",
    True,
)
metric(
    "Workforce",
    "노동 인력",
    f"max(0,2*{pop}+floor(2*{pop}*[Charter Staff]/100)+min([Census Service]*floor({pop}/10),{b('Household Census')})+2*{b('Shared Industrial Facilities')}+2*{b('Freight Terminal')}+floor({pop}*({law('Equal Employment')}+{law('Open Immigration')})/5)-[Wartime]*floor({pop}*(1+{law('Mass Mobilization')})/5))",
    True,
)
setval("Labor Shortage", "max(0,[Labor Demand]-[Workforce])", True)
metric("Spare Labor", "여유 인력", "max(0,[Workforce]-[Labor Demand])", True)
metric("Lost Jobs", "일자리 감소", "max(0,[Previous Jobs]-[Labor Demand])")
metric("Previous Jobs", "직전 노동 수요", "[Labor Demand]")
metric(
    "Displaced Workers",
    "실직 인원",
    "min([Spare Labor],max(0,[Displaced Workers]-1)+[Lost Jobs])",
    True,
)
effects(high("Displaced Workers", 2), Gold=-5)
metric(
    "Staffing Ratio",
    "인력 충족률",
    "min(200,floor(100*[Workforce]/max(1,[Labor Demand])))",
    True,
)
metric(
    "Output Efficiency",
    "산업 가동률",
    "60+20*"
    + yes("[Staffing Ratio]-59")
    + "+10*"
    + yes("[Staffing Ratio]-79")
    + "+5*"
    + yes("[Staffing Ratio]-89")
    + "+5*"
    + yes("[Staffing Ratio]-99"),
)
effects(low("Staffing Ratio", 60) + " " + high("Labor Demand", 0), Production=-15)
effects(between("Staffing Ratio", 60, 79), Production=-5)
rules.append(
    "[+5]% Production when constructing [All] buildings [in all cities] "
    + high("Staffing Ratio", 110)
    + " "
    + high("Labor Demand", 0)
)
metric(
    "Industrial Grace",
    "산업 적응 기간",
    f"min(15,[Industrial Grace]+{techflag('Electricity')})",
)
metric(
    "Modern Grace",
    "현대 적응 기간",
    f"min(15,[Modern Grace]+{techflag('Electronics')})",
)
# Final demand separate from factory purchases.
house = [pop, "0", "0", "0", "0", "0", f"floor({pop}/2)", f"floor({pop}/3)"]
for j, n in enumerate([5, 0, 6, 8, 0, 4, 8, 6, 5, 10], 8):
    house.append(f"floor({pop}/{n})*{techflag(tech[j])}" if n else "0")
# Wartime logistics. Ground, armor, naval and air units use different supplies.
arms = [
    ("Ground", "육군", ["Gunpowder", "Ranged Gunpowder", "Siege"], 12, 3, 10),
    ("Armor", "기갑", ["Armored"], 11, 2, 15),
    (
        "Fleet",
        "해군",
        ["Melee Water", "Ranged Water", "Aircraft Carrier", "Submarine"],
        5,
        3,
        12,
    ),
    ("Air", "공군", ["Fighter", "Bomber", "Helicopter"], 16, 2, 15),
]
for key, kr, types, j, per, penalty in arms:
    count = "+".join(f"[[{unit}] Units]" for unit in types)
    orders = key + " Requisitions"
    metric(
        orders,
        kr + " 군수 주문",
        f"[Wartime]*{techflag(tech[j])}*ceil(({count})/{per})",
    )
    house[j] += f"+[{orders}]"


def census(key, kr, expr):
    metric(key, kr, expr, True)
    resources[-1]["uniques"][-1] = "Not shown on world screen " + low(
        "[Household Census] Buildings", 1
    )


census(
    "Upper Households",
    "상류층 인구",
    f"min(floor({pop}/8),{b('Bank')}+{b('Stock Exchange')})",
)
census(
    "Middle Households",
    "중산층 인구",
    f"min(floor({pop}/2),floor({pop}/6)+{b('Market')}+{b('University')}+{b('Workshop')})",
)
census(
    "Working Households", "하류층 인구", pop + "-[Middle Households]-[Upper Households]"
)
land()
base = ["0"] * len(goods)
base[1] = b("Workshop")
base[2] = b("Factory")
base[3] = b("Workshop") + "+" + b("Factory")
base[4] = b("Factory")
base[5] = "+".join(map(b, ["Factory", "Hydro Plant", "Shared Industrial Facilities"]))
extend_orders()
base[13] += "+2*[Steel Upgrade]"
base[5] += "+" + yes("[Contract Batch]")
base[9] += "+" + yes("[Contract Batch]")
base[20] = f"2*{b('Oil Generator')}+{start_cost(14,1)}"
for j, x in enumerate(goods):
    orders = [
        start_cost(i, recipe[j]) for i, recipe in enumerate(recipes) if j in recipe
    ]
    if j == 13:
        base[j] += "+[Robot Power]"
    if j == 21:
        house[j] += "+[Wage Orders]"
    setval(demand(x), "+".join([house[j], base[j]] + orders))
split_orders()
metric(
    "Trade Exposure",
    "무역 개방도",
    f"(1-{law('Closed Markets')})*(1+{law('Open Markets')})",
)
metric(
    "Foreign Partners",
    "개방 국경 상대국",
    "[Remaining [Open Borders] Civilizations]",
    True,
)
# Deliver old orders and reserve new ones before domestic allocation.
rules.append(
    "Triggers a [Exchange Cycle] event <upon turn start> <for [Major] Civilizations> "
    + high("Cities", 0)
    + " <hidden from users>"
)
other = ["0"] * len(goods)
other[0] = (
    f"3*[Cities]+{t('Farm')}+2*{b('Granary')}+2*{b('Shared Logistics Network')}+min({t('Farm')},[Farm Fertilizer Supply])"
)
other[1] = (
    f"[Cities]+2*{t('Lumber mill')}+{b('Freight Terminal')}+2*{b('Shared Logistics Network')}"
)
other[2] = t("Mine") + "+" + t("Iron")
other[3] = b("Workshop")
other[4] = t("Coal")
other[6] = "[Cities]+" + b("Market")
production()
stored = {0, 2, 3, 4, 5, 20}
metric(
    "Depot Limit",
    "품목별 재고 한도",
    f"min(30,5*{b('Freight Terminal')}+5*{law('State Depots')})",
)
metric(
    "Food Storage",
    "식료품 저장 한도",
    "min(30+[Charter Cold],[Charter Cold]+[Depot Limit]+2*min(2,[Available Salt]))",
)
for j in [*range(13), 20, *range(13, 20), 21, 22, 23]:
    x = goods[j]
    # Upstream shortages constrain the marginal part of production.
    limits = ["1"] + [delivered(k) for k in recipes[j]]
    fraction = "min(" + ",".join(limits) + ")" if recipes[j] else "1"
    minimum = 2 if j == 3 else (1 if j < 5 or j in (6, 7) else 0)
    expr = f"{other[j]}+floor({plants[j]}*({minimum}+{volumes[j]-minimum}*{fraction})*[Output Efficiency]/100)"
    if minimum == 0:
        # Round fractional batches to nearest. Missing essential inputs still yield zero.
        expr = f"{other[j]}+floor(0.5+{plants[j]}*{volumes[j]}*{fraction}*[Output Efficiency]/100)"
    expr = adjust_batch(j, expr, fraction)
    metric(x + " Support", labels[j] + " 보조금 기간", f"max(0,[{x} Support]-1)")
    if j >= 8:
        active = plants[j]
        if j == 20:
            active = f"({active}+{b('Synthetic Fuel Works')})"
        if j == 13:
            active = f"({active}+{b('Oil Generator')})"
        expr = f"max(0,({expr})-{yes('['+x+' Loss]-2')}*{yes('1-['+x+' Support]')}*{yes(active)})"
    setval(x + " Output", expr)
    assign(
        x + " Output",
        f"[{x} Output]+min(ceil({plants[j]}),floor(([{x} Output]*[{x} Productivity]+50)/100))",
        high(x + " Productivity", 0),
    )
    assign(
        x + " Output",
        f"[{x} Output]+floor([{x} Output]/5)",
        between("National Sector", j + 1, j + 1),
    )
    if j in (6, 21):
        extra = "Charter Cloth" if j == 6 else "Charter Tailor"
        assign(x + " Output", f"[{x} Output]+[{extra}]", high(extra, 0))
    if j in district_goods or j in (3, 7) or j >= 8:
        assign(x + " Output", local_output(j, f"[{x} Output]"))
    # Separate last settlement's domestic quota from imports and exports.
    cap = x + " Export Capacity"
    stock(cap, labels[j] + " 수출 한도")
    rules.append(
        f"Provides [1] [{x} Trade Quota] <for every [{cap}]> <hidden from users>"
    )
    metric(
        x + " Net Imports", labels[j] + " 순수입", f"max(0,[{x} Trade Quota]-[{cap}])"
    )
    metric(x + " Exports", labels[j] + " 순수출", f"max(0,[{cap}]-[{x} Trade Quota])")
    debt = x + " Delivery Debt"
    stock(debt, labels[j] + " 미납량")
    rules.append(
        f"Triggers a [Dispatch {x}] event <upon turn start> "
        + high("Cities", 0)
        + " <hidden from users>"
    )
    raw = f"[{x} Output]+[{x} Net Imports]-[{x} Exports]-[{debt}]"
    v, z = r(demand(x)), r(supply(x))
    use = x + " Craft Use"
    stock(use, labels[j] + " 명품 투입")
    assign(use, 0)
    for slot in (1, 2):
        key = f"Craft {slot}"
        guard = between(key + " Input", j + 1, j + 1)
        available = f"min(({raw})-{v},[{x} Output]-[{x} Exports]-[{debt}])-[{use}]-[{key} Need]+1"
        assign(key + " Used", f"[{key} Need]*" + yes(available), guard)
        assign(use, f"[{use}]+[{key} Used]", guard)
    # Contract fulfillment uses only remaining local output, never inventory or imports.
    if j in (0, 1, 6, 7, 12, 19, 20, 21, 22, 23):
        order = x + " Charter Order"
        filled = x + " Charter Filled"
        stock(order, labels[j] + " 특화 주문")
        stock(filled, labels[j] + " 특화 납품")
        assign(
            filled,
            f"max(0,min([{order}],({raw})-{v}-[{use}],[{x} Output]-[{x} Exports]-[{debt}]-[{use}]))*(1-[Trade Pause])*"
            + yes("[Trade Exposure]"),
        )
        assign(use, f"[{use}]+[{filled}]", high(filled, 0))
    raw += f"-[{use}]"
    if j in stored:
        inv = x + " Inventory"
        limit = "[Depot Limit]" if j else "[Food Storage]"
        stock(inv, labels[j] + " 재고")
        metric(x + " Opening Stock", labels[j] + " 기초 재고", f"[{inv}]")
        # Draw from yesterday's stock only for shortfalls. Surplus still signals price pressure.
        metric(
            x + " Draw", labels[j] + " 방출", f"min([{inv}],{limit},max(0,{v}-({raw})))"
        )
        raw += f"+[{x} Draw]"
    setval(supply(x), f"max(0,{raw})")
    quota = b(shops[j]) + ("+" + b("Synthetic Fuel Works") if j == 20 else "")
    quota = f"({quota}+[Export Allocation]*{yes(quota)})"
    if j in (2, 4, 5, 12, 20):
        quota = f"max(0,{quota}-{law('Export Licensing')})"
    assign(
        cap,
        f"min(max(0,[{x} Output]-[{debt}]-[{x} Shipped]+[{x} Reserve Sale]-[{use}]),{quota})",
    )
    assign(debt, f"max(0,0-({raw}))")
    if j in stored:
        assign(inv, f"min({limit},[{inv}]-[{x} Draw]+max(0,{z}-{v}))")
    metric(x + " Surplus", labels[j] + " 초과", f"max(0,{z}-{v})")
    metric(x + " Shortfall", labels[j] + " 부족", f"max(0,{v}-{z})")
    metric(
        x + " Coverage", labels[j] + " 충족률", f"min(100,floor(100*{z}/max(1,{v})))"
    )
    metric(
        x + " Idle Turns",
        labels[j] + " 무수요 생산 기간",
        f"min(3,([{x} Idle Turns]+1)*{yes('1-'+v)}*{yes(b(shops[j]))}*{yes('['+x+' Output]')}*{yes(z)})",
    )
    metric(
        x + " Warn Surplus",
        labels[j] + " 과잉 경고 대상",
        f"{yes('['+x+' Output]')}*min(1,{v}+max(0,[{x} Idle Turns]-2))",
    )
    facility = next(o for o in buildings if o["name"] == shops[j])
    if j == 20:
        facility["uniques"].append(
            "[-95]% weight to this choice for AI decisions " + low("Oil", 1)
        )
    if j >= 8:
        facility["uniques"].append(
            "[-90]% weight to this choice for AI decisions " + high(x + " Loss", 2)
        )
    facility["uniques"].extend(
        [
            "[+80]% weight to this choice for AI decisions "
            + high(price(x), 124)
            + " "
            + high(demand(x), 0),
            "[-80]% weight to this choice for AI decisions "
            + low(price(x), 51)
            + " "
            + high("Market Age", 0),
            "[-50]% weight to this choice for AI decisions "
            + low("Staffing Ratio", 80)
            + " "
            + high("Labor Demand", 0),
        ]
    )
    for k in recipes[j]:
        facility["uniques"].append(
            "[-60]% weight to this choice for AI decisions " + low(supply(goods[k]), 1)
        )
    foreign = "0"
    if j in [0, 3, 5, 6]:
        foreign = f"max(-20,min(20,5*[Trade Exposure]*([[{demand(x)}] resource of [Open Borders] Civilizations]-[[{supply(x)}] resource of [Open Borders] Civilizations])/max(1,[Foreign Partners])))"
    expr = f"max(40,min(175,100+floor(75*({v}-{z})/max(1,min({v},{z}))+{foreign})))"
    expr = f"100+floor((({expr})-100)*(100-5*[Price Service])/100)"
    if j < 8:
        setval(price(x), expr, True)
    else:
        metric(x + " Unlocked", labels[j] + " 해금", techflag(tech[j]))
        stock(price(x), ko[price(x)], True)
        resources[-1]["uniques"].append(
            "Not shown on world screen " + low(x + " Unlocked", 1)
        )
        assign(price(x), expr)

    surplus_account(j, x)
    earnings(j, x)
market_results()
forecast()
local_accounts()
accounts()
# Stockpiles, living costs and purchasing power
effects(high("Paper Goods Supply", 0) + " " + low("Paper Goods Price", 101), Culture=3)
effects(
    high("Motor Vehicles Supply", 0) + " " + low("Motor Vehicles Price", 101), Gold=4
)
effects(
    high("Computing Equipment Supply", 0) + " " + low("Computing Equipment Price", 101),
    Science=5,
)
for key, kr, types, j, per, penalty in arms:
    x = goods[j]
    available = f"[{supply(x)}]" + ("+[Supply Reserve]" if j == 12 else "")
    flag = key + " Deficit"
    metric(
        flag,
        kr + " 보급 부족",
        f"min([{key} Requisitions],max(0,[{demand(x)}]-[Military Allocation]*([{demand(x)}]-[{key} Requisitions])-({available})))",
        True,
    )
    resources[-1]["uniques"].append(
        comment(
            f"During war each group of {per} needs 1 {x}. A shortage reduces strength by {penalty} percent.",
            f"전시 {per}기당 {labels[j]} 1 필요. 부족 시 해당 병과 전투력 {penalty}% 감소.",
        )
    )
    for unit in types:
        rules.append(
            f"[-{penalty}]% Strength <for [{unit}] units> <when at war> "
            + high(flag, 0)
        )
metric(
    "Supply Reserve",
    "군수 비축량",
    "max(0,min(100,[Supply Reserve]+[Ammunition Supply]-[Ammunition Demand]))",
    True,
)
effects(high("Wartime", 0) + " " + high("Ground Deficit", 0), Production=-8)
effects(high("War Fatigue", 59), growth=-10, Culture=-5)
for name, kr in [
    ("Depression Turns", "공황 잔여 턴"),
    ("Relief Turns", "구제 잔여 턴"),
    ("Event Delay", "사건 대기"),
    ("Crisis Immunity", "공황 유예"),
]:
    metric(name, kr, f"max(0,[{name}]-1)", name == "Depression Turns")


def unmet(j, pct):
    x = goods[j]
    # Household orders can be protected or served only from residual supply.
    needed = f"[{demand(x)}]-min(1,[Civil Allocation]+[Factory Allocation])*[{x} Industry Orders]"
    allotted = f"max(0,[{supply(x)}]-[Factory Allocation]*[{x} Industry Orders])"
    if j in (0, 6):
        allotted += "+[Food Substitution]" if j == 0 else "+[Clothing Substitution]"
        allotted = "(" + allotted + ")"
    return yes(f"{pct}*({needed})-100*{allotted}")


caps = [
    "100-80*" + unmet(0, 50),
    "100-65*" + unmet(0, 75),
    "100-55*" + unmet(6, 50),
    "100-40*" + unmet(7, 50),
    "100-30*" + yes("[Industrial Grace]-14") + "*" + unmet(13, 50),
    "100-20*" + yes("[Modern Grace]-14") + "*" + unmet(16, 50),
]
cost = f"60+min(8,2*{b('Housing Trust')})+floor((400-2*[Foodstuffs Price]-[Clothing Price]-[Furniture Price])/5)+5*{law('Universal Welfare')}+3*{law('Poor Relief')}-4*{law('Consumption Levy')}-5*{law('Heavy Taxation')}+4*{law('Light Taxation')}-floor([War Fatigue]/10)-10*{yes('[Depression Turns]')}+6*{yes('[Relief Turns]')}+min(5,[Medical Supplies Supply])"
cost += "+3*[Safety Net]-3*[Military Allocation]+3*[National Welfare]+[Basic Variety]+[Food Benefit]-3*min(1,[Rationing])"
cost += "+max(-3,min(3,floor(([Real Pay]-95)/10)))"
cost += "+[Craft Living]"
setval("Target Standard of Living", "max(1,min(" + ",".join(caps + [cost]) + "))")
initial = "max(48-100*[Standard of Living],[Standard of Living])"
setval(
    "Standard of Living",
    f"max(1,min(100,{initial}+max(-3,min(3,[Target Standard of Living]-{initial}))))",
    True,
)
resources[-1]["uniques"] += [
    comment(
        "Living standards move by up to 3 each turn. Basic shortages limit the target. Below 40 growth slows. At 60 or higher growth accelerates.",
        "매 턴 최대 3씩 변합니다. 생필품 부족은 목표치를 제한합니다. 40 미만은 성장 둔화, 60 이상은 성장 가속입니다.",
    )
]
# A separate dashboard is optional. Population shares add up exactly, even in tiny empires.
buildings.append(
    dict(
        name=tr("Household Census", "인구 조사국"),
        cost=45,
        requiredTech="Writing",
        culture=1,
        uniques=[
            comment(
                "Displays population and living standards for three income groups. Sell all census offices to hide the six indicators.",
                "세 계층의 인구와 생활 수준을 표시합니다. 조사국을 모두 매각하면 여섯 지표가 숨겨집니다.",
            )
        ],
    )
)


for group, label, term in [
    (
        "Working",
        "하류층",
        f"5*[Safety Net]+floor((100-[Foodstuffs Price])/6)-2*[Displaced Workers]+5*{law('Poor Relief')}+5*{law('Universal Welfare')}",
    ),
    (
        "Middle",
        "중산층",
        f"floor((200-[Clothing Price]-[Furniture Price])/12)+3*{law('Public Schools Act')}",
    ),
    (
        "Upper",
        "상류층",
        f"5+min(10,floor([Private Capital]/20))-5*{law('Graduated Income Tax')}-10*{yes('[Depression Turns]')}",
    ),
]:
    if group == "Working":
        term += "+max(-8,min(8,floor(([Real Pay]-97)/6)))"
    if group == "Middle":
        term += "+[Middle Variety]+[Premium Consumption]"
    if group == "Upper":
        term += f"+[Elite Variety]+2*[Premium Consumption]-2*{law('Luxury Excise')}-4*{law('Progressive Duties')}-6*{law('Sumptuary Code')}"
    census(
        group + " Living Standards",
        label + " 생활 수준",
        f"min(1,[{group} Households])*max(1,min(100,[Standard of Living]+{term}))",
    )
effects(high("Middle Living Standards", 69), Science=3)
effects(high("Upper Living Standards", 79), Gold=3)
for group, term, en, kr in [
    (
        "Working",
        "하류층",
        "Food prices and job losses matter most. Below 30, unrest gains 2 extra points each turn.",
        "식료품 가격과 실직에 민감합니다. 30 미만이면 매 턴 불만 변동에 +2가 적용됩니다.",
    ),
    (
        "Middle",
        "중산층",
        "Clothing, furniture and public schools affect this group. At 70 or higher, science rises by 3 percent.",
        "의류와 가구 시세, 공교육의 영향을 받습니다. 70 이상이면 과학이 3% 증가합니다.",
    ),
    (
        "Upper",
        "상류층",
        "Private capital, taxes and depressions affect this group. At 80 or higher, gold rises by 3 percent.",
        "민간 자본과 세금, 대공황의 영향을 받습니다. 80 이상이면 금이 3% 증가합니다.",
    ),
]:
    resources[
        next(
            i
            for i, r0 in enumerate(resources)
            if r0["name"] == group + " Living Standards"
        )
    ]["uniques"].append(comment(en, kr))
    buildings[-1].setdefault("civilopediaText", []).extend(
        [
            dict(
                extraImage="ResourceIcons/" + group + " Living Standards",
                imageSize=32,
                centered=True,
            ),
            dict(text=tr(group + " households · " + en, term + " · " + kr)),
        ]
    )
for lo, hi, values in [
    (1, 9, dict(growth=-50, Production=-20)),
    (10, 19, dict(growth=-30, Production=-10)),
    (20, 29, dict(growth=-20, Gold=-5)),
    (30, 39, dict(growth=-10)),
    (60, 69, dict(growth=5)),
    (70, 79, dict(growth=10, Culture=5)),
    (80, 89, dict(growth=10, Culture=10, Science=5)),
    (90, 99, dict(growth=10, Culture=10, Science=10, Great_Person_generation=10)),
    (100, 100, dict(growth=15, Culture=15, Science=15, Great_Person_generation=15)),
]:
    effects(between("Standard of Living", lo, hi), **values)
rules.extend(
    [
        "[-1 Gold] [in all cities] " + high("Foodstuffs Price", 149),
        "[+1 Gold] [in all cities] "
        + low("Clothing Price", 66)
        + " "
        + high("Clothing Demand", 0),
    ]
)
effects(
    high("Depression Turns", 0),
    Production=-25,
    Gold=-30,
    Science=-10,
    Culture=-10,
    growth=-20,
)
effects(high("Relief Turns", 0), growth=10, Production=10, Gold=-10)
invest = f"{b('Market')}+2*{b('Bank')}+3*{b('Stock Exchange')}+min(1,floor([Standard of Living]/70))+{law('Laissez Faire')}+{law('Public Banking')}"
invest += f"+3*{b('Finance District')}+2*[Easy Credit]+min(3,floor([High Returns]/3))+{law('Private Concessions')}-{law('Nationalized Mines')}"
setval(
    "Private Capital",
    f"max(0,min(999,[Private Capital]+floor(({invest})*(4-3*{yes('[Depression Turns]')})/4)))",
    True,
)
resources[-1]["uniques"] += [
    comment(
        "Market +1, Bank +2, Stock Exchange +3. Living standards of 70 or higher, laissez faire and public banking each add 1. Depression cuts inflows by 75%.",
        "시장 1, 은행 2, 증권 거래소 3. 생활 수준 70 이상, 자유방임주의, 공영 은행은 각각 1 추가. 공황 시 적립량 75% 감소.",
    )
]
# Value added uses domestic output before trade. Intermediate use cannot exceed supply.
terms = []
for j, x in enumerate(goods):
    used = f"min([{supply(x)}],max(0,[{demand(x)}]-({house[j]})))"
    terms.append(f"([{x} Output]-{used})*{weights[j]}")
# Use short, bounded subtotals. Shift before calculating the next observation.
for n in range(10, 0, -1):
    metric(
        "GDP Lag " + str(n),
        f"{n}턴 전 GDP",
        "[Real GDP]" if n == 1 else f"[GDP Lag {n-1}]",
    )
metric("Gross Domestic Output", "차감 전 부가가치", "+".join(terms))
metric(
    "Real GDP",
    "실질 GDP",
    "max(0,[Charter Service]+[Gross Domestic Output]-floor((9*[Unsold Value]+2*[Stored Value])/10))",
)
resources[-1]["uniques"] = [
    "Stockpiled",
    "Cannot be traded",
    comment(
        "Domestic value added at fixed prices. New stocks count 80%, unsold excess 10%. Reach 10000 with living standards of 70 or higher to win when Economic victory is enabled.",
        "고정 가격 기준 국내 부가가치입니다. 신규 재고는 80%, 미판매 잉여는 10%만 반영합니다. 경제 승리 활성화 시 GDP 10000과 생활 수준 70을 동시에 달성하면 승리합니다.",
    ),
]
metric(
    "GDP per Person", "1인당 실질 GDP", "floor([Real GDP]/max(1,[Domestic Population]))"
)
metric(
    "Economic Progress",
    "경제 승리 달성률",
    "min(100,floor([Real GDP]/100),floor(100*[Standard of Living]/70))",
)
metric(
    "GDP Index",
    "GDP 지수",
    "min(999,100*(1-min(1,[GDP Lag 10]))+min(1,[GDP Lag 10])*floor(100*[Real GDP]/max(1,[GDP Lag 10])))",
    True,
)
metric(
    "Territory Shock",
    "영토 상실 유예",
    "max(0,[Territory Shock]-1,10*" + yes("[Previous Cities]-[Cities]") + ")",
)
metric("Previous Cities", "직전 도시 수", "[Cities]")
metric("Crisis Watch", "침체 예비 경보", "[Forecast Service]*" + yes("96-[GDP Index]"))
metric(
    "Contraction",
    "침체 지속 기간",
    f"min(20,([Contraction]+1)*{yes('[GDP Lag 10]-99')}*{yes('71-[GDP Index]')}*{yes('1-[Territory Shock]')})",
)
metric(
    "Business Confidence",
    "기업 신뢰도",
    f"min(100,max(0,max([Business Confidence],50-50*[Market Age])+max(-3,min(3,floor(([Standard of Living]-45)/10)+[Forecast Service]*{yes('50-[Business Confidence]')}+{yes('[GDP Index]-105')}-3*{yes('[Contraction]')}-[Wartime]))))",
    True,
)
metric("Market Age", "시장 운영 기간", "min(9999,[Market Age]+1)")
metric(
    "Social Unrest",
    "사회 불만",
    f"min(100,max(0,[Social Unrest]-2+[Overtime Burden]-[Labor Accord]-[Census Service]*{yes('[Displaced Workers]')}+2*{yes('30-[Working Living Standards]')}+4*{yes('40-[Standard of Living]')}+2*{yes('[Labor Shortage]')}+3*{yes('[Displaced Workers]')}+[Wartime]+{law('Factory Discipline')}+{law('Heavy Taxation')}-{law('Collective Bargaining')}-{law('Limited Hours')}-{law('Universal Welfare')}-{law('Progressive Duties')}))",
    True,
)
metric(
    "Speculation",
    "투기 열기",
    f"min(100,max(0,[Speculation]-2+2*[Easy Credit]+4*{yes('[Business Confidence]-74')}*{yes(b('Bank'))}+2*{law('Credit Expansion')}-2*{law('Reserve Banking')}))",
    True,
)
save(
    "VictoryTypes",
    [
        dict(
            name=tr("Economic", "경제"),
            victoryScreenHeader=tr(
                "Reach 10000 real GDP and 70 living standards together",
                "실질 GDP 10000과 생활 수준 70 동시 달성",
            ),
            milestones=[
                "Have at least [10000] [Real GDP]",
                "Have at least [70] [Standard of Living]",
            ],
            victoryString=tr(
                "Your industries supply the world. You have won an economic victory!",
                "당신의 산업이 세계를 공급합니다. 경제 승리를 거두었습니다!",
            ),
            defeatString=tr(
                "Another economy has reached the production target.",
                "다른 문명이 먼저 생산 목표를 달성했습니다.",
            ),
        )
    ],
)
# One pending event per nation. Resolve alerts at turn end after the economic tick.
stock("Next Incident", "다음 사건")
metric("Food Stress", "식량난 지속", f"min(50,([Food Stress]+1)*{unmet(0,75)})")
metric(
    "Industrial Pressure",
    "산업화 압력",
    f"min(50,([Industrial Pressure]+1)*{yes('[Labor Shortage]')})",
)
metric(
    "Prosperity",
    "번영 지속",
    "min(50,([Prosperity]+1)*" + yes("[Standard of Living]-79") + ")",
)
metric("Credit Stress", "금융 불안", f"max(0,[Credit Stress]-1)")
metric(
    "Crisis Risk",
    "공황 위험",
    f"{techflag('Industrialization')}*{yes('1-[Crisis Immunity]')}*{yes('1-[Territory Shock]')}*max({yes('[Contraction]-2')},{yes('[Credit Stress]')}*{yes('36-[Business Confidence]')})",
)
metric("Default Grace", "파산 유예", "max(0,[Default Grace]-1)")
metric(
    "Insolvent Turns",
    "지급 불능 기간",
    f"min(20,([Insolvent Turns]+1)*{yes('-99-[Gold]')}*{yes('1-[Default Grace]')})",
)
metric("Fiscal Crisis", "파산 경보", f"{yes('[Insolvent Turns]-2')}")
# Higher entries take priority over lower ones.
routes = [
    (2, yes("[Demobilization]")),
    (9, "[Crisis Risk]"),
    (8, yes("[Food Stress]-4")),
    (7, "[Wartime]*" + yes("[War Fatigue]-14")),
    (6, yes("[Social Unrest]-64")),
    (5, yes("[Speculation]-64")),
    (4, yes("[Industrial Pressure]-5")),
    (3, yes("[Prosperity]-9")),
]
metric(
    "Incident Roll",
    "사건 우선순위",
    "[Fiscal Crisis]+(1-[Fiscal Crisis])*max("
    + ",".join(f"{i}*{cond}" for i, cond in routes)
    + ")",
)
events = []


def setstock(x, expr):
    return f"Set [{x}] to [{expr}] <hidden from users>"


def opt(en, kr, follow, stats, turns=6, changes=None, delay=None):
    actions = [
        setstock("Next Incident", follow),
        setstock("Event Delay", delay if delay != None else (4 if follow else 24)),
    ]
    for key, value in (changes or {}).items():
        actions.append(setstock(key, value))
    actions += [bonus(k, n) + f" <for [{turns}] turns>" for k, n in stats.items()]
    return dict(text=tr(en, kr), uniques=actions)


def event(i, en, kr, body, kbody, *options):
    name = tr(en, kr)
    events.append(
        dict(
            name=name,
            presentation="Alert",
            text=tr(en + " — " + body, kr + " · " + kbody),
            choices=list(options),
        )
    )
    cond = (
        between("Next Incident", i, i)
        if 9 < i < 60 or i >= 71
        else low("Next Incident", 1) + " " + between("Incident Roll", i, i)
    )
    rules.append(
        f"Triggers a [{name}] event <upon turn end> <for [Major] Civilizations> {high('Cities',0)} {low('Event Delay',2)} {cond} <hidden from users>"
    )


event(
    5,
    "Speculative Boom",
    "투기 열풍",
    "Banks lend against rising land prices. More credit raises the risk of a crash.",
    "땅값을 담보로 대출이 늘어납니다. 신용을 더 풀면 거품이 붕괴할 수 있습니다.",
    opt(
        "Limit credit", "대출 한도 축소", 0, dict(Gold=-5), changes={"Speculation": 15}
    ),
    opt("Expand lending", "대출 확대", 11, dict(Gold=15), changes={"Speculation": 95}),
)
event(
    11,
    "Asset Crash",
    "자산 거품 붕괴",
    "Property auctions fail. Uninsured depositors are lining up.",
    "경매가 잇따라 유찰됩니다. 예금 보장이 없으면 인출 사태가 벌어집니다.",
    opt(
        "Guarantee deposits",
        "예금 보장",
        0,
        dict(Gold=-15),
        10,
        {"Speculation": 0, "Business Confidence": 55},
    ),
    opt(
        "Let banks fail",
        "부실 은행 정리",
        12,
        dict(Production=-8),
        6,
        {"Speculation": 0, "Business Confidence": 25},
    ),
)
event(
    12,
    "Bank Run",
    "예금 인출 사태",
    "Without a rescue, industrial economies with low confidence face depression.",
    "신뢰도가 36 미만인 산업화 국가는 구제하지 않으면 공황에 빠질 수 있습니다.",
    opt("Rescue banks", "은행 구제", 0, dict(Gold=-20), 8, {"Business Confidence": 60}),
    opt(
        "Freeze accounts",
        "계좌 동결",
        0,
        dict(Gold=-10),
        6,
        {"Credit Stress": 8, "Business Confidence": 10},
        1,
    ),
)


def depression(en, kr, turns, stats, changes):
    return opt(
        en,
        kr,
        13,
        stats,
        turns,
        {
            "Depression Turns": turns,
            "Crisis Immunity": turns + 30,
            "Business Confidence": 20,
            "Credit Stress": 0,
            "Speculation": 0,
            **changes,
        },
        turns,
    )


event(
    9,
    "Great Depression",
    "대공황",
    "Production −25%, Gold −30%, science and culture −10%, growth −20%, investment −75%. Responses change duration.",
    "기본 15턴간 생산력 −25%, 금 −30%, 과학·문화 −10%, 성장 −20%, 투자 −75%. 대응에 따라 기간이 달라집니다.",
    depression("Wait 15 turns", "자율 회복 15턴", 15, {}, {}),
    depression(
        "Public works for 10 turns",
        "공공사업 10턴",
        10,
        dict(Production=15, Gold=-15),
        {},
    ),
    depression(
        "Bailout for 8 turns",
        "금융 구제 8턴",
        8,
        dict(Gold=-25),
        {"Business Confidence": 50},
    ),
    depression(
        "Relief for 12 turns",
        "복지 지출 12턴",
        12,
        dict(growth=20, Gold=-8),
        {"Social Unrest": 0},
    ),
    depression(
        "Restructure for 6 turns",
        "구조조정 6턴",
        6,
        dict(Production=-15, Culture=-15),
        {"Social Unrest": 75},
    ),
)
event(
    13,
    "Recovery Budget",
    "회복기 예산",
    "Orders return. Choose who benefits first.",
    "주문이 돌아오고 있습니다. 회복의 혜택을 먼저 받을 대상을 정하십시오.",
    opt(
        "Reopen factories",
        "공장 재가동",
        0,
        dict(Production=10),
        8,
        {"Business Confidence": 65},
        30,
    ),
    opt(
        "Clear household debts",
        "가계 채무 조정",
        0,
        dict(growth=12),
        8,
        {"Social Unrest": 5},
        30,
    ),
)
event(
    8,
    "Harvest Failure",
    "흉작",
    "Food supply has stayed below three quarters of demand for five turns.",
    "식료품 공급이 5턴 이상 수요의 75%를 밑돌았습니다. 방치하면 물가가 급등합니다.",
    opt(
        "Open relief kitchens", "급식소 개설", 0, dict(Gold=-8), 6, {"Relief Turns": 6}
    ),
    opt("Leave prices alone", "가격 자율화", 21, dict(Gold=4)),
)
event(
    21,
    "Bread Riots",
    "식료품 폭동",
    "Rationing can prevent famine. Repression risks a deeper crisis.",
    "배급으로 기근을 막을 수 있습니다. 강경 진압하면 식량 위기가 깊어집니다.",
    opt(
        "Ration supplies",
        "배급 시행",
        0,
        dict(Production=-8, growth=8),
        8,
        {"Social Unrest": 15},
    ),
    opt(
        "Guard the granaries",
        "곡창 봉쇄",
        22,
        dict(Culture=-10),
        6,
        {"Social Unrest": 65},
    ),
)
event(
    22,
    "Famine",
    "기근",
    "Families are leaving their homes in search of food.",
    "주민들이 먹을 것을 찾아 고향을 떠납니다.",
    opt(
        "Fund mass relief",
        "대규모 구호",
        0,
        dict(Gold=-18, growth=-5),
        8,
        {"Relief Turns": 8},
    ),
    opt("Protect the treasury", "국고 보전", 0, dict(growth=-35, Production=-10), 10),
)
event(
    4,
    "Industrial Migration",
    "산업화와 이촌향도",
    "Factories have lacked workers for six turns. Longer shifts risk a labor dispute.",
    "6턴간 인력이 부족했습니다. 잔업을 강제하면 노동 분쟁이 일어납니다.",
    opt("Fund worker housing", "사택 건설", 0, dict(growth=15, Gold=-5), 8),
    opt("Extend shifts", "잔업 확대", 31, dict(Production=15)),
)
event(
    31,
    "Union Petition",
    "노동조합 청원",
    "Workers demand shorter shifts. Rejecting the petition risks a strike.",
    "노동자들이 노동시간 단축을 요구합니다. 거절하면 파업에 돌입합니다.",
    opt(
        "Negotiate",
        "노사 협상",
        0,
        dict(Production=-5, Culture=10),
        8,
        {"Social Unrest": 5},
    ),
    opt("Reject the petition", "청원 거부", 32, dict(Gold=5)),
)
for code, title, label in [
    (6, "National Strike", "전국 총파업"),
    (32, "Factory Walkout", "공장 동맹 파업"),
]:
    event(
        code,
        title,
        label,
        "Work has stopped. Decide how to reopen.",
        "조업이 중단됐습니다. 재가동 조건을 결정하십시오.",
        opt(
            "Arbitrate wages",
            "임금 중재",
            0,
            dict(Gold=-12, Production=-5),
            6,
            {"Social Unrest": 15},
        ),
        opt(
            "Call in replacements",
            "대체 인력 투입",
            0,
            dict(Production=-20, Culture=-10),
            8,
            {"Social Unrest": 45},
        ),
    )
event(
    3,
    "Economic Miracle",
    "경제 기적",
    "Living standards have stayed at 80 or above for ten turns.",
    "10턴 이상 생활 수준이 80 이상입니다. 중산층이 늘어나고 있습니다.",
    opt("Invest in schools", "학교 투자", 41, dict(Science=10)),
    opt("Finance housing", "주택 금융 확대", 42, dict(growth=18)),
)
event(
    41,
    "Consumer Society",
    "소비 사회",
    "Prosperity has created a new audience for the arts.",
    "생활에 여유가 생긴 시민들이 예술과 여가에 관심을 보입니다.",
    opt("Sponsor theaters", "극장 후원", 0, dict(Culture=15), 10),
    opt("Back local shops", "상점 지원", 0, dict(Gold=12), 10),
)
event(
    42,
    "Housing Bubble",
    "부동산 거품",
    "Speculators are buying homes faster than families can move in.",
    "실수요자보다 투기꾼이 더 빠르게 주택을 사들입니다. 방치하면 거품이 붕괴합니다.",
    opt(
        "Tax vacant homes",
        "공실 과세",
        0,
        dict(Gold=6, growth=-5),
        6,
        {"Speculation": 10},
    ),
    opt("Lift loan limits", "대출 한도 해제", 11, dict(Gold=18)),
)
event(
    7,
    "Wartime Orders",
    "전시 특수",
    "Army contracts compete with civilian orders. Full mobilization drains labor.",
    "군수 주문과 민간 주문이 경쟁합니다. 전면 동원하면 전쟁 피로가 커집니다.",
    opt("Keep civilian lines", "민수 생산 유지", 0, dict(growth=8, Production=-3), 8),
    opt(
        "Mobilize industry",
        "산업 동원",
        51,
        dict(Production=20, growth=-15),
        8,
        {"War Fatigue": 55},
        8,
    ),
)
event(
    51,
    "Cost of Mobilization",
    "동원의 대가",
    "Mobilized workers demand leave. A rapid return requires reconstruction.",
    "동원된 노동자들이 휴가를 요구합니다. 빠르게 복귀시키려면 재건 예산이 필요합니다.",
    opt("Rotate shifts", "교대 근무", 0, dict(Production=-8), 8, {"War Fatigue": 20}),
    opt("Convert the factories", "공장 전환", 52, dict(Production=-15, Gold=-8), 5),
)
event(
    52,
    "Reconstruction Contracts",
    "재건 계약",
    "Idle plants can supply civilian markets again.",
    "쉬고 있던 공장을 민수용으로 전환할 수 있게 됐습니다.",
    opt("Rebuild housing", "주택 재건", 0, dict(growth=12), 10, {"War Fatigue": 5}),
    opt(
        "Rebuild railways", "철도 재건", 0, dict(Production=10), 10, {"War Fatigue": 10}
    ),
)
event(
    2,
    "Postwar Recession",
    "전후 불황",
    "Military orders have ended. Former soldiers return to a weak job market.",
    "전쟁이 끝나 군수 주문이 끊겼습니다. 귀환 병사들을 고용할 일자리가 필요합니다.",
    opt(
        "Public contracts",
        "공공 발주",
        52,
        dict(Gold=-12, Production=5),
        5,
        {"Demobilization": 0},
        5,
    ),
    opt(
        "Phase out subsidies",
        "보조금 축소",
        0,
        dict(Production=-12, growth=-5),
        8,
        {"Demobilization": 0},
    ),
)
exec(Path(__file__).with_name("shocks.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("assembly.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("nations.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("reports.py").read_text(encoding="utf-8"))
for group in (events, resources, buildings):
    names = [o["name"] for o in group]
    if len(names) != len(set(names)):
        raise ValueError(
            "Duplicate keys: " + str({n for n in names if names.count(n) > 1})
        )
(d / "Events.json").write_text(
    "[\n"
    + ",\n".join(
        json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events
    )
    + "\n]\n"
)
# Drop obsolete keys when regenerating, leaving vanilla strings untouched.
content = json.dumps(
    [
        resources,
        buildings,
        branches,
        events,
        rules,
        json.loads((d / "VictoryTypes.json").read_text()),
    ],
    ensure_ascii=False,
)
texts = set(
    json.loads(s) for s in __import__("re").findall(r'"(?:[^"\\]|\\.)*"', content)
)
ko = {k: v for k, v in ko.items() if k in texts or k in content}
translations.write_text("".join(f"{k} = {v}\n" for k, v in ko.items()))
