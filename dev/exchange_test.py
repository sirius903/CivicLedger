"""Unciv 5.0.8: actual inter-civilization stock queries and settlement."""

from pathlib import Path

dev = Path(__file__).parent
exec((dev / "demo_test.py").read_text().split("g = files.gameInfoFromString")[0])
p.setNumberOfCityStates(0)
while p.getPlayers().size() > 3:
    p.getPlayers().pop()
names = ["Korea", "Rome", "Japan"]
for i, name in enumerate(names):
    p.getPlayers()[i].setChosenCiv(name)
setup.getMapParameters().setSeed(820)
g = U("logic.GameStarter").class_.getField("Companion").get(None).startNewGame(setup)
app.setGameInfo(g)


def players():
    return [next(c for c in g.getCivilizations() if c.getCivName() == n) for n in names]


a, b, c = players()


def v(c, k):
    return c.getResourceAmount(k)


def put(c, k, n):
    c.addGameResource(g.getRuleset().getTileResources().get(k), n - v(c, k))
    assert v(c, k) == n, k


def act(c, name):
    choices = g.getRuleset().getEvents().get(name).getMatchingChoices(c.getState())
    assert choices and choices[0].triggerChoice(c, None), name


def borders():
    for buyer in players():
        for seller in players():
            if buyer != seller:
                buyer.getDiplomacyManagerOrMeet(seller).setHasOpenBorders(True)


for nation in players():
    u = next(
        x
        for x in nation.getUnits().getCivUnits().iterator()
        if x.getName() == "Settler"
    )
    city = nation.addCity(u.getTile().getPosition(), u)
    u.consume()
    city.getCityConstructions().addBuilding("Trade Exchange")
    city.getCityConstructions().addBuilding("Harbor")
    nation.addGold(500 - nation.getGold())
    for k, n in {
        "Trade Exposure": 1,
        "Foreign Partners": 2,
        "Steel Order Limit": 5,
        "Steel Order Mode": 6 if nation == a else 1,
        "Steel Output": 0 if nation == a else 5,
        "Steel Shortfall": 5 if nation == a else 0,
    }.items():
        put(nation, k, n)
borders()


def cycle(c, n):
    put(c, "Clearing Phase", n)
    act(c, "Port session")
    print(
        c.getCivName(),
        n,
        c.getGold(),
        [
            v(c, "Steel " + s)
            for s in (
                "Listed",
                "Available Lots",
                "Posted",
                "Tender",
                "Freight",
                "Incoming",
                "Quote",
            )
        ],
    )


for i, who in enumerate(players()):
    put(who, "Port History", 1)
    put(who, "National Identity", [1, 16, 2][i])
for seller in [b, c]:
    cycle(seller, 0)
cycle(a, 0)
assert v(a, "Steel Posted") == 5
for seller in [b, c]:
    cycle(seller, 1)
    put(seller, "Steel Output", 3)
    act(seller, "Dispatch Steel")
    act(seller, "Pay freight")
print("sold", v(b, "Steel Shipped"), v(c, "Steel Shipped"))
assert v(b, "Steel Shipped") == 3 and v(c, "Steel Shipped") == 2
raw = files.gameInfoToString(g, True, False)
g = files.gameInfoFromString(raw)
app.setGameInfo(g)
a, b, c = players()
put(a, "Trade Pause", 1)
cycle(a, 2)
act(a, "Dispatch Steel")
assert v(a, "Steel Net Imports") == 5
assert sum(x.getGold() for x in players()) == 1500
print("PASS save/reload, two sellers, five steel, exact money")
# Repeat on a fresh auction. Only an eligible seller can receive money.
borders()
put(a, "Trade Pause", 0)
for who in [b, c]:
    cycle(who, 0)
put(a, "Steel Bid Limit", 1)
for who in [b, c]:
    put(who, "Steel Output", 5)
    put(who, "Steel Exports", 0)
    cycle(who, 2)
cycle(a, 0)
assert not v(a, "Steel Posted")
put(a, "Steel Bid Limit", 0)
put(a, "Treasury Floor", a.getGold() - 4)
cycle(a, 0)
assert a.getGold() >= v(a, "Treasury Floor") and v(a, "Steel Posted") == 1
put(b, "Export Embargo", 1)
put(c, "Steel Ask Floor", 21)
for who in [b, c]:
    cycle(who, 1)
    assert v(who, "Steel Freight") == 0
put(a, "Trade Pause", 1)
cycle(a, 2)
assert v(a, "Port Refund") > 0 and sum(x.getGold() for x in players()) == 1500
print("PASS ceiling, treasury floor, embargo, ask floor and full refund")
# Two concurrent buyers at different rates, a single partially filled second bid.
for who in players():
    for key in (
        "Trade Pause",
        "Treasury Floor",
        "Export Embargo",
        "Steel Ask Floor",
        "Steel Exports",
        "Steel Delay",
        "Steel Posted",
        "Steel Shipped",
        "Steel Demand",
        "Steel Net Imports",
    ):
        put(who, key, 0)
    put(who, "Steel Order Mode", 1 if who == b else 6)
    put(who, "Steel Order Limit", 7 if who == b else 4)
    put(who, "Steel Output", 7 if who == b else 0)
    put(who, "Steel Listed", 0)
    put(who, "Steel Wanted", 0)
