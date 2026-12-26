"""Private investment. Included from reports.py after the national menus."""

capital = "Private Capital"
cool = "Investor Cooldown"
build_wait = "Builder Cooldown"
mode = "Builder Mandate"
project = "Private Project"
last = "Completed Investment"
desk = "Ledger Investment"
for key, title in [
    (mode, "민간 건설 방침"),
    (last, "최근 민간 준공"),
    ("Investment Total", "민간 준공 누계"),
    ("Before Construction", "착공 전 시설"),
    ("Project Delta", "준공 확인"),
    ("Investor Record", "최근 민간 사건"),
    ("Investment Result", "민간 투자 결과"),
]:
    stock(key, title)
for key, title in [(cool, "민간 사건 대기"), (build_wait, "민간 건설 대기")]:
    metric(key, title, f"max(0,[{key}]-1)")
metric(
    "Capital History",
    "민간 자본 축적 이력",
    f"max([Capital History],{yes('[Private Capital]')})",
)
metric(
    "Merger Targets",
    "인수 대상 업종 수",
    "+".join(yes(f"[{g} Loss]-2") for g in goods[8:]),
)
metric(
    "Dry Capital",
    "민간 자본 고갈 기간",
    f"min(5,([Dry Capital]+1)*[Capital History]*{yes('1-[Private Capital]')})",
)
metric(
    "Profit Count", "흑자 업종 수", "+".join(yes(f"[{g} Return]-109") for g in goods)
)
# Mirror national eligibility without consuming or rescheduling other events.
stock("History Pending", "국가 경제사 우선")
review = [setstock("History Pending", 0)]
for rule in list(rules):
    if (
        rule.startswith("Triggers a [")
        and "<upon turn end>" in rule
        and "[National Identity]" in rule
    ):
        guard = (
            rule.split("<upon turn end>")[1].replace("<hidden from users>", "").strip()
        )
        review.append(setstock("History Pending", 1) + " " + guard)


def invoke(name, guard=""):
    return f"Triggers a [{name}] event {guard} <hidden from users>"


def require(*conds):
    return " ".join(conds)


def cap(n):
    return plus(capital, n, 999)


def trust(n):
    return plus("Business Confidence", n)


def heat(n):
    return plus("Speculation", n)


def unrest(n):
    return plus("Social Unrest", n)


def deal(en, kr, *actions, guard=""):
    return natrow(en, kr, guard, *actions)


# Test each candidate against real available inputs, including existing demand.
metric(project, "민간 건설 후보", 0)
priority = [
    0,
    6,
    1,
    2,
    3,
    4,
    5,
    7,
    9,
    20,
    13,
    11,
    12,
    16,
    10,
    8,
    15,
    14,
    17,
    18,
    19,
    21,
    22,
    23,
]


metric(
    "Innovation Streak",
    "혁신 산업 호황",
    "min(3,([Innovation Streak]+1)*"
    + yes("max([Consumer Electronics Return],[Computing Equipment Return])-149")
    + ")",
)
metric(
    "Investment Style",
    "민간 투자 성향",
    f"4*{yes('[Speculation]-59')}+{yes('60-[Speculation]')}*(3*{yes('[Innovation Streak]')}+{yes('1-[Innovation Streak]')}*(2*min(1,{law('Central Planning')}+{law('State Intervention')})+{law('Laissez Faire')}))",
)
styles = [
    ("Stability", "안정 추구"),
    ("Profit", "수익 추구"),
    ("Industry", "산업 육성"),
    ("Research", "기술 혁신"),
    ("Speculation", "투기형"),
]
metric("Failed Bid", "직전 부지 실패", "[Failed Bid]*" + isval("Investment Result", 2))


def checks(j):
    return (
        [("Hiring Pool", labor[j], "Ledger Jobs")]
        + [
            (goods[k] + " Budget", n, "Ledger Details " + goods[k])
            for k, n in needs(j).items()
        ]
        + ([("Spare Crude", 1, "Ledger Resources")] if j == 20 else [])
    )


