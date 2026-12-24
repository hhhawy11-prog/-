import Foundation

enum CalendarMath {
    /// Lunar dates and the solar-term table follow Beijing time.  Doing all
    /// civil-date arithmetic in a fixed zone keeps the displayed calendar
    /// consistent no matter where the device is located.
    static let timeZone = TimeZone(identifier: "Asia/Shanghai") ?? TimeZone.current

    static let gregorian: Calendar = {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = timeZone
        calendar.locale = Locale(identifier: "zh_CN")
        calendar.firstWeekday = 1
        return calendar
    }()

    static let chinese: Calendar = {
        var calendar = Calendar(identifier: .chinese)
        calendar.timeZone = timeZone
        calendar.locale = Locale(identifier: "zh_CN")
        return calendar
    }()

    static func date(for key: DayKey) -> Date {
        var components = DateComponents()
        components.timeZone = timeZone
        components.year = key.year
        components.month = key.month
        components.day = key.day
        components.hour = 12
        return gregorian.date(from: components) ?? Date(timeIntervalSince1970: 0)
    }

    static func dayKey(for date: Date, in timeZone: TimeZone = .current) -> DayKey {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = timeZone
        let components = calendar.dateComponents([.year, .month, .day], from: date)
        return DayKey(
            year: components.year ?? 1970,
            month: components.month ?? 1,
            day: components.day ?? 1
        )
    }

    static func today(in timeZone: TimeZone = .current) -> DayKey {
        dayKey(for: Date(), in: timeZone)
    }

    /// Foundation weekday: 1 = Sunday, 2 = Monday, ... 7 = Saturday.
    static func weekday(of key: DayKey) -> Int {
        gregorian.component(.weekday, from: date(for: key))
    }

    static func daysInMonth(_ month: MonthKey) -> Int {
        let first = DayKey(year: month.year, month: month.month, day: 1)
        return gregorian.range(of: .day, in: .month, for: date(for: first))?.count ?? 30
    }

    static func addingDays(_ value: Int, to key: DayKey) -> DayKey {
        guard let date = gregorian.date(byAdding: .day, value: value, to: date(for: key)) else {
            return key
        }
        let components = gregorian.dateComponents([.year, .month, .day], from: date)
        guard let year = components.year, let month = components.month, let day = components.day else {
            return key
        }
        return DayKey(year: year, month: month, day: day)
    }

    /// Zero-based column in a week row for a Sunday- or Monday-first calendar.
    static func column(of key: DayKey, weekStartsOnMonday: Bool) -> Int {
        let value = weekday(of: key)
        return weekStartsOnMonday ? (value + 5) % 7 : value - 1
    }

    static func monthGridDays(for month: MonthKey, weekStartsOnMonday: Bool) -> [DayKey] {
        let first = month.firstDay
        let leading = column(of: first, weekStartsOnMonday: weekStartsOnMonday)
        let start = addingDays(-leading, to: first)
        return (0..<42).map { addingDays($0, to: start) }
    }

    static func weekdaySymbols(weekStartsOnMonday: Bool) -> [String] {
        if weekStartsOnMonday {
            return ["一", "二", "三", "四", "五", "六", "日"]
        }
        return ["日", "一", "二", "三", "四", "五", "六"]
    }

    static func weekdayLong(for key: DayKey) -> String {
        let value = weekday(of: key)
        guard weekdayLongNames.indices.contains(value) else { return "" }
        return weekdayLongNames[value]
    }

    static func weekdayShort(for key: DayKey) -> String {
        let value = weekday(of: key)
        guard weekdayShortNames.indices.contains(value) else { return "" }
        return weekdayShortNames[value]
    }

    static func chineseMonthTitle(_ month: Int) -> String {
        guard chineseMonthNames.indices.contains(month - 1) else { return "\(month)月" }
        return chineseMonthNames[month - 1]
    }

    static func englishMonthTitle(_ month: Int) -> String {
        guard englishMonthNames.indices.contains(month - 1) else { return "" }
        return englishMonthNames[month - 1]
    }

    private static let weekdayLongNames = [
        "", "星期日", "星期一", "星期二", "星期三", "星期四", "星期五", "星期六",
    ]
    private static let weekdayShortNames = [
        "", "周日", "周一", "周二", "周三", "周四", "周五", "周六",
    ]
    private static let chineseMonthNames = [
        "一月", "二月", "三月", "四月", "五月", "六月",
        "七月", "八月", "九月", "十月", "十一月", "十二月",
    ]
    private static let englishMonthNames = [
        "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
        "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER",
    ]
}
