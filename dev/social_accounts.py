"""Fiscal cash flows, household occupations and constituencies."""


def social_accounts():
    fiscal = "Ledger Fiscal"
    social = "Ledger Society"
    foreign = "Ledger External"
    for page_id, en, kr in [
        (fiscal, "Treasury and credit", "재정과 신용"),
        (social, "Employment and politics", "고용과 정치"),
        (foreign, "External accounts", "대외 거래"),
    ]:
        link("Ledger Outlook", en, kr, page_id)
    metric(
        "Capacity",
        "행정력",
        f"6+3*{b('Household Census')}+4*{b('Economic Observatory')}+3*{b('Legislative Hall')}+2*{b('Courthouse')}",
    )
    metric(
        "Bureaucracy",
        "행정 수요",
        f"[Cities]+floor([Domestic Population]/10)+[Group Count]+[Cities]*({law('Public Schools Act')}+{law('Universal Welfare')}+{law('National Health Service')})",
    )
    metric("Overload", "행정 과부하", "max(0,[Bureaucracy]-[Capacity])")
    effects(high("Overload", 0), Gold=-3)
    effects(high("Overload", 5), Gold=-4)
    stock("Bond Term", "잔여 상환 턴")
    stock("Debt Service", "턴당 상환금")
    metric(
        "Credit Score",
        "국가 신용",
        "max(0,min(100,40+floor([Business Confidence]/2)-2*[Overload]-10*[Insolvent Turns]-[Debt Service]-15*min(1,[Depression Turns])))",
    )
    fiscal_rows = series("Bond Term", 30, parent=fiscal)
    for k in [
        "Debt Service",
        "Capacity",
        "Bureaucracy",
        "Overload",
        "Tax Receipts",
        "Credit Score",
    ]:
        fiscal_rows += bands(
            k,
            [0, 1, 5, 10, 11, 12, 18, 19, 22, 23, 30, 40, 50, 60, 70, 80, 90, 100],
            fiscal,
        )
    for principal, service, turns, credit in [
        (100, 11, 10, 20),
        (300, 18, 20, 40),
        (500, 22, 30, 60),
    ]:
        fiscal_rows.append(
            line_action(
                f"Borrow {principal} gold · {service} × {turns}",
                f"국채 {principal}금 발행 · 매턴 {service}금씩 {turns}턴",
                fiscal,
                require(
                    low("Bond Term", 1),
                    high("Credit Score", credit - 1),
                    high("Era number", 0),
                ),
                f"Gain [{principal}] [Gold]",
                setstock("Bond Term", turns),
                setstock("Debt Service", service),
            )
        )
        rules.append(
            f"Gain [-{service}] [Gold] <upon turn start> "
            + require(high("Bond Term", 0), match("Debt Service", service))
            + " <hidden from users>"
        )
    assign("Bond Term", "max(0,[Bond Term]-1)")
    assign("Debt Service", "[Debt Service]*min(1,[Bond Term])")
    page(
        fiscal,
        "Treasury and credit",
        "재정과 신용",
        fiscal_rows,
        "Ledger Outlook",
        "One bond from Classical. Credit 20, 40 or 60. Excess load cuts gold. Build census, observatory, courthouse or hall.",
        "고전 시대부터 국채 1건만 가능. 신용 20·40·60 필요. 과부하 시 금 −3%, 6 이상 추가 −4%. 인구 조사국·관측소·법원·의사당으로 완화합니다.",
    )
    # Allocate actual labor units once. Unassigned workers include job seekers.
    metric("Employed", "취업 인력", "min([Workforce],[Labor Demand])")
    remaining = "[Employed]"
    jobs = []
    wages = []
    for key, kr, estimate, rate in [
        ("Managers", "기업 관리직 인력", "[Company Jobs]-[Labor Savings]", 4),
        ("Farm Labor", "농업 인력", "ceil([Foodstuffs Load]/4)", 1),
        (
            "Technicians",
            "기술직 인력",
            "ceil(([Computing Equipment Load]+[Consumer Electronics Load]+[Machinery Parts Load]+[Electric Power Load])/4)",
            3,
        ),
        ("Plant Labor", "기타 생산직 인력", "[Employed]", 2),
    ]:
        metric(key, kr, f"min({remaining},max(0,{estimate}))")
        remaining += "-[" + key + "]"
        jobs.append(key)
        wages.append(f"{rate}*[{key}]")
    metric(
        "Wage Index",
        "평균 임금 지수",
        "floor(50*(" + "+".join(wages) + ")/max(1,[Employed]))",
    )
    metric(
        "Purchasing Power",
        "실질 구매력",
        "floor(200*[Wage Index]/max(1,[Foodstuffs Price]+[Clothing Price]))",
    )
    assign(
        "Wage Orders",
        "min(3,floor([Employed]/12))*"
        + yes("[Purchasing Power]-99")
        + "*"
        + yes("[Company Count]")
        + "*"
        + techflag("Guilds"),
    )
    srows = []
    for k in jobs + ["Spare Labor", "Wage Index", "Purchasing Power", "Wage Orders"]:
        srows += bands(
            k, [0, 1, 2, 3, 4, 6, 10, 20, 40, 60, 80, 100, 120, 150, 200], social
        )
    dissent = []
    support = []
    for en, kr, power, favor, oppose in [
        ("Landowners", "지주", "[Upper Households]", "Agrarian Economy", "Land Levy"),
        (
            "Industrialists",
            "산업가",
            "[Company Influence]",
            "Group Incentives",
            "Mandatory Divestiture",
        ),
        (
            "Trade Unions",
            "노동조합",
            "[Plant Labor]",
            "Limited Hours",
            "Factory Discipline",
        ),
        (
            "Scholars",
            "지식인",
            "[Technicians]+" + b("University"),
            "Public Schools Act",
            "Factory Discipline",
        ),
        (
            "Officers",
            "장교단",
            "[Wartime]*5+[Ground Requisitions]",
            "Mass Mobilization",
            "Limited Hours",
        ),
        ("Farmers", "농민", "[Farm Labor]", "Poor Relief", "Heavy Taxation"),
        ("Officials", "관료", "[Bureaucracy]", "State Intervention", "Laissez Faire"),
        (
            "Merchants",
            "상인",
            "[Foreign Partners]+" + b("Market"),
            "Open Markets",
            "Closed Markets",
        ),
    ]:
        metric(en + " Strength", kr + " 영향력", f"min(10,{power})")
        metric(
            en + " Opinion",
            kr + " 입장",
            yes("[" + en + " Strength]")
            + "*(2+"
            + law(favor)
            + "-"
            + law(oppose)
            + ")",
        )
        for idx, (a, z) in enumerate(
            [("Opposed", "반대"), ("Neutral", "중립"), ("Support", "지지")], 1
        ):
            srows.append(
                nav(
                    en + " · " + a + " · " + favor + " / " + oppose,
                    kr + " · " + z + " · " + ko[favor] + " / " + ko[oppose],
                    social,
                    match(en + " Opinion", idx),
                )
            )
        dissent.append(isval(en + " Opinion", 1) + "*[" + en + " Strength]")
        support.append(isval(en + " Opinion", 3) + "*[" + en + " Strength]")
    metric("Dissent", "반대 세력", "+".join(dissent))
    metric("Coalition", "지지 세력", "+".join(support))
    effects(high("Dissent", 9), Culture=-4)
    effects(high("Coalition", 9), Culture=4)
    assign("Social Unrest", "min(100,[Social Unrest]+1)", high("Dissent", 14))
    for k in ["Dissent", "Coalition"]:
        srows += bands(k, [0, 1, 5, 10, 15, 20, 30, 40, 50], social)
    page(
        social,
        "Employment and politics",
        "고용과 정치",
        srows,
        "Ledger Outlook",
        "Labor units, not population. Each group lists favored then opposed law. Strength 10 changes culture by 4%, opposition 15 adds unrest.",
        "취업자 단위는 노동력입니다. 각 집단의 선호법 / 반대법 순. 지지·반대 영향력 합계 10부터 문화 ±4%, 반대 15부터 불만 +1.",
    )
    for key, kr, term in [
        ("Export Value", "수출 평가액", "Exports"),
        ("Import Value", "수입 평가액", "Net Imports"),
    ]:
        metric(
            key,
            kr,
            "floor((" + "+".join(f"[{x} {term}]*[{x} Price]" for x in goods) + ")/100)",
        )
    assign("Export Value", "[Export Value]+[Craft Revenue]+[Charter Receipts]")
    assign("Import Value", "[Import Value]+[Craft Spending]")
    metric("Trade Surplus", "무역 흑자", "max(0,[Export Value]-[Import Value])")
    metric("Trade Gap", "무역 적자", "max(0,[Import Value]-[Export Value])")
    metric(
        "Import Exposure",
        "수입 의존도",
        "min(100,floor(100*[Import Value]/max(1,[Import Value]+[Real GDP])))",
    )
    metric(
        "External Shock",
        "대외 충격",
        yes("[Last Partners]-[Foreign Partners]")
        + "*"
        + yes("[Last Exposure]+10*[Foreign Risk]-14"),
    )
    metric("Last Partners", "직전 교역 상대", "[Foreign Partners]")
    metric("Last Exposure", "직전 수입 의존도", "[Import Exposure]")
    effects(high("External Shock", 0), Gold=-8)
    frows = []
    for k in [
        "Export Value",
        "Import Value",
        "Trade Surplus",
        "Trade Gap",
        "Import Exposure",
        "Foreign Risk",
        "External Shock",
    ]:
        frows += bands(
            k, [0, 1, 2, 3, 4, 5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 500], foreign
        )
    page(
        foreign,
        "External accounts",
        "대외 거래",
        frows,
        "Ledger Outlook",
        "Domestic prices value net quantities per good. No extra gold transfer. Losing partners while exposed costs 8% gold.",
        "상품별 순거래량을 국내 가격으로 환산한 지표입니다. 실제 금 결제는 외교 거래에 따릅니다. 의존도가 높을 때 개방 국경 감소 시 금 −8%.",
    )
    for key, kr, src, lag in [
        ("GDP Change", "전 턴 대비 GDP", "Real GDP", "GDP Lag 1"),
        (
            "Welfare Change",
            "전 턴 대비 생활 수준",
            "Standard of Living",
            "Last Welfare",
        ),
    ]:
        metric(key, kr, f"max(0,10000+[{src}]-[{lag}])")
        options("Ledger Outlook")[-2:-2] = bands(
            key,
            [0, 9900, 9990, 9999, 10000, 10001, 10002, 10011, 10101],
            "Ledger Outlook",
            10000,
        )
    metric("Last Welfare", "직전 생활 수준", "[Standard of Living]")
    for grade, guard in [
        ("A", high("Economic Progress", 89)),
        ("B", between("Economic Progress", 60, 89)),
        ("C", between("Economic Progress", 30, 59)),
        ("D", low("Economic Progress", 30)),
    ]:
        options("Ledger Outlook").insert(
            -2,
            nav(
                "Victory grade " + grade,
                "경제 승리 진척도 " + grade,
                "Ledger Outlook",
                guard,
            ),
        )
    # Corporate incidents share the investor event slot and cooldown.
    for en, kr, cond, a, ka, ops, z, kz, alt in [
        (
            "Industrial strike",
            "대기업 파업",
            require(high("Company Count", 0), high("Social Unrest", 59)),
            "Negotiate · production −5% for 5 turns, unrest −10",
            "교섭 · 5턴 생산력 −5%, 불만 −10",
            [limited("Production", -5, 5), unrest(-10)],
            "Hold out · confidence −8",
            "버티기 · 신뢰 −8",
            [trust(-8)],
        ),
        (
            "Cartel inquiry",
            "담합 조사",
            high("Dominant Firms", 0),
            "Investigate · gold −5% for 6 turns, speculation −10",
            "조사 · 6턴 금 −5%, 투기 −10",
            [limited("Gold", -5, 6), heat(-10)],
            "Settle · unrest +5",
            "합의 · 불만 +5",
            [unrest(5)],
        ),
        (
            "Refinancing crisis",
            "그룹 차환 위기",
            require(high("Group Count", 0), high("Speculation", 69)),
            "Guarantee · gold −10% for 8 turns, confidence +5",
            "보증 · 8턴 금 −10%, 신뢰 +5",
            [limited("Gold", -10, 8), trust(5), heat(-10)],
            "Refuse · credit stress for 5 turns",
            "거부 · 신용 경색 5턴",
            [setstock("Credit Stress", 5), trust(-8)],
        ),
    ]:
        menu(
            en,
            kr,
            en,
            kr,
            [
                deal(a, ka, *ops, setstock(cool, 16)),
                deal(z, kz, *alt, setstock(cool, 16)),
            ],
        )
        options("Investor Dispatch").insert(
            4, act(require(cond, low(cool, 1)), invoke(en))
        )


social_accounts()
