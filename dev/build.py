"""CivicLedger for Unciv 5.0.8. Rebuild jsons with python build.py."""

import json
from pathlib import Path

d = Path("mods/CivicLedger/jsons")
d.mkdir(parents=True, exist_ok=True)


def save(name, obj):
    (d / (name + ".json")).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    )


goods = [
    "Foodstuffs",
    "Timber",
    "Industrial Iron",
    "Tools",
    "Industrial Coal",
    "Steel",
    "Clothing",
    "Furniture",
]
F, W, I, T, C, S, L, H = goods
shops = [
    "Food Cooperative",
    "Logging Cooperative",
    "Iron Foundry",
    "Tool Workshop",
    "Coal Mining Cooperative",
    "Steel Mill",
    "Textile Workshop",
    "Furniture Workshop",
]


def b(s):
    return "[[" + s + "] Buildings]"


def t(s):
    return "[Worked [" + s + "] Tiles]"


def r(s):
    return "[" + s + "]"


def price(x):
    return x + " Price"


def supply(x):
    return x + " Supply"


def demand(x):
    return x + " Demand"


rules = []
resources = []
buildings = []


def setval(name, expr, visible=False):
    u = ["Stockpiled", "Cannot be traded"]
    if visible and name.endswith(" Price"):
        u += [
            "Not shown on world screen " + low(b("Market Price Board")[1:-1], 1),
            "Comment [A price of 100 means the market is balanced. Prices range from 40 to 175.]",
        ]
    if name == "Labor Shortage":
        u = [
            "Stockpiled",
            "Cannot be traded",
            "Not shown on world screen " + low(b("Market Price Board")[1:-1], 1),
            "Comment [Each citizen and each Shared Industrial Facilities building provide 2 labor before laws and mobilization.]",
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
    "Supplies 5 foodstuffs",
    "Supplies 4 timber",
    "Supplies 3 industrial iron",
    "Uses 1 timber and 1 industrial iron to supply 2–3 tools",
    "Uses 1 tool to supply 1–4 industrial coal",
    "Uses 2 industrial iron and 2 industrial coal to supply 1–4 steel",
    "Supplies 4 clothing",
    "Uses 2 timber and 1 tool to supply 1–4 furniture",
]
for idx, (name, x) in enumerate(zip(shops, goods)):
    u = [
        "Comment [" + desc[idx] + "]",
        "Comment [Earns 2 Gold at prices of 120 or higher and 1 Gold at 66–119. Loses 1 Gold for each input priced at 150 or higher.]",
        effect("+2 Gold", high(price(x), 119)),
        effect("+1 Gold", between(price(x), 66, 119)),
    ]
    for y in inputs[idx]:
        u.append(effect("-1 Gold", high(price(y), 149)))
    u.append(f"Provides [1] [{x} Trade Quota]")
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
    u.append(effect("-1 Gold", high("Labor Shortage", 0)))
    u.append(
        "Comment [Labor demand "
        + str([1, 1, 1, 2, 2, 3, 1, 2][idx])
        + " · Loses 1 Gold during a national labor shortage]"
    )
    if idx in [3, 4, 5, 7]:
        obj["maintenance"] = 1
    buildings.append(obj)
buildings.extend(
    [
        dict(
            name="Shared Industrial Facilities",
            cost=90,
            production=2,
            requiredTech="Industrialization",
            uniques=[
                "Costs [30] [Private Capital]",
                "Comment [Requires 1 steel. Loses 1 Production if the steel price reaches 150.]",
                effect("-1 Production", high("Steel Price", 149)),
            ],
        ),
        dict(
            name="Consumer Cooperative",
            cost=70,
            food=1,
            culture=1,
            requiredTech="Banking",
            uniques=["Costs [20] [Private Capital]"],
        ),
    ]
)
buildings.append(
    dict(
        name="Market Price Board",
        cost=20,
        requiredTech="Pottery",
        uniques=[
            "Comment [Build one to show all eight prices and the labor shortage on the top bar and in the resource overview. Sell all boards to hide them.]"
        ],
    )
)
# An optional standing mandate, one investment at the capital per country.
buildings.append(
    dict(
        name="Investment Office",
        cost=55,
        requiredTech="Banking",
        uniques=[
            "Comment [One office per nation is enough. If you start a turn with at least 60 Private Capital, the office spends 60 to build a Shared Logistics Network in the capital once.]"
        ],
    )
)
buildings.append(
    dict(
        name="Shared Logistics Network",
        cost=160,
        production=2,
        gold=2,
        uniques=[
            "Unbuildable",
            "Comment [Only the Investment Office can build this network. Adds 2 foodstuffs and 2 timber to domestic supply.]",
        ],
    )
)
cond = (
    " <upon turn start> "
    + high("Private Capital", 59)
    + " "
    + high("[Investment Office] Buildings", 0)
    + " "
    + low("[Shared Logistics Network] Buildings", 1)
    + " <hidden from users>"
)
rules.extend(
    [
        "Gain a free [Shared Logistics Network] [in capital]" + cond,
        "Instantly consumes [60] [Private Capital]" + cond,
    ]
)
# Contextual help inside the Civilopedia.
for shop, x in zip(buildings, goods):
    shop["civilopediaText"] = [
        {"text": line}
        for line in [
            f"The price of {x} updates at the start of your turn. Research Pottery and build a Market Price Board to see it in the resource overview.",
            "One unit of output is available for trade. Exports reduce domestic supply and imports increase it.",
            "Maintenance reduces net earnings. Input shortages reduce the extra output of processing facilities.",
        ]
    ]
buildings[10]["civilopediaText"] = [
    {"text": line}
    for line in [
        "The heart shows living standards, the coins show private capital and the graph shows real GDP.",
        "Bread, logs, ore, tools, coal, ingots, a shirt and a chair mark the eight prices. Two arrows below an icon mark a trade quota.",
        "A price above 100 indicates a shortage. Foodstuffs at 150 or higher cost 1 Gold per city. Clothing below 66 earns 1 Gold per city if demand is positive.",
        "The worker with a minus sign indicates a labor shortage. Any shortage costs each CivicLedger production facility 1 Gold.",
        "Households demand 1 foodstuff per citizen, 1 clothing per 2 citizens and 1 furniture per 3 citizens.",
    ]
]
exec(Path(__file__).with_name("economy.py").read_text(encoding="utf-8"))
save("ModOptions", {})
save("GlobalUniques", dict(name="Global Uniques", uniques=rules))
save("TileResources", resources)
save("Buildings", buildings)
