"""Production, trade, inventory and reporting regression checks against Unciv."""
from pathlib import Path

dev = Path(__file__).parent
exec((dev / "demo_test.py").read_text().split("def report")[0])


def reset():
    global g, c, city
    g = files.gameInfoFromString((dev.parent / "DEMO.txt").read_text())
    app.setGameInfo(g)
    c = g.getCurrentPlayerCiv()
    city = c.getCapital(True)


def tick(pop):
    city.getPopulation().setPopulation(pop)
    city.getPopulation().setFoodStored(40)
    g.nextTurn(None, False)


def v(name):
    return c.getResourceAmount(name)


def rows(page):
    return [x.getText() for x in g.getRuleset().getEvents().get(page).getMatchingChoices(c.getState()) or []]


for build in (False, True):
    reset()
    c.getTech().addTechnology("Computers", False)
    if build:
        city.getCityConstructions().addBuilding("Computer Plant")
    tick(18)
    assert not v("Electric Power Supply") and not v("Consumer Electronics Supply")
    assert not v("Computing Equipment Output") and not v("Computing Equipment Trade Quota")
    if not build:
        baseline = v("Real GDP")
    assert v("Real GDP") == baseline
print("PASS missing inputs and GDP")

reset()
city.sellBuilding("Tool Workshop")
other = next(x for x in g.getCivilizations() if x.getCivName() == "Rome")
c.getDiplomacyManagerOrMeet(other)
deal = U("logic.trade.TradeLogic")(c, other)
offer = next(x for x in deal.getOurAvailableOffers() if x.getName() == "Furniture Trade Quota")
offer.setAmount(1)
deal.getCurrentTrade().getOurOffers().add(offer)
deal.acceptTrade(False)
for i in range(4):
    tick(2)
    assert v("Furniture Output") == 0 and v("Furniture Trade Quota") <= 0
    print("delivery", i, other.getResourceAmount("Furniture Supply"), v("Furniture Delivery Debt"))
    if i:
        assert not other.getResourceAmount("Furniture Supply")
assert v("Furniture Delivery Debt") == 1
tick(12)
assert v("Furniture Output") == 1 and not v("Furniture Supply")
assert not v("Furniture Delivery Debt")
tick(12)
assert v("Furniture Supply") == 1
print("PASS default and settlement")

reset()
city.getCityConstructions().addBuilding("Freight Terminal")
tick(5)
print("store", [v(k) for k in ("Foodstuffs Demand","Foodstuffs Output","Foodstuffs Inventory","Depot Limit")])
tick(5)
assert v("Foodstuffs Inventory") == 5
tick(24)
assert v("Foodstuffs Draw") == 5 and v("Foodstuffs Inventory") == 0
assert v("Foodstuffs Supply") == v("Foodstuffs Output") + 5
tick(108)
detail = rows("Ledger Details Foodstuffs")
print(detail)
assert 100 < v("Foodstuffs Demand") <= 120 and f"Foodstuffs Demand · {v('Foodstuffs Demand')}" in detail and "Balance · -31+" in detail
print("PASS inventory and large demand")

reset()
city.sellBuilding("Steel Mill")
for i in range(3):
    tick(10)
    assert v("Industrial Coal Demand") == 0
    assert v("Industrial Coal Idle Turns") == i + 1
    assert ("Risk · Industrial Coal Surplus" in rows("Ledger Risks")) == (i == 2)
city.getCityConstructions().addBuilding("Steel Mill")
tick(10)
assert not v("Industrial Coal Idle Turns")
print("PASS three-turn idle threshold and reset")
