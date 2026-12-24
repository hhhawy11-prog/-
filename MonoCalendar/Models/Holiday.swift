import Foundation

enum HolidayKind: String, Codable, CaseIterable, Sendable {
    case statutory
    case traditional
    case chinaDay
    case internationalFestival

    /// Short badge shown in the day card and the month list.
    var badge: String {
        switch self {
        case .statutory: return "法定"
        case .traditional: return "传统"
        case .chinaDay: return "纪念"
        case .internationalFestival: return "国际"
        }
    }

    /// Used to pick the one caption that fits into a month-grid cell when
    /// several observances share the same day.  The full list is never hidden.
    var rank: Int {
        switch self {
        case .statutory: return 0
        case .traditional: return 1
        case .internationalFestival: return 2
        case .chinaDay: return 3
        }
    }
}

enum HolidayTag: String, Codable, Hashable, Sendable {
    case china
    case international
}

enum HolidayRuleType: String, Codable, Sendable {
    case fixed
    case lunar
    case lunarNewYearEve
    case solarTerm
    case easter
    case nthWeekday
}

struct HolidayRule: Codable, Hashable, Sendable {
    let type: HolidayRuleType
    let month: Int?
    let day: Int?
    let weekday: Int?
    let nth: Int?
    let term: String?
    let offset: Int?
}

struct HolidayDefinition: Codable, Hashable, Identifiable, Sendable {
    let id: String
    let name: String
    let shortName: String?
    let kind: HolidayKind
    let tags: [HolidayTag]
    let region: String
    let rule: HolidayRule

    /// Caption used inside the compact month grid, if one fits nicely.
    var gridCaption: String? {
        guard let shortName = shortName else { return nil }
        let trimmed = shortName.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty, trimmed.count <= 5 else { return nil }
        return trimmed
    }
}

struct HolidayOccurrence: Identifiable, Hashable, Sendable {
    let holiday: HolidayDefinition
    let day: DayKey

    var id: String { "\(holiday.id)-\(day.id)" }
}

struct HolidayDayGroup: Identifiable, Hashable, Sendable {
    let day: DayKey
    let occurrences: [HolidayOccurrence]

    var id: DayKey { day }
}

enum HolidayFilter: String, CaseIterable, Identifiable, Sendable {
    case all
    case china
    case international

    var id: String { rawValue }

    var title: String {
        switch self {
        case .all: return "全部"
        case .china: return "中国"
        case .international: return "国际"
        }
    }

    func includes(_ holiday: HolidayDefinition) -> Bool {
        switch self {
        case .all:
            return true
        case .china:
            return holiday.tags.contains(.china)
        case .international:
            return holiday.tags.contains(.international)
        }
    }
}
