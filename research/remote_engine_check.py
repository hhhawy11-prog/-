"""Run the Foundation-only Swift engine on Compiler Explorer (Linux Swift 5.10).

The workspace is Windows, so this gives the pure Swift calendar engine a real
compiler and runtime with Foundation's Chinese calendar implementation.
The SwiftUI layer cannot be checked here and is reviewed/compiled only in Xcode.
"""

from __future__ import annotations

import calendar
import json
import pathlib
import sys
import urllib.request
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate_schedule import CASES, occurrences  # noqa: E402

FILES = [
    "MonoCalendar/Models/DayKey.swift",
    "MonoCalendar/Models/Holiday.swift",
    "MonoCalendar/Services/CalendarMath.swift",
    "MonoCalendar/Services/LunarDate.swift",
    "MonoCalendar/Services/HolidayEngine.swift",
]


def raw_swift_string(text: str) -> str:
    assert '"""#' not in text
    # Triple-quoted Swift literals require the content to start on the next line.
    return '#"""\n' + text + '\n"""#'


def fnv1a32(text: str) -> int:
    value = 2166136261
    for byte in text.encode("utf-8"):
        value ^= byte
        value = (value * 16777619) & 0xFFFFFFFF
    return value


def main() -> None:
    holidays_json = (ROOT / "MonoCalendar/Resources/holidays.json").read_text(encoding="utf-8")
    terms_json = (ROOT / "MonoCalendar/Resources/solar_terms.json").read_text(encoding="utf-8")
    source = "\n\n".join((ROOT / path).read_text(encoding="utf-8") for path in FILES)

    expected_counts: dict[str, int] = {}
    for year in (2025, 2026, 2027):
        for month in range(1, 13):
            expected_counts[f"{year}-{month:02d}"] = sum(
                len(occurrences(date(year, month, day)))
                for day in range(1, calendar.monthrange(year, month)[1] + 1)
            )
    expected_hashes: dict[str, int] = {}
    for month in range(1, 13):
        for day in range(1, calendar.monthrange(2026, month)[1] + 1):
            names = [holiday["name"] for holiday in occurrences(date(2026, month, day))]
            expected_hashes[f"2026-{month:02d}-{day:02d}"] = fnv1a32("\n".join(names))

    lines = [
        "",
        "// ---- Remote verification harness (not part of the app) ----",
        "struct RemoteEmbeddedDataset: Decodable { let holidays: [HolidayDefinition] }",
        "let remoteHolidaysJSON = " + raw_swift_string(holidays_json),
        "let remoteTermsJSON = " + raw_swift_string(terms_json),
        "do {",
        "    let dataset = try JSONDecoder().decode(RemoteEmbeddedDataset.self, from: Data(remoteHolidaysJSON.utf8))",
        "    let terms = try JSONDecoder().decode(SolarTermTable.self, from: Data(remoteTermsJSON.utf8))",
        "    let engine = HolidayEngine(holidays: dataset.holidays, solarTerms: terms)",
        "    var failures = 0",
        "    var checks = 0",
        "    func check(_ condition: Bool, _ label: String) {",
        "        checks += 1",
        "        if !condition { failures += 1; print(\"FAIL:\", label) }",
        "    }",
        "    func names(_ y: Int, _ m: Int, _ d: Int, _ filter: HolidayFilter = .all) -> [String] {",
        "        engine.occurrences(on: DayKey(year: y, month: m, day: d), matching: filter).map { $0.holiday.name }",
        "    }",
        "    func expect(_ name: String, _ y: Int, _ m: Int, _ d: Int, _ present: Bool = true) {",
        "        let actual = names(y, m, d)",
        "        check(actual.contains(name) == present, \"\\(name) on \\(y)-\\(m)-\\(d) present=\\(present); got \\(actual)\")",
        "    }",
        "    func fnv1a32(_ text: String) -> UInt32 {",
        "        var value: UInt32 = 2166136261",
        "        for byte in text.utf8 {",
        "            value ^= UInt32(byte)",
        "            value = value &* 16777619",
        "        }",
        "        return value",
        "    }",
        "    check(engine.holidays.count == 74, \"holiday count == 74 (got \\(engine.holidays.count))\")",
        "    check(engine.holidays.filter { $0.kind == .statutory }.count == 8, \"statutory count\")",
        "    check(engine.holidays.filter { $0.kind == .traditional }.count == 13, \"traditional count\")",
        "    check(engine.holidays.filter { $0.kind == .chinaDay }.count == 29, \"chinaDay count\")",
        "    check(engine.holidays.filter { $0.kind == .internationalFestival }.count == 24, \"internationalFestival count\")",
        "    for holiday in engine.holidays {",
        "        if let caption = holiday.gridCaption { check(caption.count <= 5, \"caption too long: \\(caption)\") }",
        "    }",
    ]
    for year, month, day, name, present in CASES:
        lines.append(f'    expect("{name}", {year}, {month}, {day}, {str(present).lower()})')
    lines += [
        "    let leap = LunarCalendar.date(for: DayKey(year: 2025, month: 7, day: 25))",
        "    check(leap?.month == 6 && leap?.day == 1 && leap?.isLeapMonth == true, \"2025 leap sixth month conversion\")",
        "    check(leap?.text == \"闰六月初一\", \"leap lunar text: \\(leap?.text ?? \"nil\")\")",
        "    let qingming = LunarCalendar.date(for: DayKey(year: 2026, month: 4, day: 5))",
        "    check(qingming?.month == 2 && qingming?.day == 18 && qingming?.isLeapMonth == false, \"2026-04-05 lunar conversion\")",
        "    check(HolidayEngine.weekdayDate(year: 2026, month: 2, weekday: 2, nth: 5) == nil, \"5th Monday of Feb 2026 does not exist\")",
        "    check(HolidayEngine.easterSunday(in: 2026) == DayKey(year: 2026, month: 4, day: 5), \"Easter 2026\")",
        "    check(HolidayEngine.easterSunday(in: 2025) == DayKey(year: 2025, month: 4, day: 20), \"Easter 2025\")",
        "    check(HolidayEngine.easterSunday(in: 2024) == DayKey(year: 2024, month: 3, day: 31), \"Easter 2024\")",
        "    check(names(2026, 3, 8, .china).contains(\"国际妇女节\"), \"women's day is visible in china filter\")",
        "    check(names(2026, 3, 8, .international).contains(\"国际妇女节\"), \"women's day is visible in international filter\")",
        "    check(!names(2026, 2, 2).contains(\"世界湿地日\"), \"UN wetland day removed\")",
        "    check(!names(2026, 7, 14).contains(\"法国国庆日\"), \"national days removed\")",
        "    let decemberInternational = engine.occurrences(in: MonthKey(year: 2026, month: 12), matching: .international)",
        "    check(!decemberInternational.isEmpty && decemberInternational.allSatisfy { $0.holiday.tags.contains(.international) }, \"international filter tags\")",
        "    let expectedCounts = try JSONDecoder().decode([String: Int].self, from: Data("
        + raw_swift_string(json.dumps(expected_counts))
        + ".utf8))",
        "    for year in 2025...2027 {",
        "        for month in 1...12 {",
        "            let key = \"\\(year)-\\(String(format: \"%02d\", month))\"",
        "            let got = engine.occurrences(in: MonthKey(year: year, month: month)).count",
        "            check(got == expectedCounts[key], \"month \\(key): expected \\(expectedCounts[key]!) got \\(got)\")",
        "        }",
        "    }",
        "    let expectedHashes = try JSONDecoder().decode([String: UInt32].self, from: Data("
        + raw_swift_string(json.dumps(expected_hashes))
        + ".utf8))",
        "    var hashedDays = 0",
        "    for month in 1...12 {",
        "        for day in 1...CalendarMath.daysInMonth(MonthKey(year: 2026, month: month)) {",
        "            let key = \"2026-\\(String(format: \"%02d\", month))-\\(String(format: \"%02d\", day))\"",
        "            let got = fnv1a32(names(2026, month, day).joined(separator: \"\\n\"))",
        "            check(got == expectedHashes[key], \"full-day set \\(key): expected \\(expectedHashes[key]!) got \\(got)\")",
        "            hashedDays += 1",
        "        }",
        "    }",
        "    check(hashedDays == 365, \"hashed 365 days\")",
        "    for year in 2025...2027 {",
        "        for month in 1...12 {",
        "            let key = MonthKey(year: year, month: month)",
        "            let groups = engine.dayGroups(in: key)",
        "            check(zip(groups, groups.dropFirst()).allSatisfy { $0.day < $1.day }, \"groups sorted \\(key)\")",
        "            check(groups.flatMap(\\.occurrences).count == engine.occurrences(in: key).count, \"groups flat \\(key)\")",
        "        }",
        "    }",
        "    for filter in HolidayFilter.allCases {",
        "        for holiday in engine.holidays where filter.includes(holiday) {",
        "            let tags = Set(holiday.tags)",
        "            let ok: Bool",
        "            switch filter {",
        "            case .all: ok = true",
        "            case .china: ok = tags.contains(.china)",
        "            case .international: ok = tags.contains(.international)",
        "            }",
        "            check(ok, \"filter tag \\(holiday.id)\")",
        "        }",
        "    }",
        "    print(\"REMOTE_CHECK_DONE checks=\\(checks) failures=\\(failures)\")",
        "    if failures == 0 { print(\"REMOTE_ENGINE_CHECK_PASSED\") }",
        "} catch {",
        "    print(\"DECODE_OR_RUN_ERROR:\", error)",
        "}",
        "",
    ]
    source += "\n".join(lines)
    (ROOT / "research" / "remote_engine_check_generated.swift").write_text(source, encoding="utf-8")
    print("Generated source chars:", len(source))
    payload = {
        "source": source,
        "options": {
            "userArguments": "",
            "filters": {"execute": True},
            "compilerOptions": {"executorRequest": True},
        },
        "lang": "swift",
        "files": [],
        "allowStoreCodeDebug": True,
    }
    request = urllib.request.Request(
        "https://godbolt.org/api/compiler/swift510/compile",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    response = urllib.request.urlopen(request, timeout=300)
    result = json.load(response)
    (ROOT / "research" / "remote_engine_check_result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("HTTP", response.status, "buildCode", result.get("buildResult", {}).get("code"), "code", result.get("code"))
    print("STDOUT:")
    print("\n".join(chunk.get("text", "") for chunk in result.get("stdout", []))[:12000])
    print("STDERR:")
    print("\n".join(chunk.get("text", "") for chunk in result.get("stderr", []))[:4000])
    build_stderr = "\n".join(
        chunk.get("text", "") for chunk in result.get("buildResult", {}).get("stderr", [])
    )
    if build_stderr:
        print("BUILD STDERR:")
        print(build_stderr[:8000])


if __name__ == "__main__":
    main()
