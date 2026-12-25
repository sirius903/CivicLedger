"""Assembly sessions and bankruptcy. Runs after economy.py creates the market rules."""


# A player can restructure the debt or liquidate an entire industry.
def default_option(en, kr, actions):
    return dict(
        text=tr(en, kr),
        uniques=[
            setstock("Default Grace", 30),
            setstock("Insolvent Turns", 0),
            setstock("Private Capital", "floor([Private Capital]/2)"),
            setstock("Event Delay", 8),
        ]
        + actions,
    )


offers = [
    default_option(
        "Restructure debt",
        "채무 재조정",
        [
            "Gain [100] [Gold]",
            bonus("Production", -15) + " <for [8] turns>",
            bonus("Gold", -10) + " <for [8] turns>",
        ],
    ),
    default_option(
        "Emergency austerity",
        "긴급 긴축",
        [
            "Gain [180] [Gold]",
            "[-1] population [in capital]",
            bonus("growth", -20) + " <for [8] turns>",
            "Only available " + high("[Population] in [in capital] Cities", 1),
        ],
    ),
]
for name in shops:
    cls = [
        f"Only available {high('['+name+'] Buildings',0)}",
        f"Remove [{name}] [in all cities]",
        "Gain [150] [Gold]",
    ]
    if name in shops[:8]:
        cls.insert(1, f"Remove [{name} Expansion] [in all cities]")
    offers.append(
        default_option("Close all " + name + " sites", ko[name] + " 전국 폐쇄", cls)
    )
event(
    1,
    "Sovereign Default",
    "국가 파산",
    "Three turns at or below −100 Gold. Half of private capital is lost. Closing an industry removes all its sites and expansions.",
    "국고가 3턴 연속 −100 이하입니다. 민간 자본 절반을 잃습니다. 산업 폐쇄 시 해당 시설과 증설분이 모든 도시에서 사라집니다.",
    *offers,
)
events[-1]["civilopediaText"] = [
    dict(extraImage="LedgerEvents/Default", imageSize=52, centered=True)
]
# Pay only on passage. A single integer per field makes mutually exclusive laws atomic.
metric(
    "Political Power",
    "정치력",
    f"min(120,[Political Power]+{yes('[Era number]')}*(2+{yes(b('Legislative Hall'))}))",
)
resources[-1]["uniques"] = [
    "Stockpiled",
    "Cannot be traded",
    "Not shown on world screen " + low("Era number", 1),
    comment(
        "Earn 2 per turn from the Classical era and 1 extra with a Legislative Hall. Passing a law costs 30. Maximum 120.",
        "고전 시대부터 턴당 2, 의사당 보유 시 추가 1. 법률 제정·개정 비용 30, 상한 120.",
    ),
]
buildings.append(
    dict(
        name=tr("Legislative Hall", "의사당"),
        cost=90,
        requiredTech="Philosophy",
        culture=1,
        uniques=[
            comment(
                "Adds 1 Political Power per turn nationwide. Multiple halls do not stack.",
                "전국 정치력 수급을 매 턴 1 늘립니다. 여러 곳에 지어도 중복되지 않습니다.",
            )
        ],
    )
)
metric("Recess", "의회 휴회", "max(0,[Recess]-1)")


def menu(name, label, body, local, choices):
    events.append(
        dict(
            name=tr(name, label),
            text=tr(body, local),
            presentation="Alert",
            choices=choices,
        )
    )


def later():
    return dict(
        text=tr("Adjourn for 10 turns", "10턴 휴회"),
        uniques=[
            setstock("Recess", 10),
            "[-95]% weight to this choice for AI decisions",
        ],
    )


def go(en, kr, target, era=1, icon=None):
    item = dict(
        text=tr(en, kr),
        uniques=[
            "Only available " + high("Era number", era - 1),
            f"Triggers a [{target}] event <hidden from users>",
        ],
    )
    if icon:
        item["civilopediaText"] = [dict(extraImage=icon, imageSize=32, centered=True)]
    return item


