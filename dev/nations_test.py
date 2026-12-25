"""Run with Unciv 5.0.8 from the test root, as in industry_test.py."""

from pathlib import Path

dev = Path(__file__).parent
exec((dev / "industry_test.py").read_text().split("reset()\nbase")[0])
reset()
c.getTech().addTechnology("Industrialization", False)
c.getTech().addTechnology("Electronics", False)
tick(25)
print("Korea", v("National Identity"), v("Foodstuffs Open Slots"))
assert v("National Identity") == 1
assert len(rows("Ledger Directory")) == 26
assert "National economic history" in rows("Ledger Home")
assert len([r for r in rows("Ledger War") if "1 per" in r]) == 4
put("Private Capital", 60)
before = v("Foodstuffs Output")
jobs = v("Labor Demand")
for _ in range(3):
    select("Ledger Lines Foodstuffs", "Add one line for 20 private capital")
assert v("Private Capital") == 0 and v("Foodstuffs Shifts") == 3
put("Private Capital", 100)
assert "Add one line for 20 private capital" not in rows("Ledger Lines Foodstuffs")
tick(25)
print("shift test", before, v("Foodstuffs Output"), jobs, v("Labor Demand"))
assert v("Foodstuffs Output") >= before + 14 and v("Labor Demand") == jobs + 3
select("Ledger Lines Foodstuffs", "Retire one extra line without refund")
assert v("Foodstuffs Shifts") == 2
put("Political Power", 120)
assert rows("Legislative Session").count("National legislation") == 1
assert "Korea · Heavy Industry Drive · 45" in rows("Korea National Path")
select("Korea National Path", "Korea · Heavy Industry Drive · 45")
assert v("National Sector") == 6 and v("Political Power") == 75 and v("Recess") == 10
assert "Korea · Semiconductor Promotion Act · 60" not in rows("Korea National Path")
put("Real GDP", 2500)
select("Five Year Development Plan", rows("Five Year Development Plan")[2])
assert v("Plan GDP") == 2500 and v("National Stage") == 1
select("Miracle on the Han River", "Research · science +7%")
select("Korea National Path", "Korea · Semiconductor Promotion Act · 60")
assert v("National Sector") == 17 and v("Political Power") == 15 and v("Recess") == 15
select("Foreign Exchange Crisis", rows("Foreign Exchange Crisis")[0])
select("Gold Collection Campaign", rows("Gold Collection Campaign")[1])
assert v("National Stage") == 4 and v("Reform Path") == 2
print("PASS Korea law costs, phases, history and shifts")
rs = g.getRuleset()
nations = [
    r.split("|")[0]
    for r in (dev / "nations.py").read_text().split('"""')[3].splitlines()
]
assert len(nations) == 34
for idx, nation in enumerate(nations, 1):
    assert rs.getNations().get(nation).matchesFilter(nation, None, True)
    put("National Identity", idx)
    put("Political Power", 120)
    put("National Stage", 2)
    assert rows("Legislative Session").count("National legislation") == 1
    for slot in ["National Path", "National Charter"]:
        key = nation + " " + slot
        laws = [
            u
            for u in rs.getEvents().get(key).getChoices()
            if any("Instantly consumes" in str(t) for t in u.getUniques())
        ]
        assert len(laws) == 4
        for i, u in enumerate(laws, 1):
            put("Political Power", 120)
            assert u.triggerChoice(c, None)
            assert v(slot) == i
print("PASS 34 nations and 272 law actions")

# Check actual turn-end dispatch, including exclusion of other nations.
reset()
c.getTech().addTechnology("Industrialization", False)
for tile in sorted(
    g.getTileMap().getValues(), key=lambda t: t.aerialDistanceTo(city.getCenterTile())
):
    if (
        tile.isLand()
        and tile.getBaseTerrain() not in ["Mountain", "Snow"]
        and tile.getOwner() is None
        and all(tile.aerialDistanceTo(s.getCenterTile()) >= 5 for s in c.getCities())
    ):
        c.addCity(tile.getPosition(), None)
        if c.getCities().size() == 3:
            break
tick(14)
assert v("National Identity") == 1
for i, key in enumerate(
    [
        "Five Year Development Plan",
        "Miracle on the Han River",
        "Foreign Exchange Crisis",
        "Gold Collection Campaign",
    ]
):
    c.getPopupAlerts().clear()
    for name, level in [
        ("Agenda Conflict", 0),
        ("Event Delay", 0),
        ("Incident Roll", 0),
        ("Next Incident", 0),
        ("Depression Turns", 0),
        ("National Window", 1),
        ("National Wait", 0),
        ("Recess", 4),
        ("Business Confidence", 25 if i == 2 else 80),
        ("Speculation", 75),
        ("GDP Index", 80),
        ("Real GDP", 2500 if not i else 6100),
        ("Standard of Living", 65),
        ("National Growth", 1),
        ("National Risk", 1),
    ]:
        put(name, level)
    tick(14)
    alerts = [a.getValue() for a in c.getPopupAlerts() if str(a.getType()) == "Event"]
    print("dispatch", key, alerts)
    assert alerts == [key]
    select(key, rows(key)[0])
    assert v("National Stage") == i + 1
print("PASS full Korean turn-end dispatch")
