"""Headless regression of company accounts, limits, ownership and exits."""

from pathlib import Path

dev = Path(__file__).parent
exec((dev / "management_test.py").read_text().split("\nsetup()\n")[0])
setup()
p = "Ledger Firm Foodstuffs"
seed(Private_Capital=150, Business_Confidence=50)
print(rows(p))
select(p, "Found · Private · 100 PC")
assert v("Private Capital") == 50 and v("Company Count") == 1
assert not any(r.startswith("Found") for r in rows(p))
c.addGold(500 - c.getGold())
select(p, "Nationalize for 200 gold")
assert c.getGold() == 300 and v("Foodstuffs Firm Owner") == 2
seed(Private_Capital=80)
select(p, "Privatize for 80 private capital")
assert c.getGold() == 380 and v("Private Capital") == 0
seed(Foodstuffs_Firm_Funds=300, Profit_Tax_Statute=5)
select(p, "Acquire supplier for 200 equity")
assert v("Group Count") == 1 and v("Foodstuffs Firm Funds") == 100
tick(18)
print(rows(p))
assert v("Foodstuffs Firm Tax") == max(0, v("Foodstuffs Firm Margin") - 50) * 4 // 10
assert v("Foodstuffs Firm Funds") == 100 + v("Foodstuffs Firm Margin") - 50 - v(
    "Foodstuffs Firm Tax"
)
for t in [1, 5, 15, 67, 120]:
    put("Tax Clearing", t)
    before = c.getGold()
    select("Pay corporate taxes", "Process ledger")
    print("Tax", t, c.getGold() - before, v("Tax Clearing"))
    assert c.getGold() == before + t and not v("Tax Clearing")
select("Liquidation of Foodstuffs", "Dissolve without refund")
assert not v("Group Count") and not v("Company Count")
select("Ledger Director Foodstuffs", "Balance inventory")
seed(Foodstuffs_Shortfall=2)
tick(18)
assert v("Foodstuffs Schedule") == 3
select("Ledger Schedule Foodstuffs", "Normal 100%")
assert not v("Foodstuffs Director")
seed(Private_Capital=999, Business_Confidence=60)
for sector in ["Foodstuffs", "Timber", "Industrial Iron", "Steel", "Clothing"]:
    select("Ledger Firm " + sector, "Found · Private · 100 PC")
assert v("Company Count") == 5 and not any(
    r.startswith("Found") for r in rows("Ledger Firm Finance")
)
seed(Foodstuffs_Firm_Distress=5, Foodstuffs_Firm_Funds=0)
select("Close Foodstuffs Corporation", "Process ledger")
assert v("Company Count") == 4 and v("Last Failure") == 1
seed(National_Identity=1, National_Stage=2)
assert "POSCO · national franchise" in rows("Ledger Firm Steel")
print(
    "PASS ownership, tax, five slots, automatic scheduling, failure and national franchise"
)
setup()
seed(Credit_Score=80)
before = c.getGold()
select("Ledger Fiscal", "Borrow 100 gold · 11 × 10")
assert c.getGold() == before + 100 and v("Bond Term") == 10
assert not any(x.startswith("Borrow") for x in rows("Ledger Fiscal"))
for n in range(9, -1, -1):
    tick(18)
    assert v("Bond Term") == n
    assert v("Debt Service") == 11 * int(n > 0)
    assert sum(
        v(k) for k in ["Managers", "Technicians", "Farm Labor", "Plant Labor"]
    ) == v("Employed")
print("PASS bond expiry and jobs")
setup()
seed(
    Foodstuffs_Firm_Owner=1,
    Company_Count=1,
    Foodstuffs_Firm_Funds=200,
    Foodstuffs_Firm_Margin=60,
    Hiring_Pool=1,
    Foodstuffs_Shortfall=1,
)
before = v("Private Capital")
select("Reinvest Foodstuffs Corporation", "Process ledger")
assert (
    v("Foodstuffs Firm Funds") == 160
    and v("Foodstuffs Shifts") == 1
    and v("Hiring Pool") == 0
    and v("Private Capital") == before
)
select("Patent at Foodstuffs Corporation", "Approve plan")
assert v("Foodstuffs Firm Funds") == 100 and v("Foodstuffs Firm Patent") == 1
print("PASS patent and corporate investment reservation")
