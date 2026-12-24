"""Independent Python check of the bundled schedule.

This mirrors the Swift rules using lunar_python for lunar dates and the checked-in
solar-term table. It is a data validation tool, not part of the app.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "_pydeps_extract" / "lunar_python-1.5.0"))

from lunar_python import Solar  # noqa: E402

TERMS = json.loads((ROOT / "MonoCalendar" / "Resources" / "solar_terms.json").read_text(encoding="utf-8"))
HOLIDAYS = json.loads((ROOT / "MonoCalendar" / "Resources" / "holidays.json").read_text(encoding="utf-8"))["holidays"]


def weekday(d: date) -> int:
    return ((d.weekday() + 1) % 7) + 1


def easter(year: int) -> date:
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    n = h + l - 7 * m + 114
    return date(year, n // 31, n % 31 + 1)


def weekday_date(year: int, month: int, wd: int, nth: int) -> date | None:
    import calendar

    total = calendar.monthrange(year, month)[1]
    if nth > 0:
        first = date(year, month, 1)
        off = (wd - weekday(first) + 7) % 7
        day = 1 + off + (nth - 1) * 7
        return date(year, month, day) if day <= total else None
    last = date(year, month, total)
    last_occ = total - (weekday(last) - wd + 7) % 7
    day = last_occ - (abs(nth) - 1) * 7
    return date(year, month, day) if day >= 1 else None


def lunar_parts(d: date) -> tuple[int, int, bool] | None:
    lunar = Solar.fromYmd(d.year, d.month, d.day).getLunar()
    month = lunar.getMonth()
    return abs(month), lunar.getDay(), month < 0


def matches(rule: dict, d: date) -> bool:
    kind = rule["type"]
    if kind == "fixed":
        return d.month == rule["month"] and d.day == rule["day"]
    if kind == "lunar":
        parts = lunar_parts(d)
        return bool(parts and not parts[2] and parts[0] == rule["month"] and parts[1] == rule["day"])
    if kind == "lunarNewYearEve":
        nxt = d + timedelta(days=1)
        parts = lunar_parts(nxt)
        return bool(parts and not parts[2] and parts[0] == 1 and parts[1] == 1)
    if kind == "solarTerm":
        mmdd = TERMS[rule["term"]].get(str(d.year))
        if not mmdd:
            return False
        month, day = (int(value) for value in mmdd.split("-"))
        return date(d.year, month, day) + timedelta(days=rule.get("offset", 0)) == d
    if kind == "easter":
        return easter(d.year) + timedelta(days=rule.get("offset", 0)) == d
    if kind == "nthWeekday":
        return weekday_date(d.year, rule["month"], rule["weekday"], rule["nth"]) == d
    raise ValueError(kind)


def occurrences(d: date, filter_: str = "all") -> list[dict]:
    result = []
    for holiday in HOLIDAYS:
        if filter_ != "all" and filter_ not in holiday["tags"]:
            continue
        if matches(holiday["rule"], d):
            result.append(holiday)
    result.sort(key=lambda h: (_RANK[h["kind"]], h["name"], h["id"]))
    return result


_RANK = {
    "statutory": 0,
    "traditional": 1,
    "internationalFestival": 2,
    "chinaDay": 3,
}


def check(year: int, month: int, day: int, expected: str, present: bool = True) -> list[str]:
    actual = [h["name"] for h in occurrences(date(year, month, day))]
    if present and expected not in actual:
        return [f"MISSING {expected} on {year}-{month:02d}-{day:02d}: {actual}"]
    if not present and expected in actual:
        return [f"UNEXPECTED {expected} on {year}-{month:02d}-{day:02d}: {actual}"]
    return []


CASES = [
    (2026, 1, 1, "元旦", True),
    (2026, 2, 16, "除夕", True),
    (2026, 2, 17, "春节", True),
    (2026, 4, 5, "清明节", True),
    (2026, 5, 1, "国际劳动节", True),
    (2026, 6, 19, "端午节", True),
    (2026, 9, 25, "中秋节", True),
    (2026, 10, 1, "国庆节", True),
    (2026, 2, 15, "春节", False),
    (2026, 1, 26, "腊八节", True),
    (2026, 2, 10, "小年（北方）", True),
    (2026, 2, 11, "小年（南方）", True),
    (2026, 3, 3, "元宵节", True),
    (2026, 3, 20, "龙抬头", True),
    (2026, 8, 19, "七夕节", True),
    (2026, 8, 27, "中元节", True),
    (2026, 10, 18, "重阳节", True),
    (2027, 1, 15, "腊八节", True),
    (2025, 7, 25, "七夕节", False),
    (2025, 8, 29, "七夕节", True),
    (2025, 4, 4, "清明节", True),
    (2025, 4, 3, "寒食节", True),
    (2026, 4, 4, "寒食节", True),
    (2025, 12, 21, "冬至", True),
    (2026, 12, 22, "冬至", True),
    (2026, 9, 23, "中国农民丰收节", True),
    (2026, 9, 22, "中国农民丰收节", False),
    (2024, 3, 31, "复活节", True),
    (2025, 4, 20, "复活节", True),
    (2026, 4, 5, "复活节", True),
    (2026, 4, 3, "耶稣受难日", True),
    (2026, 4, 6, "复活节星期一", True),
    (2026, 2, 14, "情人节", True),
    (2026, 12, 24, "平安夜", True),
    (2026, 12, 25, "圣诞节", True),
    (2026, 5, 10, "母亲节", True),
    (2026, 6, 21, "父亲节", True),
    (2026, 10, 12, "加拿大感恩节", True),
    (2026, 11, 26, "感恩节", True),
    (2026, 11, 25, "感恩节", False),
    (2026, 5, 17, "全国助残日", True),
    (2026, 3, 30, "全国中小学生安全教育日", True),
    (2026, 3, 8, "国际妇女节", True),
    # Removed categories must stay removed.
    (2026, 2, 2, "世界湿地日", False),
    (2026, 5, 9, "世界候鸟日", False),
    (2026, 7, 14, "法国国庆日", False),
    (2026, 10, 24, "联合国日", False),
]


def main() -> None:
    errors: list[str] = []
    print(f"Total holidays: {len(HOLIDAYS)}")
    print("Kinds:", dict(sorted(Counter(h["kind"] for h in HOLIDAYS).items())))
    assert len(HOLIDAYS) == 74
    assert {h["kind"] for h in HOLIDAYS} <= set(_RANK)
    for case in CASES:
        errors += check(*case)
    for month in range(1, 13):
        counts = sum(len(occurrences(date(2026, month, day))) for day in range(1, 32) if _valid(2026, month, day))
        print(f"2026-{month:02d}: {counts} occurrences")
    if errors:
        print("\nFAILURES:")
        for error in errors:
            print(" ", error)
        raise SystemExit(1)
    print(f"\nAll {len(CASES)} checks passed.")
    print("\nSelected day 2026-04-05:")
    for holiday in occurrences(date(2026, 4, 5)):
        print(" ", holiday["kind"], holiday["name"], holiday["shortName"])
    print("\nSelected day 2026-03-08:")
    for holiday in occurrences(date(2026, 3, 8)):
        print(" ", holiday["kind"], holiday["name"])


def _valid(year: int, month: int, day: int) -> bool:
    import calendar

    return day <= calendar.monthrange(year, month)[1]


if __name__ == "__main__":
    main()
