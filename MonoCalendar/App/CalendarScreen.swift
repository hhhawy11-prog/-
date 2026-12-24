import SwiftUI

struct CalendarScreen: View {
    private let engine = HolidayEngine.shared
    private let minimumMonth = MonthKey(year: 1900, month: 1)
    private let maximumMonth = MonthKey(year: 2100, month: 12)

    @State private var today: DayKey
    @State private var displayedMonth: MonthKey
    @State private var selectedDay: DayKey
    @State private var filter: HolidayFilter = .all
    @State private var showingSettings = false
    @AppStorage("weekStartsOnMonday") private var weekStartsOnMonday = false

    init() {
        let now = CalendarMath.today()
        _today = State(initialValue: now)
        _displayedMonth = State(initialValue: MonthKey(year: now.year, month: now.month))
        _selectedDay = State(initialValue: now)
    }

    var body: some View {
        ZStack {
            Theme.background.ignoresSafeArea()

            ScrollView(showsIndicators: false) {
                VStack(alignment: .leading, spacing: 0) {
                    topBar

                    monthHeader
                        .padding(.top, 22)

                    weekdayHeader
                        .padding(.top, 24)

                    monthGrid
                        .padding(.top, 6)

                    selectedDayCard
                        .padding(.top, 16)

                    HolidayFilterBar(selection: $filter)
                        .padding(.top, 28)

                    monthHolidayList
                        .padding(.top, 18)

                    footer
                        .padding(.top, 30)
                }
                .padding(.horizontal, 20)
                .padding(.top, 8)
                .padding(.bottom, 44)
            }
            .simultaneousGesture(monthSwipeGesture)
        }
        .sheet(isPresented: $showingSettings) {
            SettingsSheet(
                weekStartsOnMonday: $weekStartsOnMonday,
                holidayCount: engine.holidays.count
            )
        }
    }

    // MARK: - Header

    private var topBar: some View {
        HStack(spacing: 8) {
            Text("墨历")
                .font(.system(size: 17, weight: .bold))
                .tracking(1.2)
                .foregroundStyle(Theme.primary)

            Text("MONO CALENDAR")
                .font(.system(size: 8.5, weight: .semibold))
                .tracking(1.5)
                .foregroundStyle(Theme.tertiary)

            Spacer()

            Button(action: goToToday) {
                Text("今天")
                    .font(.system(size: 12, weight: .semibold))
                    .foregroundStyle(Theme.primary)
                    .padding(.horizontal, 13)
                    .frame(height: 30)
                    .overlay(
                        Capsule()
                            .stroke(Theme.primary.opacity(0.25), lineWidth: 1)
                    )
            }
            .buttonStyle(.plain)
            .accessibilityLabel("回到今天")

            Button {
                showingSettings = true
            } label: {
                Image(systemName: "slider.horizontal.3")
                    .font(.system(size: 14, weight: .medium))
                    .foregroundStyle(Theme.primary)
                    .frame(width: 36, height: 30)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("设置")
        }
        .frame(minHeight: 32)
    }

    private var monthHeader: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .firstTextBaseline) {
                Text(CalendarMath.chineseMonthTitle(displayedMonth.month))
                    .font(.system(size: 40, weight: .semibold, design: .serif))
                    .foregroundStyle(Theme.primary)
                    .accessibilityAddTraits(.isHeader)

                Spacer()

                Text(String(displayedMonth.year))
                    .font(.system(size: 21, weight: .light, design: .monospaced))
                    .foregroundStyle(Theme.secondary)
            }

