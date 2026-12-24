import XCTest

final class HolidayEngineTests: XCTestCase {
    private var engine: HolidayEngine!

    override func setUpWithError() throws {
        // The test bundle contains its own copy of the two JSON resources.
        engine = try HolidayEngine.load(from: Bundle(for: HolidayEngineTests.self))
    }

    private func names(
        on year: Int,
        _ month: Int,
        _ day: Int,
        filter: HolidayFilter = .all
    ) -> [String] {
        engine.occurrences(
            on: DayKey(year: year, month: month, day: day),
            matching: filter
        ).map { $0.holiday.name }
    }

    private func assertContains(
        _ expected: String,
        on year: Int,
        _ month: Int,
        _ day: Int,
        file: StaticString = #filePath,
        line: UInt = #line
    ) {
        let actual = names(on: year, month, day)
        XCTAssertTrue(
            actual.contains(expected),
            "\(expected) not found on \(year)-\(month)-\(day). Got: \(actual)",
            file: file,
            line: line
        )
    }

    // MARK: - Dataset

    func testBundledDatasetLoads() {
        XCTAssertEqual(engine.holidays.count, 74)
        XCTAssertEqual(engine.holidays.filter { $0.kind == .statutory }.count, 8)
        XCTAssertEqual(engine.holidays.filter { $0.kind == .traditional }.count, 13)
        XCTAssertEqual(engine.holidays.filter { $0.kind == .chinaDay }.count, 29)
        XCTAssertEqual(engine.holidays.filter { $0.kind == .internationalFestival }.count, 24)
        XCTAssertFalse(engine.solarTerms.qingming.isEmpty)
    }

    func testOnlyFourCuratedCategoriesRemain() {
        let names = engine.holidays.map { $0.name }
        XCTAssertFalse(names.contains("世界湿地日"))
        XCTAssertFalse(names.contains("世界候鸟日"))
        XCTAssertFalse(names.contains("联合国日"))
        XCTAssertFalse(names.contains("法国国庆日"))
        XCTAssertFalse(names.contains("美国独立日"))
        // International Women's Day is a common international festival and stays.
        XCTAssertTrue(names.contains("国际妇女节"))
    }

    func testEveryGridCaptionIsShortEnough() {
        for holiday in engine.holidays {
            if let caption = holiday.gridCaption {
                XCTAssertLessThanOrEqual(caption.count, 5, "Caption too long: \(caption)")
            }
        }
    }

    // MARK: - Chinese calendar

    func testStatutoryHolidaysIn2026() {
        assertContains("元旦", on: 2026, 1, 1)
        assertContains("除夕", on: 2026, 2, 16)
        assertContains("春节", on: 2026, 2, 17)
        assertContains("清明节", on: 2026, 4, 5)
        assertContains("国际劳动节", on: 2026, 5, 1)
        assertContains("端午节", on: 2026, 6, 19)
        assertContains("中秋节", on: 2026, 9, 25)
        assertContains("国庆节", on: 2026, 10, 1)
        XCTAssertFalse(names(on: 2026, 2, 15).contains("春节"))
    }

    func testLunarFestivalsIn2026() {
        assertContains("腊八节", on: 2026, 1, 26)
        assertContains("小年（北方）", on: 2026, 2, 10)
        assertContains("小年（南方）", on: 2026, 2, 11)
        assertContains("元宵节", on: 2026, 3, 3)
        assertContains("龙抬头", on: 2026, 3, 20)
        assertContains("七夕节", on: 2026, 8, 19)
        assertContains("中元节", on: 2026, 8, 27)
        assertContains("重阳节", on: 2026, 10, 18)
        assertContains("腊八节", on: 2027, 1, 15)
    }

    func testLeapMonthDoesNotDuplicateRegularLunarFestival() {
        // 2025 has a leap sixth lunar month; 七夕 (7/7) must appear only in the
        // regular seventh month.
        let leapMonthStart = DayKey(year: 2025, month: 7, day: 25)
        let lunar = LunarCalendar.date(for: leapMonthStart)
        XCTAssertEqual(lunar?.month, 6)
        XCTAssertEqual(lunar?.day, 1)
        XCTAssertEqual(lunar?.isLeapMonth, true)
        XCTAssertEqual(lunar?.text, "闰六月初一")
        XCTAssertFalse(names(on: 2025, 7, 25).contains("七夕节"))
        assertContains("七夕节", on: 2025, 8, 29)
    }