stats_kr = {
    "growth": "성장",
    "Science": "과학",
    "Culture": "문화",
    "Gold": "금",
    "Production": "생산력",
}
notes = {
    "Private Concessions": (
        "Iron and coal bonus, private capital +1",
        "철·석탄 증산, 민간 자본 +1",
    ),
    "Public Mining": ("Iron and coal bonus", "철·석탄 증산"),
    "Nationalized Mines": ("Private capital inflow −1", "민간 자본 유입 −1"),
    "Duty Free Luxuries": ("Premium orders +1", "고급품 주문 +1"),
    "Luxury Excise": ("Upper living standards −2", "상류층 생활 수준 −2"),
    "Progressive Duties": (
        "Upper living standards −4, unrest −1",
        "상류층 생활 수준 −4, 불만 −1",
    ),
    "Sumptuary Code": (
        "Premium orders −1 and upper living standards −6",
        "고급품 주문 −1, 상류층 생활 수준 −6",
    ),
    "State Depots": ("Storage +5 per staple and fuel", "저장 품목별 한도 +5"),
    "Export Licensing": (
        "Strategic commodity quotas −1",
        "산업철·산업탄·강재·탄약·연료의 수출 한도 −1",
    ),
    "War Rations": (
        "At war, civilian fuel orders −1 and living target −3",
        "전시 민간 연료 수요 −1, 생활 목표 −3",
    ),
    "Laissez Faire": ("Private capital inflow +1", "민간 자본 유입 +1"),
    "Consumption Levy": ("Living target −4", "생활 목표 −4"),
    "Graduated Income Tax": ("Upper living standards −5", "상류층 생활 수준 −5"),
    "Light Taxation": ("Living target +4", "생활 목표 +4"),
    "Heavy Taxation": (
        "Living target −5, unrest +1 per turn",
        "생활 목표 −5, 턴당 불만 +1",
    ),
    "Closed Markets": ("No foreign price transmission", "해외 시세 전파 차단"),
    "Open Markets": ("Double foreign price sensitivity", "해외 시세 민감도 2배"),
    "Reserve Banking": ("Speculation −2 per turn", "턴당 투기 열기 −2"),
    "Credit Expansion": ("Speculation +2 per turn", "턴당 투기 열기 +2"),
    "Public Banking": ("Private capital inflow +1", "민간 자본 유입 +1"),
    "Factory Discipline": ("Unrest +1 per turn", "턴당 불만 +1"),
    "Limited Hours": ("Unrest −1 per turn", "턴당 불만 −1"),
    "Collective Bargaining": ("Unrest −1 per turn", "턴당 불만 −1"),
    "Poor Relief": (
        "Living target +3, working class +5",
        "생활 목표 +3, 하류층 생활 수준 +5",
    ),
    "Universal Welfare": (
        "Living target +5, working class +5, unrest −1 per turn",
        "생활 목표 +5, 하류층 생활 수준 +5, 턴당 불만 −1",
    ),
    "Public Schools Act": ("Middle living standards +3", "중산층 생활 수준 +3"),
    "Equal Employment": ("One extra worker per five people", "인구 5명당 노동 +1"),
    "Open Immigration": ("One extra worker per five people", "인구 5명당 노동 +1"),
    "Volunteer Service": (
        "War fatigue grows 1 slower per turn",
        "전시 피로도 증가량 −1",
    ),
    "Mass Mobilization": (
        "War fatigue grows 1 faster and wartime labor losses double",
        "전시 피로도 증가량 +1, 전시 노동 손실 2배",
    ),
}
# Reuse existing theme icons without changing atlas coordinates.
corporate_icons = {row[0]: branches[i][0] for i, row in enumerate(branches[17:])}
law_icons = {
    opt[0]: branches[i][3][j % len(branches[i][3])][0]
    for i, row in enumerate(branches[17:])
    for j, opt in enumerate(row[3])
}
for name, key, _, opts in branches[17:]:
    for idx, (title, _, _) in enumerate(opts):
        notes[title] = {
            "Corporate Ownership": [
                ("Local firms retain 2 extra", "비그룹 이익 +2"),
                ("Private earnings +4", "민영 이익 +4"),
                ("Joint earnings +4", "합작 이익 +4"),
                ("State earnings +4", "국영 이익 +4"),
                ("Cooperative earnings +4", "협동조합 이익 +4"),
            ],
            "Market Competition": [
                ("Share +10", "점유율 +10"),
                ("Share ceiling 65%", "점유율 상한 65%"),
                ("Share ceiling 50%", "점유율 상한 50%"),
                ("Group earnings +5", "그룹 이익 +5"),
                (
                    "No groups, share capped at 40%",
                    "그룹 해체 및 금지, 점유율 상한 40%",
                ),
            ],
            "Profit Tax": [
                (
                    "Retained profit falls by the tax, revenue paid in gold",
                    "이익에서 세액 차감 후 국고 수입으로 전환",
                )
            ]
            * 5,
            "Foreign Equity": [
                ("No foreign entry", "외자 설립 금지"),
                ("Two partners required", "교역 상대 2개국 필요"),
                ("One partner required", "교역 상대 1개국 필요"),
                (
                    "Foreign earnings +4, one partner required",
                    "외자 이익 +4, 교역 상대 1개국 필요",
                ),
            ],
        }[name][idx]
