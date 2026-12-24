import Foundation

/// A civil (year, month, day) date.  Calendar days are handled as labels rather
/// than instants, which avoids time-zone and daylight-saving surprises.
struct DayKey: Hashable, Codable, Identifiable, Comparable, Sendable {
    let year: Int
    let month: Int
    let day: Int

    var id: Int { year * 10_000 + month * 100 + day }
    var monthKey: MonthKey { MonthKey(year: year, month: month) }

    static func < (lhs: DayKey, rhs: DayKey) -> Bool {
        if lhs.year != rhs.year { return lhs.year < rhs.year }
        if lhs.month != rhs.month { return lhs.month < rhs.month }
        return lhs.day < rhs.day
    }
}

struct MonthKey: Hashable, Codable, Identifiable, Comparable, Sendable {
    let year: Int
    let month: Int

    var id: Int { year * 100 + month }
    var firstDay: DayKey { DayKey(year: year, month: month, day: 1) }

    func addingMonths(_ offset: Int) -> MonthKey {
        let total = year * 12 + (month - 1) + offset
        let newYear: Int
        if total >= 0 {
            newYear = total / 12
        } else {
            newYear = (total - 11) / 12
        }
        let newMonth = total - newYear * 12 + 1
        return MonthKey(year: newYear, month: newMonth)
    }

    static func < (lhs: MonthKey, rhs: MonthKey) -> Bool {
        if lhs.year != rhs.year { return lhs.year < rhs.year }
        return lhs.month < rhs.month
    }
}
