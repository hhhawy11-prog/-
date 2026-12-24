import SwiftUI

struct SelectedDayCard: View {
    let day: DayKey
    let occurrences: [HolidayOccurrence]
    let isToday: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(alignment: .top, spacing: 14) {
                Text("\(day.day)")
                    .font(.system(size: 42, weight: .regular, design: .serif))
                    .foregroundStyle(Theme.primary)
                    .monospacedDigit()
                    .frame(width: 56, alignment: .leading)

                VStack(alignment: .leading, spacing: 5) {
                    HStack(spacing: 7) {
                        Text("\(day.month)月 · \(CalendarMath.weekdayLong(for: day))")
                            .font(.system(size: 14, weight: .semibold))
                            .foregroundStyle(Theme.primary)

                        if isToday {
                            Text("今天")
                                .font(.system(size: 9, weight: .bold))
                                .foregroundStyle(Theme.onHighlight)
                                .padding(.horizontal, 7)
                                .padding(.vertical, 3)
                                .background(Capsule().fill(Theme.primary))
                        }
                    }

                    if let lunar = LunarCalendar.date(for: day) {
                        Text("农历 \(lunar.text)")
                            .font(.system(size: 11, weight: .regular))
                            .foregroundStyle(Theme.secondary)
                    }

                    Text("\(day.year)年")
                        .font(.system(size: 10, weight: .medium))
                        .tracking(0.8)
                        .foregroundStyle(Theme.tertiary)
                }

                Spacer(minLength: 0)
            }

            Rectangle()
                .fill(Theme.hairline)
                .frame(height: 1)
                .padding(.vertical, 14)

            if occurrences.isEmpty {
                Text("这一天没有节日记录")
                    .font(.system(size: 13, weight: .regular))
                    .foregroundStyle(Theme.secondary)
                    .padding(.vertical, 4)
            } else {
                VStack(alignment: .leading, spacing: 10) {
                    ForEach(occurrences) { occurrence in
                        HolidayRow(holiday: occurrence.holiday, showsRegion: true)
                    }
                }
            }
        }
        .padding(20)
        .background(
            RoundedRectangle(cornerRadius: 24, style: .continuous)
                .fill(Theme.surface)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 24, style: .continuous)
                .stroke(Theme.hairline, lineWidth: 1)
        )
    }
}

struct HolidayRow: View {
    let holiday: HolidayDefinition
    let showsRegion: Bool

    var body: some View {
        HStack(alignment: .firstTextBaseline, spacing: 8) {
            Text(holiday.kind.badge)
                .font(.system(size: 9, weight: .semibold))
                .tracking(0.4)
                .foregroundStyle(Theme.secondary)
                .frame(width: 32, alignment: .leading)

            Text(holiday.name)
                .font(.system(size: 13, weight: .medium))
                .foregroundStyle(Theme.primary)
                .multilineTextAlignment(.leading)
                .fixedSize(horizontal: false, vertical: true)
                .layoutPriority(1)

            Spacer(minLength: 4)

            if showsRegion {
                Text(holiday.region)
                    .font(.system(size: 9.5, weight: .regular))
                    .foregroundStyle(Theme.tertiary)
                    .lineLimit(1)
                    .fixedSize(horizontal: true, vertical: false)
            }
        }
    }
}