def constraints(j):
    return require(
        match(goods[j] + " Schedule", 0), *[high(key, n - 1) for key, n, _ in checks(j)]
    )


def reserve(j):
    return [setstock(key, f"max(0,[{key}]-{n})") for key, n, _ in checks(j)]


def ready(j):
    return require(
        high(capital, 199),
        constraints(j),
        low(goods[j] + " Loss", 3),
        low(build_wait, 1),
        low(mode, 2),
        high("[Researched [" + tech[j] + "] Technologies]", 0),
        high(goods[j] + " Shortfall", 0),
        high("Spare Labor", labor[j] - 1),
        *[high(goods[k] + " Surplus", n - 1) for k, n in recipes[j].items()],
        *([high("Fuel Surplus", 0)] if j == 14 else []),
    )


def bid(j, guard=""):
    room = (
        yes(f"min(16,[Cities])-{b(shops[j])}")
        + "*(1-"
        + isval("Failed Bid", j + 1)
        + ")"
    )
    review.append(
        setstock(project, f"{j+1}*{room}")
        + " "
        + require(low(project, 1), ready(j), guard)
    )


stock("Best Opportunity", "최고 투자 점수")
review.append(setstock("Best Opportunity", 0))
for j, x in enumerate(goods):
    key = x + " Appeal"
    stock(key, labels[j] + " 투자 매력도")
    cluster = "+" + b(district_goods[j]) + "*6" if j in district_goods else ""
    score = f"10+min(30,3*[{x} Shortfall])+floor([{x} Price]/5)+min(20,floor([{x} Return]/10))+min(10,[{x} Shipped])+min(10,[{x} Support]){cluster}"
    review.append(setstock(key, 0))
    review.append(
        setstock(
            key,
            f"({score})*{yes(f'min(16,[Cities])-{b(shops[j])}')}*(1-{isval('Failed Bid',j+1)})",
        )
        + " "
        + ready(j)
    )
    review.append(setstock("Best Opportunity", f"max([Best Opportunity],[{key}])"))
# Law and market priorities precede the default essential goods order.
for j in (12, 11, 5, 16, 20):
    bid(j, high("Military Allocation", 0))
for j in (2, 4, 3, 5, 9, 13):
    bid(j, high("Factory Allocation", 0))
for j in (0, 6, 7):
    bid(j, high("Civil Allocation", 0))
for j in priority:
    bid(j, require(match("Investment Style", 1), high(goods[j] + " Return", 149)))
for style, group in [(2, (3, 5, 13, 11)), (3, (16, 17, 15)), (4, (23, 22, 21))]:
    for j in group:
        bid(j, match("Investment Style", style))
for j in priority:
    key = goods[j] + " Appeal"
    review.append(
        setstock(project, f"{j+1}*{yes('1+['+key+']-[Best Opportunity]')}")
        + " "
        + require(low(project, 1), high(key, 0))
    )
# Turn triggers prefilter conditions before settlement. A nested event reads
# settled stocks sequentially and stops nomination at the first viable bid.
review.append(setstock("Failed Bid", 0) + " " + low(build_wait, 1))
silent("Private Bid Review", [act("", *review)])
rules.append(
    invoke(
        "Private Bid Review",
        require("<upon turn start>", high("Cities", 0), "<for [Major] Civilizations>"),
    )
)