cycle(b, 0)
cycle(a, 0)
cycle(c, 0)
assert v(a, "Steel Posted") == 4 and v(c, "Steel Posted") == 4
cycle(b, 1)
act(b, "Dispatch Steel")
act(b, "Pay freight")
assert v(b, "Steel Shipped") == 7 and v(b, "Steel Second Sale") == 3
for who, n in [(a, 4), (c, 3)]:
    put(who, "Trade Pause", 1)
    cycle(who, 2)
    act(who, "Dispatch Steel")
    assert v(who, "Steel Net Imports") == n
assert v(c, "Port Refund") > 0 and sum(x.getGold() for x in players()) == 1500
print("PASS two buyers, partial delivery, single seller and conservation")
# A stock sale must not also consume current factory output. While a depot
# order is on the water, do not buy its target a second time.
for who in players():
    for key in (
        "Trade Pause",
        "Steel Delay",
        "Steel Shipped",
        "Steel Exports",
        "Steel Incoming",
        "Steel Shortfall",
        "Steel Surplus",
        "Steel Net Imports",
        "Steel Demand",
        "Steel Output",
        "Steel Wanted",
        "Steel Listed",
    ):
        put(who, key, 0)
put(c, "Trade Pause", 1)
put(b, "Steel Order Mode", 9)
put(b, "Steel Home Reserve", 3)
put(b, "Steel Inventory", 9)
put(b, "Steel Demand", 2)
put(a, "Steel Order Mode", 5)
put(a, "Steel Home Reserve", 4)
put(a, "Depot Limit", 5)
cycle(b, 0)
cycle(a, 0)
assert v(a, "Steel Posted") == 4
cycle(b, 1)
act(b, "Dispatch Steel")
act(b, "Pay freight")
cycle(a, 1)
assert v(a, "Steel In Transit") == 4 and v(a, "Steel Wanted") == 0
assert v(b, "Steel Inventory") == 5 and v(b, "Steel Exports") == 0
cycle(a, 2)
assert v(a, "Steel Incoming") == 4 and v(a, "Steel Wanted") == 0
assert sum(x.getGold() for x in players()) == 1500
print("PASS stock sales, pipeline deduction and deposit recovery")
# Reset the game to avoid inheriting hand-injected orders.
setup.getMapParameters().setSeed(820)
g = U("logic.GameStarter").class_.getField("Companion").get(None).startNewGame(setup)
app.setGameInfo(g)
a, b, c = players()
for nation in players():
    u = next(
        x
        for x in nation.getUnits().getCivUnits().iterator()
        if x.getName() == "Settler"
    )
    city = nation.addCity(u.getTile().getPosition(), u)
    u.consume()
    for building in ["Trade Exchange", "Market", "Harbor"] + (
        ["Food Cooperative", "Granary"] if nation != a else []
    ):
        city.getCityConstructions().addBuilding(building)
    nation.addGold(1000 - nation.getGold())
    nation.getTech().addTechnology("Civil Service", False)
for who in [b, c]:
    a.getDiplomacyManagerOrMeet(who)
    deal = U("logic.trade.TradeLogic")(a, who)
    for side in [
        deal.getCurrentTrade().getOurOffers(),
        deal.getCurrentTrade().getTheirOffers(),
    ]:
        side.add(
            U("logic.trade.TradeOffer")(
                "Open Borders", U("logic.trade.TradeOfferType").Agreement, 1, 30
            )
        )
    deal.acceptTrade(False)


def click(page, text):
    opts = g.getRuleset().getEvents().get(page).getMatchingChoices(a.getState())
    assert next(o for o in opts if o.getText() == text).triggerChoice(a, None)


cc = a.getCapital(True).getCityConstructions()
assert cc.purchaseConstruction(
    "Trade Office", -1, False, U("models.stats.Stat").Gold, None
)
assert not cc.isBuilt("Trade Office")
click("Ledger Exchange", "Orders · Household goods")
click("Exchange Household goods", "Foodstuffs · No orders")
click("Exchange order Foodstuffs", "Order policy")
click("Exchange Foodstuffs Order Mode", "Buy shortage")
click("Exchange Foodstuffs Order Mode", "Close report")
assert not v(a, "Ledger Pending")
counts = [0, 0, 0]
for n in range(9):
    for nation in players():
        city = nation.getCapital(True)
        city.getPopulation().setPopulation(13 if nation == a else 2)
        city.getPopulation().setFoodStored(40)
    g.nextTurn(None, False)
    values = [
        v(a, "Foodstuffs Posted"),
        sum(v(o, "Foodstuffs Shipped") for o in [b, c]),
        v(a, "Foodstuffs Incoming"),
    ]
    print(
        "live",
        g.getTurns(),
        values,
        [v(o, "Clearing Phase") for o in players()],
        v(a, "Foreign Partners"),
        v(b, "Port AI"),
        v(b, "Foodstuffs Listed"),
        v(a, "Foodstuffs Available Lots"),
        v(a, "Foodstuffs Net Imports"),
        v(a, "Foodstuffs Shortfall"),
    )
    for nation in players():
        food = lambda s: v(nation, "Foodstuffs " + s)
        assert food("Supply") == food("Output") + food("Net Imports") - food(
            "Exports"
        ) + food("Draw")
        assert food("Shortfall") == max(0, food("Demand") - food("Supply"))
    counts = [x + y for x, y in zip(counts, values)]
    assert counts[0] >= counts[1] >= counts[2]
assert counts[2] > 0
print("PASS automatic trade office to real turn cycle", counts)
