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
val = (
    U("models.ruleset.validation.RulesetValidator")
    .class_.getField("Companion")
    .get(None)
)
for obj in [cache.get("CivicLedger"), rs]:
    err = val.create(obj, False).getErrorList()
    print("rules", len(err))
    for e in list(err)[:6]:
        print(e)
    assert len(err) == 0
if "check" in sys.argv:
    sys.exit()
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
    g.nextTurn(None, False)
    for x in "식료품 목재 산업철 공구 산업탄 강재 의류 가구".split():
        a, z = v(x + " 수요"), v(x + " 공급")
        assert v(x + " 시세") == max(
            40, min(175, 100 + 75 * (a - z) // max(1, min(a, z)))
        ), (x, a, z, v(x + " 시세"))
    assert 10 <= v("생활 수준") <= 90


def add(*names):
    for name in names:
        city.getCityConstructions().addBuilding(name)


def gold(name):
    return rs.getBuildings().get(name).getStats(city).getGold()


city.getPopulation().setPopulation(8)
tick()
print("test shortage", c.getResourceStockpiles())
assert v("식료품 시세") == 175 and gold("식료 조합") == 2
add("식료 조합", "가구 공방", "강재 공장", "Market")
tick()
print("test partial", c.getResourceStockpiles())
assert v("가구 공급") == 1 and v("강재 공급") == 1
add("벌목 조합", "제련 공방", "탄광 조합", "공구 공방", "직물 공방", "Bank", "Granary")
tick()
print("test full", c.getResourceStockpiles())
assert v("가구 공급") == 4 and v("강재 공급") == 4 and v("공구 공급") == 3
files = U("logic.files.UncivFiles").class_.getField("Companion").get(None)
add("시세 게시판")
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
city.getCityConstructions().removeBuilding("시세 게시판")
for n in range(12):
    tick()
print("test save and turns", g.getTurns(), v("민간 자본"))
c.getTech().addTechnology("Banking", False)
before = v("민간 자본")
cc = city.getCityConstructions()
cc.setCurrentConstruction("생활 협동조합")
cc.endTurn(city.getCityStats().getCurrentCityStats())
print("test investment", before, v("민간 자본"), cc.currentConstructionName())
assert v("민간 자본") == before - 20
other = next(x for x in g.getCivilizations() if x.getCivName() == "Rome")
c.getDiplomacyManagerOrMeet(other)
deal = U("logic.trade.TradeLogic")(c, other)
exports = [x for x in deal.getOurAvailableOffers() if x.getName().endswith("교역분")]
print("test trade offers", len(exports))
offer = next(x for x in exports if x.getName() == "가구 교역분")
offer.setAmount(1)
deal.getCurrentTrade().getOurOffers().add(offer)
deal.acceptTrade(False)
tick()
print(
    "test trade",
    v("가구 공급"),
    other.getResourceAmount("가구 교역분"),
    other.getResourceAmount("가구 공급"),
)
assert v("가구 공급") == 3 and other.getResourceAmount("가구 교역분") == 1
for n in range(45):
    tick()
print("test end", g.getTurns(), v("가구 공급"), other.getResourceAmount("가구 교역분"))
assert v("가구 공급") == 4 and other.getResourceAmount("가구 교역분") == 0
before = v("민간 자본")
assert before >= 60
add("투자 위임소")
tick()
print("test auto", before, v("민간 자본"), cc.isBuilt("공동 물류망"))
assert cc.isBuilt("공동 물류망") and before - 57 <= v("민간 자본") <= before - 56
after = v("민간 자본")
tick()
assert v("민간 자본") >= after + 3
hide = U("models.ruleset.unique.UniqueType").NotShownOnWorldScreen
pr = g.getRuleset().getTileResources().get("의류 시세")
assert pr.hasUnique(hide, c.getState())
add("시세 게시판")
assert not pr.hasUnique(hide, c.getState())
print("test dashboard OK")
cc.removeBuilding("시세 게시판")
assert pr.hasUnique(hide, c.getState())
city.getPopulation().setPopulation(2)
tick()
print("test labor", v("일손 부족"), gold("가구 공방"))
assert v("일손 부족") > 0
for n in range(int(os.getenv("LONG_TEST", "0"))):
    tick()
print(
    "PASS",
    g.getTurns(),
    "AI",
    other.getCities().size(),
    other.getResourceAmount("생활 수준"),
)
for player in [c, other]:
    print(
        player.getCivName(),
        "cities",
        player.getCities().size(),
        "population",
        player.getResourceAmount("국내 인구"),
        "facilities",
        [
            (x, player.getResourceAmount(x + " 교역분"))
            for x in "식료품 목재 산업철 공구 산업탄 강재 의류 가구".split()
        ],
    )