# A prefix of 1, 2, ... cities can introduce at most one new site per step.
# Check actual building count after every attempt, stopping on first success.
proposals = []
for j in priority:
    shop = shops[j]
    build = "Finance " + shop
    check = require(match(project, j + 1), ready(j))
    actions = [setstock("Before Construction", b(shop)), setstock("Project Delta", 0)]
    for n in range(1, 17):
        actions += [
            f"Provides a [{shop}] in your first [{n}] cities for free "
            + low("Project Delta", 1)
            + " "
            + high("Cities", n - 1)
            + " <hidden from users>",
            setstock("Project Delta", f"max(0,{b(shop)}-[Before Construction])"),
        ]
    success = high("Project Delta", 0)
    actions += [
        setstock(capital, "max(0,[Private Capital]-60+10*[Investment Service])")
        + " "
        + success,
        *[effect + " " + success for effect in reserve(j)],
        setstock("Failed Bid", f"{j+1}*max(0,1-[Project Delta])"),
        setstock(last, j + 1) + " " + success,
        setstock("Investment Total", "[Investment Total]+1") + " " + success,
        setstock(
            "Investment Result", "min(1,[Project Delta])+2*max(0,1-[Project Delta])"
        ),
        setstock(build_wait, "2+6*min(1,[Project Delta])"),
        setstock(project, 0),
    ]
    silent(build, [act(check, *actions)])
    proposals.append(
        deal(
            "Build " + shop + " for 50–60 · " + goods[j],
            ko[shop] + " 건설 · " + labels[j] + " · 민간 자본 50~60",
            invoke(build),
            guard=check,
        )
    )

# The human default is approval per project. An explicit mandate skips the prompt.
offer = "Private Factory Proposal"
menu(
    offer,
    "대기업의 공장 건설 제안",
    "A shortage drew a private bid. Build one facility in the first available city among the first 16. Pay 60 on completion, 50 with an Investment Office. Supply updates next turn.",
    "부족한 상품에 투자 제안이 왔습니다. 앞선 16개 도시 중 처음 가능한 곳에 시설 한 곳을 짓습니다. 준공 시에만 민간 자본 60(투자 위임소 보유 시 50)이 들고 공급은 다음 결산에 반영됩니다.",
    proposals
    + [
        deal("Defer eight turns", "8턴 보류", setstock(build_wait, 8)),
        deal("Pause offers", "건설 제안 중지", setstock(mode, 2), guard=user),
    ],
)
silent(
    "Automatic Private Investment",
    [
        act(require(match(project, j + 1), ready(j)), invoke("Finance " + shops[j]))
        for j in priority
    ],
)
# Normal events and scheduled sequels go first. Parliament remains independent.
free = require(
    "<for [Major] Civilizations>",
    high("Cities", 0),
    high("Era number", 0),
    low("Next Incident", 1),
    low("Agenda Conflict", 1),
    low("History Pending", 1),
    high("National Window", 0),
    low("Depression Turns", 1),
)
rules.append(
    invoke(
        "Automatic Private Investment",
        require("<upon turn end>", free, match(mode, 1), high(project, 0)),
    )
)
# Route a single choice. A second trigger cannot chain off the changed stock.
cases = []
records = []


def story5(en, kr, guard, body, bodykr, *choices):
    num = len(records) + 1
    records.append((en, kr))
    for choice in choices:
        choice["uniques"] += [setstock(cool, 16), setstock("Investor Record", num)]
    menu(en, kr, body, bodykr, list(choices))
    cases.append(act(require(low(cool, 1), guard), invoke(en)))


