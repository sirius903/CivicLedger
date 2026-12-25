"""Exercise 0.6.1 report controls, settlement math and investor routes in Unciv."""

from pathlib import Path

dev = Path(__file__).parent
exec((dev / "industry_test.py").read_text().split("reset()\nbase")[0])


def setup():
    reset()
    for tech in [
        "Industrialization",
        "Combustion",
        "Pottery",
        "Biology",
        "Rifling",
        "Electronics",
    ]:
        c.getTech().addTechnology(tech, False)
    tick(18)


def seed(**kwargs):
    for key, n in kwargs.items():
        put(key.replace("_", " "), n)


setup()
assert "Overview and diagnosis" in rows("Ledger Home")
assert "Mobilization forecast" in rows("Ledger War")
assert "Operating schedule · Normal 100%" in rows("Ledger Lines Foodstuffs")
add("Oil Refinery")
tick(18)
put("Private Capital", 100)
buy = "Add one line for 20 private capital"
assert not v("Available Oil") and buy not in rows("Ledger Lines Fuel")
assert v("Private Capital") == 100
put("Hiring Pool", 1)
select("Ledger Lines Foodstuffs", buy)
assert (
    v("Hiring Pool") == 0
    and buy not in rows("Ledger Lines Foodstuffs")
    and v("Private Capital") == 80
)
assert not rows("AI line purchase")
print("PASS oil and same-turn reservations")
setup()
add("Household Census")
add("Economic Observatory")
put("GDP Lag 9", 5000)
put("Business Confidence", 35)
tick(18)
assert v("Census Service") == 1 and v("Workforce") == 37 and v("Forecast Service") == 1
assert v("Crisis Watch") == 1
for name, load in [
    ("Stop 0%", 0),
    ("Reduce 50%", 2),
    ("Overtime 125%", 5),
    ("Normal 100%", 4),
]:
    select("Ledger Schedule Foodstuffs", name)
    tick(18)
    print(name, v("Foodstuffs Load"), v("Foodstuffs Output"), v("Labor Demand"))
    assert v("Foodstuffs Load") == load
    assert v("Overtime Burden") == int(load == 5)
assert "Emergency 150%" not in rows("Ledger Schedule Foodstuffs")
print("PASS rates, census and outlook")
setup()
for n in [1, 2, 3]:
    put("Foodstuffs Shifts", n)
    tick(14)
    print("GDP", n, v("Foodstuffs Output"), v("Foodstuffs Waste"), v("Real GDP"))
    assert v("Real GDP") == max(
        0,
        v("Gross Domestic Output")
        - (9 * v("Unsold Value") + 2 * v("Stored Value")) // 10,
    )
    if n == 2:
        prev = v("Real GDP")
assert v("Real GDP") - prev == 5
setup()
for i in range(5):
    assert c.getUnits().addUnit("Tank", city)
tick(18)
assert v("Armor Projection") == 3 and v("Armor Requisitions") == 0
expected = v("Fuel Projection")
assert expected >= 3
other = next(x for x in g.getCivilizations() if x.getCivName() == "Rome")
dm = c.getDiplomacyManagerOrMeet(other)
dm.declareWar(
    U("logic.civilization.diplomacy.DeclareWarReason")(
        U("logic.civilization.diplomacy.WarType").DirectWar, None
    )
)
select("Ledger Distribution", "Military first")
tick(18)
assert (
    v("Armor Requisitions") == 3
    and v("Fuel Orders") == expected
    and v("Military Allocation") == 1
)
select("Ledger Schedule Foodstuffs", "Emergency 150%")
tick(18)
assert v("Foodstuffs Load") == 6
print("PASS military projections and emergency")
setup()
for label, flag in [
    ("Households first", "Civil Allocation"),
    ("Industry first", "Factory Allocation"),
    ("Exports first", "Export Allocation"),
]:
    select("Ledger Distribution", label)
    tick(18)
    assert v(flag) == 1
put("Political Power", 80)
put("Labor Code Statute", 2)
put("Social Unrest", 0)
select("Vote on Labor Code", "Factory Discipline")
assert v("Social Unrest") == 9 and v("Political Power") == 50
seed(
    Economic_Order_Statute=4,
    Banking_Law_Statute=2,
    Labor_Code_Statute=2,
    Social_Insurance_Statute=3,
)
tick(18)
assert v("Easy Credit") == 1 and v("Labor Accord") == 1
print("PASS allocation and labor backlash")
setup()
seed(Private_Capital=90, Foodstuffs_Shortfall=4, Clothing_Shortfall=3)
select("AI line purchase", "Process ledger")
assert (
    v("Foodstuffs Shifts") == 1
    and not v("Clothing Shifts")
    and v("Private Capital") == 70
)
city.getCityConstructions().removeBuilding("Food Cooperative")
seed(Clothing_Shortfall=0, Private_Capital=5)
assert not rows("AI line purchase")
tick(18)
assert v("Foodstuffs Shifts") == 0 and v("Foodstuffs Open Slots") == 0
print("PASS AI purchase and capacity cleanup")
setup()
seed(Private_Capital=250, Foodstuffs_Shortfall=5, Private_Project=1, Builder_Mandate=1)
select("Automatic Private Investment", "Process ledger")
assert v("Builder Cooldown") == 2 and v("Private Capital") == 250
put("Builder Cooldown", 0)
select("Private line fallback", "Process ledger")
assert (
    v("Private Capital") == 230
    and v("Builder Cooldown") == 8
    and v("Foodstuffs Shifts") == 1
)
print("PASS failed bid and alternative")
for title, params in [
    ("Deposit Panic", dict(Business_Confidence=20)),
    ("Corporate Rescue", dict(Merger_Targets=2, Legacy_Choice=1)),
    ("Mass Layoffs", dict(Displaced_Workers=5)),
    ("Corporate Insolvency", dict(Merger_Targets=1, Business_Confidence=40)),
    ("Industrial Hollowing", dict(Import_Reliance=36, Distressed_Industries=1)),
    ("Industrial Innovation", dict(Innovation_Streak=3)),
    (
        "Foreign Investment",
        dict(Business_Confidence=85, Foreign_Partners=1, Trade_Exposure=2),
    ),
    (
        "Construction Rush",
        dict(Private_Capital=350, High_Returns=3, Shortage_Count=1, Builder_Cooldown=4),
    ),
]:
    setup()
    if title == "Deposit Panic":
        add("Bank")
    seed(
        Market_Age=21,
        Private_Capital=120,
        Business_Confidence=55,
        Investor_Cooldown=0,
        Private_Project=0,
        High_Returns=0,
    )
    seed(**params)
    c.getPopupAlerts().clear()
    select("Investor Dispatch", "Process ledger")
    alerts = [a.getValue() for a in c.getPopupAlerts() if str(a.getType()) == "Event"]
    print(title, alerts)
    assert alerts == [title]
    select(title, rows(title)[0])
    assert v("Investor Cooldown") == 16
print("PASS eight new incidents")
