"""Finance stories, using the existing investor cooldown and priority queue."""

metric("Banking Network", "은행 수", b("Bank"))


def incident(en, kr, guard, body, local, *choices):
    story5(en, kr, require(high("Market Age", 19), guard), body, local, *choices)


incident(
    "Deposit Panic",
    "민간 은행 인출 쇄도",
    require(
        low("Business Confidence", 25), high("Banking Network", 0), high(capital, 29)
    ),
    "Depositors are queuing outside banks.",
    "예금 인출이 몰립니다. 지급 보증에 나설까요?",
    deal(
        "Guarantee · gold −10% for 6 turns, confidence +15",
        "지급 보증 · 6턴 금 −10%, 신뢰 +15",
        limited("Gold", -10, 6),
        trust(15),
    ),
    deal(
        "Let banks settle · capital −30, unrest +5",
        "은행 자율 청산 · 민간 자본 −30, 불만 +5",
        cap(-30),
        unrest(5),
    ),
)
incident(
    "Corporate Rescue",
    "대기업 구제 요청",
    require(high("Merger Targets", 1), high(capital, 79), match("Legacy Choice", 1)),
    "A group requests support for distressed lines.",
    "대기업이 장기 적자 부문 지원을 요청했습니다.",
    deal(
        "Restructure · capital −80, relief for five settlements",
        "구조조정 · 자본 −80, 5회 감산 유예",
        cap(-80),
        *[setstock(x + " Support", 6) + " " + high(x + " Loss", 2) for x in goods[8:]]
    ),
    deal(
        "Refuse · confidence −6, speculation −10",
        "거절 · 신뢰 −6, 투기 −10",
        trust(-6),
        heat(-10),
    ),
)
incident(
    "Mass Layoffs",
    "노동자 대량 해고",
    high("Displaced Workers", 4),
    "Factories have released workers.",
    "공장들이 한꺼번에 인원을 줄였습니다.",
    deal(
        "Retrain · gold −6% for 6 turns, 4 fewer displaced",
        "재교육 · 6턴 금 −6%, 실직자 4명 감소",
        limited("Gold", -6, 6),
        setstock("Displaced Workers", "max(0,[Displaced Workers]-4)"),
    ),
    deal("No intervention · unrest +7", "불개입 · 불만 +7", unrest(7)),
)
incident(
    "Corporate Insolvency",
    "기업 도산",
    require(high("Merger Targets", 0), low("Business Confidence", 45)),
    "An insolvent supplier faces liquidation.",
    "장기 적자 업종의 납품업체가 도산 위기에 놓였습니다.",
    deal(
        "Bridge loan · gold −8% for 5 turns, confidence +6",
        "긴급 대출 · 5턴 금 −8%, 신뢰 +6",
        limited("Gold", -8, 5),
        trust(6),
    ),
    deal(
        "Liquidate · capital −15, unrest +6",
        "청산 · 민간 자본 최대 15 감소, 불만 +6",
        cap(-15),
        unrest(6),
    ),
)
incident(
    "Industrial Hollowing",
    "산업 공동화",
    require(high("Import Reliance", 34), high("Distressed Industries", 0)),
    "Import competition is displacing local production.",
    "수입 의존도 35% 이상인 시장에서 적자 기업이 경쟁력을 잃고 있습니다.",
    deal(
        "Local contracts · gold −5%, production +8% for 8 turns",
        "국내 발주 · 8턴 금 −5%, 생산력 +8%",
        limited("Gold", -5, 8),
        limited("Production", 8, 8),
    ),
    deal(
        "Accept imports · unrest +4, capital +15",
        "수입 허용 · 불만 +4, 민간 자본 +15",
        unrest(4),
        cap(15),
    ),
)
incident(
    "Industrial Innovation",
    "기술 혁신",
    high("Innovation Streak", 2),
    "Three settlements of high returns in electronics or computing.",
    "전자제품 또는 컴퓨터 산업에서 3회 연속 고수익이 발생했습니다.",
    deal(
        "Publish · science +10% for 8 turns",
        "공개 · 8턴 과학 +10%",
        limited("Science", 10, 8),
    ),
    deal(
        "License · capital +25, speculation +5",
        "특허 판매 · 자본 +25, 투기 +5",
        cap(25),
        heat(5),
    ),
)
incident(
    "Foreign Investment",
    "해외 투자 유치",
    require(
        high("Business Confidence", 79),
        high("Foreign Partners", 0),
        high("Trade Exposure", 1),
    ),
    "An overseas partner proposes a joint venture.",
    "자유 무역과 높은 신뢰도를 바탕으로 해외 기업이 합작을 제안했습니다.",
    deal(
        "Accept · capital +50, speculation +10",
        "유치 · 자본 +50, 투기 +10",
        cap(50),
        heat(10),
    ),
    deal(
        "Local partners · production +5% for 6 turns",
        "국내 기업 우대 · 6턴 생산력 +5%",
        limited("Production", 5, 6),
    ),
)
incident(
    "Construction Rush",
    "민간 건설 열풍",
    require(
        high(capital, 349),
        high("High Returns", 2),
        high("Shortage Count", 0),
        high(build_wait, 1),
        low(mode, 2),
    ),
    "Investors want to expedite the next project.",
    "고수익 기업이 다음 건설을 앞당기려 합니다.",
    deal(
        "Expedite · capital −25, ready next turn",
        "조기 착공 · 자본 −25, 다음 턴 재검토",
        cap(-25),
        setstock(build_wait, 1),
    ),
    deal("Keep schedule · confidence +3", "일정 유지 · 신뢰 +3", trust(3)),
)
# Give bank runs priority over capital flight. Sector-specific crises precede generic mergers.
new_cases = cases[-8:]
del cases[-8:]
cases.insert(2, new_cases[0])
cases[-4:-4] = new_cases[1:]
