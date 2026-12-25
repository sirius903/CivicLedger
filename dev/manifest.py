"""Map Unciv's visible identifiers to sprites, without rendering or editing images."""

import json
from pathlib import Path

dev = Path(__file__).parent


def load(n):
    return json.loads((dev.parent / "jsons" / (n + ".json")).read_text())


entries = {}


def put(name, source, mode="std"):
    assert name not in entries, name
    entries[name] = f"{source}|{mode}|{name}"


aliases = json.loads((dev / "aliases.json").read_text())
buildings = [obj["name"] for obj in load("Buildings")]
resources = [
    x["name"]
    for x in load("TileResources")
    if "Will not be displayed in Civilopedia" not in x["uniques"]
]
goods = [
    x.removesuffix(" Trade Quota") for x in resources if x.endswith(" Trade Quota")
]
for i, x in enumerate(goods):
    for j, suffix in enumerate([" Price", " Trade Quota"]):
        put(
            "ResourceIcons/" + x + suffix,
            (
                "base" + str(2 * i + j)
                if i < 8
                else ("0-" + str(i - 8) if i < 18 else "4-" + str(i - 18))
            ),
            "keep" if i < 8 else ("trade" if j else "std"),
        )
for idx, item in enumerate(
    ["Standard of Living", "Private Capital", None, "Labor Shortage"], 16
):
    if item:
        put("ResourceIcons/" + item, "base" + str(idx), "keep")
for i, key in enumerate(
    [
        "War Fatigue",
        "Labor Demand",
        "Workforce",
        "Spare Labor",
        "Displaced Workers",
        "Staffing Ratio",
        "Foreign Partners",
        "Supply Reserve",
        "Depression Turns",
        "Real GDP",
        "GDP Index",
        "Business Confidence",
        "Social Unrest",
        "Speculation",
        "Political Power",
        "Working Households",
        "Middle Households",
        "Upper Households",
        "Working Living Standards",
        "Middle Living Standards",
        "Upper Living Standards",
        "Ground Deficit",
        "Armor Deficit",
        "Fleet Deficit",
        "Air Deficit",
    ]
):
    put("ResourceIcons/" + key, "1-" + str(i))
assert {x[14:] for x in entries} == set(resources)
for i, name in enumerate(buildings):
    if name in aliases:
        continue
    if i < 13:
        put("BuildingIcons/" + name, "base" + str(i + 20), "keep")
    elif 23 <= i <= 28:
        put("BuildingIcons/" + name, "4-" + str(i - 17))
    elif 33 <= i <= 38:
        put(
            "BuildingIcons/" + name,
            ["4-27", "4-28", "4-29", "4-15", "4-7", "4-9"][i - 33],
        )
    elif name.endswith(" Expansion"):
        put(
            "BuildingIcons/" + name,
            "base" + str(20 + buildings.index(name.removesuffix(" Expansion"))),
            "expand",
        )
    elif name == "Legislative Hall":
        put("BuildingIcons/" + name, "0-25")
    elif name == "Household Census":
        put("BuildingIcons/" + name, "0-27")
    else:
        put("BuildingIcons/" + name, "0-" + str(i - (9 if i >= 29 else 3)))
put("VictoryTypeIcons/Economic", "0-24", "white")
laws = [x for x in load("Events") if x["name"].startswith("Vote on ")][:17]
idx = 0
for i, row in enumerate(laws):
    put(
        "DepartmentIcons/" + row["name"][8:],
        "3-" + str(15 + i) if i < 14 else "4-" + str(i - 2),
        "white",
    )
    for option in row["choices"][:-1:2]:
        put(
            "LawIcons/" + option["text"],
            (
                str(2 + idx // 30) + "-" + str(idx % 30)
                if idx < 45
                else "4-" + str(idx - 30)
            ),
            "white",
        )
        idx += 1
assert idx == 57
put("LedgerEvents/Default", "0-29", "white")
put("LedgerEvents/Session", "0-26", "white")
for event in load("Events"):
    for item in [event] + event["choices"]:
        for line in item.get("civilopediaText", []):
            if "extraImage" in line:
                assert line["extraImage"] in entries
(dev / "atlas.txt").write_text("\n".join(entries.values()) + "\n")
print(
    len(resources),
    "visible resources,",
    len(buildings),
    "buildings,",
    len(entries),
    "total",
)
