"""Rolling three-slot clearing house. Triggered by the production ledger.
Two prepaid buyers per good per round. Any number of eligible suppliers
may fill it in game order. Bids store 100 * quantity + gold price.
"""

# Known includes the observing nation. Remove its stock from every quote.
peaceful = "{Major} {Known} {non-[Hostile]}"
openScope = peaceful + " {Open Borders}"
friendlyScope = openScope + " {Friendly}"
access_count = "max(0,[Remaining [" + peaceful + "] Civilizations]-1)"


def exchange():
    rates = [2, 2, 3, 4, 3, 5, 4, 5, 3, 5, 3, 6, 5, 3, 10, 7, 9, 12, 3, 4, 6, 8, 7, 10]
    phase = "Clearing Phase"
    permit = "Exchange Access"
    room = "Freight Space"
    money = "Cash Clearing"
    offer = "Port Offer"
    want = "Port Request"
    pause = "Trade Pause"
    auto = "Port AI"
    floorcash = "Treasury Floor"
    duty = "Border Duty"
    ban = "Export Code"
    mode = " Order Mode"
    priority = " Rush"
    slot = " Order Limit"
    keep = " Home Reserve"
    buy = " Bid Limit"
    sell = " Ask Floor"
    names = [
        ("Clearing Phase", "거래 회차"),
        (permit, "자동 무역 허가"),
        (room, "잔여 처리량"),
        (money, "무역 결제금"),
        (pause, "자동 무역 중지"),
        (auto, "자동 주문 담당"),
        (floorcash, "국고 보호액"),
        (duty, "수입 부담률"),
        (ban, "수출 통제"),
        ("Freight Capacity", "무역 처리 용량"),
        ("Port Budget", "가용 결제액"),
        ("Port Spend", "신규 예치금"),
        ("Port Refund", "주문 환급금"),
        ("Port Income", "판매 대금"),
        ("Port Cost", "입고 원가"),
        ("Port Volume", "입고 수량"),
        ("Port Sales", "출고 수량"),
        ("Port History", "무역 운영 기록"),
        ("Port Fee", "수입 부대비용"),
        ("Port Rate", "실효 수입 부담률"),
        ("Port Block", "전략 물자 통제"),
        ("Port Shock", "수입 중단"),
        ("Port Deficit", "무역 적자 기간"),
        ("Port Boom", "수출 호황 기간"),
        ("Port Cooldown", "무역 사건 대기"),
        ("Previous Cargo", "직전 입고량"),
        ("Port Reserve", "결제 대기금"),
        ("Last Port Income", "직전 판매 대금"),
        ("Last Port Cost", "직전 입고 원가"),
        ("Port Cash Buffer", "거래 예산 보호"),
        ("Transit Rights", "중계 무역권"),
        ("Port Rebate", "수출 장려금"),
        ("Port Bonus", "문명 무역 혜택"),
        ("Export Embargo", "수출 제재 대상"),
        ("Port Levies", "무역 규제 대기"),
        ("Port Ledger Lock", "무역 관리소 대기"),
    ]
    for key, kr in names:
        stock(key, kr)

    def at(k):
        return "[" + k + "]"

    def total(k, scope="Major"):
        return f"[[{k}] resource of [{scope}] Civilizations]"

    def remote(k):
        return f"max(0,{total(k, peaceful)}-[{k}])"

    def gate(k, v):
        return high(k, v - 1)

    def setx(k, expr, *conds):
        return setstock(k, expr) + " " + require(*conds)

    def invoke_if(k, *conds):
        return invoke(k, require(*conds))

    def run(k, ops):
        silent(k, [act("", *ops)])

    def cash(name, sign):
        seq = []
        for n in [2048, 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1]:
            seq.extend(
                [
                    f"Gain [{n*sign}] [Gold] " + gate(money, n),
                    setx(money, f"[{money}]-{n}", gate(money, n)),
                ]
            )
        run(name, seq)

    cash("Port debit", -1)
    cash("Port credit", 1)
    # All turns rotate, including when orders are suspended or the exchange is lost.
    before = [
        setx("Port Ledger Lock", 0),
        setx("Port Levies", "max(0,[Port Levies]-1)"),
        setx(phase, "[turns]-3*floor([turns]/3)"),
        setx(auto, 0),
        setx(auto, 1, "<for [AI player] Civilizations>"),
        setx("Port History", 1, high("[Trade Exchange] Buildings", 0)),
        setx(
            "Port History",
            "max([Port History]," + yes(b("Market") + "*" + techflag("Currency")) + ")",
        ),
    ]
    run(
        "Exchange Cycle",
        before + [invoke_if("Port session", high("Port History", 0))],
    )

    def identity(n):
        return isval("National Identity", n)

    begin = [
        setx("Trade Partners", access_count),
        setx("Port Percent", 50),
        setx(
            "Port Percent", 100, high("Remaining [" + openScope + "] Civilizations", 0)
        ),
        setx(
            "Port Percent",
            125,
            high("Remaining [" + friendlyScope + "] Civilizations", 0),
        ),
        setx("Transit Rights", identity(41)),
        setx("Port Rebate", 0),
        setx(
            "Port Bonus",
            f"4*{identity(36)}+2*{identity(37)}+{identity(42)}*min(10,[Cities])+2*{identity(41)}",
        ),
        setx("Last Port Income", "[Port Income]"),
        setx("Last Port Cost", "[Port Cost]"),
        setx("Previous Cargo", "[Port Volume]"),
        *[
            setx(k, 0)
            for k in [
                "Port Income",
                "Port Cost",
                "Port Refund",
                "Port Fee",
                "Port Spend",
                "Port Volume",
                "Port Sales",
            ]
        ],
        setx(
            "Freight Capacity",
            f"min(96,3*{b('Trade Exchange')}+{b('Market')}+{b('Bank')}+4*{b('Harbor')}+2*{b('Stock Exchange')}+5*{b('Freight Terminal')}+10*{b('World Trade Hall')}+2*[Trade Firm Operating]+2*[Trade Firm Overseas]+3*{b('Shipping District')}+[Port Bonus])",
        ),
        setx(
            "Freight Capacity",
            "min(96,floor(1.25*[Freight Capacity]))",
            match("Trade Law Statute", 3),
        ),
        setx(
            permit,
            f"{yes(b('Trade Exchange')+'+'+b('Market')+'*'+techflag('Currency'))}*(1-[Trade Pause])*{yes('[Trade Exposure]')}*{yes('[Trade Partners]')}",
        ),
        setx(
            "Freight Capacity",
            "floor([Freight Capacity]*(100-min(30,5*[Transit Gap]))/100)",
        ),
        setx(room, "[Freight Capacity]*[Exchange Access]"),
        setx("Port Rate", "min(35,[Border Duty]+20*" + law("Protective Tariffs") + ")"),
        setx("Port Rate", 0, match("Trade Law Statute", 3)),
        setx("Port Rate", "max(0,[Port Rate]-10)", match("National Identity", 37)),
        setx("Port Block", law("Export Licensing")),
        setx("Port Cash Buffer", f"max([Treasury Floor],50*[Port AI])"),
    ]
    seq = [
        0,
        6,
        15,
        19,
        13,
        20,
        12,
        4,
        2,
        5,
        3,
        1,
        9,
        10,
        11,
        18,
        8,
        7,
        14,
        16,
        17,
        21,
        22,
        23,
    ]
    rounds = [[] for _ in range(3)]
    plan = []
    route = []
    for j in seq:
        x = goods[j]
        kr = labels[j]

        def k(s):
            return x + s

        def v(s):
            return at(k(s))

        def change(s, expr, *conds):
            return setx(k(s), expr, *conds)

        for suffix, title in [
            (mode, "거래 방식"),
            (priority, "우선 거래"),
            (slot, "거래 한도"),
            (keep, "국내 여유"),
            (buy, "최고 매입가"),
            (sell, "최저 매도가"),
            (" Last Sale", "직전 출고"),
            (" Customer", "구매국 번호"),
            (" Last Customer", "체결국 번호"),
            (" Listed", "매도 예정"),
            (" Wanted", "매입 예정"),
            (" Incoming", "도착"),
            (" Shipped", "출고"),
            (" Freight", "배정 물량"),
            (" Quote", "국제 기준가"),
            (" Index", "국제 시세"),
            (" Landed", "수입 단가"),
            (" Available Lots", "상대 매도"),
            (" Bidders", "상대 수요"),
            (" Tender", "상대 주문"),
            (" Rate", "체결 제시가"),
            (" Left", "잔여 주문"),
            (" Delay", "입찰 대기"),
            (" Posted", "신규 주문"),
            (" Proceeds", "수출 대금"),
            (" Returned", "미체결 환급"),
            (" Allowance", "거래 상한"),
            (" Guard", "국내 보호량"),
        ]:
            stock(k(suffix), kr + " " + title)
        for p in range(3):
            for field, disp in [
                ("Bid", "매입표"),
                ("Second Bid", "두 번째 매입표"),
                ("Second Cargo", "두 번째 선적표"),
                ("Charge", "예치 단가"),
                ("Cargo", "선적표"),
            ]:
                stock(k(f" {field} {p}"), kr + " " + disp + " " + str(p))
        for field, disp in [
            ("Second Freight", "추가 출고 배정"),
            ("Second Rate", "추가 출고 단가"),
            ("Second Customer", "추가 판매처"),
            ("Second Sale", "추가 판매량"),
            ("In Transit", "미결제 주문량"),
            ("Price Block", "가격 제한 초과"),
            ("Wait Age", "매입 대기"),
            ("Reserve Sale", "재고 출고"),
            ("Past Receipt", "직전 입고"),
        ]:
            stock(k(" " + field), kr + " " + disp)
        for p in range(3):
            prev = (p + 2) % 3
            old = (p + 1) % 3
            for lane in ("", "Second "):
                bid = f" {lane}Bid {old}"
                rate = f" Charge {old}"
                delivery = k(f" {lane}Cargo {prev}")
                collect = "Collect " + lane + x + " " + str(p)
                run(
                    collect,
                    [
                        change(
                            " Incoming",
                            f"min(floor({v(bid)}/100)-100*floor({v(bid)}/10000),{total(delivery)})",
                        ),
                        change(
                            " Returned",
                            f"(floor({v(bid)}/100)-100*floor({v(bid)}/10000)-{v(' Incoming')})*{v(rate)}",
                        ),
                        setx("Port Refund", "[Port Refund]+" + v(" Returned")),
                        setx("Port Cost", f"[Port Cost]+{v(' Incoming')}*{v(rate)}"),
                        setx("Port Volume", "[Port Volume]+" + v(" Incoming")),
                        setx(
                            "Port Fee",
                            f"[Port Fee]+{v(' Incoming')}*({v(rate)}-{v(bid)}+100*floor({v(bid)}/100))",
                        ),
                        setx(
                            "Port Reserve",
                            f"max(0,[Port Reserve]-(floor({v(bid)}/100)-100*floor({v(bid)}/10000))*{v(rate)})",
                        ),
                        change(bid, 0),
                        change(rate, 0),
                    ],
                )
            rounds[p] += [
                change(" Past Receipt", v(" Incoming")),
                change(" Incoming", 0),
                change(" Last Sale", f"max(0,{v(' Shipped')}-{v(' Reserve Sale')})"),
                change(" Last Customer", 0),
                change(" Shipped", 0),
                change(" Proceeds", 0),
                change(" Returned", 0),
                change(
                    " Wait Age",
                    f"min(12,({v(' Wait Age')}+1)*{yes(v(' Wanted'))}*{yes('1-'+v(' Posted'))})",
                ),
                change(" Posted", 0),
                change(" Freight", 0),
                change(" Tender", 0),
                change(" Left", 0),
                change(f" Cargo {old}", 0),
                change(" Second Freight", 0),
                change(" Second Sale", 0),
                change(" Reserve Sale", 0),
                change(f" Second Cargo {old}", 0),
                *[
                    invoke_if(
                        "Collect " + lane + x + " " + str(p),
                        high(k(f" {lane}Bid {old}"), 0),
                    )
                    for lane in ("", "Second ")
                ],
                change(
                    " In Transit",
                    "+".join(
                        f"(floor({v(f' {lane}Bid {prev}')}/100)-100*floor({v(f' {lane}Bid {prev}')}/10000))"
                        for lane in ("", "Second ")
                    ),
                ),
            ]
        normal = isval(k(mode), 1)
        aggressive = isval(k(mode), 2)
        fixed = isval(k(mode), 3)
        balance = isval(k(mode), 7)
        demand_mode = isval(k(mode), 4)
        target = isval(k(mode), 5)
        buy_fixed = isval(k(mode), 6)
        allowed = f"({normal}+{aggressive}+{fixed}+{balance})"
        ops = [
            change(mode, 7, high(auto, 0)),
            change(" Price Block", 0),
            change(
                " Allowance",
                f"max(1,floor(min(16,{v(slot)}+4*{isval(k(slot),0)})*[Port Percent]/100))",
            ),
            change(" Guard", v(keep)),
            change(" Guard", f"{v(keep)}+[{x} Demand]", low(k(mode), 2)),
            change(" Guard", f"{v(keep)}+[{x} Demand]", high(k(mode), 3)),
            change(" Guard", f"{v(keep)}+[{x} Demand]", match(ban, 1)),
            change(
                " Listed",
                f"min({v(' Allowance')},max(0,[{x} Output]-max(0,[{x} Exports]-{v(' Last Sale')})-{v(' Guard')}))*{allowed}*[Exchange Access]",
            ),
            change(
                " Wanted",
                f"min({v(' Allowance')},({demand_mode}+{balance})*max(0,[{x} Shortfall]+{v(' Past Receipt')}+{v(keep)}-[{x} Surplus])+{buy_fixed}*{v(' Allowance')})*[Exchange Access]",
            ),
            change(" Wanted", 0, high(k(" Listed"), 0)),
            change(" Delay", f"max(0,{v(' Delay')}-1)"),
        ]
        if j in stored:
            ceiling = "Food Storage" if not j else "Depot Limit"
            ops += [
                change(
                    " Wanted",
                    f"min({v(' Allowance')},max(0,min([{ceiling}],{v(keep)})-[{x} Inventory]-{v(' In Transit')}-{v(' Incoming')})+max(0,[{x} Shortfall]+{v(' Past Receipt')}-[{x} Surplus]))*[Exchange Access]",
                    match(k(mode), 5),
                )
            ]
        ops += [
            change(
                " Listed",
                f"min({v(' Allowance')},{v(' Incoming')})*[Exchange Access]*[Transit Rights]",
                match(k(mode), 8),
            ),
            change(
                " Wanted",
                f"{v(' Allowance')}*[Exchange Access]*[Transit Rights]",
                match(k(mode), 8),
                low(k(" Incoming"), 1),
            ),
            *(
                [
                    change(
                        " Listed",
                        f"min({v(' Allowance')},max(0,[{x} Inventory]-{v(keep)}-[{x} Demand]))*[Exchange Access]",
                        match(k(mode), 9),
                    )
                ]
                if j in stored
                else []
            ),
            change(" Listed", 0, match(ban, 4), high("Wartime", 0)),
            change(" Available Lots", 0),
            change(" Bidders", 0),
            change(" Index", 100),
            change(" Quote", rates[j]),
            change(" Landed", rates[j]),
        ]
        if j in (2, 4, 5, 12, 20):
            ops += [
                change(" Listed", 0, high("Port Block", 0)),
                change(" Listed", 0, match(ban, 2)),
            ]
        if j == 12:
            ops += [change(" Listed", 0, match(ban, 3))]
        quote = "Quote " + x
        run(
            quote,
            [
                change(" Available Lots", remote(k(" Listed"))),
                change(" Bidders", remote(k(" Wanted"))),
                change(
                    " Index",
                    f"max(40,min(175,100+floor(80*({v(' Bidders')}+{v(' Wanted')}-{v(' Available Lots')}-{v(' Listed')})/max(1,{v(' Available Lots')}+{v(' Listed')}))))",
                ),
                change(" Quote", f"max(1,floor(0.5+{rates[j]}*{v(' Index')}/100))"),
                change(
                    " Landed",
                    f"{v(' Quote')}+floor(({v(' Quote')}*[Port Rate]+50)/100)",
                ),
            ],
        )
        ops += [
            invoke_if(quote, high(k(" Listed"), 0)),
            invoke_if(quote, high(k(" Wanted"), 0)),
        ]
        plan += ops
        for p in range(3):
            for lane in ("", "Second "):
                already = v(" Freight") if lane else "0"
                prior = k(" " + lane + "Bid " + str((p + 2) % 3))
                submitted = k(" " + lane + "Bid " + str(p))
                filled = k(" " + lane + "Cargo " + str(p))
                post = "Bid " + lane + x + " " + str(p)
                run(
                    post,
                    [
                        change(
                            " Posted",
                            f"min([{room}],{v(' Wanted')},floor([Port Budget]/max(1,{v(' Landed')})))*{yes('1-'+total(submitted))}",
                        ),
                        setx(
                            submitted,
                            f"10000*[National Identity]+100*{v(' Posted')}+{v(' Quote')}",
                            high(k(" Posted"), 0),
                        ),
                        change(
                            " Charge " + str(p), v(" Landed"), high(k(" Posted"), 0)
                        ),
                        change(
                            " Delay", 2, high(k(" Posted"), 0), high(k(" Bidders"), 0)
                        ),
                        setx(room, f"[{room}]-{v(' Posted')}"),
                        setx(
                            "Port Spend", f"[Port Spend]+{v(' Posted')}*{v(' Landed')}"
                        ),
                        setx(
                            "Port Budget",
                            f"[Port Budget]-{v(' Posted')}*{v(' Landed')}",
                        ),
                    ],
                )
                reserve = "Route " + lane + x + " " + str(p)
                run(
                    reserve,
                    [
                        change(" Left", 0),
                        change(" Tender", remote(prior)),
                        # A single buyer owns each bid. Cap each bilateral shipment
                        # even if another partner has better terms.
                        setx(
                            "Route Percent",
                            "50+50*"
                            + yes(total(prior, openScope))
                            + "+25*"
                            + yes(total(prior, friendlyScope)),
                        ),
                        change(" " + lane + "Customer", f"floor({v(' Tender')}/10000)"),
                        change(
                            " Tender", f"{v(' Tender')}-10000*{v(' '+lane+'Customer')}"
                        ),
                        change(
                            " " + lane + "Rate",
                            f"{v(' Tender')}-100*floor({v(' Tender')}/100)",
                        ),
                        change(
                            " Left",
                            f"max(0,floor({v(' Tender')}/100)-{total(filled)})",
                            high(k(" Tender"), 0),
                        ),
                        change(
                            " " + lane + "Freight",
                            f"min([{room}],{v(' Listed')}-{already},{v(' Left')},max(1,floor(min(16,{v(slot)}+4*{isval(k(slot),0)})*[Route Percent]/100)))*{yes(v(' '+lane+'Rate')+'+1-'+v(sell))}",
                        ),
                        change(
                            " " + lane + "Freight",
                            f"{v(' '+lane+'Freight')}*{yes('abs([Export Embargo]-'+v(' '+lane+'Customer')+')')}",
                            high("Export Embargo", 0),
                        ),
                        setx(room, f"[{room}]-{v(' '+lane+'Freight')}"),
                    ],
                )
        handle = "Match " + x
        work = [
            invoke_if(
                "Route " + lane + x + " " + str(p),
                match(phase, p),
                high(k(" Listed"), 0),
            )
            for p in range(3)
            for lane in ("", "Second ")
        ]
        work += [
            invoke_if(
                "Bid " + lane + x + " " + str(p),
                match(phase, p),
                high(k(" Wanted"), 0),
                high(k(" Available Lots"), 0),
                low(k(" Delay"), 1),
                low(k(" Listed"), 1),
                low(k(" Posted"), 1),
            )
            for p in range(3)
            for lane in ("", "Second ")
        ]
        run(handle, work)
        plan += [
            change(
                " Price Block",
                yes(v(" Landed") + "-" + v(buy)),
                high(k(buy), 0),
                high(k(" Wanted"), 0),
            ),
            change(
                " Guard",
                f"[{x} Demand]+{v(keep)}",
                match(k(mode), 2),
                low(k(" Index"), 111),
            ),
            change(" Delay", 0, high(k(" Wait Age"), 1)),
            change(
                " Listed",
                f"min({v(' Listed')},max(0,[{x} Output]-[{x} Demand]-{v(keep)}))",
                match(k(mode), 2),
                low(k(" Index"), 111),
            ),
            change(
                " Wanted",
                f"{v(' Wanted')}*{yes(v(buy)+'+1-'+v(' Landed'))}",
                high(k(buy), 0),
            ),
        ]
        route.append((handle, k(priority), k(mode)))
        free = f"max(0,[{x} Output]-[{x} Exports]-[{x} Delivery Debt]-{v(' Guard')})"
        ship = [
            change(" Net Imports", f"[{x} Net Imports]+{v(' Incoming')}"),
            change(" Shipped", f"min({v(' Freight')}+{v(' Second Freight')},{free})"),
            change(
                " Shipped",
                f"min({v(' Freight')}+{v(' Second Freight')},{v(' Incoming')})",
                match(k(mode), 8),
            ),
            *(
                [
                    change(
                        " Shipped",
                        f"min({v(' Freight')}+{v(' Second Freight')},max(0,[{x} Inventory]-{v(keep)}-[{x} Demand]))",
                        match(k(mode), 9),
                    ),
                    change(" Reserve Sale", v(" Shipped"), match(k(mode), 9)),
                    change(
                        " Inventory",
                        f"[{x} Inventory]-{v(' Reserve Sale')}",
                        match(k(mode), 9),
                    ),
                ]
                if j in stored
                else []
            ),
            change(" Second Sale", f"max(0,{v(' Shipped')}-{v(' Freight')})"),
            change(" Last Customer", v(" Customer"), high(k(" Shipped"), 0)),
            change(
                " Last Customer",
                v(" Second Customer"),
                high(k(" Second Sale"), 0),
                low(k(" Freight"), 1),
            ),
            change(" Exports", f"[{x} Exports]+{v(' Shipped')}-{v(' Reserve Sale')}"),
            change(
                " Proceeds",
                f"({v(' Shipped')}-{v(' Second Sale')})*{v(' Rate')}+{v(' Second Sale')}*{v(' Second Rate')}",
            ),
            setx("Port Income", "[Port Income]+" + v(" Proceeds")),
            setx("Port Sales", "[Port Sales]+" + v(" Shipped")),
        ]
        special = {0: 39, 19: 39, 1: 35, 21: 35, 20: 40, 12: 36}
        if j in special:
            ship.append(
                setx(
                    "Port Rebate",
                    "min(max(8,[Craft Grants]),[Port Rebate]+" + v(" Shipped") + ")",
                    match("National Identity", special[j]),
                )
            )
        ship.append(
            setx(
                "Port Rebate",
                "min(max(8,[Craft Grants]),[Port Rebate]+" + v(" Shipped") + ")",
                match(k(mode), 8),
            )
        )
        ship += [
            change(
                " Cargo " + str(p),
                f"{v(' Shipped')}-{v(' Second Sale')}",
                match(phase, p),
            )
            for p in range(3)
        ]
        ship += [
            change(" Second Cargo " + str(p), v(" Second Sale"), match(phase, p))
            for p in range(3)
        ]
        silent("Dispatch " + x, [act(high("Port History", 0), *ship)])
    for p, ops in enumerate(rounds):
        run("Deliveries " + str(p), ops)
        begin.append(invoke_if("Deliveries " + str(p), match(phase, p)))
    begin += [
        setx(money, "[Port Refund]"),
        invoke_if("Port credit", high(money, 0)),
        setx("Port Budget", "max(0,[Gold]-[Port Cash Buffer])"),
    ]
    begin += plan
    for level in [1, 0]:
        begin.extend(
            invoke_if(handle, match(key, level), high(setting, 0), high(room, 0))
            for handle, key, setting in route
        )
    begin += [
        setx("Port Reserve", "[Port Reserve]+[Port Spend]"),
        setx(money, "[Port Spend]"),
        invoke_if("Port debit", high(money, 0)),
    ]
    run("Port session", begin)
    silent(
        "Pay freight",
        [
            act(
                high("Port History", 0),
                setx(money, "[Port Income]+[Port Rebate]"),
                invoke_if("Port credit", high(money, 0)),
                setx(
                    "Trade Firm Funds",
                    "min(9999,[Trade Firm Funds]+min(6,[Port Sales]+[Port Volume]))",
                    high("Trade Firm Operating", 0),
                ),
                setx(
                    "Finance Firm Funds",
                    "min(9999,[Finance Firm Funds]+min(4,[Port Volume]))",
                    high("Finance Firm Operating", 0),
                ),
                setx(
                    "Credit Score",
                    "min(100,[Credit Score]+5)",
                    match("National Identity", 38),
                    high("Port Volume", 0),
                ),
                setx(
                    "Port Shock",
                    yes("[Previous Cargo]-3") + "*" + yes("1-[Port Volume]"),
                ),
                setx(
                    "Port Deficit",
                    "min(12,([Port Deficit]+1)*"
                    + yes("[Port Cost]-[Port Income]-9")
                    + ")",
                ),
                setx(
                    "Port Boom",
                    "min(12,([Port Boom]+1)*"
                    + yes("[Port Income]-[Port Cost]-9")
                    + ")",
                ),
                setx("Port Cooldown", "max(0,[Port Cooldown]-1)"),
            )
        ],
    )
    rules.append(
        invoke_if(
            "Pay freight",
            "<upon turn start>",
            "<for [Major] Civilizations>",
            high("Cities", 0),
        )
    )
    buildings.append(
        dict(
            name=tr("Trade Exchange", "무역소"),
            cost=100,
            maintenance=2,
            gold=2,
            requiredTech="Currency",
            uniques=[
                comment(
                    "Enables trade with known peaceful nations. Freight capacity +3.",
                    "접촉한 평화 상대와 자동 무역. 무역 처리 용량 +3.",
                )
            ],
        )
    )
    icons["Trade Exchange"] = "BuildingIcons/Market Price Board"
    exchange_pages(rates)


