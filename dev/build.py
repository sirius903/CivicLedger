"""CivicLedger for Unciv 5.0.8. Rebuild jsons with python build.py."""

import json
from pathlib import Path

d = Path("mods/CivicLedger/jsons")
d.mkdir(parents=True, exist_ok=True)


def save(name, obj):
    (d / (name + ".json")).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    )


goods = "식료품 목재 산업철 공구 산업탄 강재 의류 가구".split()
F, W, I, T, C, S, L, H = goods
names = "식료 조합 벌목 조합 제련 공방 공구 공방 탄광 조합 강재 공장 직물 공방 가구 공방".split()
shops = [" ".join(names[i : i + 2]) for i in range(0, 16, 2)]


def b(s):
    return "[[" + s + "] Buildings]"


def t(s):
    return "[Worked [" + s + "] Tiles]"


def r(s):
    return "[" + s + "]"


def price(x):
    return x + " 시세"


def supply(x):
    return x + " 공급"


def demand(x):
    return x + " 수요"


rules = []
resources = []
buildings = []


def setval(name, expr, visible=False):
    u = ["Stockpiled", "Cannot be traded"]
    if visible and name.endswith(" 시세"):
        u += [
            "Not shown on world screen " + low(b("시세 게시판")[1:-1], 1),
            "Comment [시세 100은 균형, 40은 최저, 175는 최고입니다.]",
        ]
    if name == "일손 부족":
        u = [
            "Stockpiled",
            "Cannot be traded",
            "Not shown on world screen " + low(b("시세 게시판")[1:-1], 1),
            "Comment [인구 1당 노동 2, 공동 설비소당 2를 더해 수요와 비교합니다.]",
        ]
    if name == "생활 수준":
        u += [
            "Comment [식료품, 의류, 가구 가격에 따라 매 턴 최대 3 변화합니다. 34 이하 성장 -10%, 70 이상 성장 +10%]"
        ]
    if name == "산업 부가가치":
        u += [
            "Comment [국내 공급 평가액에서 중간재 수요 평가액을 뺀 지표입니다. 국고 수입과 구분됩니다.]"
        ]
    if name == "민간 자본":
        u += [
            "Comment [시장 1, 은행 2, 증권 거래소 3, 생활 수준 70 이상 1 적립. 한도 999]"
        ]
    if not visible:
        u += ["Not shown on world screen", "Will not be displayed in Civilopedia"]
    resources.append(dict(name=name, resourceType="Strategic", uniques=u))
    rules.append(
        f"Set [{name}] to [{expr}] <upon turn start> <when number of [Cities] is more than [0]> <hidden from users>"
    )


def high(x, n):
    return f"<when number of [{x}] is more than [{n}]>"


def low(x, n):
    return f"<when number of [{x}] is less than [{n}]>"


def between(x, a, z):
    return f"<when number of [{x}] is between [{a}] and [{z}]>"


def effect(s, cond):
    return f"[{s}] {cond} <hidden from users>"


pop = "[국내 인구]"
setval("국내 인구", "[[Population] in [in all cities] Cities]")
a, w, i, q, c, s, l, h = map(b, shops)
# Raw materials, intermediate products, then finished goods. No feedback within a tick.
D = [
    pop,
    f'{q}+2*{h}+{b("Workshop")}',
    f'{q}+2*{s}+{b("Factory")}',
    f'{c}+{h}+{b("Workshop")}+{b("Factory")}',
    f'2*{s}+{b("Factory")}',
    f'{b("Factory")}+{b("Hydro Plant")}+{b("공동 설비소")}',
    f"floor({pop}/2)",
    f"floor({pop}/3)",
]
Q = [
    f'3*[Cities]+{t("Farm")}+2*{b("Granary")}+5*{a}+2*{b("공동 물류망")}',
    f'[Cities]+2*{t("Lumber mill")}+4*{w}+2*{b("공동 물류망")}',
    f'{t("Mine")}+3*{i}',
    None,
    None,
    None,
    f'[Cities]+{b("Market")}+4*{l}',
    None,
]


# Allocate scarce inputs in proportion to nationwide demand.
def capacity(count, extra, *inputs):
    terms = [f"{extra}*{count}"]
    for x in inputs:
        terms.append(f"floor({extra}*{count}*[{supply(x)}]/max(1,[{demand(x)}]))")
    return "min(" + ",".join(terms) + ")"


