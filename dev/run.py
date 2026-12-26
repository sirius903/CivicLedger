import jpype as j, sys, os

j.startJVM(classpath=[os.getenv("UNCIV_JAR", "Unciv.jar")], convertStrings=True)
J = j.JClass
U = lambda s: J("com.unciv." + s)
J("com.badlogic.gdx.Gdx").files = J(
    "com.badlogic.gdx.backends.headless.HeadlessFiles"
)()
app = U("UncivGame")(True)
U("UncivGame").class_.getField("Companion").get(None).setCurrent(app)
app.setSettings(U("models.metadata.GameSettings")())
cache = U("models.ruleset.RulesetCache").INSTANCE
import atexit

atexit.register(lambda: U("utils.Concurrency").INSTANCE.stopThreadPools())
print(cache.loadRulesets(True, False))
assert cache.containsKey("CivicLedger")
setup = U("models.metadata.GameSetupInfo")()
p = setup.getGameParameters()
p.getMods().add("CivicLedger")
p.setBaseRuleset("Civ V - Gods & Kings")
rs = cache.getComplexRuleset(p)
# Read the installed mod through Unciv's language loader.
from pathlib import Path

app.getSettings().setLanguage("Korean")
tr = app.getTranslations()
tr.tryReadTranslationForCurrentLanguage()
translations = Path("mods/CivicLedger/jsons/translations/Korean.properties")
for line in translations.read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    key, korean = line.split(" = ", 1)
    assert tr.getText(key, "Korean", p.getMods()) == korean, key
    assert tr.getText(key, "English", p.getMods()) == key, key
print("Korean and English OK")
app.getSettings().setLanguage("English")
val = (
    U("models.ruleset.validation.RulesetValidator")
    .class_.getField("Companion")
    .get(None)
)
for obj in [cache.get("CivicLedger"), rs]:
    err = val.create(obj, False).getErrorList()
    if obj != rs:
        # The standalone checker lacks G&K nations and unit types. Combined rules must be clean.
        optional = [
            e
            for e in err
            if str(e.getErrorSeverityToReport()) == "WarningOptionsOnly"
            and (
                ("mapUnitFilter" in e.getText() and "% Strength" in e.getText())
                or ("civFilter" in e.getText() and "Civilizations" in e.getText())
                or (
                    "buildingFilter" in e.getText()
                    and " District" in e.getText()
                    and any(
                        f"[{name}]" in e.getText()
                        for name in (
                            "Granary",
                            "Workshop",
                            "Market",
                            "Factory",
                            "Bank",
                            "Harbor",
                            "University",
                            "Library",
                        )
                    )
                )
            )
        ]
        print("Standalone base ruleset warnings", len(optional))
        err = [e for e in err if e not in optional]
    print("rules", len(err))
    for e in list(err)[:15]:
        print(e.getText())
    assert len(err) == 0
if "check" in sys.argv:
    sys.exit()
p.getVictoryTypes().add("Economic")
p.setNumberOfCityStates(0)
while p.getPlayers().size() > 2:
    p.getPlayers().pop()
p.getPlayers()[0].setChosenCiv("Korea")
p.getPlayers()[1].setChosenCiv("Rome")
setup.getMapParameters().setSeed(820)
g = U("logic.GameStarter").class_.getField("Companion").get(None).startNewGame(setup)
app.setGameInfo(g)
c = g.getCurrentPlayerCiv()
print(c.getCivName())
u = c.getUnits().getCivUnits().iterator()
while u.hasNext():
    unit = u.next()
    if unit.getName() == "Settler":
        break
city = c.addCity(unit.getTile().getPosition(), unit)
unit.consume()


def v(name):
    return c.getResourceAmount(name)