story5(
    "Private Bubble Burst",
    "투자 거품 붕괴",
    require(high("Speculation", 84), high(capital, 0)),
    "At speculation 85 investors rush to liquidate. Choose who bears the loss.",
    "투기 열기가 85를 넘나들며 매도 주문이 몰립니다. 손실을 어떻게 분담할까요?",
    deal(
        "Write off 25% · speculation −40",
        "민간 자본 25% 상각 · 투기 −40",
        setstock(capital, "floor([Private Capital]*3/4)"),
        heat(-40),
    ),
    deal(
        "Guarantee deposits · gold −12% for 8 turns, speculation −25",
        "예금 보증 · 8턴 금 −12%, 투기 −25",
        limited("Gold", -12, 8),
        heat(-25),
    ),
)
story5(
    "Capital Drought",
    "민간 자본 고갈",
    high("Dry Capital", 4),
    "Five settlements without capital. Small firms cannot borrow.",
    "5회 연속 결산에서 민간 자본이 바닥났습니다. 영세 기업의 자금 조달이 막혔습니다.",
    deal(
        "Seed fund · capital +30, gold −6% for 8 turns",
        "창업 기금 · 민간 자본 +30, 8턴 금 −6%",
        cap(30),
        limited("Gold", -6, 8),
    ),
    deal("Wait · confidence −5", "시장 회복 대기 · 신뢰 −5", trust(-5)),
)
story5(
    "Capital Flight",
    "자본의 해외 유출",
    require(low("Business Confidence", 30), high(capital, 19)),
    "Confidence below 30 has driven investors abroad.",
    "기업 신뢰도 30 미만으로 해외 자금 이전이 늘어납니다.",
    deal(
        "Allow exits · capital −20%, confidence +5",
        "송금 허용 · 민간 자본 20% 감소, 신뢰 +5",
        setstock(capital, "floor([Private Capital]*4/5)"),
        trust(5),
    ),
    deal(
        "Controls · capital −10, unrest +5",
        "자본 통제 · 민간 자본 −10, 불만 +5",
        cap(-10),
        unrest(5),
    ),
)
story5(
    "Asset Market Overheating",
    "자산 시장 과열",
    require(high(capital, 499), high("Speculation", 59)),
    "Excess capital is flowing into speculative assets.",
    "민간 자본이 500 이상 쌓이고 투기 열기가 60에 도달했습니다.",
    deal(
        "Raise margins · capital −30, speculation −25",
        "증거금 인상 · 민간 자본 −30, 투기 −25",
        cap(-30),
        heat(-25),
    ),
    deal(
        "Let prices run · capital +40, speculation +15",
        "거래 자율화 · 민간 자본 +40, 투기 +15",
        cap(40),
        heat(15),
    ),
)
story5(
    "Corporate Monopoly",
    "산업 독점",
    require(high(capital, 399), match("Legacy Choice", 1)),
    "Large groups are buying up smaller suppliers.",
    "대기업 중심 성장으로 대규모 자본을 축적한 기업들이 납품업체를 인수하고 있습니다.",
    deal(
        "Break up trusts · capital −40, unrest −10",
        "독점 해소 · 민간 자본 −40, 불만 −10",
        cap(-40),
        unrest(-10),
    ),
    deal(
        "Consolidate · production +8% for 8 turns, unrest +10",
        "통합 승인 · 8턴 생산력 +8%, 불만 +10",
        limited("Production", 8, 8),
        unrest(10),
    ),
)
story5(
    "Business Lobby",
    "자본가의 정치 개입",
    require(high(capital, 599), high("Era number", 2)),
    "Investors offer political support if the legislature permits credit expansion. This changes banking law immediately.",
    "기업들이 신용 팽창 시행을 조건으로 정치적 지원을 제의합니다. 수락하면 금융법이 즉시 바뀝니다.",
    deal(
        "Accept · Credit Expansion, political power +15, unrest +8, recess 10",
        "수락 · 신용 팽창 시행, 정치력 +15, 불만 +8, 휴회 10턴",
        setstock("Banking Law Statute", 2),
        setstock("Recess", 10),
        plus("Political Power", 15, 120),
        unrest(8),
        guard=low("Lobby Aligned", 1),
    ),
    deal(
        "Reject · confidence −4, unrest −5",
        "로비 거절 · 신뢰 −4, 불만 −5",
        trust(-4),
        unrest(-5),
    ),
)
metric("Lobby Aligned", "신용 팽창 시행", law("Credit Expansion"))
cases[-1]["uniques"].insert(0, "Only available " + low("Lobby Aligned", 1))
cases.insert(-1, cases.pop())
story5(
    "Industrial Merger",
    "기업 인수합병",
    require(high("Profit Count", 0), high("Merger Targets", 0), high(capital, 39)),
    "Profitable companies propose acquiring distressed producers.",
    "흑자 기업이 장기 적자 기업의 인수를 제안했습니다. 인수 시 적자 산업의 감산을 다음 5회 결산 동안 유예합니다.",
    deal(
        "Approve · capital −40, five settlements of relief, speculation +5",
        "인수 승인 · 민간 자본 −40, 감산 5회 유예, 투기 +5",
        cap(-40),
        heat(5),
        *[setstock(x + " Support", 6) + " " + high(x + " Loss", 2) for x in goods[8:]],
    ),
    deal(
        "Keep firms independent · culture +5% for 6 turns",
        "독립 유지 · 6턴 문화 +5%",
        limited("Culture", 5, 6),
    ),
)
story5(
    "Private Investment Boom",
    "민간 투자 열풍",
    require(high(capital, 149), high("Business Confidence", 69)),
    "Confident investors seek a new project.",
    "높은 기업 신뢰도를 바탕으로 기업들이 대규모 투자를 준비합니다.",
    deal(
        "Modernize · capital −35, production +10% for 10 turns",
        "현대화 · 민간 자본 −35, 10턴 생산력 +10%",
        cap(-35),
        limited("Production", 10, 10),
    ),
    deal(
        "Keep cash · capital +10, speculation +8",
        "현금 보유 · 민간 자본 +10, 투기 +8",
        cap(10),
        heat(8),
    ),
)
story5(
    "New Ventures",
    "신흥 기업의 등장",
    require(high(capital, 99), high("High Returns", 0)),
    "New firms seek investment following strong industry returns.",
    "고수익 업종이 등장하면서 신생 기업들이 연구 투자를 요청합니다.",
    deal(
        "Fund research · capital −20, science +8% for 8 turns",
        "연구 투자 · 민간 자본 −20, 8턴 과학 +8%",
        cap(-20),
        limited("Science", 8, 8),
    ),
    deal("Rely on markets · confidence +3", "시장에 맡기기 · 신뢰 +3", trust(3)),
)
exec(Path(__file__).with_name("finance.py").read_text(encoding="utf-8"))
cases.insert(
    4, act(require(match(mode, 0), high(project, 0), low(build_wait, 1)), invoke(offer))
)
silent("Investor Dispatch", cases)
rules.append(invoke("Investor Dispatch", require("<upon turn end>", free)))
rows = [
    nav(
        "Investor preference · " + en,
        "투자 성향 · " + kr,
        desk,
        match("Investment Style", i),
    )
    for i, (en, kr) in enumerate(styles)
]
for i, (en, kr) in enumerate(
    [
        ("Ask each time", "건별 승인"),
        ("Automatic approval", "자동 승인"),
        ("Pause construction", "건설 중지"),
    ]
):
    rows.append(nav("Active · " + en, "현재 · " + kr, desk, match(mode, i)))
    item = line_action("Switch to " + en, "전환 · " + kr, desk, user, setstock(mode, i))
    item["uniques"].insert(0, "Unavailable " + match(mode, i))
    rows.append(item)
