"""Check the victory targets using real output and living costs on a controlled map."""

import json
from pathlib import Path

dev = Path(__file__).parent
exec((dev / "demo_test.py").read_text().split("def report")[0])
buildings = json.loads((dev.parent / "jsons/Buildings.json").read_text())
for row in buildings:
    if "requiredTech" in row:
        c.getTech().addTechnology(row["requiredTech"], False)
# Exclude pillaging in this production fixture. The industry test covers
# deliberate loss of a deposit and the long game keeps barbarians enabled.
g.getGameParameters().setNoBarbarians(True)
barbarians = next(p for p in g.getCivilizations() if p.isBarbarian())


def clear_raiders():
    # The demo was created with active camps, which can still spawn units.
    for unit in list(barbarians.getUnits().getCivUnits().iterator()):
        unit.destroy(True)


clear_raiders()
sites = [city]
for tile in sorted(
    g.getTileMap().getValues(), key=lambda t: t.aerialDistanceTo(city.getCenterTile())
):
    if (
        not tile.isLand()
        or tile.getBaseTerrain() in ["Mountain", "Snow"]
        or tile.getOwner() is not None
    ):
        continue
    if min(tile.aerialDistanceTo(x.getCenterTile()) for x in sites) < 5:
        continue
    sites.append(c.addCity(tile.getPosition(), None))
    if len(sites) == 6:
        break
for x in sites:
    cc = x.getCityConstructions()
    for name in ["Granary", "Market", "Bank", "Workshop"] + [
        row["name"]
        for row in buildings
        if row["name"] != "Shared Logistics Network"
        and not row["name"].endswith(" District")
        and not any(u.startswith("Unbuildable") for u in row.get("uniques", []))
    ]:
        if not cc.isBuilt(name):
            cc.addBuilding(name)
v = c.getResourceAmount
assert len(sites) == 6
won = False
wheat_farms = []
for step, pop in enumerate((24, 18, 18, 18, 18)):
    if step == 1:
        # Free staff before funding new lines. Confirm downsizing through report choices.
        for product in (
            "Ammunition",
            "Fuel",
            "Luxury Clothes",
            "Pleasure Goods",
            "Luxury Goods",
            "Construction Materials",
            "Motor Vehicles",
        ):
            menu = g.getRuleset().getEvents().get("Ledger Schedule " + product)
            assert next(
                o
                for o in menu.getMatchingChoices(c.getState())
                if o.getText() == "Stop 0%"
            ).triggerChoice(c, None)
            c.getPopupAlerts().clear()
        for x in sites:
            x.getPopulation().setPopulation(24)
        g.nextTurn(None, False)
        print("released", v("Hiring Pool"))
        # Competing chemical and power sites now share coal. Finance the missing
        # upstream capacity using capital accumulated over the first eighteen turns.
        for product, count in [
            ("Industrial Coal", 8),
            ("Tools", 3),
            ("Industrial Iron", 2),
        ]:
            for _ in range(count):
                print(product, v("Private Capital"), v(product + " Open Slots"))
                market = g.getRuleset().getEvents().get("Ledger Lines " + product)
                add = next(
                    o
                    for o in market.getMatchingChoices(c.getState())
                    if o.getText().startswith(
                        ("Add one line", "Plan ahead despite shortage")
                    )
                )
                assert add.triggerChoice(c, None)
                if add.getText().startswith("Plan ahead"):
                    advance = (
                        g.getRuleset().getEvents().get("Ledger Advance " + product)
                    )
                    assert next(
                        o
                        for o in advance.getMatchingChoices(c.getState())
                        if o.getText() == "Spend 20 anyway"
                    ).triggerChoice(c, None)
                c.getPopupAlerts().clear()
    if step == 2:
        for x in sites:
            farms = 0
            for tile in g.getTileMap().getValues():
                if farms >= 3:
                    break
                if tile.getCity() != x or tile.aerialDistanceTo(x.getCenterTile()) > 2:
                    continue
                if (
                    tile.isCityCenter()
                    or not tile.isLand()
                    or tile.getBaseTerrain() in ("Mountain", "Snow")
                ):
                    continue
                tile.setTileResource("Wheat", True)
                tile.setImprovement("Farm")

                wheat_farms.append((x, tile))
                farms += 1
    for _ in range(18 if step == 0 else 5):
        clear_raiders()
        for x in sites:
            x.getPopulation().setPopulation(pop)
            x.getPopulation().setFoodStored(40)
        # Work and lock the same plots a human player would select. Reallocate
        # other citizens normally so the test never assigns more than population.
        for owner, tile in wheat_farms:
            worker = tile.getWorkingCity()
            if worker is not None and worker != owner:
                worker.stopWorkingTile(tile)
            owner.workTile(tile)
            owner.lockTile(tile)
        for x in sites:
            x.reassignPopulation(False)
        g.nextTurn(None, False)
        if wheat_farms:
            for owner, tile in wheat_farms:
                if not owner.isWorked(tile) or not tile.matchesFilter(
                    "{Wheat} {improved}", c
                ):
                    print(
                        "changed",
                        tile,
                        owner.getName(),
                        owner.isWorked(tile),
                        tile.isLocked(),
                        tile.isPillaged(),
                    )
            assert v("Available Wheat") >= len(wheat_farms), (
                v("Available Wheat"),
                len(wheat_farms),
            )
    print(
        len(sites),
        pop,
        [
            (n, v(n))
            for n in [
                "Domestic Population",
                "Industrial Coal Supply",
                "Industrial Coal Demand",
                "Staffing Ratio",
                "Available Wheat",
                "Foodstuffs Supply",
                "Foodstuffs Price",
                "Clothing Price",
                "Furniture Price",
                "Real GDP",
                "Target Standard of Living",
                "Standard of Living",
            ]
        ],
        c.getVictoryManager().getVictoryTypeAchieved(),
    )
    if step < 2:
        assert v("Standard of Living") < 70
        assert v("Real GDP") >= 10000
        assert c.getVictoryManager().getVictoryTypeAchieved() is None
    if c.getVictoryManager().getVictoryTypeAchieved() == "Economic":
        assert v("Real GDP") >= 10000 and v("Standard of Living") >= 70
        won = True
assert won
print("PASS production and living standards without editing either indicator")