Q[3] = b("Workshop") + "+2*" + q + "+" + capacity(q, 1, W, I)
Q[4] = c + "+" + capacity(c, 3, T)
Q[5] = s + "+" + capacity(s, 3, I, C)
Q[7] = h + "+" + capacity(h, 3, W, T)
for x, dem in zip(goods, D):
    setval(demand(x), dem)
for x, out in zip(goods, Q):
    # Each producer reserves one unit for its owner's domestic market or bilateral trade.
    contract = x + " 교역분"
    resources.append(
        dict(
            name=contract,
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
    setval(supply(x), f"max(0,{out}+[{contract}]-{b(shops[goods.index(x)])})")
# price = 100 + 75 * imbalance / smaller volume, clamped; idle markets neutral
for x in goods:
    v, z = r(demand(x)), r(supply(x))
    setval(
        price(x), f"max(40,min(175,100+floor(75*({v}-{z})/max(1,min({v},{z})))))", True
    )
setval(
    "생활 목표",
    "max(10,min(90,60+floor((400-2*[식료품 시세]-[의류 시세]-[가구 시세])/5)))",
)
setval(
    "생활 수준",
    "max(10,min(90,max(48-100*[생활 수준],[생활 수준])+max(-3,min(3,[생활 목표]-max(48-100*[생활 수준],[생활 수준])))))",
    True,
)
setval(
    "일손 부족",
    f'max(0,{a}+{w}+{i}+2*{q}+2*{c}+3*{s}+{l}+2*{h}-2*[국내 인구]-2*{b("공동 설비소")})',
    True,
)
setval(
    "민간 자본",
    f'min(999,[민간 자본]+{b("Market")}+2*{b("Bank")}+3*{b("Stock Exchange")}+floor([생활 수준]/70))',
    True,
)
# Gross output less intermediate purchases, excluding final household consumption from deductions.
setval(
    "산업 부가가치",
    "max(0,floor(("
    + "+".join(
        f"({r(supply(x))}"
        + ("" if x in [F, L, H] else "-" + r(demand(x)))
        + f")*{r(price(x))}"
        for x in goods
    )
    + ")/100))",
    True,
)
rules.extend(
    [
        "[-10]% growth [in all cities] " + between("생활 수준", 1, 34),
        "[+10]% growth [in all cities] " + high("생활 수준", 69),
        "[-1 Gold] [in all cities] " + high("식료품 시세", 149),
        "[+1 Gold] [in all cities] "
        + low("의류 시세", 66)
        + " "
        + high("의류 수요", 0),
    ]
)
tech = [
    "Pottery",
    "Mining",
    "Iron Working",
    "Metal Casting",
    "Machinery",
    "Industrialization",
    "Trapping",
    "Construction",
]
inputs = [[], [], [], [W, I], [T], [I, C], [], [W, T]]
desc = [
    "식료품 5 공급",
    "목재 4 공급",
    "산업철 3 공급",
    "목재·산업철 각 1 수요, 공구 2~3 공급",
    "공구 1 수요, 산업탄 1~4 공급",
    "산업철·산업탄 각 2 수요, 강재 1~4 공급",
    "의류 4 공급",
    "목재 2·공구 1 수요, 가구 1~4 공급",
]
for idx, (name, x) in enumerate(zip(shops, goods)):
    u = [
        "Comment [" + desc[idx] + "]",
        "Comment [시세 120 이상 금 +2, 66~119 금 +1, 투입재별 150 이상 금 -1]",
        effect("+2 Gold", high(price(x), 119)),
        effect("+1 Gold", between(price(x), 66, 119)),
    ]
    for y in inputs[idx]:
        u.append(effect("-1 Gold", high(price(y), 149)))
    u.append(f"Provides [1] [{x} 교역분]")
    obj = dict(
        name=name,
        cost=[55, 50, 75, 95, 110, 165, 65, 90][idx],
        requiredTech=tech[idx],
        uniques=u,
    )
    obj[
        [
            "food",
            "production",
            "production",
            "production",
            "production",
            "production",
            "culture",
            "culture",
        ][idx]
    ] = [1, 1, 1, 2, 1, 3, 1, 1][idx]
    u.append(effect("-1 Gold", high("일손 부족", 0)))
    u.append(
        "Comment [노동 수요 "
        + str([1, 1, 1, 2, 2, 3, 1, 2][idx])
        + " · 전국 일손 부족 시 금 -1]"
    )
    if idx in [3, 4, 5, 7]:
        obj["maintenance"] = 1
    buildings.append(obj)
buildings.extend(
    [
        dict(
            name="공동 설비소",
            cost=90,
            production=2,
            requiredTech="Industrialization",
            uniques=[
                "Costs [30] [민간 자본]",
                "Comment [강재 1 수요, 시세 150 이상이면 생산력 1 감소]",
                effect("-1 Production", high("강재 시세", 149)),
            ],
        ),
        dict(
            name="생활 협동조합",
            cost=70,
            food=1,
            culture=1,
            requiredTech="Banking",
            uniques=["Costs [20] [민간 자본]"],
        ),
    ]
)
buildings.append(
    dict(
        name="시세 게시판",
        cost=20,
        requiredTech="Pottery",
        uniques=[
            "Comment [한 도시에 지으면 상단과 자원 개요에 8종 시세와 일손 부족이 표시됩니다. 모두 매각하면 사라집니다.]"
        ],
    )
)
# An optional standing mandate, one investment at the capital per country.
buildings.append(
    dict(
        name="투자 위임소",
        cost=55,
        requiredTech="Banking",
        uniques=[
            "Comment [국내 한 곳이면 충분합니다. 턴 시작 전 민간 자본 60 이상이면 60을 투자해 수도에 한 번 공동 물류망을 세웁니다.]"
        ],
    )
)
buildings.append(
    dict(
        name="공동 물류망",
        cost=160,
        production=2,
        gold=2,
        uniques=[
            "Unbuildable",
            "Comment [투자 위임소를 통해서만 건설합니다. 식료품·목재 공급이 각각 2 증가합니다.]",
        ],
    )
)
cond = (
    " <upon turn start> "
    + high("민간 자본", 59)
    + " "
    + high("[투자 위임소] Buildings", 0)
    + " "
    + low("[공동 물류망] Buildings", 1)
    + " <hidden from users>"
)
rules.extend(
    [
        "Gain a free [공동 물류망] [in capital]" + cond,
        "Instantly consumes [60] [민간 자본]" + cond,
    ]
)
# Contextual help inside the Civilopedia.
for shop, x in zip(buildings, goods):
    shop["civilopediaText"] = [
        {"text": line}
        for line in [
            x
            + " 시세는 내 턴이 시작될 때 갱신됩니다. 도예를 연구하고 시세 게시판을 세우면 자원 개요에서 확인할 수 있습니다.",
            "생산량 중 한 단위는 교역할 수 있습니다. 수출하면 국내 공급이 줄고 수입하면 늘어납니다.",
            "별도의 유지비가 있는 건물은 시세 수익에서 유지비도 차감됩니다. 원료가 부족하면 가공업의 추가 공급량이 줄어듭니다.",
        ]
    ]
buildings[10]["civilopediaText"] = [
    {"text": line}
    for line in [
        "기본 지표 • 하트는 생활 수준, 동전은 민간 자본, 상승 그래프는 산업 부가가치입니다.",
        "시세 • 빵은 식료품, 통나무는 목재, 광석은 산업철, 망치와 렌치는 공구, 석탄 더미는 산업탄, 금속 주괴는 강재, 셔츠는 의류, 의자는 가구입니다. 아래에 양방향 화살표가 있으면 교역분입니다.",
        "지수가 100보다 높으면 공급이 부족합니다. 식료품이 150 이상이면 도시당 금 1을 잃습니다. 의류 수요가 있고 시세가 66 미만이면 도시당 금 1을 얻습니다.",
        "작업자와 빼기 기호는 일손 부족을 뜻합니다. 1 이상이면 모든 추가 생산 시설이 각각 금 1을 잃습니다.",
        "식료품은 인구 1명마다, 의류는 2명마다, 가구는 3명마다 한 단위씩 필요합니다.",
    ]
]
save("ModOptions", {})
save("GlobalUniques", dict(name="Global Uniques", uniques=rules))
save("TileResources", resources)
save("Buildings", buildings)
