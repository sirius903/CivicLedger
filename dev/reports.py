"""CivicLedger 0.3.0. Executed by economy.py after the last market calculation."""

core = {"Real GDP", "Standard of Living", "Political Power", "Private Capital"}
for obj in resources:
    if obj["name"] not in core:
        obj["uniques"] = [
            u for u in obj["uniques"] if not u.startswith("Not shown on world screen")
        ] + ["Not shown on world screen"]
for obj in buildings:
    name = obj["name"]
    if name in ("Market Price Board", "Household Census", "Economic Observatory"):
        obj["uniques"] = [u for u in obj["uniques"] if not u.startswith("Comment [")]
        obj["uniques"].append(
            comment(
                "Use the free National Economic Report in your capital. No extra building is required.",
                "수도에서 국가 경제 보고서를 무료로 열람하세요. 별도 건물 없이도 이용할 수 있습니다.",
            )
        )
        if name == "Market Price Board":
            obj["gold"] = 1
    for line in obj.get("civilopediaText", []):
        if "Research Pottery and build a Market Price Board" in line.get("text", ""):
            line["text"] = tr(
                "Check current prices in your capital's National Economic Report. Prices update at turn start.",
                "수도의 국가 경제 보고서에서 매 턴 시작 시 갱신되는 시세를 확인하세요.",
            )
report_start = len(events)
pending = "Ledger Pending"
stock(pending, "경제 보고서 대기")
assign(pending, 0)
user = "<for [Human player] Civilizations>"


def silent(name, items):
    events.append(
        dict(
            name=tr(name, "내부 처리 · " + name),
            presentation="None",
            uniques=["Only the first available choice is offered"],
            choices=items,
        )
    )


def act(cond, *effects):
    return dict(
        text=tr("Process ledger", "경제 기록 처리"),
        uniques=(["Only available " + cond] if cond else []) + list(effects),
    )


def call(name):
    return f"Triggers a [{name}] event <for [Human player] Civilizations> <hidden from users>"


silent("Reserve Ledger", [act("", setstock(pending, 1))])
root = "National Economic Report"
buildings.append(
    dict(
        name=tr(root, "국가 경제 보고서"),
        cost=0,
        uniques=[
            "Unbuildable",
            "Can be purchased for [0] [Gold] [in capital]",
            "Only available " + user + " " + low(pending, 1),
            call("Reserve Ledger"),
            call("Ledger Home"),
            "Remove [National Economic Report] [in this city] <hidden from users>",
            comment(
                "Buy for zero gold, then return to the map. Does not replace current production.",
                "0금 구매 후 세계 화면으로 돌아가세요. 기존 생산은 유지됩니다.",
            ),
        ],
    )
)
home = "Ledger Home"


def nav(en, kr, target, cond=""):
    return dict(
        text=tr(en, kr),
        uniques=(["Only available " + cond] if cond else []) + [call(target)],
    )


def page(
    key,
    title,
    kr,
    rows,
    parent=home,
    tip="Select a row to return.",
    local="항목을 누르면 이전 화면으로 돌아갑니다.",
):
    if parent:
        rows.append(
            nav(
                "Back to contents" if parent == home else "Previous page",
                "목차로" if parent == home else "이전 화면",
                parent,
            )
        )
    rows.append(
        dict(text=tr("Close report", "보고서 닫기"), uniques=[setstock(pending, 0)])
    )
    menu(key, kr, title + " · " + tip, kr + " · " + local, rows)


def series(key, cap, suffix="", parent=home):
    return [
        nav(
            f"{key} · {v}{suffix}",
            f"{ko[key]} · {v}{suffix}",
            parent,
            between(key, v, v),
        )
        for v in range(cap + 1)
    ] + [nav(f"{key} · {cap+1}+", f"{ko[key]} · {cap+1}+", parent, high(key, cap))]


def panel(key, en, kr, fields):
    rows = []
    for field, cap in fields:
        rows += series(
            field, cap, "%" if field in ("Staffing Ratio", "Economic Progress") else ""
        )
    page(key, en, kr, rows)


