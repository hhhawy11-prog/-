import SwiftUI

struct HolidayFilterBar: View {
    @Binding var selection: HolidayFilter

    var body: some View {
        HStack(spacing: 8) {
            ForEach(HolidayFilter.allCases) { filter in
                Button {
                    selection = filter
                } label: {
                    Text(filter.title)
                        .font(.system(size: 12, weight: selection == filter ? .semibold : .regular))
                        .foregroundStyle(selection == filter ? Theme.onHighlight : Theme.secondary)
                        .padding(.horizontal, 13)
                        .frame(height: 30)
                        .background(
                            Capsule()
                                .fill(selection == filter ? Theme.primary : Color.clear)
                        )
                        .overlay(
                            Capsule()
                                .stroke(
                                    selection == filter ? Color.clear : Theme.hairline,
                                    lineWidth: 1
                                )
                        )
                }
                .buttonStyle(.plain)
            }
            Spacer(minLength: 0)
        }
    }
}

struct MonthHolidayList: View {
    let month: MonthKey
    let groups: [HolidayDayGroup]
    let selectedDay: DayKey
    let onSelect: (DayKey) -> Void

    private var totalCount: Int {
        groups.reduce(0) { $0 + $1.occurrences.count }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(alignment: .firstTextBaseline, spacing: 8) {
                Text("本月节日")
                    .font(.system(size: 21, weight: .semibold, design: .serif))
                    .foregroundStyle(Theme.primary)
                Text("\(totalCount) 项")
                    .font(.system(size: 10, weight: .medium))
                    .tracking(0.6)
                    .foregroundStyle(Theme.tertiary)
                Spacer()
            }

            if groups.isEmpty {
                Text("本月没有符合条件的节日")
                    .font(.system(size: 13, weight: .regular))
                    .foregroundStyle(Theme.secondary)
                    .frame(maxWidth: .infinity, alignment: .center)
                    .padding(.vertical, 24)
            } else {
                VStack(alignment: .leading, spacing: 0) {
                    ForEach(groups) { group in
                        Button {
                            onSelect(group.day)
                        } label: {
                            row(for: group)
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel("\(month.month)月\(group.day.day)日，\(group.occurrences.count)个节日或纪念日")

                        if group.id != groups.last?.id {
                            Rectangle()
                                .fill(Theme.hairline)
                                .frame(height: 1)
                        }
                    }
                }
                .padding(.top, 4)
            }
        }
    }

    private func row(for group: HolidayDayGroup) -> some View {
        HStack(alignment: .top, spacing: 14) {
            VStack(spacing: 3) {
                Text("\(group.day.day)")
                    .font(.system(size: 25, weight: .regular, design: .serif))
                    .foregroundStyle(group.day == selectedDay ? Theme.primary : Theme.secondary)
                    .monospacedDigit()
                Text(CalendarMath.weekdayShort(for: group.day))
                    .font(.system(size: 9, weight: .medium))
                    .tracking(0.4)
                    .foregroundStyle(Theme.tertiary)
            }
            .frame(width: 34, alignment: .leading)

            VStack(alignment: .leading, spacing: 7) {
                ForEach(group.occurrences) { occurrence in
                    HolidayRow(holiday: occurrence.holiday, showsRegion: false)
                }
            }

            Spacer(minLength: 0)
        }
        .padding(.vertical, 13)
        .contentShape(Rectangle())
    }
}