rows += (
    series(build_wait, 8, parent=desk)
    + series(cool, 16, parent=desk)
    + series("Investment Total", 30, parent=desk)
)
for j, shop in enumerate(shops):
    rows.append(
        nav(
            "Last project · " + shop,
            "최근 준공 · " + ko[shop],
            "Ledger Details " + goods[j],
            match(last, j + 1),
        )
    )
rows.append(
    nav(
        "No site · not charged",
        "건설 불가 · 차감 없음",
        desk,
        match("Investment Result", 2),
    )
)
for i, (en, kr) in enumerate(records, 1):
    rows.append(
        nav(
            "Last incident · " + en,
            "최근 사건 · " + kr,
            desk,
            match("Investor Record", i),
        )
    )
page(
    desk,
    "Private investment",
    "민간 투자",
    rows,
    home,
    "Classical era, 200 capital, unmet demand, spare workers and inputs. One facility per eight turns, cost 60 or 50 with an Investment Office. Automatic approval also allows a 20-capital line if no new site qualifies. Switching affects future bids, not logistics.",
    "고전 시대부터 민간 자본 200 이상, 수요 미충족, 여유 인력과 원료가 있으면 8턴마다 최대 한 곳을 건설합니다. 준공 시 60(투자 위임소 50) 차감. 자동 승인 시 신설 후보가 없으면 20으로 증설합니다. 전환은 추후 공장 제안에 적용되며 공동 물류망과 별개입니다.",
)
options(home).insert(-1, nav("Private investment", "민간 투자", desk))