assert set(notes) <= set(law_ids)
buildings[-1]["civilopediaText"] = [
    dict(
        text=tr(
            "Parliament opens from the Classical era with at least 30 Political Power. Enact one law per session. Replacing a law adds 5 unrest. Sessions are separated by at least 10 turns.",
            "고전 시대부터 정치력이 30 이상이면 의회가 열립니다. 회기마다 한 법률을 정하며 개정 시 불만이 5 증가합니다. 다음 회기까지 최소 10턴이 걸립니다.",
        )
    )
]
sections = [
    ("Corporate Affairs", "기업과 경쟁", [17, 18, 19, 20]),
    ("Economy and Finance", "경제와 재정", [0, 1, 2, 3, 4]),
    ("Labor and Society", "노동과 사회", [5, 6, 7, 8, 9]),
    ("Rights and Defense", "권리와 국방", [10, 11, 12, 13]),
    ("Resource Governance", "자원과 산업", [14, 15, 16]),
]
parent_group = {branches[i][0]: group for group, _, ids in sections for i in ids}


def assembly_back(en, kr, target):
    # Human-only navigation. No changes to laws, resources or recess.
    return dict(
        text=tr(en, kr),
        uniques=[
            "Only available <for [Human player] Civilizations>",
            f"Triggers a [{target}] event <for [Human player] Civilizations> <hidden from users>",
        ],
    )


