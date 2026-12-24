"""Build a lookup table for the Chinese solar terms used by the calendar.

The app displays Qingming (a statutory holiday), Dongzhi and Qiufen (traditional
or observance days).  Their Gregorian dates move between the 20th, 21st and 22nd
of a month, so they are precomputed rather than approximated with a formula.

Requires the pure-Python `lunar_python` package (v1.5.0 was used to build the
checked-in table).  It was downloaded from PyPI into research/_pydeps_extract
for this build; the generated JSON is self-contained and committed.
"""

from __future__ import annotations

import json
import sys
from calendar import monthrange
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "_pydeps_extract" / "lunar_python-1.5.0"))

from lunar_python import Solar  # noqa: E402

TERMS = {"清明": "qingming", "冬至": "dongzhi", "秋分": "qiufen"}
YEAR_START = 1900
YEAR_END = 2100


def main() -> None:
    table: dict[str, dict[str, str]] = {key: {} for key in TERMS.values()}
    for year in range(YEAR_START, YEAR_END + 1):
        for month in range(1, 13):
            for day in range(1, monthrange(year, month)[1] + 1):
                solar = Solar.fromYmd(year, month, day)
                term = solar.getLunar().getJieQi()
                if term in TERMS:
                    table[TERMS[term]][str(year)] = f"{month:02d}-{day:02d}"
        if year % 25 == 0:
            print(f"computed through {year}")
    for term, values in table.items():
        missing = [year for year in range(YEAR_START, YEAR_END + 1) if str(year) not in values]
        print(f"{term}: {len(values)} years; missing: {missing[:5]}")
    out = ROOT / "MonoCalendar" / "Resources" / "solar_terms.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(table, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("Wrote", out)
    print("Spot check:", {term: table[term].get("2026") for term in TERMS.values()})


if __name__ == "__main__":
    main()
