"""Regional and fiscal integration, using real Unciv city construction and turns."""

from pathlib import Path

dev = Path(__file__).parent
exec((dev / "industry_test.py").read_text().split("reset()\nbase")[0])
reset()
for tech in ("Currency", "Rifling", "Electricity", "Computers"):
    c.getTech().addTechnology(tech, False)
cc = city.getCityConstructions()


def buildable(item):
    return g.getRuleset().getBuildings().get(item).isBuildable(cc)


for name in ["Granary", "Food Cooperative", "Market", "Textile Workshop"]:
    if not cc.isBuilt(name):
        add(name)
assert buildable("Farm District") and buildable("Garment District")
tick(12)
baseline = v("Foodstuffs Output")
add("Farm District")
assert not buildable("Garment District")
tick(12)
print("district", baseline, v("Foodstuffs Output"), rows("Ledger Network")[:5])
assert v("Foodstuffs Output") == baseline + 1
assert "Find bottlenecks" in rows("Ledger Outlook")
assert "Domestic network and procurement" in rows("Ledger Home")
before = v("Transport Supply")
add("Relay Station")
tick(12)
assert v("Transport Supply") == before + 2
print("PASS district lock, production, transport and navigation")
select("Regional Mill Method", "Computer control")
select("Regional Army Contract", "Order four")
add("Steel Mill")
add("Munitions Works")
put("Electric Power Surplus", 4)
put("Steel Surplus", 1)
put("Industrial Chemicals Surplus", 1)
c.addGold(500 - c.getGold())
put("Supply Reserve", 0)


def settle():
    opt = (
        g.getRuleset()
        .getEvents()
        .get("Settle economy")
        .getMatchingChoices(c.getState())[0]
    )
    assert opt.triggerChoice(c, None)


settle()
print(
    "fiscal", v("Steel Upgrade"), v("Contract Batch"), v("Supply Reserve"), c.getGold()
)
assert v("Steel Upgrade") == 2 and v("Contract Batch") == 4 and c.getGold() == 480
put("Electric Power Surplus", 1)
put("Steel Surplus", 1)
put("Industrial Chemicals Surplus", 1)
c.addGold(10 - c.getGold())
settle()
assert not v("Steel Upgrade") and not v("Contract Batch") and c.getGold() == 10
assert 0 < v("Real Pay") <= 200
assert 0 < v("Foodstuffs World Share") <= 100
assert any("World output share" in item for item in rows("Ledger Details Foodstuffs"))
print("PASS power fallback, contract payments and output share")