for name, key, era_id, options in branches:
    choices = []
    for i, (title, label, stats) in enumerate(options, 1):
        desc = ", ".join(f"{k} {n:+}%" for k, n in stats.items())
        local = ", ".join(f"{stats_kr[k]} {n:+}%" for k, n in stats.items())
        if title in notes:
            desc += (" · " if desc else "") + notes[title][0]
            local += (" · " if local else "") + notes[title][1]
        checks = [
            "Only available " + high("Political Power", 29),
            "Only available " + high("Era number", era_id - 1),
            "Unavailable " + between(key, i, i),
        ]
        changes = [
            "Instantly consumes [30] [Political Power] <hidden from users>",
            setstock("Social Unrest", f"min(100,[Social Unrest]+5*min(1,[{key}]))"),
            setstock(key, i),
            setstock("Recess", 10),
        ]
        # Immediate constituency reactions are shown in the vote itself.
        reactions = {
            "Graduated Income Tax": (
                "Upper-class opposition · unrest +3 if present",
                "상류층 존재 시 반발 · 불만 +3",
                setstock(
                    "Social Unrest",
                    "min(100,[Social Unrest]+3*" + yes("[Upper Households]") + ")",
                ),
            ),
            "Open Markets": (
                "Distressed sectors · up to +5 unrest",
                "장기 적자 업종당 불만 +1, 최대 5",
                setstock(
                    "Social Unrest",
                    "min(100,[Social Unrest]+min(5,[Distressed Industries]))",
                ),
            ),
            "Nationalized Mines": (
                "Capital flight · lose 10%",
                "자본 유출 · 민간 자본 10% 감소",
                setstock("Private Capital", "floor(0.9*[Private Capital])"),
            ),
            "Universal Welfare": (
                "Worker support · unrest −4",
                "하류층 지지 · 불만 −4",
                setstock("Social Unrest", "max(0,[Social Unrest]-4)"),
            ),
        }
        if title in reactions:
            note, kr_note, reaction = reactions[title]
            desc += " · " + note
            local += " · " + kr_note
            changes.append(reaction)
        if name == "Labor Code" and title != "Limited Hours":
            desc += " · Repealing limited hours adds 4 unrest"
            local += " · 노동시간 제한 폐지 시 불만 +4"
            changes.insert(
                2,
                setstock(
                    "Social Unrest",
                    "min(100,[Social Unrest]+4*" + law("Limited Hours") + ")",
                ),
            )
        art = dict(
            extraImage="LawIcons/" + law_icons.get(title, title),
            imageSize=32,
            centered=True,
        )
        choices.append(
            dict(
                text=title,
                civilopediaText=[art, dict(text=tr(desc, local))],
                uniques=checks + changes,
            )
        )
        choices.append(
            dict(
                text=tr("In force · " + title, "시행 중 · " + label),
                civilopediaText=[art, dict(text=tr(desc, local))],
                uniques=[
                    "Only available " + between(key, i, i),
                    setstock("Recess", 10),
                    "[-100]% weight to this choice for AI decisions",
                ],
            )
        )
    menu(
        "Vote on " + name,
        ko[name] + " 표결",
        name
        + " · Spend 30 Political Power. Replacement adds 5 unrest. Keeping the current law ends the session at no cost.",
        ko[name]
        + " · 정치력 30 소모. 개정 시 불만 5 증가. 시행 중인 법률을 누르면 무료로 유지하고 10턴 휴회합니다.",
        choices
        + [assembly_back("Back to fields", "분야 목록으로", parent_group[name])],
    )
for group, kr, ids in sections:
    items = [
        go(
            name,
            ko[name],
            "Vote on " + name,
            era_id,
            "DepartmentIcons/" + corporate_icons.get(name, name),
        )
        for name, _, era_id, _ in [branches[i] for i in ids]
    ]
    menu(
        group,
        kr,
        "Select a field · " + group,
        "분야 선택 · " + kr,
        items
        + [assembly_back("Back to agendas", "의제 목록으로", "Legislative Session")],
    )
menu(
    "Legislative Session",
    "의회 개회",
    "Browse freely without ending the session. Passing a law costs 30 Political Power.",
    "휴회 없이 여러 분야를 살펴볼 수 있습니다. 제정·개정할 때만 정치력 30을 씁니다.",
    [
        go(group, kr, group, min(branches[i][2] for i in ids))
        for group, kr, ids in sections
    ]
    + [later()],
)
events[-1]["civilopediaText"] = [
    dict(extraImage="LedgerEvents/Session", imageSize=52, centered=True)
]
metric(
    "Agenda Conflict",
    "의제 충돌",
    yes("[Incident Roll]") + "*" + yes("2-[Event Delay]"),
)
rules.append(
    "Triggers a [Legislative Session] event <upon turn end> <for [Major] Civilizations> "
    + high("Cities", 0)
    + " "
    + high("Political Power", 29)
    + " "
    + high("Era number", 0)
    + " "
    + low("Recess", 1)
    + " "
    + low("Next Incident", 1)
    + " "
    + low("Agenda Conflict", 1)
    + " <hidden from users>"
)
