from pathlib import Path

dev = Path(__file__).parent
exec((dev / "industry_test.py").read_text().split("reset()\nbase")[0])


def setup_cities():
    reset()
    c.getTech().addTechnology("Industrialization", False)
    for tile in sorted(
        g.getTileMap().getValues(),
        key=lambda t: t.aerialDistanceTo(city.getCenterTile()),
    ):
        if (
            tile.isLand()
            and tile.getBaseTerrain() not in ["Mountain", "Snow"]
            and tile.getOwner() is None
            and all(
                tile.aerialDistanceTo(s.getCenterTile()) >= 5 for s in c.getCities()
            )
        ):
            c.addCity(tile.getPosition(), None)
            if c.getCities().size() == 3:
                break
    tick(14)
    c.getTech().addTechnology("Pottery", False)


setup_cities()


def built():
    return [s.getCityConstructions().isBuilt("Food Cooperative") for s in c.getCities()]


def prepare():
    for name, value in [
        ("Private Capital", 240),
        ("Foodstuffs Shortfall", 3),
        ("Spare Labor", 20),
        ("Private Project", 1),
        ("Builder Cooldown", 0),
    ]:
        put(name, value)


assert built() == [True, False, False]
prepare()
assert "Switch to Automatic approval" in rows("Ledger Investment")
select("Ledger Investment", "Switch to Automatic approval")
assert v("Builder Mandate") == 1
for key in ["Next Incident", "Agenda Conflict", "History Pending", "Depression Turns"]:
    put(key, 0)
put("National Window", 1)
tick(28)
print(built(), v("Investment Total"), v("Builder Cooldown"), v("Private Project"))
assert built() == [True, True, False] and v("Investment Total") == 1
prepare()
put("Private Capital", 199)
assert not rows("Automatic Private Investment")
prepare()
select("Automatic Private Investment", "Process ledger")
assert (
    built() == [True, True, True]
    and v("Private Capital") == 180
    and v("Investment Total") == 2
)
assert not rows("Automatic Private Investment")
prepare()
select("Automatic Private Investment", "Process ledger")
assert (
    v("Private Capital") == 240
    and v("Investment Total") == 2
    and v("Investment Result") == 2
)
print("PASS construction")
defaults = {
    "Private Capital": 0,
    "Business Confidence": 50,
    "Speculation": 0,
    "Builder Mandate": 0,
    "Private Project": 0,
    "Builder Cooldown": 0,
    "Investor Cooldown": 0,
    "Merger Targets": 0,
    "Profit Count": 0,
    "High Returns": 0,
    "Dry Capital": 0,
    "Legacy Choice": 0,
    "Lobby Aligned": 0,
}
for title, amount, extra in [
    (
        "Private Factory Proposal",
        200,
        {"Private Project": 1, "Foodstuffs Shortfall": 3, "Spare Labor": 20},
    ),
    ("Private Bubble Burst", 120, {"Speculation": 85}),
    ("Capital Drought", 0, {"Dry Capital": 5}),
    ("Capital Flight", 120, {"Business Confidence": 29}),
    ("Asset Market Overheating", 500, {"Speculation": 60}),
    ("Corporate Monopoly", 400, {"Legacy Choice": 1}),
    ("Business Lobby", 600, {}),
    ("Industrial Merger", 100, {"Merger Targets": 1, "Profit Count": 1}),
    ("Private Investment Boom", 150, {"Business Confidence": 70}),
    ("New Ventures", 100, {"High Returns": 1}),
]:
    for key, val in {**defaults, "Private Capital": amount, **extra}.items():
        put(key, val)
    c.getPopupAlerts().clear()
    select("Investor Dispatch", "Process ledger")
    alerts = [a.getValue() for a in c.getPopupAlerts() if str(a.getType()) == "Event"]
    print(title, alerts)
    assert alerts == [title] and len(rows(title)) >= 2
    if title == "Private Factory Proposal":
        select(title, "Defer eight turns")
        assert v("Builder Cooldown") == 8 and v("Private Capital") == 200
    else:
        select(title, rows(title)[0])
        assert v("Investor Cooldown") == 16 and not rows("Investor Dispatch")
print("PASS private events")

# Nomination is calculated during a real settlement, without seeding a project.
setup_cities()


select("Ledger Investment", "Switch to Pause construction")
put("Private Capital", 250)
put("Builder Cooldown", 0)

tick(35)
assert not v("Private Project")
select("Ledger Investment", "Switch to Ask each time")
tick(35)
print(
    "nomination",
    *[
        v(key)
        for key in [
            "Private Project",
            "Foodstuffs Shortfall",
            "Spare Labor",
            "Private Capital",
        ]
    ]
)
assert v("Private Project") == 1
select("Private Factory Proposal", "Build Food Cooperative for 50–60 · Foodstuffs")
assert built() == [True, True, False] and v("Investment Total") == 1
print("PASS pause, nomination and approval")
