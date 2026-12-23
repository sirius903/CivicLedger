"""Verify live G&K raw materials, processed goods, emergency support and event routing."""

from pathlib import Path
import json

dev = Path(__file__).parent
exec((dev / "market_test.py").read_text().split("for build in")[0])


def put(name, n):
    c.addGameResource(g.getRuleset().getTileResources().get(name), n - v(name))


def add(name):
    city.getCityConstructions().addBuilding(name)


def select(name, label):
    opts = g.getRuleset().getEvents().get(name).getMatchingChoices(c.getState())
    item = next(x for x in opts if x.getText() == label)
    assert item.triggerChoice(c, None)


def check():
    c.getCache().updateCivResources()
    tick(12)


reset()
base = set(
    str(x) for x in cache.get("Civ V - Gods & Kings").getTileResources().keySet()
)
fields = {
    r["name"][10:]
    for r in json.loads((dev.parent / "jsons/TileResources.json").read_text())
    if r["name"].startswith("Available ")
}
print("resources", len(base), len(fields), base - fields, fields - base)
assert base == fields and len(base) == 35
for title in (
    "Bonus resources",
    "Strategic resources",
    "Textiles and food",
    "Valuables and crafts",
    "Other luxuries",
):
    assert len(rows("Ledger " + title)) > 2
for tech in [
    "Biology",
    "Mining",
    "Trapping",
    "Calendar",
    "Chemistry",
    "Economics",
    "Guilds",
    "Currency",
    "Banking",
    "Masonry",
]:
    c.getTech().addTechnology(tech, False)
tiles = [
    t
    for t in g.getTileMap().getValues()
    if t.getCity() == city and not t.isCityCenter() and t.isLand()
]
for tile, (n, imp) in zip(
    tiles,
    [
        ("Oil", "Oil well"),
        ("Silk", "Plantation"),
        ("Gems", "Mine"),
        ("Cotton", "Plantation"),
        ("Wheat", "Farm"),
    ],
):
    tile.setTileResource(n, True)
    tile.setResourceAmount(2)
    tile.setImprovement(imp)
    city.workTile(tile)
for fac in [
    "Oil Refinery",
    "Brickworks",
    "Cannery",
    "Tailor House",
    "Roastery",
    "Artisan Guild",
]:
    add(fac)
check()
print(
    "raw",
    [(x, v("Available " + x)) for x in ["Oil", "Silk", "Gems", "Cotton", "Wheat"]],
    v("Luxury Range"),
)
print(
    "output",
    [
        v(k + " Output")
        for k in [
            "Fuel",
            "Construction Materials",
            "Processed Food",
            "Luxury Clothes",
            "Pleasure Goods",
            "Luxury Goods",
        ]
    ],
)
assert v("Luxury Range") >= 3 and v("Basic Variety") >= 1 and v("Fuel Output") > 0
tiles[0].setPillaged()
check()
print(
    "disrupted", tiles[0].isPillaged(), v("Oil"), v("Available Oil"), v("Fuel Output")
)
assert not v("Available Oil") and not v("Fuel Output")
print("PASS deposits and oil disruption")
reset()
c.getTech().addTechnology("Biology", False)
add("Oil Refinery")
for i in range(3):
    tick(7)
assert v("Fuel Loss") == 3
put("Private Capital", 20)
select("Ledger Rescue Fuel", "Spend 20 private capital")
assert v("Private Capital") == 0 and v("Fuel Support") == 6 and not v("Fuel Loss")
assert "Spend 20 private capital" not in rows("Ledger Rescue Fuel")
for i in range(5):
    tick(7)
    assert not v("Fuel Loss")
print("PASS rescue cost and five settlements")
reset()
c.getTech().addTechnology("Combustion", False)
c.getTech().addTechnology("Biology", False)
put("Event Delay", 0)
put("Commodity Cooldown", 0)
tick(12)
print("story", v("Fuel Demand"), v("Resource Story"), v("Incident Roll"))
assert v("Incident Roll") == 63
select("Oil Shock", "Cap pump prices")
assert v("Next Incident") == 71
print("PASS oil shock follow-up")