panel(
    "Ledger Jobs",
    "Labor market",
    "노동 시장",
    [
        ("Workforce", 300),
        ("Labor Demand", 300),
        ("Staffing Ratio", 200),
        ("Labor Shortage", 100),
        ("Spare Labor", 100),
        ("Displaced Workers", 100),
    ],
)
panel(
    "Ledger People",
    "Households",
    "계층별 인구와 생활 수준",
    [
        (gp + " " + s, 150 if s == "Households" else 100)
        for gp in ("Working", "Middle", "Upper")
        for s in ("Households", "Living Standards")
    ],
)
panel(
    "Ledger Finance",
    "National accounts",
    "경기와 재정",
    [
        ("Economic Progress", 100),
        ("GDP per Person", 250),
        ("GDP Index", 250),
        ("Target Standard of Living", 100),
        ("Business Confidence", 100),
        ("Social Unrest", 100),
        ("Speculation", 100),
        ("Foreign Partners", 30),
        ("Depression Turns", 20),
        ("Recess", 10),
    ],
)
panel(
    "Ledger War",
    "Wartime supplies",
    "전쟁과 군수 보급",
    [("War Fatigue", 100), ("Supply Reserve", 100)]
    + [(gp + " Deficit", 50) for gp in ("Ground", "Armor", "Fleet", "Air")],
)
lawrows = []
for field, key, era, options in branches:
    lawrows.append(
        nav(field + " · No statute", ko[field] + " · 미제정", home, low(key, 1))
    )
    for index, (en, kr, stats) in enumerate(options, 1):
        row = nav(
            field + " · " + en, ko[field] + " · " + kr, home, between(key, index, index)
        )
        lawrows.append(row)
page("Ledger Laws", "Current laws", "시행 법률", lawrows)
market = "Ledger Markets"
groups = [
    ("Household goods", "생활 소비재", [0, 6, 7, 8, 15]),
    ("Raw materials", "원재료와 공구", [1, 2, 3, 4, 5]),
    ("Industrial products", "산업재와 군수품", [9, 10, 11, 12, 13]),
    ("Resource industries", "자원 가공과 연료", [18, 19, 20]),
    ("Premium products", "고급 소비재", [21, 22, 23]),
    ("Advanced products", "첨단 소비재", [14, 16, 17]),
]
tabs = []
for en, kr, ids in groups:
    key = "Ledger " + en
    tabs.append(nav(en, kr, key))
    rows = []
    for i in ids:
        x = goods[i]
        ready = high(x + " Unlocked", 0) if i >= 8 else high("Market Age", 0)
        rows.append(
            nav(
                x + " · Pending",
                labels[i] + " · 집계 전" if i < 8 else labels[i] + " · 미해금",
                market,
                low(x + " Unlocked" if i >= 8 else "Market Age", 1),
            )
        )
        for v in range(40, 176):
            rows.append(
                nav(
                    f"{x} · {v}",
                    f"{labels[i]} · {v}",
                    "Ledger Details " + x,
                    ready + " " + between(price(x), v, v),
                )
            )
        details = []
        for suffix in (" Output", " Demand", " Supply"):
            details += series(x + suffix, 120 if i in (0, 1, 3, 6) else 60, parent=key)
        for suffix, sign, local in [
            (" Surplus", "+", "초과"),
            (" Shortfall", "-", "부족"),
        ]:
            field = x + suffix
            for n in range(1, 32):
                label = str(n) if n <= 30 else "31+"
                details.append(
                    nav(
                        "Balance · " + sign + label,
                        local + " · " + label,
                        key,
                        between(field, n, n) if n <= 30 else high(field, 30),
                    )
                )
        details.append(
            nav(
                "Balanced",
                "수급 균형",
                key,
                low(x + " Shortfall", 1) + " " + low(x + " Surplus", 1),
            )
        )
        for n in range(0, 101, 10):
            label = f"{n}–{n+9}%" if n < 100 else "100%"
            details.append(
                nav(
                    "Coverage · " + label,
                    "수요 충족률 · " + label,
                    key,
                    high(demand(x), 0)
                    + " "
                    + between(x + " Coverage", n, min(n + 9, 100)),
                )
            )
        details.append(nav("No demand", "수요 없음", key, low(demand(x), 1)))
        if i in stored:
            for row in series(x + " Inventory", 30, parent=key):
                row["uniques"].insert(
                    0,
                    "Only available "
                    + high("Food Storage" if not i else "Depot Limit", 0),
                )
                details.append(row)
        details.append(
            nav(
                "Delivery debt",
                "이전 수출 미납분 발생",
                key,
                high(x + " Delivery Debt", 0),
            )
        )
        page(
            "Ledger Details " + x,
            x,
            labels[i] + " 수급",
            details,
            key,
            "Supply includes trade. Tap a row to return.",
            "공급은 교역 반영 후 수량입니다. 항목을 누르면 시세로 돌아갑니다.",
        )
    page(
        key,
        en,
        kr,
        rows,
        market,
        "Select a price to see production, demand and supply.",
        "시세를 누르면 생산·수요·공급을 확인합니다.",
    )
page(
    market,
    "Market prices",
    "국내 시장",
    tabs,
    home,
    "100 is balanced. Higher prices indicate scarcity.",
    "균형 가격은 100입니다. 높을수록 공급이 부족합니다.",
)
page(
    home,
    "National Economic Report",
    "국가 경제 보고서",
    [
        nav(en, kr, target)
        for en, kr, target in [
            ("Market prices", "국내 시장", market),
            ("Labor market", "노동 시장", "Ledger Jobs"),
            ("Households", "계층별 인구와 생활 수준", "Ledger People"),
            ("National accounts", "경기와 재정", "Ledger Finance"),
            ("Current laws", "시행 법률", "Ledger Laws"),
            ("Wartime supplies", "전쟁과 군수 보급", "Ledger War"),
        ]
    ],
    None,
    "Select a section. Values reflect your latest settlement.",
    "최근 턴 결산 기준입니다. 열람할 분야를 선택하세요.",
)