def exchange_pages(prices):
    office = "Trade Office"
    hub = "Ledger Exchange"
    waiting = "Port Ledger Lock"
    access = high("Port History", 0)

    def incident(name, title, cond, desc, body, first, second):
        for row in (first, second):
            row["uniques"] += [
                setstock("Investor Cooldown", 16),
                setstock("Port Cooldown", 16),
            ]
        menu(name, title, desc, body, [first, second])
        options("Investor Dispatch").insert(
            4,
            act(
                require(
                    access, low("Investor Cooldown", 1), low("Port Cooldown", 1), cond
                ),
                invoke(name),
            ),
        )

    incident(
        "Export Windfall",
        "수출 호황",
        high("Port Boom", 2),
        "Three turns of export gains have attracted investors.",
        "3턴 연속 무역 흑자가 10금 이상입니다. 수익을 어디에 쓸까요?",
        deal(
            "Expand mills · capital +20, speculation +5",
            "설비 확충 · 민간 자본 +20, 투기 +5",
            cap(20),
            heat(5),
        ),
        deal("Share profits · unrest −4", "이익 분배 · 불안 −4", unrest(-4)),
    )
    incident(
        "Customs Backlog",
        "세관 적체",
        high("Port Fee", 7),
        "Import fees reached eight gold this turn.",
        "이번 턴 수입 부담금이 8금 이상입니다. 통관 지연에 대응하세요.",
        deal(
            "Train inspectors · 20 gold for six turns of science +5%",
            "검사관 교육 · 20금 지출, 6턴 과학 +5%",
            "Gain [-20] [Gold]",
            limited("Science", 5, 6),
            guard=high("Gold", 19),
        ),
        deal("Allow delays · confidence −2", "처리 연기 · 신뢰 −2", trust(-2)),
    )
    incident(
        "Import Dependence",
        "수입 의존",
        high("Port Deficit", 2),
        "Net import costs reached ten gold for three consecutive turns.",
        "3턴 연속 무역 적자가 10금 이상입니다.",
        deal(
            "Local substitutes · capital −15, confidence +4",
            "국산화 투자 · 민간 자본 −15, 신뢰 +4",
            cap(-15),
            trust(4),
            guard=high("Private Capital", 14),
        ),
        deal("Extend credit · speculation +4", "외상 확대 · 투기 +4", heat(4)),
    )
    incident(
        "Cargo Interruption",
        "화물 반입 중단",
        require(high("Port Shock", 0), low("Trade Pause", 1)),
        "Imports dropped from at least four units to zero.",
        "직전 턴에 4개 이상 들어오던 상품이 이번 턴에는 도착하지 않았습니다.",
        deal(
            "Relief fund · 15 gold, unrest −2",
            "긴급 지원 · 15금 지출, 불안 −2",
            "Gain [-15] [Gold]",
            unrest(-2),
            guard=high("Gold", 14),
        ),
        deal("Wait for ships · unrest +3", "다음 선박 대기 · 불안 +3", unrest(3)),
    )
    incident(
        "Currency Squeeze",
        "외환 경색",
        require(high("Port Deficit", 4), low("Credit Score", 40)),
        "Five turns of deficits meet tight credit.",
        "무역 적자가 5턴 이상 이어지고 신용도가 40 미만입니다.",
        deal(
            "Guarantee payment · 40 gold, credit +8",
            "지급 보증 · 40금 지출, 신용도 +8",
            "Gain [-40] [Gold]",
            plus("Credit Score", 8),
            guard=high("Gold", 39),
        ),
        deal(
            "Suspend new orders · confidence −3",
            "신규 자동 무역 중지 · 신뢰 −3",
            setstock("Trade Pause", 1),
            trust(-3),
        ),
    )
    incident(
        "Quays at Capacity",
        "항만 포화",
        require(high("Port Sales", 3), low("Freight Space", 1), high("Transit Gap", 0)),
        "Cargo queues have outgrown inland transport.",
        "수출 부두는 가득 찼지만 내륙으로 화물을 실어 나를 수단이 부족합니다.",
        deal(
            "Lease trucks · 20 gold for confidence +4",
            "차량 임차 · 20금 지출, 신뢰 +4",
            "Gain [-20] [Gold]",
            trust(4),
            guard=high("Gold", 19),
        ),
        deal("Ration freight · confidence −2", "화물 배정 제한 · 신뢰 −2", trust(-2)),
    )
    incident(
        "Fragile Supply Chain",
        "필수품 공급망 위기",
        require(high("Foodstuffs Reliance", 59), high("Foodstuffs Shortfall", 0)),
        "Dependence on imported food has left households exposed.",
        "수입 의존도가 60%를 넘나드는 식료품 시장에 공급 부족이 발생했습니다.",
        deal(
            "Emergency vouchers · 25 gold, unrest −4",
            "긴급 식료품권 · 25금 지출, 불안 −4",
            "Gain [-25] [Gold]",
            unrest(-4),
            guard=high("Gold", 24),
        ),
        deal("Wait for deliveries · unrest +3", "입고 대기 · 불안 +3", unrest(3)),
    )
    incident(
        "Steel Export Inquiry",
        "철강 독점 조사",
        require(high("Steel World Share", 59), high("Steel Shipped", 2)),
        "Overseas clients question the dominance of our steel mills.",
        "세계 강재 생산의 60% 이상을 차지한 국내 제철소의 수출 관행이 도마에 올랐습니다.",
        deal("Publish terms · confidence +3", "계약 공개 · 신뢰 +3", trust(3)),
        deal(
            "Keep terms private · capital +10, speculation +4",
            "계약 비공개 · 민간 자본 +10, 투기 +4",
            cap(10),
            heat(4),
        ),
    )
    link(home, "Automatic trade", "자동 무역", hub, access)
    silent("Open Trade Office", [act("", setstock(waiting, 1), setstock(pending, 1))])
    buildings.extend(
        [
            dict(
                name=tr("World Trade Hall", "국제 무역 센터"),
                cost=260,
                maintenance=4,
                requiredTech="Economics",
                uniques=[
                    "Only available " + high("[Trade Exchange] Buildings", 0),
                    comment("Freight capacity +10.", "무역 처리 용량 +10."),
                ],
            ),
            dict(
                name=tr(office, "무역 관리소"),
                cost=0,
                uniques=[
                    "Unbuildable",
                    "Can be purchased for [0] [Gold] [in capital]",
                    "Only available " + require(user, access, low(pending, 1)),
                    call("Open Trade Office"),
                    call(hub),
                    f"Remove [{office}] [in this city] <hidden from users>",
                    comment(
                        "Open standing orders from the map after buying for zero gold.",
                        "0금 구매 후 세계 화면에서 상품별 자동 주문을 관리합니다.",
                    ),
                ],
            ),
        ]
    )
    icons[office] = "BuildingIcons/Investment Office"
    icons["World Trade Hall"] = "BuildingIcons/Freight Terminal"

    def pick(p, key, values, labels2=None, cost=False):
        rows = []
        for i, n in enumerate(values):
            en, kr = labels2[i] if labels2 else (str(n), str(n))
            if not n and key.endswith(" Order Limit"):
                en, kr = "Default · 4", "기본 · 4"
            if not n and key.endswith(" Bid Limit"):
                en, kr = "No price ceiling", "가격 제한 없음"
            rows.append(nav("Active · " + en, "현재 · " + kr, p, match(key, n)))
            guard = (
                require(user, high("Political Power", 9), low("Port Levies", 1))
                if cost
                else user
            )
            actions = [setstock(key, n)]
            if cost:
                actions += [
                    "Instantly consumes [10] [Political Power]",
                    setstock("Port Levies", 5),
                ]
            row = line_action(en, kr, p, guard, *actions)
            row["uniques"].insert(0, "Unavailable " + match(key, n))
            rows.append(row)
        return rows

    summary = "Ledger Trade Accounts"
    tariffs = "Ledger Tariffs"
    controls = "Ledger Freight Rules"
    limit = "Ledger Safety Cash"
    embargo = "Ledger Trade Embargo"
    partners = "Ledger Port Directory"
    top = [
        nav("Accounts and transactions", "무역 결산과 거래 기록", summary),
        nav("Peaceful trade partners", "평화 교역 상대국", partners),
        nav("Treasury protection", "국고 보호액 설정", limit),
        nav("Import charges", "수입 부담률 설정", tariffs),
        nav("Export restrictions", "수출 통제 설정", controls),
        nav("Export embargo", "특정 문명 수출 제재", embargo),
    ]
    top += switch(
        hub,
        "Trade Pause",
        [("Run exchange", "자동 무역 가동"), ("Suspend new trade", "신규 무역 중지")],
    )
    top += [
        nav(
            "No peaceful partners",
            "접촉한 평화 상대 없음",
            partners,
            low("Trade Partners", 1),
        ),
        nav(
            "Closed markets block orders",
            "시장 봉쇄로 거래 불가",
            "Ledger Laws",
            match("Trade Law Statute", 1),
        ),
    ]
    ledger = []
    for key in [
        "Freight Capacity",
        "Freight Space",
        "Port Volume",
        "Port Sales",
        "Port Spend",
        "Port Reserve",
        "Port Refund",
        "Port Cost",
        "Port Income",
        "Last Port Cost",
        "Last Port Income",
        "Port Fee",
        "Port Rebate",
        "Port Deficit",
        "Port Boom",
        "Port Rate",
        "Port Levies",
    ]:
        ledger += bands(
            key,
            [
                0,
                1,
                2,
                3,
                4,
                5,
                6,
                7,
                8,
                9,
                10,
                11,
                12,
                15,
                20,
                25,
                30,
                35,
                40,
                50,
                60,
                80,
                100,
                150,
                200,
                300,
                500,
                1000,
            ],
            summary,
        )
    page(
        limit,
        "Keep this much gold",
        "국고 보호액",
        pick(limit, "Treasury Floor", [0, 20, 50, 100, 200, 300, 500, 1000]),
        hub,
        "The exchange cannot spend this balance.",
        "신규 매입에 쓰지 않을 금입니다.",
    )
    page(
        tariffs,
        "Import charges",
        "수입 부담률",
        pick(
            tariffs,
            "Border Duty",
            [0, 5, 10, 20, 35],
            [(f"{n}%", f"{n}%") for n in (0, 5, 10, 20, 35)],
            True,
        ),
        hub,
        "10 political power, five-turn wait. Protection adds 20 points up to 35%. Open markets waive fees.",
        "정치력 10, 무역 규제 대기 5턴. 보호무역은 20%p 가산해 최대 35%, 자유무역은 0%. 별도 국고 수입은 없습니다.",
    )
    page(
        controls,
        "Export controls",
        "수출 통제",
        pick(
            controls,
            "Export Code",
            list(range(5)),
            [
                ("Unrestricted", "자율 수출"),
                ("Domestic demand first", "국내 수요 우선"),
                (
                    "Block iron, coal, steel, ammunition and fuel",
                    "산업철·산업탄·철강·탄약·연료 제한",
                ),
                ("Block ammunition", "탄약 수출 금지"),
                ("Stop all exports in wartime", "전시 수출 금지"),
            ],
            True,
        ),
        hub,
        "10 political power, five-turn wait. Export Licensing takes precedence.",
        "정치력 10, 무역 규제 대기 5턴. 전략 물자 수출 제한법이 우선합니다.",
    )
    directory = []
    names = [(n[0], n[1]) for n in nations] + [
        ("Hudson's Bay Company", "허드슨만 회사"),
        ("British East India Company", "영국 동인도 회사"),
        ("Dutch East India Company", "네덜란드 동인도 회사"),
        ("Swiss Confederation", "스위스 연방"),
        ("Argentina", "아르헨티나"),
        ("Saudi Arabia", "사우디아라비아"),
        ("Republic of Singapore", "싱가포르 공화국"),
        ("Hanseatic League", "한자동맹"),
    ]
    blocks = pick(
        embargo,
        "Export Embargo",
        [0] + list(range(1, len(names) + 1)),
        [("No embargo", "제재 없음")] + names,
    )
    for n, (en, kr) in enumerate(names, 1):
        marker = "Port Member " + str(n)
        stock(marker, kr + " 무역국 표식")
        assign(marker, 1, match("National Identity", n))
        directory.append(
            nav(
                en,
                kr,
                partners,
                require(
                    high(f"[{marker}] resource of [{peaceful}] Civilizations", 0),
                    low(marker, 1),
                ),
            )
        )
    page(
        embargo,
        "Embargo one destination",
        "수출 제재",
        blocks,
        hub,
        "Only stops your own automatic exports to that buyer. Economic Nations needs the updated add-on.",
        "지정 구매국에 대한 자동 수출만 중단합니다. 추가 문명은 최신 확장 필요.",
    )
    page(
        partners,
        "Trading partners",
        "교역 상대국",
        series("Trade Partners", 34, parent=partners)
        + series("Foreign Partners", 34, parent=partners)
        + directory,
        hub,
        "Names appear after registration.",
        "상대 문명 등록 다음 턴부터 이름이 표시됩니다.",
    )
    modes = [
        ("No orders", "거래 금지"),
        ("Sell surplus", "잉여분 판매"),
        ("Sell above reserve", "적극 판매"),
        ("Sell a fixed lot", "정량 판매"),
        ("Buy shortage", "부족분 구매"),
        ("Restock depots", "비축 구매"),
        ("Buy a fixed lot", "정량 구매"),
        ("Balance automatically", "자동 균형"),
        ("Transship arrivals", "도착 물량 중계"),
        ("Sell depot stock", "재고 정리"),
    ]
    for en, kr, ids in groups:
        category = "Exchange " + en
        top.append(nav("Orders · " + en, "주문 · " + kr, category))
        rows = []
        for j in ids:
            x = goods[j]
            label = labels[j]
            p = "Exchange order " + x
            link(
                "Ledger Details " + x, "Set standing order", "자동 주문 설정", p, access
            )
            controls_rows = [
                nav(
                    "Aggressive sales use surplus until index 111",
                    "적극 판매 · 시세 지수 111부터 내수분 허용",
                    p,
                    match(x + " Order Mode", 2),
                ),
                nav(
                    "Depot sale protects demand and reserve",
                    "재고 정리 · 한 턴 수요와 여유분 보호",
                    p,
                    match(x + " Order Mode", 9),
                ),
                nav(
                    "Above landed ceiling",
                    "수입 단가 초과 · 상한 조정",
                    p,
                    high(x + " Price Block", 0),
                ),
                nav(
                    "No offers in reach",
                    "상대 판매 물량 없음",
                    p,
                    require(high(x + " Wanted", 0), low(x + " Available Lots", 1)),
                ),
                nav(
                    "Funds reserved or exhausted",
                    "가용 금 부족 · 국고 보호액 확인",
                    limit,
                    require(high(x + " Wanted", 0), low("Port Budget", 1)),
                ),
                nav(
                    "Freight exhausted",
                    "처리량 소진 · 항구 증설 검토",
                    hub,
                    require(high(x + " Wanted", 0), low("Freight Space", 1)),
                ),
                nav(
                    "Earlier order outstanding",
                    "전 회차 주문 운송 중",
                    summary,
                    high(x + " In Transit", 0),
                ),
                nav(
                    "Second destination filled",
                    "두 번째 주문 출고",
                    summary,
                    high(x + " Second Sale", 0),
                ),
                nav(
                    "Waiting two rounds or more",
                    "2회 이상 미체결 · 주문 경쟁 확인",
                    summary,
                    high(x + " Wait Age", 1),
                ),
            ]
            for suffix, a, bkr, vals in [
                (" Order Mode", "Order policy", "거래 방침", None),
                (
                    " Order Limit",
                    "Quantity limit",
                    "거래 한도",
                    [0, 1, 2, 3, 5, 6, 8, 10, 12, 16],
                ),
                (
                    " Home Reserve",
                    "Reserve or stock target",
                    "국내 여유 또는 비축 목표",
                    [0, 1, 2, 3, 4, 5, 8, 10, 15, 20, 30],
                ),
                (" Ask Floor", "Minimum sale price", "최저 판매가", list(range(22))),
                (
                    " Bid Limit",
                    "Maximum landed cost",
                    "최대 수입 단가",
                    list(range(30)),
                ),
                (" Rush", "Priority", "우선순위", None),
            ]:
                key = x + suffix
                child = "Exchange " + key
                controls_rows.append(nav(a, bkr, child))
                if suffix == " Order Mode":
                    items = []
                    for i, (me, mk) in enumerate(modes):
                        if i in (5, 9) and j not in stored:
                            continue
                        entries = pick(child, key, [i], [(me, mk)])
                        if i == 8:
                            for entry in entries:
                                gated(entry, match("National Identity", 41))
                        items += entries
                        rows.append(
                            nav(x + " · " + me, label + " · " + mk, p, match(key, i))
                        )
                        controls_rows.append(
                            nav("Policy · " + me, "방침 · " + mk, child, match(key, i))
                        )
                elif suffix == " Rush":
                    items = switch(
                        child,
                        key,
                        [("Standard priority", "일반"), ("High priority", "우선")],
                    )
                else:
                    items = pick(child, key, vals)
                page(
                    child,
                    x + " · " + a,
                    label + " · " + bkr,
                    items,
                    p,
                    "Click a value to save. Orders already funded will settle.",
                    "값을 선택하면 저장됩니다. 이미 예치한 주문은 정상 결산됩니다.",
                )
            for suffix in [
                " Allowance",
                " Home Reserve",
                " Ask Floor",
                " Bid Limit",
                " Quote",
                " Landed",
                " Listed",
                " Available Lots",
                " Bidders",
                " Posted",
                " Incoming",
                " Shipped",
                " Returned",
                " Proceeds",
            ]:
                controls_rows += bands(
                    x + suffix, list(range(0, 17)) + [20, 25, 30, 40, 60, 100, 200], p
                )
            controls_rows.append(nav("High priority", "우선", p, high(x + " Rush", 0)))
            for i, (dest, dkr) in enumerate(names, 1):
                controls_rows.append(
                    nav(
                        "Sold to " + dest,
                        "판매처 · " + dkr,
                        p,
                        match(x + " Last Customer", i),
                    )
                )
            for suffix, tag, local in [
                (" Shipped", "Sold", "수출"),
                (" Incoming", "Received", "입고"),
                (" Posted", "Funded", "예치"),
                (" Returned", "Refunded", "환급"),
            ]:
                ledger.append(
                    nav(tag + " · " + x, local + " · " + label, p, high(x + suffix, 0))
                )
            page(
                p,
                x + " exchange",
                label + " 자동 무역",
                controls_rows,
                category,
                f"Base {prices[j]} gold. All figures are last settlement. Fixed sales can reduce domestic supply.",
                f"기준 {prices[j]}금. 수치는 직전 결산 기준. 적극·정량 판매는 내수 부족을 일으킬 수 있습니다.",
            )
        page(
            category,
            en + " orders",
            kr + " 주문",
            rows,
            hub,
            "Select a commodity.",
            "상품을 선택하세요.",
        )
    page(
        summary,
        "Trade accounts",
        "무역 결산",
        ledger,
        hub,
        "Fund today, ship next turn, receive or refund one turn later. Values are ranges.",
        "예치 다음 턴에 출고하고 그다음 턴에 입고·환급합니다. 큰 금액은 구간 표시합니다.",
    )
    page(
        hub,
        "Trade Office",
        "무역 관리소",
        top,
        home,
        "Two funded buyers per good per turn. Peace 50%, open borders 100%, friendly open borders 125%. Choose a category below.",
        "상품당 매턴 선결제 구매국 최대 두 곳. 평화 50%, 개방 100%, 우호·개방 125%. 아래 품목군에서 주문하세요.",
    )


exchange()
regional_pages()
exec(Path(__file__).with_name("specialties.py").read_text(encoding="utf-8"))


def order_settlement():
    # UniqueMap groups triggers by type. EventChoice applies each effect in
    # array order. Keep supply, inventory, prices and GDP downstream of cargo.
    steps = []
    keep = []
    for rule in rules:
        if "<upon turn start>" in rule and rule.startswith(
            (
                "Set [",
                "Triggers a [Exchange Cycle]",
                "Triggers a [Army procurement]",
                "Triggers a [Dispatch ",
            )
        ):
            steps.append(
                rule.replace("<upon turn start>", "")
                .replace(high("Cities", 0), "")
                .strip()
            )
        else:
            keep.append(rule)
    for prefix, event in [
        ("Set [Foodstuffs Output]", "Craft preparation"),
        ("Set [Target Standard of Living]", "Craft production"),
    ]:
        pos = next(i for i, r in enumerate(steps) if r.startswith(prefix))
        steps.insert(pos, invoke(event, "<for [Major] Civilizations>"))
    silent("Settle economy", [act("", *steps)])
    rules[:] = [
        invoke("Settle economy", require("<upon turn start>", high("Cities", 0)))
    ] + keep


order_settlement()
