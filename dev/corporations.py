"""National corporations. Compile sector-local accounts, then settle aggregate flows."""


def bands(key, limits, parent, offset=0):
    out = []
    for a, z in zip(limits, limits[1:] + [None]):
        txt = str(a - offset) + (
            "+" if z is None else ("" if z == a + 1 else "…" + str(z - 1 - offset))
        )
        out.append(
            nav(
                key + " · " + txt,
                ko[key] + " · " + txt,
                parent,
                high(key, a - 1) if z is None else between(key, a, z - 1),
            )
        )
    return out


def install_companies():
    hub = "Ledger Companies"
    link(home, "Companies and capital", "기업과 자본", hub)
    owners = [
        ("Small businesses", "중소기업"),
        ("Private", "민영"),
        ("State", "국영"),
        ("Joint", "민관 합작"),
        ("Cooperative", "협동조합"),
        ("Foreign", "외자"),
    ]
    sectors = [
        (0, 10),
        (19,),
        (2, 4),
        (1, 8),
        (5,),
        (11, 3),
        (6, 21),
        (9,),
        (20,),
        (13,),
        (14,),
        (16, 17),
        (15,),
        (12,),
        (18,),
        (23, 22),
        (7,),
    ]
    # The last two firms use retail and banking sites, with returns linked to domestic trade and credit.
    brands = {
        1: [
            (16, "Samsung Electronics", "삼성전자"),
            (14, "Hyundai Motor", "현대자동차"),
            (5, "POSCO", "포스코"),
        ],
        2: [(11, "Mitsubishi", "미쓰비시"), (14, "Toyota", "도요타")],
        3: [(13, "State Grid", "국가전망")],
        7: [(23, "East India Company", "동인도 회사")],
        8: [(14, "Renault", "르노")],
        9: [(5, "Krupp", "크루프"), (16, "Siemens", "지멘스")],
        10: [(23, "VOC", "네덜란드 동인도 회사")],
        13: [(14, "Volvo", "볼보")],
        25: [(14, "Ford", "포드"), (20, "Standard Oil", "스탠더드 오일")],
        30: [(20, "Gazprom", "가스프롬")],
    }
    for n, (code, local, era, primary, *rest) in enumerate(nations, 1):
        if n not in brands:
            sector = next(q[0] for q in sectors if int(primary) in q)
            brands[n] = [(sector, code + " Development Union", local + " 산업개발연합")]
    for key, kr in [
        ("Company Count", "대기업 수"),
        ("Group Count", "기업집단 수"),
        ("Company Jobs", "기업 관리직"),
        ("Labor Savings", "자동화 절감 인력"),
        ("Robot Power", "자동화 전력 주문"),
        ("Wage Orders", "임금 소비 주문"),
        ("Corporate Research", "생산 방식"),
        ("Corporate Mandate", "기업 투자 방침"),
        ("Last Failure", "최근 파산 업종"),
    ]:
        stock(key, kr)
    metric("Tax Rate", "법인세율", "max(0,10*([Profit Tax Statute]-1))")
    metric(
        "Equity Access",
        "외자 진입",
        yes("[Foreign Equity Statute]-1")
        + "*"
        + yes("[Foreign Partners]-" + law("Screened Investment"))
        + "*"
        + yes("[Trade Exposure]"),
    )
    metric(
        "Automation Ready",
        "자동화 가능",
        isval("Corporate Research", 1)
        + "*"
        + yes("[Electric Power Supply]-[Electric Power Demand]+1")
        + "*"
        + yes("[Electric Power Supply]"),
    )
    index = series("Company Count", 5, parent=hub) + series(
        "Group Count", 3, parent=hub
    )
    director = [
        ("Manual control", "수동 운영"),
        ("Follow returns", "수익 우선"),
        ("Balance inventory", "수급 균형"),
        ("Full employment", "완전 고용"),
        ("Maximum output", "최대 생산"),
    ]
    for x, kr in zip(goods, labels):
        p = "Ledger Schedule " + x
        child = "Ledger Director " + x
        link(p, "Automatic schedules", "자동 가동 방침", child)
        page(
            child,
            x + " director",
            kr + " 자동 운영",
            switch(child, x + " Director", director),
            p,
            "Uses previous settlement. Manual retains the last rate.",
            "직전 결산 기준입니다. 수동 복귀 시 마지막 가동률을 유지합니다.",
        )
    settings = "Ledger Corporate Policy"
    index.append(nav("Reinvestment and automation", "재투자와 자동화", settings))
    page(
        settings,
        "Corporate investment",
        "기업 투자",
        switch(
            settings,
            "Corporate Mandate",
            [("Reinvest profits", "이익 재투자"), ("Retain cash", "유보금 축적")],
        )
        + [
            line_action(
                "Use manual processes",
                "일반 공정 적용",
                settings,
                user,
                setstock("Corporate Research", 0),
            ),
            line_action(
                "Enable automation",
                "자동화 적용",
                settings,
                high(techflag("Computers"), 0),
                setstock("Corporate Research", 1),
            ),
        ],
        hub,
        "Computers unlock automation. Each operating automated firm saves one job and orders one power.",
        "컴퓨터 연구 후 자동화 가능. 가동 기업당 관리직 1명 절감, 전력 1 추가 주문. 전력이 부족하면 중지됩니다.",
    )
    for idx, (en, kr) in enumerate(
        [("Ordinary process", "일반 공정"), ("Automation requested", "자동화 요청")]
    ):
        options(settings).insert(
            0,
            nav(
                "Active · " + en,
                "현재 · " + kr,
                settings,
                match("Corporate Research", idx),
            ),
        )
    totals = {
        k: []
        for k in [
            "Company Count",
            "Group Count",
            "Company Jobs",
            "Labor Savings",
            "Tax Receipts",
            "Dominant Firms",
            "Worker Dividends",
            "Company Influence",
            "Foreign Risk",
        ]
    }
    proposals = []
    incidents = []
    metric(
        "Industrial Champions",
        "대기업 유산 효과",
        isval("Legacy Choice", 1) + "*" + yes("[National Stage]-1"),
    )
    for num, group in enumerate(sectors, 1):
        j = group[0]
        x = goods[j]
        title, local = {23: ("Trade", "무역"), 7: ("Finance", "금융")}.get(
            j, (x, labels[j])
        )
        p = "Ledger Firm " + title
        site = {23: "Market", 7: "Bank"}.get(j, shops[j])
        name = title + " Corporation"
        label = local + " 기업"
        index.append(nav(name, label, p))

        def key(k):
            return title + " Firm " + k

        def ref(k):
            return "[" + key(k) + "]"

        def field(k, txt, expr=None):
            stock(key(k), local + " " + txt)
            if expr is not None:
                assign(key(k), expr, "" if k == "Sites" else active)

        for k, txt in [
            ("Owner", "소유"),
            ("Funds", "자기자본"),
            ("Group", "계열 보유"),
            ("Patent", "특허"),
            ("Distress", "적자 기간"),
            ("Listed", "상장"),
            ("Overseas", "해외 지사"),
        ]:
            field(k, txt)
        active = high(key("Owner"), 0)
        live = yes(ref("Owner"))
        funds = ref("Funds")
        grp = ref("Group")
        field("Sites", "시설 수", b(site))
        running = (
            yes(ref("Sites"))
            if j in (7, 23)
            else yes("[" + x + " Load]") + "*" + yes("[" + x + " Output]")
        )
        field(
            "Operating",
            "가동",
            live + "*" + running + "*" + yes("5-" + ref("Distress")),
        )
        op = ref("Operating")
        assign(key("Group"), grp + "*(1-" + law("Mandatory Divestiture") + ")", active)
        field(
            "Scale",
            "기업 규모",
            live
            + f"*(1+{yes(funds+'-99')}+{yes(funds+'-299')}*{yes(ref('Sites'))}+{yes(funds+'-699')}*{yes(ref('Sites'))}*{techflag('Industrialization')}+{yes(funds+'-1499')}*{yes(ref('Sites'))}*{techflag('Industrialization')}*{ref('Overseas')}*{yes('[Foreign Partners]')})",
        )
        size = ref("Scale")
        special = []
        rows = []
        for n, items in brands.items():
            for sector, en, kr in items:
                if sector != j:
                    continue
                guard = require(
                    active, match("National Identity", n), high("National Stage", 1)
                )
                special.append(isval("National Identity", n))
                rows.append(
                    nav(en + " · national franchise", kr + " · 대표 기업", p, guard)
                )
        field(
            "Franchise",
            "대표 기업",
            yes("[National Stage]-1") + "*(" + ("+".join(special) or "0") + ")",
        )
        field(
            "Share",
            "시장 점유율",
            f"{op}*min(90-25*{law('Merger Review')}-40*{law('Competition Act')}-50*{law('Mandatory Divestiture')},10+10*{size}+20*{grp}+10*{law('Unrestricted Mergers')})",
        )
        field("Jobs", "관리 인력", f"{op}*(1+{grp}+{yes(size+'-2')})")
        field("Automation", "자동화", op + "*[Automation Ready]")
        # Profit is encoded with an offset so losses never become negative stockpiles.
        ret = {
            7: "2*[Business Confidence]+10-2*[Credit Stress]",
            23: "90+10*min(6,[Foreign Partners])*[Trade Exposure]",
        }.get(j, "[" + x + " Return]")
        fav = "+".join(
            isval(key("Owner"), n) + "*" + law(a)
            for n, a in enumerate(
                [
                    "Private Enterprise",
                    "Public Corporations",
                    "Joint Stock Companies",
                    "Worker Ownership",
                    "Investment Incentives",
                ],
                1,
            )
        )
        field(
            "Margin",
            "세전 손익",
            f"50+{live}*max(-40,min(60,-15+{op}*(15+floor((({ret})-90)/4)+2*{ref('Patent')}+{ref('Franchise')}*(3+2*[Industrial Champions])+4*({fav})+2*(1-{grp})*{law('Family Firms')}+{grp}*(3+5*{law('Group Incentives')})+4*{ref('Overseas')}*{yes('[Foreign Partners]')}+2*{ref('Automation')})-8*{yes('[Depression Turns]')}-5*{isval(key('Owner'),5)}*{yes('1-[Equity Access]')}))",
        )
        margin = ref("Margin")
        field("Tax", "세액", f"floor(max(0,{margin}-50)*[Tax Rate]/100)")
        assign(
            key("Funds"), f"min(9999,max(0,{funds}+{margin}-50-{ref('Tax')}))", active
        )
        assign(
            key("Distress"), f"min(6,({ref('Distress')}+1)*{yes('50-'+margin)})", active
        )
        # Supply bonus only applies to working lines and never substitutes missing inputs.
        for k in group:
            assign(
                goods[k] + " Productivity",
                f"{op}*(3*{size}+4*{ref('Patent')}+4*{grp}+5*{ref('Automation')}+3*{ref('Franchise')})",
                active,
            )
        for k, expr in zip(
            totals,
            [
                live,
                grp,
                ref("Jobs"),
                ref("Automation"),
                ref("Tax"),
                yes(ref("Share") + "-69"),
                op + "*" + isval(key("Owner"), 4),
                size + "+2*" + grp,
                op + "*" + isval(key("Owner"), 5),
            ],
        ):
            totals[k].append(expr)

        def wipe():
            return (
                [
                    setstock("Group Count", f"max(0,[Group Count]-{grp})"),
                    plus("Company Count", -1),
                ]
                + [
                    setstock(key(k), 0)
                    for k in (
                        "Group",
                        "Owner",
                        "Funds",
                        "Distress",
                        "Patent",
                        "Listed",
                        "Overseas",
                        "Scale",
                        "Jobs",
                        "Share",
                        "Margin",
                        "Tax",
                        "Operating",
                        "Automation",
                    )
                ]
                + [setstock(goods[k] + " Productivity", 0) for k in group]
            )

        def qualify(n):
            return require(
                low(key("Owner"), 1),
                low("Company Count", 5),
                high(key("Sites"), 0),
                high("Era number", 2),
                [
                    require(high(capital, 149), high("Business Confidence", 49)),
                    high("Gold", 199),
                    require(high("Gold", 99), high(capital, 49)),
                    high(capital, 79),
                    high("Equity Access", 0),
                ][n - 1],
            )

        def found(n):
            return [
                ["Instantly consumes [100] [Private Capital]"],
                ["Gain [-200] [Gold]"],
                ["Gain [-100] [Gold]", "Instantly consumes [50] [Private Capital]"],
                ["Instantly consumes [80] [Private Capital]"],
                [heat(5)],
            ][n - 1] + [
                setstock(key("Funds"), [100, 100, 100, 80, 100][n - 1]),
                setstock(key("Owner"), n),
                setstock(key("Margin"), 50),
                setstock(key("Scale"), 1 if n == 4 else 2),
                plus("Company Count", 1),
            ]

        for n, (en, kr) in enumerate(owners):
            rows.append(
                nav("Ownership · " + en, "소유 · " + kr, p, match(key("Owner"), n))
            )
            if n:
                fee = ["100 PC", "200 G", "50 PC + 100 G", "80 PC", "risk +5"][n - 1]
                rows.append(
                    line_action(
                        "Found · " + en + " · " + fee,
                        kr
                        + " 설립 · "
                        + fee.replace("PC", "민간 자본")
                        .replace("G", "금")
                        .replace("risk", "투기"),
                        p,
                        qualify(n),
                        *found(n),
                    )
                )
        rows.append(
            nav(
                "All five places are occupied",
                "대기업 5개 한도 도달",
                p,
                require(low(key("Owner"), 1), high("Company Count", 4)),
            )
        )
        rows.append(
            nav(
                "Requires " + site,
                "필요 시설 · "
                + ko.get(site, {"Bank": "은행", "Market": "시장"}.get(site, site)),
                p,
                low(key("Sites"), 1),
            )
        )
        for k, limits in [
            ("Scale", list(range(1, 6))),
            ("Funds", [0, 30, 50, 80, 100, 150, 200, 300, 500, 700, 1000, 1500, 2000]),
            ("Margin", [10, 35, 50, 51, 60, 70, 90]),
            ("Tax", [0, 1, 5, 10, 20]),
            ("Share", list(range(0, 91, 10))),
            ("Jobs", [0, 1, 2, 3]),
            ("Distress", list(range(0, 7))),
        ]:
            rows.extend(
                gated(row, active)
                for row in bands(key(k), limits, p, 50 if k == "Margin" else 0)
            )
        rows.append(
            nav(
                "Operations suspended",
                "조업 중단",
                p,
                require(active, low(key("Operating"), 1)),
            )
        )
        for k, kr in [
            ("Group", "기업집단"),
            ("Patent", "특허 공정"),
            ("Listed", "상장사"),
            ("Overseas", "해외 지사"),
            ("Automation", "자동화"),
        ]:
            rows.append(nav("Status · " + k, "상태 · " + kr, p, high(key(k), 0)))

        def action(en, kr, guard, *ops):
            rows.append(line_action(en, kr, p, require(active, guard), *ops))

        action(
            "Inject 100 gold for 50 equity",
            "국고 100 투자 · 자본 +50",
            require(high("Gold", 99), low(key("Funds"), 9950)),
            "Gain [-100] [Gold]",
            plus(key("Funds"), 50, 9999),
        )
        action(
            "Rescue for 150 gold",
            "구제 금융 150금 · 자본 +80 및 적자 초기화",
            require(high("Gold", 149), high(key("Distress"), 1)),
            "Gain [-150] [Gold]",
            plus(key("Funds"), 80, 9999),
            setstock(key("Distress"), 0),
            heat(4),
        )
        for n in (1, 3, 4, 5):
            action(
                "Nationalize for 200 gold",
                "국유화 · 200금",
                require(match(key("Owner"), n), high("Gold", 199)),
                "Gain [-200] [Gold]",
                setstock(key("Owner"), 2),
            )
        action(
            "Privatize for 80 private capital",
            "민영화 · 민간 자본 80 → 국고 80금",
            require(match(key("Owner"), 2), high(capital, 79)),
            "Instantly consumes [80] [Private Capital]",
            "Gain [80] [Gold]",
            setstock(key("Owner"), 1),
        )
        action(
            "Acquire supplier for 200 equity",
            "협력사 인수 · 자기자본 200으로 그룹 결성",
            require(
                low(key("Group"), 1),
                low("Group Count", 3),
                low("Market Competition Statute", 5),
                high(key("Funds"), 299),
            ),
            plus(key("Funds"), -200, 9999),
            setstock(key("Group"), 1),
            plus("Group Count", 1),
        )
        action(
            "Divest subsidiary",
            "계열사 분리",
            high(key("Group"), 0),
            setstock(key("Group"), 0),
            plus("Group Count", -1),
        )
        exit_page = "Liquidation of " + title
        rows.append(nav("Review liquidation", "청산 검토", exit_page, active))
        page(
            exit_page,
            "Liquidation of " + title,
            local + " 기업 청산",
            [
                line_action(
                    "Dissolve without refund",
                    "청산 확정 · 환급 없음",
                    p,
                    active,
                    *wipe(),
                )
            ],
            p,
            "All equity and corporate privileges will be lost. Buildings and lines remain.",
            "자기자본과 특허·계열사·해외 지사가 소멸합니다. 기존 시설과 라인은 유지됩니다.",
        )
        page(
            p,
            name,
            label,
            rows,
            hub,
            "Renaissance, facility and free slot required. Private needs 150 capital and 50 confidence. Foreign needs admission. Accounts settle next turn.",
            "르네상스부터 시설과 빈자리 필요. 민영은 민간 자본 150·신뢰 50, 외자는 투자 허가 필요. 결산은 다음 턴에 반영됩니다.",
        )
        offer = "Found " + name
        guard = require(
            qualify(1),
            high("Market Age", 24),
            high(x + " Return", 129),
            low(cool, 1),
            low(mode, 2),
        )
        if j not in (7, 23):
            menu(
                offer,
                label + " 설립 제안",
                "Invest 100 private capital in " + name + "?",
                label + "에 민간 자본 100을 투자하시겠습니까?",
                [
                    deal(
                        "Accept investment",
                        "투자 승인",
                        *found(1),
                        setstock(cool, 16),
                        guard=qualify(1),
                    ),
                    deal("Defer investment", "투자 보류", setstock(cool, 12)),
                ],
            )
            proposals.append(act(guard, invoke(offer)))
        close = "Close " + name
        silent(
            close,
            [
                act(
                    require(active, high(key("Distress"), 4), low(key("Funds"), 1)),
                    setstock("Last Failure", num),
                    unrest(4),
                    trust(-5),
                    *wipe(),
                )
            ],
        )
        rules.append(
            invoke(
                close,
                require(
                    "<upon turn end>",
                    active,
                    high(key("Distress"), 4),
                    low(key("Funds"), 1),
                ),
            )
        )
        # Optional investment never draws from household private capital.
        if j not in (7, 23):
            expand = "Reinvest " + name
            gate = require(
                active,
                match("Corporate Mandate", 0),
                high(key("Funds"), 179),
                high(key("Margin"), 59),
                high(x + " Open Slots", 0),
                high(x + " Shortfall", 0),
                high(techflag("Industrialization"), 0),
                constraints(j),
            )
            silent(
                expand,
                [
                    act(
                        gate,
                        plus(key("Funds"), -40, 9999),
                        plus(x + " Shifts", 1, 999),
                        plus(x + " Open Slots", -1, 999),
                        *reserve(j),
                    )
                ],
            )
            rules.append(invoke(expand, require("<upon turn end>", gate)))
        for kind, kr, condition, accept, other in [
            (
                "Patent",
                "공정 특허",
                require(
                    low(key("Patent"), 1),
                    high(key("Funds"), 159),
                    high(key("Margin"), 54),
                ),
                [plus(key("Funds"), -60, 9999), setstock(key("Patent"), 1)],
                [trust(1)],
            ),
            (
                "IPO",
                "기업 공개",
                require(
                    match(key("Owner"), 1),
                    high(key("Funds"), 299),
                    low(key("Listed"), 1),
                    high(capital, 49),
                ),
                [
                    "Instantly consumes [50] [Private Capital]",
                    plus(key("Funds"), 50, 9999),
                    setstock(key("Listed"), 1),
                    heat(3),
                ],
                [heat(-2)],
            ),
            (
                "Expansion",
                "해외 진출",
                require(
                    high(key("Funds"), 699),
                    high("Foreign Partners", 0),
                    high("Trade Exposure", 0),
                    low(key("Overseas"), 1),
                ),
                [plus(key("Funds"), -100, 9999), setstock(key("Overseas"), 1)],
                [trust(2)],
            ),
            (
                "Insolvency",
                "유동성 위기",
                require(high(key("Distress"), 2), low(key("Funds"), 51)),
                [
                    plus(key("Funds"), 80, 9999),
                    setstock(key("Distress"), 0),
                    "Gain [-150] [Gold]",
                    heat(4),
                ],
                [unrest(2), *wipe()],
            ),
        ]:
            event = kind + " at " + name
            desc, desc_kr = {
                "Patent": (
                    "Spend 60 equity on productivity or gain 1 confidence",
                    "자기자본 60으로 생산성 개선 또는 신뢰 +1",
                ),
                "IPO": (
                    "Move 50 private capital to equity and add 3 speculation or reduce speculation by 2",
                    "민간 자본 50을 이전하고 투기 +3 또는 투기 −2",
                ),
                "Expansion": (
                    "Spend 100 equity for overseas returns or gain 2 confidence",
                    "자기자본 100으로 해외 지사 설립 또는 신뢰 +2",
                ),
                "Insolvency": (
                    "Rescue for 150 gold or liquidate with 2 unrest",
                    "150금으로 구제 또는 청산 후 불만 +2",
                ),
            }[kind]
            menu(
                event,
                label + " · " + kr,
                desc,
                desc_kr,
                [
                    deal(
                        "Approve plan",
                        "계획 승인",
                        *accept,
                        setstock(cool, 12),
                        guard=require(
                            active,
                            condition,
                            high("Gold", 149) if kind == "Insolvency" else "",
                        ),
                    ),
                    deal(
                        "Liquidate" if kind == "Insolvency" else "Decline plan",
                        "청산" if kind == "Insolvency" else "계획 거절",
                        *other,
                        setstock(cool, 12),
                    ),
                ],
            )
            incidents.append(
                act(require(active, condition, low(cool, 1)), invoke(event))
            )
    for k, kr in [
        ("Tax Receipts", "법인세 수입"),
        ("Dominant Firms", "독점 기업"),
        ("Worker Dividends", "조합 배당"),
        ("Company Influence", "재계 영향력"),
        ("Foreign Risk", "외자 기업"),
    ]:
        stock(k, kr)
    for keyname, parts in totals.items():
        assign(keyname, "+".join(parts))
    assign(
        "Speculation",
        "min(100,[Speculation]+1)",
        require(
            high("Industrial Champions", 0),
            high("Group Count", 0),
            high("Foreign Risk", 0),
        ),
    )
    assign("Robot Power", "[Labor Savings]")
    assign(
        "Social Unrest",
        "min(100,max(0,[Social Unrest]+[Dominant Firms]-[Worker Dividends]))",
        high("Company Count", 0),
    )
    # Transfer tax receipts exactly once, including non-multiples of ten.
    metric("Tax Clearing", "세금 정산", "[Tax Receipts]")
    pay = []
    for amount in (64, 32, 16, 8, 4, 2, 1):
        test = high("Tax Clearing", amount - 1)
        pay.extend(
            [
                f"Gain [{amount}] [Gold] " + test,
                plus("Tax Clearing", -amount, 200) + " " + test,
            ]
        )
    silent("Pay corporate taxes", [act("", *pay)])
    rules.append(
        invoke(
            "Pay corporate taxes",
            require("<upon turn start>", high("Company Count", 0)),
        )
    )
    options("Investor Dispatch")[4:4] = (
        incidents[3::4] + incidents[2::4] + incidents[1::4] + incidents[::4] + proposals
    )
    for n, (j, *_) in enumerate(sectors, 1):
        title, local = {23: ("Trade", "무역"), 7: ("Finance", "금융")}.get(
            j, (goods[j], labels[j])
        )
        index.append(
            nav(
                "Last failure · " + title,
                "최근 파산 · " + local,
                hub,
                match("Last Failure", n),
            )
        )
    page(
        hub,
        "Companies and capital",
        "기업과 자본",
        index,
        home,
        "Five national firms, three groups. Sectors without one retain small businesses.",
        "대기업 최대 5개, 그룹 최대 3개. 대기업이 없는 업종은 중소기업이 담당합니다.",
    )


install_companies()
exec(Path(__file__).with_name("social_accounts.py").read_text(encoding="utf-8"))
