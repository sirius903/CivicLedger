from pathlib import Path

dev = Path(__file__).parent
exec((dev / "exchange_test.py").read_text().split("\nborders()")[0])
for who in players():
    put(who, "Port History", 1)


def cycle(c, n):
    put(c, "Clearing Phase", n)
    act(c, "Port session")


cycle(a, 0)
assert v(a, "Trade Partners") == 0
a.getDiplomacyManagerOrMeet(b)
cycle(b, 0)
cycle(a, 0)
print("peace", v(a, "Trade Partners"), v(a, "Steel Posted"), v(a, "Port Percent"))
assert v(a, "Trade Partners") == 1 and v(a, "Steel Posted") == 2
cycle(b, 1)
act(b, "Dispatch Steel")
assert v(b, "Steel Shipped") == 2
cycle(a, 2)
assert v(a, "Steel Incoming") == 2
for left, right in [(a, b), (b, a)]:
    mgr = left.getDiplomacyManagerOrMeet(right)
    mgr.setHasOpenBorders(True)
cycle(b, 0)
assert v(b, "Port Percent") == 100
for left, right in [(a, b), (b, a)]:
    left.getDiplomacyManagerOrMeet(right).setModifier(
        U("logic.civilization.diplomacy.DiplomaticModifiers").GaveUsGifts, 100.0
    )
cycle(b, 1)
print("friendly", v(b, "Port Percent"))
assert v(b, "Port Percent") == 125
put(a, "Trade Exposure", 0)
cycle(a, 1)
assert v(a, "Exchange Access") == 0
put(a, "Trade Exposure", 1)
status = U("logic.civilization.diplomacy.DiplomaticStatus")
for left, right in [(a, b), (b, a)]:
    left.getDiplomacyManagerOrMeet(right).setDiplomaticStatus(status.War)
cycle(a, 0)
cycle(b, 0)
assert not v(a, "Trade Partners") and not v(b, "Exchange Access")
print("PASS unknown, peace, war")
