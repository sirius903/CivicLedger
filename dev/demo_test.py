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
    for e in list(err)[:6]:
        print(e.getText())
    assert len(err) == 0
if "check" in sys.argv:
    sys.exit()
files = U("logic.files.UncivFiles").class_.getField("Companion").get(None)
g = files.gameInfoFromString(open("mods/CivicLedger/DEMO.txt").read())
app.setGameInfo(g)
c = g.getCurrentPlayerCiv()
city = c.getCapital(True)


def report():
    print(
        g.getTurns(),
        [
            c.getResourceAmount(x)
            for x in [
                "Furniture Demand",
                "Furniture Supply",
                "Furniture Price",
                "Industrial Coal Supply",
                "Steel Supply",
            ]
        ],
    )


# Repeat the same shortage with and without nationwide price stabilization.
for board in (True, False):
    g = files.gameInfoFromString(open("mods/CivicLedger/DEMO.txt").read())
    app.setGameInfo(g)
    c = g.getCurrentPlayerCiv()
    city = c.getCapital(True)
    if not board:
        city.getCityConstructions().removeBuilding("Market Price Board")
    city.sellBuilding("Tool Workshop")
    g.nextTurn(None, False)
    report()
    assert c.getResourceAmount("Price Service") == int(board)
    assert c.getResourceAmount("Furniture Demand") == 2
    assert c.getResourceAmount("Furniture Supply") == 1
    assert c.getResourceAmount("Furniture Price") == (171 if board else 175)
print("PASS market price board and unregulated shortage")
