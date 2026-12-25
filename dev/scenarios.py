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
for n, sol in [(9999, 70), (10000, 69), (10000, 70), (10001, 71), (9999, 80)]:
    put("Real GDP", n)
    put("Standard of Living", sol)
    print(n, sol, m.getVictoryTypeAchieved())
    assert (m.getVictoryTypeAchieved() == "Economic") == (n >= 10000 and sol >= 70)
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
    if row["name"] == "Sovereign Default":
        break
    for i in range(len(row["choices"])):
        assert (
            g.getRuleset()
            .getEvents()
            .get(row["name"])
            .getChoices()[i]
            .triggerChoice(c, None)
        )
        assert value("Event Delay") > 0
print("PASS original economic event choices")
reset()
c.getTech().addTechnology("Computers", False)


def available(name):
    return list(g.getRuleset().getEvents().get(name).getMatchingChoices(c.getState()))


def choose(key):
    name = alerts()[0]
    choice = next(i for i in available(name) if i.getText() == key)
    c.getPopupAlerts().clear()
    assert choice.triggerChoice(c, None)


put("Political Power", 30)
turn()
assert "Legislative Session" in alerts(), alerts()


# Visit all unlocked fields in a single session, then pass a law.
def session_state():
    return (
        g.getTurns(),
        c.getPolicies().getStoredCulture(),
        *(value(k) for k in ("Political Power", "Recess", "Social Unrest")),
        *(value(row["name"][8:] + " Statute") for row in votes),
    )


votes = [
    r
    for r in json.loads((dev.parent / "jsons/Events.json").read_text())
    if r["name"].startswith("Vote on ")
]
start = session_state()
visited = set()
for group in [
    x.getText()
    for x in available("Legislative Session")
    if x.getText() not in ("Adjourn for 10 turns", "National legislation")
]:
    choose(group)
    for field in [
        x.getText() for x in available(group) if x.getText() != "Back to agendas"
    ]:
        choose(field)
        assert alerts() == ["Vote on " + field]
        visited.add(field)
        choose("Back to fields")
        assert alerts() == [group] and session_state() == start
    choose("Back to agendas")
    assert alerts() == ["Legislative Session"] and session_state() == start
assert len(visited) == len(votes) == 17
print("PASS 17 fields and 4 agendas without recess or cost")
for name in ["Economy and Finance", "Tax Burden"]:
    choose(name)
before = c.getPolicies().getStoredCulture()
power = value("Political Power")
choose("Heavy Taxation")
assert value("Recess") == 10 and not alerts()
assert value("Tax Burden Statute") == 3
assert (
    c.getPolicies().getStoredCulture() == before
    and value("Political Power") == power - 30
)
print("PASS parliament without culture", power, value("Political Power"))
assert not any(x.getText() == "Light Taxation" for x in available("Vote on Tax Burden"))
turn()
print("tax target", value("Target Standard of Living"))
put("Political Power", 120)
put("Social Unrest", 0)
assert next(
    x for x in available("Vote on Tax Burden") if x.getText() == "Light Taxation"
).triggerChoice(c, None)
assert value("Social Unrest") == 5 and value("Tax Burden Statute") == 1
total = 0
for row in json.loads((dev.parent / "jsons/Events.json").read_text()):
    if not row["name"].startswith("Vote on "):
        continue
    for i, option in enumerate(row["choices"][:-1:2], 1):
        put("Political Power", 60)
        policy = g.getRuleset().getEvents().get(row["name"]).getChoices()[(i - 1) * 2]
        assert policy.triggerChoice(c, None)
        assert value(row["name"][8:] + " Statute") == i
        total += 1
