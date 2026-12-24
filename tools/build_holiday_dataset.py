"""Build the offline holiday database bundled with the iOS app.

The app keeps only four curated groups:
  * 中国法定节假日
  * 中国传统节日
  * 中国纪念日
  * 常见国际/西方节日

Input:  tools/curated_holidays.py
Output: MonoCalendar/Resources/holidays.json
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from curated_holidays import CURATED

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "MonoCalendar" / "Resources" / "holidays.json"

ALLOWED_KINDS = {"statutory", "traditional", "chinaDay", "internationalFestival"}
ALLOWED_TAGS = {"china", "international"}
ALLOWED_RULES = {"fixed", "lunar", "lunarNewYearEve", "solarTerm", "easter", "nthWeekday"}


def validate(holidays: list[dict]) -> None:
    ids = [item["id"] for item in holidays]
    assert len(ids) == len(set(ids)), "Duplicate holiday ids"
    for item in holidays:
        assert item["kind"] in ALLOWED_KINDS, item
        assert set(item["tags"]) <= ALLOWED_TAGS, item
        assert item["rule"]["type"] in ALLOWED_RULES, item
        if item["shortName"] is not None:
            assert len(item["shortName"]) <= 5, (item["shortName"], item["name"])
        rule = item["rule"]
        if rule["type"] == "fixed":
            assert 1 <= rule["month"] <= 12
            assert 1 <= rule["day"] <= 31
        if rule["type"] == "lunar":
            assert 1 <= rule["month"] <= 12
            assert 1 <= rule["day"] <= 30
        if rule["type"] == "nthWeekday":
            assert 1 <= rule["month"] <= 12
            assert 1 <= rule["weekday"] <= 7
            assert rule["nth"] in (1, 2, 3, 4, 5, -1)
        if rule["type"] == "solarTerm":
            assert rule["term"] in {"qingming", "dongzhi", "qiufen"}, item


def main() -> None:
    holidays = list(CURATED)
    validate(holidays)
    OUT.write_text(
        json.dumps(
            {"version": 1, "holidays": holidays},
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    kinds = Counter(item["kind"] for item in holidays)
    tags = Counter(tag for item in holidays for tag in item["tags"])
    print(f"Wrote {len(holidays)} holidays to {OUT.relative_to(ROOT)}")
    print("Kinds:", dict(kinds))
    print("Tags:", dict(tags))


if __name__ == "__main__":
    main()