def tick():
    if g.getTurns() < 63:
        city.getPopulation().setPopulation(7)
        city.getPopulation().setFoodStored(40)
    g.nextTurn(None, False)
    for x in [
        "Foodstuffs",
        "Timber",
        "Industrial Iron",
        "Tools",
        "Industrial Coal",
        "Steel",
        "Clothing",
        "Furniture",
    ]:
        a, z = v(x + " Demand"), v(x + " Supply")
        assert v(x + " Price") == max(
            40, min(175, 100 + 75 * (a - z) // max(1, min(a, z)))
        ), (x, a, z, v(x + " Price"))
    assert 1 <= v("Standard of Living") <= 100


def add(*names):
    for name in names:
        city.getCityConstructions().addBuilding(name)


def gold(name):
    return rs.getBuildings().get(name).getStats(city).getGold()


city.getPopulation().setPopulation(7)
tick()
print("test shortage", c.getResourceStockpiles())
assert v("Foodstuffs Price") == 175 and gold("Food Cooperative") == 2
add("Food Cooperative", "Furniture Workshop", "Steel Mill", "Market")
tick()
print("test partial", c.getResourceStockpiles())
assert v("Furniture Supply") == 1 and v("Steel Supply") == 0
add(
    "Logging Cooperative",
    "Iron Foundry",
    "Coal Mining Cooperative",
    "Tool Workshop",
    "Textile Workshop",
    "Bank",
    "Granary",
)
tick()
print("test full", c.getResourceStockpiles())
assert v("Furniture Supply") == 4 and v("Steel Supply") == 4 and v("Tools Supply") == 3
files = U("logic.files.UncivFiles").class_.getField("Companion").get(None)
add("Market Price Board")
raw = files.gameInfoToString(g, True, False)
if os.getenv("DEMO_PATH"):
    from pathlib import Path

    Path(os.environ["DEMO_PATH"]).write_text(raw)
old = str(c.getResourceStockpiles())
g = files.gameInfoFromString(raw)
app.setGameInfo(g)
c = g.getCurrentPlayerCiv()
city = c.getCapital(True)
assert old == str(c.getResourceStockpiles())
city.getCityConstructions().removeBuilding("Market Price Board")
for n in range(12):
    tick()
print("test save and turns", g.getTurns(), v("Private Capital"))
c.getTech().addTechnology("Banking", False)
before = v("Private Capital")
cc = city.getCityConstructions()
cc.setCurrentConstruction("Consumer Cooperative")
cc.endTurn(city.getCityStats().getCurrentCityStats())
print("test investment", before, v("Private Capital"), cc.currentConstructionName())
assert v("Private Capital") == before - 20
other = next(x for x in g.getCivilizations() if x.getCivName() == "Rome")
c.getDiplomacyManagerOrMeet(other)
deal = U("logic.trade.TradeLogic")(c, other)
exports = [
    x for x in deal.getOurAvailableOffers() if x.getName().endswith("Trade Quota")
]
print("test trade offers", len(exports))
offer = next(x for x in exports if x.getName() == "Furniture Trade Quota")
offer.setAmount(1)
deal.getCurrentTrade().getOurOffers().add(offer)
deal.acceptTrade(False)
tick()
print(
    "test trade",
    v("Furniture Supply"),
    other.getResourceAmount("Furniture Trade Quota"),
    other.getResourceAmount("Furniture Supply"),
)
assert (
    v("Furniture Supply") == 3 and other.getResourceAmount("Furniture Trade Quota") == 1
)
for n in range(45):
    tick()
print(
    "test end",
    g.getTurns(),
    v("Furniture Supply"),
    other.getResourceAmount("Furniture Trade Quota"),
)
assert (
    v("Furniture Supply") == 4 and other.getResourceAmount("Furniture Trade Quota") == 0
)
before = v("Private Capital")
assert before >= 60
add("Investment Office")
tick()
print("test auto", before, v("Private Capital"), cc.isBuilt("Shared Logistics Network"))
assert cc.isBuilt("Shared Logistics Network") and v(
    "Private Capital"
) == before - 57 + min(3, v("High Returns") // 3) + int(v("Standard of Living") >= 70)
after = v("Private Capital")
tick()
assert v("Private Capital") >= after + 3
hide = U("models.ruleset.unique.UniqueType").NotShownOnWorldScreen
pr = g.getRuleset().getTileResources().get("Clothing Price")
assert pr.hasUnique(hide, c.getState())
add("Market Price Board")
assert pr.hasUnique(hide, c.getState())
print("test compact bar OK")
cc.removeBuilding("Market Price Board")
assert pr.hasUnique(hide, c.getState())
city.getPopulation().setPopulation(2)
tick()
print("test labor", v("Labor Shortage"), gold("Furniture Workshop"))
assert v("Labor Shortage") > 0
for n in range(int(os.getenv("LONG_TEST", "0"))):
    tick()
print(
    "PASS",
    g.getTurns(),
    "AI",
    other.getCities().size(),
    other.getResourceAmount("Standard of Living"),
)
for player in [c, other]:
    print(
        player.getCivName(),
        "cities",
        player.getCities().size(),
        "population",
        player.getResourceAmount("Domestic Population"),
        "facilities",
        [
            (x, player.getResourceAmount(x + " Trade Quota"))
            for x in [
                "Foodstuffs",
                "Timber",
                "Industrial Iron",
                "Tools",
                "Industrial Coal",
                "Steel",
                "Clothing",
                "Furniture",
            ]
        ],
    )
