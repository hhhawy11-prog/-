import Foundation

struct LunarDate: Equatable, Sendable {
    let month: Int
    let day: Int
    let isLeapMonth: Bool

    var text: String {
        let monthText: String
        if LunarDate.monthNames.indices.contains(month) {
            monthText = LunarDate.monthNames[month]
        } else {
            monthText = "\(month)月"
        }

        let dayText: String
        if LunarDate.dayNames.indices.contains(day) {
            dayText = LunarDate.dayNames[day]
        } else {
            dayText = "\(day)日"
        }

        return "\(isLeapMonth ? "闰" : "")\(monthText)\(dayText)"
    }

    private static let monthNames = [
        "", "正月", "二月", "三月", "四月", "五月", "六月",
        "七月", "八月", "九月", "十月", "冬月", "腊月",
    ]

    private static let dayNames = [
        "", "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
        "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
        "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十",
    ]
}

enum LunarCalendar {
    static func date(for key: DayKey) -> LunarDate? {
        // Foundation's Chinese calendar does not expose `.isLeapMonth` as a
        // Calendar.Component; it is filled into the returned DateComponents for
        // the Chinese calendar automatically (e.g. 2025-07-25 -> month 6, leap true).
        let components = CalendarMath.chinese.dateComponents(
            [.month, .day],
            from: CalendarMath.date(for: key)
        )
        guard let month = components.month, let day = components.day else { return nil }
        return LunarDate(month: month, day: day, isLeapMonth: components.isLeapMonth ?? false)
    }

    /// Chinese New Year's Eve is the day immediately before lunar month 1 / day 1.
    /// Deriving it from the following day works for both 29- and 30-day final months.
    static func isNewYearsEve(_ key: DayKey) -> Bool {
        let next = CalendarMath.addingDays(1, to: key)
        guard let lunar = date(for: next) else { return false }
        return lunar.month == 1 && lunar.day == 1 && !lunar.isLeapMonth
    }
}
