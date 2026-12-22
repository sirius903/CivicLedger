"""Deterministic integration checks for Unciv 5.0.8. Run from the test root."""

from pathlib import Path
import json

dev = Path(__file__).parent
exec((dev / "demo_test.py").read_text().split("def report")[0])


def value(key):
    return c.getResourceAmount(key)


def put(key, n):
    c.addGameResource(g.getRuleset().getTileResources().get(key), n - value(key))
    assert value(key) == n


def turn():
    g.nextTurn(None, False)


def reset():
    global g, c, city
    g = files.gameInfoFromString((dev.parent / "DEMO.txt").read_text())
    app.setGameInfo(g)
    c = g.getCurrentPlayerCiv()
    city = c.getCapital(True)


def alerts():
    return [a.getValue() for a in c.getPopupAlerts() if str(a.getType()) == "Event"]


def select(name, n=0):
    assert alerts() == [name], (alerts(), name)
    c.getPopupAlerts().clear()
    assert g.getRuleset().getEvents().get(name).getChoices()[n].triggerChoice(c, None)


m = c.getVictoryManager()
for n in [9999, 10000, 10001]:
    put("Real GDP", n)
    print(n, m.getVictoryTypeAchieved())
    assert (m.getVictoryTypeAchieved() == "Economic") == (n >= 10000)
reset()
put("Incident Roll", 5)
turn()
print("alerts", alerts())
select("Speculative Boom", 1)
print("next", value("Next Incident"), value("Event Delay"))
assert value("Next Incident") == 11
for _ in range(4):
    turn()
select("Asset Crash", 1)
for _ in range(4):
    turn()
select("Bank Run", 0)
assert value("Next Incident") == 0
print("PASS credit chain")
reset()
c.getTech().addTechnology("Industrialization", False)
for i in range(1, 11):
    put(f"GDP Lag {i}", 3000)
put("Real GDP", 3000)
for _ in range(4):
    turn()
    print(
        "shock",
        value("Real GDP"),
        value("Contraction"),
        value("Incident Roll"),
        alerts(),
    )
select("Great Depression", 4)
assert value("Depression Turns") == 6
for _ in range(6):
    turn()
select("Recovery Budget")
assert value("Crisis Immunity") > 0
print("PASS depression and recovery")
reset()
for row in json.loads((dev.parent / "jsons/Events.json").read_text()):
    for i in range(len(row["choices"])):
        assert (
            g.getRuleset()
            .getEvents()
            .get(row["name"])
            .getChoices()[i]
            .triggerChoice(c, None)
        )
        assert value("Event Delay") > 0
print("PASS all choices")
reset()
c.getTech().addTechnology("Computers", False)
manager = c.getPolicies()
manager.setStoredCulture(999999)
for row in json.loads((dev.parent / "jsons/Policies.json").read_text()):
    names = [v["name"] for v in row["policies"][:-1]]
    for name in [row["name"]] + names + [names[0]]:
        policy = g.getRuleset().getPolicies().get(name)
        assert manager.isAdoptable(policy, True), name
        manager.adopt(policy, False)
        if name == "Commercial Economy":
            assert value("Social Unrest") == 5, value("Social Unrest")
        if name in names:
            assert set(manager.getAdoptedPolicies()) & set(names) == {name}
    print("law", row["name"], manager.getCultureNeededForNextPolicy())
print("PASS laws")
reset()
for row in json.loads((dev.parent / "jsons/Buildings.json").read_text())[13:]:
    if "requiredTech" in row:
        c.getTech().addTechnology(row["requiredTech"], False)
    city.getCityConstructions().addBuilding(row["name"])
city.getPopulation().setPopulation(35)
turn()
print(
    "late",
    value("Real GDP"),
    value("Electric Power Supply"),
    value("Computing Equipment Supply"),
    value("Supply Reserve"),
)
assert value("Computing Equipment Supply") > 0 and value("Supply Reserve") > 0
print("PASS late game")


def dip():
    other = next(x for x in g.getCivilizations() if x.getCivName() == "Rome")
    return other, c.getDiplomacyManagerOrMeet(other)


reset()
other, dm = dip()
deal = U("logic.trade.TradeLogic")(c, other)
deal.getCurrentTrade().getTheirOffers().add(
    U("logic.trade.TradeOffer")(
        "Open Borders", U("logic.trade.TradeOfferType").Agreement, 1, 30
    )
)
deal.acceptTrade(False)
turn()
print(
    "foreign market",
    [
        (
            x,
            value(x + " Price"),
            other.getResourceAmount(x + " Demand"),
            other.getResourceAmount(x + " Supply"),
        )
        for x in ["Tools", "Foodstuffs", "Clothing", "Steel"]
    ],
)
print("foreign", value("Foreign Partners"), value("Tools Price"))
assert value("Foreign Partners") == 1
assert value("Foodstuffs Price") == max(
    40,
    min(
        175,
        100
        + (
            75
            * (value("Foodstuffs Demand") - value("Foodstuffs Supply"))
            // max(1, min(value("Foodstuffs Demand"), value("Foodstuffs Supply")))
        )
        + max(
            -20,
            min(
                20,
                5
                * (
                    other.getResourceAmount("Foodstuffs Demand")
                    - other.getResourceAmount("Foodstuffs Supply")
                ),
            ),
        ),
    ),
)
reset()
other, dm = dip()
reason = U("logic.civilization.diplomacy.DeclareWarReason")(
    U("logic.civilization.diplomacy.WarType").DirectWar, None
)
dm.declareWar(reason)
c.getTech().addTechnology("Rifling", False)
put("Supply Reserve", 20)
turn()
print("war", value("Wartime"), value("War Fatigue"), value("Supply Reserve"))
assert value("War Fatigue") > 0 and value("Supply Reserve") < 20
put("War Fatigue", 35)
dm.makePeace()
turn()
assert value("Demobilization") > 0
turn()
select("Postwar Recession", 0)
print("PASS demobilization")
reset()
turn()
city.getCityConstructions().removeBuilding("Tool Workshop")
turn()
print("lost jobs", value("Displaced Workers"))
assert value("Displaced Workers") == 2
turn()
assert value("Displaced Workers") == 1
reset()
put("Previous Cities", 2)
put("GDP Lag 9", 3000)
turn()
assert value("Territory Shock") == 10 and value("Contraction") == 0
print("PASS territory shock")
reset()
for i in range(14):
    turn()
assert value("Prosperity") >= 1
print("living", value("Standard of Living"), value("Prosperity"))
reset()
# Check AI replacement lock and measure household caps.
other, dm = dip()
other.getTech().addTechnology("Computers", False)
pm = other.getPolicies()
pm.setStoredCulture(9999)
for name in ["Tax Burden", "Light Taxation"]:
    policy = g.getRuleset().getPolicies().get(name)
    assert pm.isAdoptable(policy, True)
    pm.adopt(policy, False)
assert not pm.isAdoptable(g.getRuleset().getPolicies().get("Heavy Taxation"), True)
city.getPopulation().setPopulation(40)
turn()
assert value("Target Standard of Living") <= 20
print("PASS AI lock and food cap")