# A silent event reads current values after the turn-start stockpile assignments.
# Use normal building notifications rather than broadcasting a global alert.
budget = "Ledger Notices"
metric(budget, "이번 턴 경제 알림", 0)
icons = {root: "BuildingIcons/Research Fund"}


risk_rows = []


def warning(key, kr, source, trigger, reset, guard=""):
    alert = "Ledger Alert " + key
    flag = alert + " Flag"
    stock(flag, kr + " 발송 여부")
    icons[alert] = "ResourceIcons/" + source
    buildings.append(
        dict(
            name=tr(alert, kr),
            cost=0,
            uniques=[
                "Unbuildable",
                "Cannot be purchased",
                "Unsellable",
                "Will not be displayed in Civilopedia",
                "Suppress warning [is both granted free and could possibly be removed by triggers]",
            ],
        )
    )
    check = "Check " + alert
    risk_rows.append(
        nav(
            "Risk · " + key,
            kr.removesuffix(" 보고서"),
            home,
            (trigger + " " + guard).strip(),
        )
    )
    show = " ".join([trigger, low(flag, 1), low(budget, 2), guard]).strip()
    silent(
        check,
        [
            act(
                show,
                setstock(flag, 1),
                setstock(budget, "[Ledger Notices]+1"),
                f"Gain a free [{alert}] [in capital]",
                f"Remove [{alert}] [in all cities]",
            ),
            act(reset + " " + high(flag, 0), setstock(flag, 0)),
        ],
    )
    rules.append(call(check) + " <upon turn start> " + high("Cities", 0))


def danger(k, limit, recover, up=True):
    warning(
        k,
        ko[k] + (" 상승 경보 보고서" if up else " 하락 경보 보고서"),
        k,
        high(k, limit - 1) if up else low(k, limit),
        low(k, recover) if up else high(k, recover - 1),
    )


danger("Standard of Living", 40, 50, False)
for gp in ("Ground", "Armor", "Fleet", "Air"):
    key = gp + " Deficit"
    warning(key, ko[key] + " 보고서", key, high(key, 0), low(key, 1))


def commodity(i, rising):
    x = goods[i]
    key = price(x)
    hi, lo = {0: (125, 110), 6: (140, 115)}.get(i, (150, 120))
    guard = high(demand(x), 0) if rising else high(x + " Warn Surplus", 0)
    if i >= 8:
        guard += " " + high(x + " Unlocked", 0)
    warning(
        x + (" Shortage" if rising else " Surplus"),
        labels[i] + (" 가격 급등 보고서" if rising else " 공급 과잉 보고서"),
        key,
        high(key, hi - 1) if rising else low(key, 51),
        low(key, lo) if rising else high(key, 69),
        guard,
    )


commodity(0, True)
commodity(6, True)
danger("Social Unrest", 60, 45)
danger("Business Confidence", 35, 50, False)
danger("Speculation", 60, 40)
warning(
    "Staffing",
    "노동력 부족 보고서",
    "Staffing Ratio",
    low("Staffing Ratio", 80),
    high("Staffing Ratio", 94),
    high("Labor Demand", 0),
)
for i in range(len(goods)):
    if i not in (0, 6):
        commodity(i, True)
for i in range(len(goods)):
    commodity(i, False)
page(
    "Ledger Risks",
    "Current risks",
    "위험 현황",
    risk_rows,
    home,
    "All active thresholds, including alerts beyond the turn limit.",
    "알림 한도를 넘은 위험도 표시합니다. 항목이 없으면 현재 경고 기준에 해당하지 않습니다.",
)
next(e for e in events if e["name"] == home)["choices"].insert(
    -1, nav("Current risks", "위험 현황", "Ledger Risks")
)
exec(Path(__file__).with_name("resources_ui.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("guide.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("private.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("management.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("corporations.py").read_text(encoding="utf-8"))
exec(Path(__file__).with_name("exchange.py").read_text(encoding="utf-8"))
# Reuse existing sprites; aliases do not consume extra texture memory.
Path(__file__).with_name("aliases.json").write_text(json.dumps(icons, indent=2) + "\n")


# Hide internal requirements and actions, including the close and back rows.
def hidden(u):
    return u if "<hidden from users>" in u else u + " <hidden from users>"


for event in events[report_start:]:
    for row in event["choices"]:
        row["uniques"] = [hidden(u) for u in row["uniques"]]
book = next(obj for obj in buildings if obj["name"] == root)
book["uniques"] = [hidden(u) for u in book["uniques"] if not u.startswith("Comment [")]