    func testSolarTermsAndColdFoodFestival() {
        assertContains("清明节", on: 2025, 4, 4)
        assertContains("寒食节", on: 2025, 4, 3)
        assertContains("清明节", on: 2026, 4, 5)
        assertContains("寒食节", on: 2026, 4, 4)
        assertContains("冬至", on: 2025, 12, 21)
        assertContains("冬至", on: 2026, 12, 22)
        assertContains("中国农民丰收节", on: 2026, 9, 23)
        XCTAssertFalse(names(on: 2026, 9, 22).contains("中国农民丰收节"))
    }

    // MARK: - Floating rules

    func testEasterAndWesternFestivals() {
        assertContains("复活节", on: 2024, 3, 31)
        assertContains("复活节", on: 2025, 4, 20)
        assertContains("复活节", on: 2026, 4, 5)
        assertContains("耶稣受难日", on: 2026, 4, 3)
        assertContains("复活节星期一", on: 2026, 4, 6)
        assertContains("情人节", on: 2026, 2, 14)
        assertContains("平安夜", on: 2026, 12, 24)
        assertContains("圣诞节", on: 2026, 12, 25)
    }

    func testMotherFatherAndThanksgiving2026() {
        assertContains("母亲节", on: 2026, 5, 10)
        assertContains("父亲节", on: 2026, 6, 21)
        assertContains("加拿大感恩节", on: 2026, 10, 12)
        assertContains("感恩节", on: 2026, 11, 26)
        XCTAssertFalse(names(on: 2026, 11, 25).contains("感恩节"))
    }

    func testChineseWeekdayBasedObservances2026() {
        assertContains("全国助残日", on: 2026, 5, 17)
        assertContains("全国中小学生安全教育日", on: 2026, 3, 30)
    }

    func testWeekdayDateHelper() {
        XCTAssertEqual(
            HolidayEngine.weekdayDate(year: 2026, month: 4, weekday: 5, nth: 4),
            DayKey(year: 2026, month: 4, day: 23)
        )
        XCTAssertEqual(
            HolidayEngine.weekdayDate(year: 2026, month: 9, weekday: 5, nth: -1),
            DayKey(year: 2026, month: 9, day: 24)
        )
        XCTAssertEqual(
            HolidayEngine.weekdayDate(year: 2026, month: 3, weekday: 2, nth: -1),
            DayKey(year: 2026, month: 3, day: 30)
        )
        XCTAssertNil(
            HolidayEngine.weekdayDate(year: 2026, month: 2, weekday: 2, nth: 5)
        )
    }

    // MARK: - Filtering

    func testFiltersOnlyReturnMatchingTags() {
        let day = DayKey(year: 2026, month: 3, day: 8)

        let china = engine.occurrences(on: day, matching: .china)
        XCTAssertFalse(china.isEmpty)
        XCTAssertTrue(china.allSatisfy { $0.holiday.tags.contains(.china) })
        XCTAssertTrue(china.contains { $0.holiday.name == "国际妇女节" })

        let international = engine.occurrences(on: day, matching: .international)
        XCTAssertFalse(international.isEmpty)
        XCTAssertTrue(international.allSatisfy { $0.holiday.tags.contains(.international) })
        XCTAssertTrue(international.contains { $0.holiday.name == "国际妇女节" })

        let decemberInternational = engine.occurrences(
            in: MonthKey(year: 2026, month: 12),
            matching: .international
        )
        XCTAssertFalse(decemberInternational.isEmpty)
        XCTAssertTrue(decemberInternational.allSatisfy {
            $0.holiday.tags.contains(.international)
        })
    }

    func testMonthGroupsAreSortedAndConsistent() {
        let month = MonthKey(year: 2026, month: 10)
        let groups = engine.dayGroups(in: month)
        XCTAssertFalse(groups.isEmpty)
        XCTAssertTrue(groups.allSatisfy { $0.day.month == 10 && $0.day.year == 2026 })
        XCTAssertTrue(zip(groups, groups.dropFirst()).allSatisfy { $0.day < $1.day })
        XCTAssertEqual(groups.flatMap(\.occurrences).count, engine.occurrences(in: month).count)
    }

    func testTodayIsWithinSupportedSolarTermRange() {
        let today = CalendarMath.today()
        XCTAssertGreaterThanOrEqual(today.year, 1900)
        XCTAssertLessThanOrEqual(today.year, 2100)
    }
}