assert total == 57
print("PASS 57 laws")
reset()
for row in json.loads((dev.parent / "jsons/Buildings.json").read_text())[13:]:
    if any(u.startswith("Unbuildable") for u in row.get("uniques", [])):
        continue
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
foreign_raw = max(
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
assert (
    value("Foodstuffs Price")
    == 100 + (foreign_raw - 100) * (100 - 5 * value("Price Service")) // 100
)
reset()
other, dm = dip()
reason = U("logic.civilization.diplomacy.DeclareWarReason")(
    U("logic.civilization.diplomacy.WarType").DirectWar, None
)
dm.declareWar(reason)
c.getTech().addTechnology("Rifling", False)
rifle = c.getUnits().addUnit("Musketman", city)
assert rifle is not None


def mods(unit):
    seq = unit.getMatchingUniques(
        U("models.ruleset.unique.UniqueType").Strength,
        U("models.ruleset.unique.GameContext")(unit),
        True,
    ).iterator()
    out = []
    while seq.hasNext():
        out.append(seq.next().getText())
    return out


put("Supply Reserve", 20)
turn()
print("war", value("Wartime"), value("War Fatigue"), value("Supply Reserve"))
assert value("War Fatigue") > 0 and value("Supply Reserve") < 20
assert value("Ground Requisitions") == 1
put("Supply Reserve", 0)
turn()
assert value("Ground Deficit") == 1
print("rifle", mods(rifle))
assert any("Ground Deficit" in x for x in mods(rifle))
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
city.getPopulation().setPopulation(40)
turn()
assert value("Target Standard of Living") <= 20
assert sum(value(gp + " Households") for gp in ["Working", "Middle", "Upper"]) == value(
    "Domestic Population"
)
print("PASS households and food cap")
reset()
for _ in range(4):
    c.addGold(-170 - c.getGold())
    turn()
print("default", alerts(), value("Insolvent Turns"))
assert "Sovereign Default" in alerts()
choose("Close all Tool Workshop sites")
assert not city.getCityConstructions().isBuilt("Tool Workshop")
assert value("Default Grace") == 30
reset()
start = city.getPopulation().getPopulation()
next(
    i for i in available("Sovereign Default") if i.getText() == "Emergency austerity"
).triggerChoice(c, None)
assert city.getPopulation().getPopulation() == start - 1
print("PASS default, closure and population loss")

reset()
other, dm = dip()
dm.declareWar(reason)
c.getTech().addTechnology("Electronics", False)
c.getTech().addTechnology("Industrialization", False)
armor = c.getUnits().addUnit("Tank", city)
air = c.getUnits().addUnit("Fighter", city)
ship = c.getUnits().addUnit("Destroyer", city)
city.getCityConstructions().removeBuilding("Steel Mill")
turn()
print(
    "military",
    [
        (x, value(x + " Requisitions"), value(x + " Deficit"))
        for x in ["Ground", "Armor", "Fleet", "Air"]
    ],
)
for key, unit in [("Armor", armor), ("Air", air), ("Fleet", ship)]:
    if unit is None:
        print("No valid spawn for", key)
        continue
    assert value(key + " Requisitions") > 0
    if value(key + " Deficit") > 0:
        assert any(key + " Deficit" in x for x in mods(unit)), mods(unit)
    assert not any("Ground Deficit" in x for x in mods(unit))
print("PASS military")
reset()
other, dm = dip()
other.getTech().addTechnology("Computers", False)
for _ in range(25):
    turn()
statutes = [
    x.getName()
    for x in g.getRuleset().getTileResources().values()
    if x.getName().endswith(" Statute")
]
print(
    "AI laws",
    [(n, other.getResourceAmount(n)) for n in statutes if other.getResourceAmount(n)],
)
print("AI PP", other.getResourceAmount("Political Power"))
assert any(
    other.getResourceAmount(n) for n in statutes + ["National Path", "National Charter"]
)

# Optional world screen indicators come and go together.
reset()
hide = U("models.ruleset.unique.UniqueType").NotShownOnWorldScreen
counters = [
    group + " " + tag
    for group in ("Working", "Middle", "Upper")
    for tag in ("Households", "Living Standards")
]


def visible(key):
    return not g.getRuleset().getTileResources().get(key).hasUnique(hide, c.getState())


assert not any(map(visible, counters))
city.getCityConstructions().addBuilding("Household Census")
assert not any(map(visible, counters))
city.getCityConstructions().removeBuilding("Household Census")
assert not any(map(visible, counters))
assert not visible("Political Power")
c.getTech().addTechnology("Computers", False)
city.getCityConstructions().addBuilding("Legislative Hall")
turn()
assert value("Political Power") == 3 and visible("Political Power")
put("Political Power", 119)
turn()
assert value("Political Power") == 120
print("PASS compact census, political power visibility, income and cap")
