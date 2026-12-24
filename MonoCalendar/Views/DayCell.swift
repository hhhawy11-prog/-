import SwiftUI

struct DayCell: View {
    let day: DayKey
    let isInCurrentMonth: Bool
    let isSelected: Bool
    let isToday: Bool
    let caption: String?
    let holidayCount: Int
    let onTap: () -> Void

    private var isWeekend: Bool {
        let value = CalendarMath.weekday(of: day)
        return value == 1 || value == 7
    }

    private var numberColor: Color {
        if isSelected { return Theme.onHighlight }
        if !isInCurrentMonth { return Theme.tertiary.opacity(0.55) }
        if isToday { return Theme.primary }
        return isWeekend ? Theme.secondary : Theme.primary
    }

    private var captionColor: Color {
        if !isInCurrentMonth { return Theme.tertiary.opacity(0.45) }
        return isSelected ? Theme.primary : Theme.secondary
    }

    var body: some View {
        Button(action: onTap) {
            VStack(spacing: 2) {
                ZStack {
                    if isSelected {
                        Circle()
                            .fill(Theme.primary)
                            .frame(width: 32, height: 32)
                    } else if isToday {
                        Circle()
                            .stroke(Theme.primary, lineWidth: 1)
                            .frame(width: 32, height: 32)
                    }
                    Text("\(day.day)")
                        .font(.system(size: 16, weight: isToday || isSelected ? .semibold : .regular))
                        .monospacedDigit()
                        .foregroundStyle(numberColor)
                }
                .frame(height: 32)

                captionView
                    .frame(height: 13)
            }
            .frame(maxWidth: .infinity)
            .frame(height: 54)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(accessibilityText)
        .accessibilityAddTraits(.isButton)
    }

    @ViewBuilder
    private var captionView: some View {
        if isInCurrentMonth && holidayCount > 0 {
            if let caption = caption {
                HStack(spacing: 1) {
                    Text(caption)
                        .lineLimit(1)
                        .minimumScaleFactor(0.72)
                    if holidayCount > 1 {
                        Text("+\(holidayCount - 1)")
                            .font(.system(size: 7, weight: .semibold))
                    }
                }
                .font(.system(size: 8.5, weight: .medium))
                .foregroundStyle(captionColor)
            } else {
                HStack(spacing: 3) {
                    Circle()
                        .fill(captionColor)
                        .frame(width: 3, height: 3)
                    if holidayCount > 1 {
                        Text("\(holidayCount)")
                            .font(.system(size: 8, weight: .semibold))
                            .foregroundStyle(captionColor)
                    }
                }
            }
        } else {
            Color.clear
        }
    }

    private var accessibilityText: String {
        var parts = ["\(day.month)月\(day.day)日", CalendarMath.weekdayLong(for: day)]
        if isToday { parts.append("今天") }
        if isSelected { parts.append("已选中") }
        if isInCurrentMonth && holidayCount > 0 {
            parts.append("\(holidayCount)个节日或纪念日")
        }
        return parts.joined(separator: "，")
    }
}
