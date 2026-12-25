"""Corporate legislation shares the ordinary session, cost and recess."""


def enterprise_laws():
    for name, local, options in [
        (
            "Corporate Ownership",
            "기업 소유",
            [
                ("Family Firms", "가족 기업", dict(growth=3)),
                ("Private Enterprise", "민영 기업", dict(Gold=3)),
                ("Joint Stock Companies", "주식회사", dict(Science=3)),
                ("Public Corporations", "공기업", dict(Production=3)),
                ("Worker Ownership", "노동자 소유", dict(Culture=3)),
            ],
        ),
        (
            "Market Competition",
            "시장 경쟁",
            [
                ("Unrestricted Mergers", "자유 합병", dict(Gold=4)),
                ("Merger Review", "합병 심사", dict(Gold=1)),
                ("Competition Act", "공정거래법", dict(growth=3)),
                ("Group Incentives", "기업집단 육성", dict(Production=4)),
                ("Mandatory Divestiture", "강제 분할", dict(Culture=4)),
            ],
        ),
        (
            "Profit Tax",
            "법인세",
            [(f"Profit tax {i}%", f"법인세 {i}%", {}) for i in range(0, 41, 10)],
        ),
        (
            "Foreign Equity",
            "외국인 투자",
            [
                ("Capital Controls", "외자 금지", dict(Culture=4)),
                ("Screened Investment", "외자 심사", dict(Gold=2)),
                ("Open Investment", "외자 허용", dict(Gold=1)),
                ("Investment Incentives", "외자 유치", dict(Gold=-2, Science=4)),
            ],
        ),
    ]:
        branch(name, local, "Renaissance", options)


enterprise_laws()
