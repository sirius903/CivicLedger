"""National specialties, executed in the ledger generator after markets."""


def specialties():
    hub = "Ledger Specialties"
    market = "Specialty Exchange"
    guild = high("[Researched [Guilds] Technologies]", 0)
    major = "<for [Major] Civilizations>"

    def eq(k, i):
        return match(k, i)

    def set_(key, val, *guards):
        return setstock(key, val) + " " + require(*guards)

    def run(name, ops):
        silent(name, [act("", *ops)])

    def trigger(name, *guards):
        return invoke(name, require(*guards))

    def ref(k):
        return f"[{k}]"

    def total(k, who="Major"):
        return f"[[{k}] resource of [{who}] Civilizations]"

    def national(i):
        return eq("National Identity", i)

    # Source index (0-based), translated product, small producer dividend
    data = """0|Estate Ingredients|최고급 식재료|growth
1|Select Timber|최고급 원목|Production
2|Pure Iron|고순도 철|Production
3|Precision Tools|정밀 공구|Production
4|Metallurgical Coke|최고급 코크스|Production
5|Specialty Steel|특수 합금강|Production
6|Designer Dress|명품 복식|Culture
7|Master Furniture|장인 가구|Living
8|Fine Editions|최고급 인쇄물|Science
9|Reagent Chemicals|고순도 화학제품|Science
10|Precision Fertilizer|고효율 비료|growth
11|Precision Machinery|정밀 기계|Production
12|Precision Ammunition|정밀 탄약|Production
13|Premium Grid Service|고품질 전력 공급|Production
14|Luxury Cars|고급 자동차|Gold
15|Advanced Medicine|첨단 의약품|growth
16|Premium Electronics|프리미엄 전자제품|Living
17|High Performance Computers|고성능 컴퓨터|Science
18|Architectural Materials|고급 건축 자재|Production
19|Gourmet Preserves|미식 가공품|Living
20|High Performance Fuel|고성능 연료|Production
21|Haute Couture|오트쿠튀르|Culture
22|Reserve Blends|최고급 기호품|Living
23|Fine Jewelry|명품 보석 세공품|Gold
0|Prime Beef|최고급 쇠고기|growth
6|Fine Wool|최고급 양모|Gold
6|Artisan Leather|고급 가죽 제품|Culture
0|Tropical Desserts|열대 과일 특산품|Living
0|Artisan Bread|장인 제빵|growth
18|Carved Stone|석공예품|Production
0|Cured Fish|고급 수산 가공품|growth
0|Pedigree Horses|명마|Gold
2|Master Forgings|장인 단조품|Production
4|Refined Solid Fuel|고순도 산업 연료|Production
20|Premium Lubricants|고급 윤활유|Production
11|Aerospace Alloys|항공용 합금|Science
13|Advanced Energy Systems|첨단 에너지 설비|Science
6|Fine Fur Coat|최고급 모피 코트|Gold
6|Fine Cotton|고급 면직물|Gold
6|Artisan Textiles|전통 염색 공예품|Culture
6|Fine Silk|최고급 견직물|Culture
0|Reserve Spices|프리미엄 향신료|Living
0|Confectionery|고급 제과|Living
0|Citrus Preserves|고급 과실 가공품|growth
0|Deluxe Seafood|최고급 해산물|Living
0|Sea Salt|고급 천일염|growth
0|Truffle Cuisine|최고급 송로버섯 요리|Living
23|Crown Jewels|왕실 보석|Gold
23|Gold Filigree|황금 장신구|Gold
23|Silversmith Ware|은세공품|Culture
23|Pearl Necklaces|진주 장신구|Gold
23|Enamel Brooches|칠보 브로치|Culture
18|Painted Porcelain|채색 도자기|Culture
7|Ornamental Inlay|정교한 장식 공예품|Culture
18|Marble Sculpture|대리석 조각상|Culture
22|Fine Perfume|명품 향수|Living
22|Vintage Wine|빈티지 와인|Living
3|Copper Filigree|정밀 동세공품|Science
7|Maritime Handicrafts|전통 해양 공예품|Culture
21|Northern Fur Coat|북방 모피 코트|Gold
6|Bengal Muslin|벵골 명품 직물|Production
22|East Indies Spice Collection|동방 향신료 컬렉션|Gold
11|Swiss Luxury Watch|스위스 명품 시계|Science
0|Pampas Premium Beef|팜파스 최고급 쇠고기|growth
9|Royal Oud Perfume|왕실 우드 향수|Gold
16|Singapore Precision Electronics|싱가포르 정밀 전자기기|Science
7|Hanseatic Masterwork Furniture|한자 장인 가구|Production"""
    raw = list(raw_names)
    assert len(raw) == 35 and len(goods) == 24 and len(data.splitlines()) == 67
    catalogue = {}
    stats = {
        "Gold": "금",
        "Science": "과학",
        "Culture": "문화",
        "growth": "성장",
        "Production": "생산력",
        "Living": "생활 목표",
    }
    special_raw = ["Furs", "Cotton", "Spices", None, "Cattle", "Incense", None, None]
    groups = [
        ("Materials", "생산재"),
        ("Manufactures", "공산품"),
        ("Luxuries", "소비재"),
        ("Harvests", "농축수산·석재"),
        ("Strategic", "전략 자원"),
        ("Textiles", "섬유·식품"),
        ("Crafts", "귀금속·공예"),
        ("Charters", "문명 고유"),
    ]
    for i, line in enumerate(data.splitlines(), 1):
        j, en, kr, stat = line.split("|")
        j = int(j)
        source = (
            raw[i - 25] if 25 <= i <= 59 else special_raw[i - 60] if i >= 60 else None
        )
        nation = i - 25 if i >= 60 else 0
        group = next(k for k, z in enumerate((8, 16, 24, 31, 37, 47, 59, 67)) if i <= z)
        catalogue[i] = (j, en, kr, stat, source, nation, group)
        tr(en, kr)
    for key, title in [
        ("Craft Slots", "명품 지정 한도"),
        ("Craft Living", "명품 생활 효과"),
        ("Craft Count", "명품 다양성"),
        ("Craft Imports", "이번 명품 수입"),
        ("Craft Spending", "명품 매입 지출"),
        ("Craft Revenue", "명품 판매 수익"),
        ("Craft Orders", "명품 구매 방침"),
        ("Craft Budget", "명품 가용 예산"),
        ("Craft Price", "명품 거래 단가"),
        ("Craft Ports", "교역 가능한 도시국가"),
        ("Craft Friends", "우호 도시국가"),
        ("Craft Clients", "도시국가 구매 여력"),
        ("Craft Outlet", "도시국가 명품 판매"),
        ("Craft License", "명품 교역 가능"),
        ("Craft Buyer", "명품 수입 한도"),
        ("Craft Fame", "경제적 명성"),
        ("Craft Last", "최근 수입 명품"),
        ("Craft Grade", "최근 수입 품질"),
        ("Craft Listed", "명품 매물 수"),
        ("Craft Local", "국내 명품 효과"),
        ("Craft Grants", "특산품 장려 한도"),
        ("Craft Sales", "명품 수출량"),
    ]:
        stock(key, title)
    for n in [1, 2]:
        for key, title in [
            ("Item", "품목"),
            ("Input", "원료 번호"),
            ("Quality", "품질"),
            ("Plan", "생산 방침"),
            ("Stock", "재고"),
            ("Made", "생산"),
            ("Used", "원료 투입"),
            ("Need", "원료 주문"),
            ("Lock", "변경 대기"),
            ("Practice", "장인 초빙 대기"),
            ("Policy", "출고 방침"),
            ("Home", "국내 소비"),
            ("Ship", "출품"),
            ("Price", "판매 단가"),
            ("Origin", "원산지 충족"),
            ("Active", "가동"),
        ]:
            stock(f"Craft {n} {key}", f"제{n} 명품 {title}")
    slots = "1+" + isval("National Identity", 37) + "+" + isval("National Identity", 42)
    stock("Charter Hide Mode", "원피 사용")
    assign("Craft Slots", slots)
    link(home, "National specialties", "명품과 특산 산업", hub)
    ui = [nav("International specialty market", "국제 명품 시장", market)]
    for key, cap0 in [
        ("Craft Slots", 2),
        ("Craft Count", 14),
        ("Craft Living", 10),
        ("Craft Fame", 100),
        ("Craft Revenue", 110),
        ("Craft Spending", 46),
        ("Craft Imports", 2),
        ("Craft Sales", 6),
        ("Craft Outlet", 4),
    ]:
        ui += series(key, cap0, parent=hub)
    ui += switch(
        hub,
        "Craft Orders",
        [
            ("No automatic imports", "명품 수입 중지"),
            ("Import one per turn", "턴당 1개 수입"),
            ("Import up to two", "턴당 최대 2개 수입"),
        ],
    )
    book = [
        nav("Only new varieties are purchased", "최근 소비하지 않은 품목만 매입", hub)
    ]
    for key, cap0 in [
        ("Craft Ports", 25),
        ("Craft Friends", 25),
        ("Craft Listed", 30),
        ("Craft Grade", 100),
    ]:
        book += series(key, cap0, parent=market)
    pre = [set_("Craft Slots", slots), set_("Craft Grants", 8)]
    finish = [
        set_(k, 0)
        for k in [
            "Craft Revenue",
            "Craft Sales",
            "Craft Spending",
            "Craft Outlet",
            "Craft Imports",
            "Craft Count",
            "Craft Local",
            "Craft Listed",
        ]
    ]
    finish += [
        set_("Trade Partners", access_count),
        set_(
            "Craft Ports",
            "[Remaining [{City-State} {Known} {non-[Hostile]}] Civilizations]",
        ),
        set_(
            "Craft Friends",
            "[Remaining [{City-State} {Known} {Friendly} {non-[Hostile]}] Civilizations]",
        ),
        set_(
            "Craft License",
            "(1-[Trade Pause])*"
            + yes("[Trade Exposure]")
            + "*"
            + yes(b("Market") + "*" + techflag("Currency") + "+" + b("Trade Exchange")),
        ),
        set_(
            "Craft Clients",
            "min(4,ceil([Craft Ports]/2)+min([Craft Ports],[Craft Friends]))*[Craft License]",
        ),
        set_("Craft Buyer", "[Craft Orders]"),
        set_("Craft Buyer", "1+" + yes("[Standard of Living]-69"), high("Port AI", 0)),
        set_("Craft Budget", "max(0,[Gold]-max(50,[Treasury Floor]))"),
    ]
    periods = [[] for _ in range(3)]
    # An offer reserves one physical unit for one round. The original stock
    # returns if nobody took it. A claim is visible only in the next phase.
    for i, (j, en, kr, stat, source, nation, group) in catalogue.items():
        tag = f"Brand {i}"
        for suffix, title in [
            (" Days", "소비 기간"),
            (" Seen", "해외 매물"),
            (" Price", "호가"),
            (" Sold", "체결"),
        ]:
            stock(tag + suffix, kr + " " + title)
        for p in range(3):
            stock(f"{tag} Lot {p}", f"{kr} 위탁 {p}")
            stock(f"{tag} Claim {p}", f"{kr} 구매 {p}")
        finish.append(
            set_(tag + " Days", f"max(0,[{tag} Days]-1)", high(tag + " Days", 0))
        )
        book += [
            nav(en + " · consumed", kr + " · 소비 중", market, high(tag + " Days", 0)),
            nav(
                en + " · last import", kr + " · 최근 수입", market, eq("Craft Last", i)
            ),
        ]
        for grade, (start, end, price0) in enumerate(
            [
                (0, 19, 6),
                (20, 39, 8),
                (40, 59, 10),
                (60, 74, 13),
                (75, 89, 17),
                (90, 100, 23),
            ]
        ):
            book.append(
                nav(
                    f"{en} · Q{start}–{end} · {price0} gold",
                    f"{kr} · 품질 {start}~{end} · {price0}금",
                    market,
                    between(tag + " Seen", start + 1, end + 1),
                )
            )
        for p in range(3):
            old = f"{tag} Lot {(p+1)%3}"
            prev = f"{tag} Lot {(p+2)%3}"
            claim = f"{tag} Claim {p}"
            last = f"{tag} Claim {(p+2)%3}"
            lot = f"{tag} Lot {p}"
            pay = f"Redeem {i} {p}"
            payout = [set_(tag + " Sold", total(last))]

            def price_expr(key):
                return "6+" + "+".join(
                    f"{plus0}*{yes(ref(key)+'-'+str(cut))}"
                    for plus0, cut in [(2, 20), (2, 40), (3, 60), (4, 75), (6, 90)]
                )

            payout += [
                set_(
                    "Craft Revenue",
                    f"[Craft Revenue]+({price_expr(old)})",
                    high(tag + " Sold", 0),
                ),
                set_("Craft Sales", "[Craft Sales]+1", high(tag + " Sold", 0)),
            ]
            for n in (1, 2):
                payout.append(
                    set_(
                        f"Craft {n} Stock",
                        f"min(12,[Craft {n} Stock]+1)",
                        eq(f"Craft {n} Item", i),
                        low(tag + " Sold", 1),
                    )
                )
            run(pay, payout + [set_(old, 0)])
            periods[p] += [
                trigger(pay, high(old, 0)),
                set_(f"{tag} Claim {(p+1)%3}", 0, high(f"{tag} Claim {(p+1)%3}", 0)),
                set_(tag + " Seen", 0, high(tag + " Seen", 0)),
                set_(
                    tag + " Seen",
                    f"max(0,{total(prev,peaceful)}-[{prev}])",
                    high("Trade Partners", 0),
                    high("Craft License", 0),
                ),
                set_("Craft Listed", "[Craft Listed]+1", high(tag + " Seen", 0)),
            ]
            buy = f"Buy brand {i} {p}"
            run(
                buy,
                [
                    set_(tag + " Price", price_expr(tag + " Seen")),
                    set_(
                        claim,
                        yes("[Craft Budget]+1-[" + tag + " Price]")
                        + "*"
                        + yes("1-" + total(claim)),
                    ),
                    set_("Craft Budget", f"[Craft Budget]-[{claim}]*[{tag} Price]"),
                    set_("Craft Spending", f"[Craft Spending]+[{claim}]*[{tag} Price]"),
                    set_("Craft Imports", f"[Craft Imports]+[{claim}]"),
                    set_("Craft Buyer", f"[Craft Buyer]-[{claim}]"),
                    set_("Craft Last", i, high(claim, 0)),
                    set_("Craft Grade", f"[{tag} Seen]-1", high(claim, 0)),
                    set_(tag + " Days", 6, high(claim, 0)),
                ],
            )
            periods[p] += [
                trigger(
                    buy,
                    high(tag + " Seen", 0),
                    high("Craft Buyer", 0),
                    low(tag + " Days", 1),
                    high("Craft Budget", 5),
                )
            ]
    for p in range(3):
        run("Specialty clearing " + str(p), periods[p])
        finish.append(trigger("Specialty clearing " + str(p), eq("Clearing Phase", p)))
    plans = [
        ("Standard", "표준", 2, 4, 0),
        ("Mass", "양산", 3, 6, -1),
        ("Rush", "속성", 4, 8, -3),
        ("Precision", "정밀", 2, 3, 1),
        ("Artisan", "장인", 1, 2, 2),
        ("Idle", "중지", 0, 0, 0),
    ]
    for n in (1, 2):
        prefix = f"Craft {n} "
        (
            item,
            inp,
            q,
            plan,
            stock0,
            made,
            used,
            need,
            lock,
            practice,
            policy,
            homeuse,
            ship,
            price,
            origin,
            active,
        ) = [
            prefix + s
            for s in "Item Input Quality Plan Stock Made Used Need Lock Practice Policy Home Ship Price Origin Active".split()
        ]
        other = f"Craft {3-n} Item"
        slot = prefix + "Office"
        ready = high("Craft Slots", n - 1)
        empty = require(ready, low(item, 1), low(lock, 1))
        ui.insert(n - 1, nav(f"Specialty slot {n}", f"제{n} 명품 관리", slot, ready))
        rows = []
        for k, lim in [
            (lock, 12),
            (q, 100),
            (stock0, 12),
            (made, 8),
            (used, 4),
            (price, 23),
            (practice, 6),
        ]:
            rows += series(k, lim, parent=slot)
        rows += [
            nav(
                "Check source or production facility",
                "원산지 또는 생산 시설 미충족",
                slot,
                require(high(item, 0), low(origin, 1)),
            ),
            nav(
                "Insufficient domestic surplus",
                "내수 충족 후 잉여 원료 부족",
                slot,
                require(high(need, 0), low(used, 1)),
            ),
        ]
        pre.extend(
            [set_(k, 0) for k in [origin, used, need]]
            + [set_(k, f"max(0,[{k}]-1)") for k in [lock, practice]]
        )
        ai = []
        checks = []
        deliveries = []
        extras = []
        for group_id, (ge, gk) in enumerate(groups):
            name = prefix + ge
            rows.append(nav(ge, gk, name, empty))
            picks = []
            for i, (j, en, kr, stat, source, nation, group) in catalogue.items():
                if group != group_id:
                    continue
                owns = national(nation) if nation else ""
                site = f"[{shops[j]}] Buildings"
                local = require(
                    high(site, 0),
                    high("Available " + source, 0) if source else "",
                    owns,
                )
                guard = require(empty, guild, high("Private Capital", 99), local)
                changes = [setstock(item, i), setstock(inp, j + 1), setstock(q, 40)]
                # Exclude identical items in either direction.
                choose = line_action(
                    "Designate " + en,
                    "지정 · " + kr,
                    slot,
                    require(user, guard),
                    *changes,
                )
                choose["uniques"].insert(0, "Unavailable " + eq(other, i))
                amount = 2 if not nation else (5 if i in (64, 67) else 3)
                effect = stat + f" +{amount}%" if stat != "Living" else "Living +1"
                local_effect = stats[stat] + (
                    f" +{amount}%" if stat != "Living" else " +1"
                )
                picks += [
                    nav(
                        f"{en} · {source or goods[j]} / {shops[j]} · {effect}",
                        f"{kr} · {raw_names.get(source,labels[j])} / {ko[shops[j]]} · {local_effect}",
                        name,
                        owns,
                    ),
                    choose,
                ]
                rows.insert(
                    0,
                    nav(
                        f"{en} · {goods[j]} · {effect}",
                        f"{kr} · {labels[j]} · {local_effect}",
                        slot,
                        eq(item, i),
                    ),
                )
                aiops = [
                    set_(item, i, guard, high(goods[j] + " Output", 1), low(other, i)),
                    set_(item, i, guard, high(goods[j] + " Output", 1), high(other, i)),
                ]
                ai[0:0] = aiops
                checks += [set_(origin, 1, eq(item, i), local)]
                on = require(eq(item, i), high(active, 0))
                if stat == "Living":
                    extras.append(set_("Craft Local", "[Craft Local]+1", on))
                else:
                    effects(on, **{stat: amount})
                if i == 63:
                    effects(require(on, high(q, 89)), Gold=5)
                    extras.append(
                        set_(
                            "Finance Firm Funds",
                            "min(9999,[Finance Firm Funds]+2)",
                            on,
                            high(q, 74),
                            high("Finance Firm Operating", 0),
                        )
                    )
                if i == 60:
                    checks.append(
                        set_("Craft Grants", 12, eq(item, i), high(origin, 0))
                    )
                    extras.append(
                        set_(
                            "Private Capital",
                            "min(999,[Private Capital]+2)",
                            on,
                            high(q, 74),
                        )
                    )
                tag = f"Brand {i}"
                deliveries.append(set_(tag + " Days", 6, eq(item, i), high(homeuse, 0)))
                for p in range(3):
                    lot = f"{tag} Lot {p}"
                    deliveries.append(
                        set_(
                            lot,
                            f"[{q}]+1",
                            eq(item, i),
                            high(ship, 0),
                            eq("Clearing Phase", p),
                            low(f"[{lot}] resource of [Major] Civilizations", 1),
                        )
                    )
                    deliveries.append(
                        set_(
                            stock0,
                            f"[{stock0}]-1",
                            eq(item, i),
                            high(ship, 0),
                            eq("Clearing Phase", p),
                            high(lot, 0),
                        )
                    )
            page(
                name,
                ge + " specialties",
                gk + " 명품",
                picks,
                slot,
                "Guilds, 100 private capital, listed source and plant. No duplicate.",
                "길드·민간 자본 100·표시 원료와 시설 필요. 중복 지정 불가. 조건 충족 시 지정 버튼이 나타납니다.",
            )
        run(
            prefix + "Select",
            ai
            + [set_(inp, j + 1, eq(item, i)) for i, (j, *_) in catalogue.items()]
            + [set_(q, 40, high(item, 0)), set_(plan, 4, high(item, 0))],
        )
        pre.append(
            trigger(
                prefix + "Select",
                empty,
                guild,
                high("Port AI", 0),
                high("Private Capital", 99),
            )
        )
        run(prefix + "Eligibility", checks)
        pre.append(trigger(prefix + "Eligibility", ready, high(item, 0)))
        for idx, (en, kr, cost0, out, delta) in enumerate(plans):
            pre.append(
                set_(need, cost0, eq(plan, idx), high(origin, 0), low(stock0, 13 - out))
            )
        rows += switch(
            slot,
            plan,
            [
                (f"{e} · {c} → {o} / Q{d:+}", f"{k} · {c} → {o} / 품질 {d:+}")
                for e, k, c, o, d in plans
            ],
        )
        rows += switch(
            slot,
            policy,
            [
                ("Home and exports", "내수 후 수출"),
                ("Exports only", "수출 전용"),
                ("Domestic only", "내수 전용"),
            ],
        )
        manage = require(user, high(item, 0))
        rows += [
            line_action(
                "Hire artisans · 100 gold / Q+5",
                "장인 초빙 · 100금 / 품질 +5",
                slot,
                require(manage, high("Gold", 99), low(practice, 1), low(q, 100)),
                "Gain [-100] [Gold]",
                plus(q, 5),
                setstock(practice, 6),
            ),
            line_action(
                "Cut costs · Q−10 / capital +30",
                "원가 절감 · 품질 -10 / 민간 자본 +30",
                slot,
                require(manage, high(q, 9), low(practice, 1)),
                plus(q, -10),
                plus("Private Capital", 30, 999),
                setstock(practice, 6),
            ),
            line_action(
                "Retire · discard stock, 50 capital, wait 12 turns",
                "지정 해제 · 재고 폐기, 민간 자본 50 소모, 12턴 대기",
                hub,
                require(manage, high("Private Capital", 49)),
                plus("Private Capital", -50, 999),
                setstock(lock, 12),
                *[
                    setstock(k, 0)
                    for k in (
                        item,
                        inp,
                        q,
                        stock0,
                        plan,
                        policy,
                        need,
                        used,
                        made,
                        active,
                        price,
                        origin,
                    )
                ],
            ),
        ]
        page(
            slot,
            f"Specialty {n}",
            f"제{n} 명품",
            rows,
            hub,
            "Inputs → units / quality change. Storage 12. Full batches only.",
            "투입 → 생산 / 품질 변화. 내수 우선, 재고 한도 12. 한 묶음이 들어갈 때 가동합니다.",
        )
        ops = [set_(made, 0), set_(active, yes(ref(used)))]
        for idx, (_, _, _, out, delta) in enumerate(plans):
            ops += [
                set_(made, out, high(active, 0), eq(plan, idx)),
                set_(
                    q,
                    f"min(100,max(0,[{q}]+({delta})))",
                    high(active, 0),
                    eq(plan, idx),
                ),
            ]
        ops += [
            set_(
                q, f"min(100,[{q}]+[Charter Prestige])", high(item, 59), high(active, 0)
            ),
            set_(
                q,
                f"[{q}]-min(1,{yes(ref(q)+'-89')}+1-([turns]-2*floor([turns]/2)))",
                high(q, 74),
            ),
            set_(stock0, f"[{stock0}]+[{made}]"),
            set_(price, price_expr(q).replace(ref(q), "(" + ref(q) + "+1)")),
            set_(homeuse, 0),
            set_(homeuse, 1, high(stock0, 0), eq(policy, 0)),
            set_(homeuse, 1, high(stock0, 0), eq(policy, 2)),
            set_(stock0, f"[{stock0}]-[{homeuse}]"),
            set_(ship, 0),
            set_(
                ship,
                1,
                high(stock0, 0),
                low(policy, 2),
                high("Craft License", 0),
                high("Trade Partners", 0),
            ),
            *deliveries,
            set_("Craft Price", 0),
            set_("Craft Price", f"min([{stock0}],[Craft Clients])", low(policy, 2)),
            set_(stock0, f"[{stock0}]-[Craft Price]"),
            set_("Craft Clients", "[Craft Clients]-[Craft Price]"),
            set_("Craft Outlet", "[Craft Outlet]+[Craft Price]"),
            set_(
                "Craft Revenue", f"[Craft Revenue]+[Craft Price]*floor([{price}]*0.7)"
            ),
        ]
        run(prefix + "Make", ops + extras)
        finish.append(trigger(prefix + "Make", high(item, 0), ready))
    finish += [
        set_("Craft Count", "[Craft Count]+1", high(f"Brand {i} Days", 0))
        for i in catalogue
    ]
    finish += [
        set_(
            "Craft Living",
            "[Craft Local]+"
            + "+".join(
                f"{a}*{yes('[Craft Count]-'+str(t-1))}"
                for t, a in [(1, 1), (2, 1), (3, 1), (5, 2), (8, 2), (12, 1)]
            ),
        ),
        set_(
            "Craft Fame",
            "min(100,max(0,[Craft Fame]-1+2*[Craft Sales]+[Craft Outlet]))",
        ),
    ]
    for k, event in [
        ("Craft Spending", "Port debit"),
        ("Craft Revenue", "Port credit"),
    ]:
        finish += [set_("Cash Clearing", ref(k)), trigger(event, high(k, 0))]
    for start, end, amount in [(3, 4, 2), (5, 7, 3), (8, 67, 5)]:
        effects(between("Craft Count", start, end), Culture=amount)
    for n in (1, 2):
        # Ring-fence the other slot before ordering expensive inputs.
        pre.append(
            set_(
                f"Craft {n} Need",
                0,
                eq(f"Craft {n} Item", 60),
                high("Charter Hide Mode", 0),
                low("Charter Pelts", 2),
            )
        )
        finish.append(
            set_(
                "Charter Pelts",
                "max(0,[Charter Pelts]-2)",
                eq(f"Craft {n} Item", 60),
                high(f"Craft {n} Used", 0),
                high("Charter Hide Mode", 0),
            )
        )
    run("Craft preparation", pre)
    run("Craft production", finish)
    page(
        hub,
        "National specialties",
        "명품과 특산 산업",
        ui,
        home,
        "Guilds and 100 private capital. Consumption lasts six turns.",
        "길드·민간 자본 100 필요. 최근 6턴 소비한 종류에 따라 생활 목표와 문화 증가.",
    )
    page(
        market,
        "Specialty market",
        "국제 명품 시장",
        book,
        hub,
        "Last offers. Purchases reserve at least 50 gold.",
        "직전 결산 매물. 최소 50금 보전. 도시국가 납품은 단가의 70%입니다.",
    )


specialties()
