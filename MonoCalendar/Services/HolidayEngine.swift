import Foundation

struct SolarTermTable: Decodable, Sendable {
    let qingming: [String: String]
    let dongzhi: [String: String]
    let qiufen: [String: String]

    func monthAndDay(for term: String, year: Int) -> (month: Int, day: Int)? {
        let values: [String: String]
        switch term {
        case "qingming":
            values = qingming
        case "dongzhi":
            values = dongzhi
        case "qiufen":
            values = qiufen
        default:
            return nil
        }
        guard let text = values[String(year)] else { return nil }
        let pieces = text.split(separator: "-")
        guard pieces.count == 2,
              let month = Int(pieces[0]),
              let day = Int(pieces[1]) else { return nil }
        return (month, day)
    }
}

private struct HolidayDataset: Decodable {
    let version: Int
    let holidays: [HolidayDefinition]
}

enum HolidayEngineError: LocalizedError {
    case missingResource(String)

    var errorDescription: String? {
        switch self {
        case .missingResource(let name):
            return "缺少内置资源：\(name)"
        }
    }
}

struct HolidayEngine: Sendable {
    let holidays: [HolidayDefinition]
    let solarTerms: SolarTermTable

    static let shared: HolidayEngine = {
        do {
            return try HolidayEngine.load(from: .main)
        } catch {
            assertionFailure("Unable to load holiday data: \(error)")
            return HolidayEngine(
                holidays: [],
                solarTerms: SolarTermTable(qingming: [:], dongzhi: [:], qiufen: [:])
            )
        }
    }()

    static func load(from bundle: Bundle) throws -> HolidayEngine {
        guard let holidaysURL = bundle.url(forResource: "holidays", withExtension: "json") else {
            throw HolidayEngineError.missingResource("holidays.json")
        }
        guard let termsURL = bundle.url(forResource: "solar_terms", withExtension: "json") else {
            throw HolidayEngineError.missingResource("solar_terms.json")
        }
        let decoder = JSONDecoder()
        let dataset = try decoder.decode(HolidayDataset.self, from: Data(contentsOf: holidaysURL))
        let terms = try decoder.decode(SolarTermTable.self, from: Data(contentsOf: termsURL))
        return HolidayEngine(holidays: dataset.holidays, solarTerms: terms)
    }

    func occurrences(on day: DayKey, matching filter: HolidayFilter = .all) -> [HolidayOccurrence] {
        var result: [HolidayOccurrence] = []
        for holiday in holidays where filter.includes(holiday) {
            if matches(holiday.rule, on: day) {
                result.append(HolidayOccurrence(holiday: holiday, day: day))
            }
        }
        result.sort { lhs, rhs in
            if lhs.holiday.kind.rank != rhs.holiday.kind.rank {
                return lhs.holiday.kind.rank < rhs.holiday.kind.rank
            }
            if lhs.holiday.name != rhs.holiday.name {
                return lhs.holiday.name < rhs.holiday.name
            }
            return lhs.holiday.id < rhs.holiday.id
        }
        return result
    }

    func dayGroups(in month: MonthKey, matching filter: HolidayFilter = .all) -> [HolidayDayGroup] {
        let count = CalendarMath.daysInMonth(month)
        guard count > 0 else { return [] }
        var groups: [HolidayDayGroup] = []
        for number in 1...count {
            let day = DayKey(year: month.year, month: month.month, day: number)
            let items = occurrences(on: day, matching: filter)
            if !items.isEmpty {
                groups.append(HolidayDayGroup(day: day, occurrences: items))
            }
        }
        return groups
    }

    func occurrences(in month: MonthKey, matching filter: HolidayFilter = .all) -> [HolidayOccurrence] {
        dayGroups(in: month, matching: filter).flatMap(\.occurrences)
    }

    private func matches(_ rule: HolidayRule, on day: DayKey) -> Bool {
        switch rule.type {
        case .fixed:
            return rule.month == day.month && rule.day == day.day

        case .lunar:
            guard let month = rule.month,
                  let dayOfMonth = rule.day,
                  let lunar = LunarCalendar.date(for: day) else { return false }
            return !lunar.isLeapMonth && lunar.month == month && lunar.day == dayOfMonth

        case .lunarNewYearEve:
            return LunarCalendar.isNewYearsEve(day)

        case .solarTerm:
            guard let term = rule.term,
                  let value = solarTerms.monthAndDay(for: term, year: day.year) else { return false }
            let base = DayKey(year: day.year, month: value.month, day: value.day)
            return CalendarMath.addingDays(rule.offset ?? 0, to: base) == day

        case .easter:
            guard let easter = Self.easterSunday(in: day.year) else { return false }
            return CalendarMath.addingDays(rule.offset ?? 0, to: easter) == day

        case .nthWeekday:
            guard let month = rule.month,
                  day.month == month,
                  let weekday = rule.weekday,
                  let nth = rule.nth,
                  let target = Self.weekdayDate(
                      year: day.year,
                      month: month,
                      weekday: weekday,
                      nth: nth
                  ) else { return false }
            return target == day
        }
    }

    /// Anonymous Gregorian algorithm (Meeus/Jones/Butcher) for Western Easter.
    static func easterSunday(in year: Int) -> DayKey? {
        let a = year % 19
        let b = year / 100
        let c = year % 100
        let d = b / 4
        let e = b % 4
        let f = (b + 8) / 25
        let g = (b - f + 1) / 3
        let h = (19 * a + b - d - g + 15) % 30
        let i = c / 4
        let k = c % 4
        let l = (32 + 2 * e + 2 * i - h - k) % 7
        let m = (a + 11 * h + 22 * l) / 451
        let numerator = h + l - 7 * m + 114
        let month = numerator / 31
        let day = numerator % 31 + 1
        guard (1...12).contains(month), (1...31).contains(day) else { return nil }
        return DayKey(year: year, month: month, day: day)
    }

    /// Date of the `nth` occurrence of a weekday in a month.  Use `nth = -1`
    /// for the last such weekday of the month.
    static func weekdayDate(year: Int, month: Int, weekday: Int, nth: Int) -> DayKey? {
        guard (1...12).contains(month),
              (1...7).contains(weekday),
              nth != 0 else { return nil }
        let total = CalendarMath.daysInMonth(MonthKey(year: year, month: month))
        guard total > 0 else { return nil }

        if nth > 0 {
            let firstWeekday = CalendarMath.weekday(of: DayKey(year: year, month: month, day: 1))
            let offset = (weekday - firstWeekday + 7) % 7
            let day = 1 + offset + (nth - 1) * 7
            guard (1...total).contains(day) else { return nil }
            return DayKey(year: year, month: month, day: day)
        }

        let lastWeekday = CalendarMath.weekday(of: DayKey(year: year, month: month, day: total))
        let lastOccurrence = total - (lastWeekday - weekday + 7) % 7
        let day = lastOccurrence - (abs(nth) - 1) * 7
        guard (1...total).contains(day) else { return nil }
        return DayKey(year: year, month: month, day: day)
    }
}
