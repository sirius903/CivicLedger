from pathlib import Path

dev = Path(__file__).parent
exec(
    (dev / "exchange_test.py")
    .read_text()
    .replace("setNumberOfCityStates(0)", "setNumberOfCityStates(1)")
    .split("def cycle(c, n):")[0]
)


# Start here
def options(page):
    return {
        o.getText(): o
        for o in g.getRuleset().getEvents().get(page).getMatchingChoices(a.getState())
        or []
    }


def check(c, **pairs):
    for k, x in pairs.items():
        val = v(c, k.replace("_", " "))
        print(k, val)
        assert val == x, (k, x, val)


a.getTech().addTechnology("Guilds", False)
a.getCapital(True).getCityConstructions().addBuilding("Logging Cooperative")
put(a, "Private Capital", 100)
act(a, "Craft preparation")
print(list(options("Craft 1 Materials")))
assert options("Craft 1 Materials")["Designate Select Timber"].triggerChoice(a, None)
act(a, "Settle economy")
print(
    [
        (k, v(a, k))
        for k in [
            "Timber Output",
            "Timber Demand",
            "Craft 1 Need",
            "Craft 1 Used",
            "Craft 1 Origin",
            "Craft 1 Made",
            "Craft Slots",
            "Craft Count",
            "Craft Living",
        ]
    ]
)
check(a, Craft_1_Item=2, Craft_1_Input=2)
for c0 in players():
    put(c0, "Foreign Partners", 2)
    put(c0, "Trade Exposure", 1)
    put(c0, "Clearing Phase", 0)
for p0 in range(3):
    put(a, "Brand 2 Lot " + str(p0), 0)
put(a, "Craft 1 Used", 2)
put(a, "Craft 1 Stock", 0)
act(a, "Craft production")
check(a, Craft_1_Made=4, Craft_1_Stock=2, Brand_2_Lot_0=41, Craft_Count=1)
for who in [b, c]:
    put(who, "Craft Orders", 1)
    put(who, "Clearing Phase", 1)
    act(who, "Craft production")
check(b, Craft_Imports=1, Craft_Spending=10, Craft_Count=1)
check(c, Craft_Imports=0)
assert b.getGold() == 490, b.getGold()
put(a, "Clearing Phase", 2)
put(a, "Craft 1 Quality", 91)
old = a.getGold()
act(a, "Craft production")
check(a, Craft_Revenue=10, Craft_1_Quality=90)
assert a.getGold() == old + 10
put(a, "National Identity", 37)
act(a, "Craft preparation")
check(a, Craft_Slots=2)
assert "Designate Select Timber" not in options("Craft 2 Materials")
print("Specialty clearing OK")
minor = next(n for n in g.getCivilizations() if n.isCityState())
a.getDiplomacyManagerOrMeet(minor)
put(a, "Foreign Partners", 0)
put(a, "Craft 1 Quality", 40)
put(a, "Craft 1 Stock", 3)
put(a, "Craft 1 Used", 0)
act(a, "Craft production")
check(a, Craft_Ports=1, Craft_Outlet=1, Craft_Revenue=7)
put(a, "Trade Pause", 1)
act(a, "Craft production")
check(a, Craft_Outlet=0, Craft_Revenue=0)
for i in range(1, 13):
    put(a, f"Brand {i} Days", 2)
act(a, "Craft production")
check(a, Craft_Count=12, Craft_Living=8)
act(a, "Craft production")
check(a, Craft_Count=0, Craft_Living=0)
b.getTech().addTechnology("Guilds", False)
b.getCapital(True).getCityConstructions().addBuilding("Logging Cooperative")
put(b, "Port AI", 1)
put(b, "Timber Output", 5)
put(b, "Private Capital", 100)
act(b, "Craft preparation")
check(b, Craft_1_Item=2, Craft_1_Plan=4)
print("City-state, consumption and AI OK")
put(a, "Private Capital", 150)
retire = next(
    o for text, o in options("Craft 1 Office").items() if text.startswith("Retire")
)
assert retire.triggerChoice(a, None)
check(a, Craft_1_Lock=12, Craft_1_Item=0, Private_Capital=100)
assert "Designate Select Timber" not in options("Craft 1 Materials")
put(a, "National Identity", 38)
put(a, "Craft 1 Lock", 0)
act(a, "Craft preparation")
check(a, Craft_Slots=1)
assert any("Swiss Luxury Watch" in text for text in options("Craft 1 Charters"))
assert not any("Northern Fur Coat" in text for text in options("Craft 1 Charters"))
print("Retirement and exclusive offers OK")
