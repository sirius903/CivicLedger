"""Engine-only checks for CivicLedger's repeatable reports and private notices."""

from pathlib import Path
import json

dev = Path(__file__).parent
exec((dev / "demo_test.py").read_text().split("def report")[0])
app.getSettings().setLanguage("Korean")
app.getTranslations().tryReadTranslationForCurrentLanguage()
tr = U("models.translations.TranslationExtensionsKt")
rs = g.getRuleset()
cc = city.getCityConstructions()
name = "National Economic Report"
book = rs.getBuildings().get(name)
gold = U("models.stats.Stat").Gold
other = next(x for x in g.getCivilizations() if x.getCivName() == "Rome")


def put(key, n):
    c.addGameResource(rs.getTileResources().get(key), n - c.getResourceAmount(key))
    assert c.getResourceAmount(key) == n


def alerts():
    return [a.getValue() for a in c.getPopupAlerts() if str(a.getType()) == "Event"]


def rows(page):
    return list(rs.getEvents().get(page).getMatchingChoices(c.getState()) or [])


def click(page, i):
    assert alerts() == [page], alerts()
    opt = rows(page)[i]
    c.getPopupAlerts().clear()
    assert opt.triggerChoice(c, None), opt.getText()


def check():
    return cc.isConstructionPurchaseAllowed(book, gold, 0)


c.getPopupAlerts().clear()
c.addGold(-c.getGold())
cc.setCurrentConstruction("Warrior")
cc.addProductionPoints(7)
home = "Ledger Home"
turn = g.getTurns()
for i, target in enumerate(
    [
        "Ledger Markets",
        "Ledger Jobs",
        "Ledger People",
        "Ledger Finance",
        "Ledger Laws",
        "Ledger War",
        "Ledger Risks",
        "Ledger Resources",
    ]
):
    assert check() and book.getStatBuyCost(city, gold) == 0
    assert cc.purchaseConstruction(name, -1, False, gold, None) and not cc.isBuilt(name)
    assert not check() and not book.shouldBeDisplayed(cc, cc.getConstructionQueue())
    click(home, i)
    if not i:
        click(target, 0)
        page = "Ledger Household goods"
        print(
            "Korean", [tr.tr(x.getText(), "Korean", False, False) for x in rows(page)]
        )
        click(page, 0)
        detail = "Ledger Details Foodstuffs"
        print("Details", [x.getText() for x in rows(detail)])
        click(detail, -2)
        click(page, -2)
    print(target, len(rows(target)))
    if target == "Ledger Laws":
        assert len(rows(target)) == 23
    click(target, -2)
    click(home, -1)
    assert check() and not alerts() and not c.getGold() and turn == g.getTurns()
    assert cc.currentConstructionName() == "Warrior" and cc.getWorkDone("Warrior") == 7
print("PASS eight sections, nested pages, repeat purchases, no cost or queue loss")
for page in rs.getEvents().values():
    if not page.getName().startswith("Ledger "):
        continue
    for row in page.getChoices():
        assert not row.getCivilopediaText(), page.getName()
        assert all(u.isHiddenToUsers() for u in row.getUniqueObjects()), row.getText()
assert all(u.isHiddenToUsers() for u in book.getUniqueObjects())
print("PASS report rows and building hide all mechanics")

res = json.loads((dev.parent / "jsons/TileResources.json").read_text())
# The commodity board displays price indices. Specialty offers are quoted in gold.
quotes = {"Craft Price", "Craft 1 Price", "Craft 2 Price"} | {
    f"Brand {i} Price" for i in range(1, 68)
}
assert {
    x["name"]
    for x in res
    if x["name"] in quotes and "Not shown on world screen" in x["uniques"]
} == quotes
items = [
    x["name"] for x in res if x["name"].endswith(" Price") and x["name"] not in quotes
]
assert len(items) == 24
for x in items[8:]:
    put(x[:-6] + " Unlocked", 1)
tabs = ["Ledger " + x.getText() for x in rows("Ledger Markets")[:-2]]
for n in range(136):
    for i, x in enumerate(items):
        put(x, 40 + (n + i) % 136)
    actual = [r.getText() for page in tabs for r in rows(page)[:-2]]
    assert len(actual) == 24 and all(
        f"{x[:-6]} · {40+(n+i)%136}" in actual for i, x in enumerate(items)
    ), actual
print("PASS 3264 price values")
assert {x["name"] for x in res if "Not shown on world screen" not in x["uniques"]} == {
    "Political Power",
    "Real GDP",
    "Standard of Living",
    "Private Capital",
}
other.setPlayerType(c.getPlayerType())


def notices(who):
    return [
        a.getText() for a in who.getNotifications() if "Ledger Alert" in a.getText()
    ]


defs = json.loads((dev / "aliases.json").read_text())
alerts_to_check = [key for key in defs if key.startswith("Ledger Alert")]
assert len(alerts_to_check) == 57
for alert in alerts_to_check:
    obj = next(
        x
        for x in json.loads((dev.parent / "jsons/Events.json").read_text())
        if x["name"] == "Check " + alert
    )
    import re

    def apply(index):
        for k, op, v in re.findall(
            r"when number of \[([^\]]+)\] is (less|more) than \[(\d+)\]",
            obj["choices"][index]["uniques"][0],
        ):
            if k not in ("Ledger Notices", alert + " Flag"):
                put(k, int(v) + (1 if op == "more" else -1))

    put(alert + " Flag", 0)
    put("Ledger Notices", 0)
    apply(0)
    c.getNotifications().clear()
    other.getNotifications().clear()

    def step():
        opts = rows("Check " + alert)
        if opts:
            assert opts[0].triggerChoice(c, None)

    step()
    assert (
        len(notices(c)) == 1
        and not notices(other)
        and not alerts()
        and not cc.isBuilt(alert)
    ), alert
    step()
    assert len(notices(c)) == 1, alert
    apply(1)
    step()
    assert not c.getResourceAmount(alert + " Flag")
    apply(0)
    step()
    assert len(notices(c)) == 2 and not notices(other) and not alerts()
    put(alert + " Flag", 0)
    step()
    assert len(notices(c)) == 2
print("PASS 57 personal warning triggers, recovery, rearm and cap")

# Simulate real settlements in the demo, including the recovery between two spikes.
g = files.gameInfoFromString((dev.parent / "DEMO.txt").read_text())
app.setGameInfo(g)
c = g.getCurrentPlayerCiv()
city = c.getCapital(True)
for pop, expect in [(24, True), (24, False), (5, False), (24, True)]:
    c.getNotifications().clear()
    city.getPopulation().setPopulation(pop)
    g.nextTurn(None, False)
    received = notices(c)
    print("food", pop, c.getResourceAmount("Foodstuffs Price"), received)
    assert (
        len(received) <= 2
        and any("Foodstuffs Shortage" in m for m in received) == expect
    )
    assert not any("Ledger" in alert for alert in alerts())
print("PASS turn-start market notifications")