            HStack(spacing: 10) {
                Text(CalendarMath.englishMonthTitle(displayedMonth.month))
                    .font(.system(size: 10, weight: .semibold))
                    .tracking(2.4)
                    .foregroundStyle(Theme.secondary)

                Spacer()

                monthArrow(
                    systemName: "chevron.left",
                    offset: -1,
                    enabled: displayedMonth > minimumMonth,
                    label: "上个月"
                )
                monthArrow(
                    systemName: "chevron.right",
                    offset: 1,
                    enabled: displayedMonth < maximumMonth,
                    label: "下个月"
                )
            }
        }
    }

    private func monthArrow(
        systemName: String,
        offset: Int,
        enabled: Bool,
        label: String
    ) -> some View {
        Button {
            stepMonth(offset)
        } label: {
            Image(systemName: systemName)
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(Theme.primary)
                .frame(width: 32, height: 32)
                .overlay(
                    Circle()
                        .stroke(Theme.hairline, lineWidth: 1)
                )
                .contentShape(Circle())
        }
        .buttonStyle(.plain)
        .disabled(!enabled)
        .opacity(enabled ? 1 : 0.3)
        .accessibilityLabel(label)
    }

    private var weekdayHeader: some View {
        VStack(spacing: 10) {
            HStack(spacing: 0) {
                ForEach(CalendarMath.weekdaySymbols(weekStartsOnMonday: weekStartsOnMonday), id: \.self) { symbol in
                    Text(symbol)
                        .font(.system(size: 11, weight: .semibold))
                        .foregroundStyle(symbol == "六" || symbol == "日" ? Theme.tertiary : Theme.secondary)
                        .frame(maxWidth: .infinity)
                }
            }

            Rectangle()
                .fill(Theme.hairline)
                .frame(height: 1)
        }
    }

    // MARK: - Calendar

    private var monthGrid: some View {
        let columns = Array(repeating: GridItem(.flexible(), spacing: 0), count: 7)
        let cells = CalendarMath.monthGridDays(
            for: displayedMonth,
            weekStartsOnMonday: weekStartsOnMonday
        )

        return LazyVGrid(columns: columns, spacing: 0) {
            ForEach(cells, id: \.self) { day in
                let isInMonth = day.monthKey == displayedMonth
                let occurrences = isInMonth
                    ? engine.occurrences(on: day, matching: filter)
                    : []

                DayCell(
                    day: day,
                    isInCurrentMonth: isInMonth,
                    isSelected: day == selectedDay,
                    isToday: day == today,
                    caption: occurrences.first?.holiday.gridCaption,
                    holidayCount: occurrences.count,
                    onTap: { selectDay(day) }
                )
            }
        }
    }

    private var selectedDayCard: some View {
        SelectedDayCard(
            day: selectedDay,
            occurrences: engine.occurrences(on: selectedDay, matching: filter),
            isToday: selectedDay == today
        )
    }

    private var monthHolidayList: some View {
        let groups = engine.dayGroups(in: displayedMonth, matching: filter)
        return MonthHolidayList(
            month: displayedMonth,
            groups: groups,
            selectedDay: selectedDay,
            onSelect: { day in selectDay(day) }
        )
    }

    private var footer: some View {
        Text("内置 \(engine.holidays.count) 条节日与纪念日 · 全部离线")
            .font(.system(size: 9.5, weight: .medium))
            .tracking(0.4)
            .foregroundStyle(Theme.tertiary)
            .frame(maxWidth: .infinity, alignment: .center)
    }

    private var monthSwipeGesture: some Gesture {
        DragGesture(minimumDistance: 60)
            .onEnded { value in
                guard abs(value.translation.width) > abs(value.translation.height) * 1.4,
                      abs(value.translation.width) > 70 else { return }
                stepMonth(value.translation.width < 0 ? 1 : -1)
            }
    }

    // MARK: - Actions

    private func stepMonth(_ offset: Int) {
        let target = displayedMonth.addingMonths(offset)
        guard target >= minimumMonth, target <= maximumMonth else { return }
        withAnimation(.easeInOut(duration: 0.18)) {
            displayedMonth = target
            if target == today.monthKey {
                selectedDay = today
            } else {
                selectedDay = target.firstDay
            }
        }
    }

    private func selectDay(_ day: DayKey) {
        guard day.monthKey >= minimumMonth, day.monthKey <= maximumMonth else { return }
        if day.monthKey != displayedMonth {
            withAnimation(.easeInOut(duration: 0.18)) {
                displayedMonth = day.monthKey
                selectedDay = day
            }
        } else {
            selectedDay = day
        }
    }

    private func goToToday() {
        let now = CalendarMath.today()
        today = now
        withAnimation(.easeInOut(duration: 0.18)) {
            displayedMonth = now.monthKey
            selectedDay = now
        }
    }
}
