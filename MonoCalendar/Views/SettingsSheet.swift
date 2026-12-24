import SwiftUI

struct SettingsSheet: View {
    @Binding var weekStartsOnMonday: Bool
    let holidayCount: Int
    @Environment(\.dismiss) private var dismiss

    private let sources: [SourceLink] = [
        SourceLink(
            title: "国务院 · 全国年节及纪念日放假办法",
            url: "https://www.gov.cn/zhengce/content/202411/content_6986380.htm"
        ),
    ]

    var body: some View {
        NavigationStack {
            Form {
                Section("日历") {
                    Toggle(isOn: $weekStartsOnMonday) {
                        VStack(alignment: .leading, spacing: 3) {
                            Text("从周一开始")
                            Text("关闭时，每周从周日开始")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .tint(Theme.primary)
                }
                .listRowBackground(Theme.surface)

                Section("关于节日数据") {
                    VStack(alignment: .leading, spacing: 10) {
                        Text("内置 \(holidayCount) 条节日与纪念日")
                            .font(.headline)

                        Text("覆盖中国法定节假日、中国传统节日、中国纪念日，以及常见国际/西方节日。全部随 App 离线提供，无需联网。")
                            .font(.footnote)
                            .foregroundStyle(.secondary)

                        Text("说明：只标记节日当天，不包含每年国务院公布的调休安排。清明、冬至、秋分等节气日期按中国标准时间预计算（1900–2100）。")
                            .font(.footnote)
                            .foregroundStyle(.secondary)
                    }
                    .padding(.vertical, 4)
                }
                .listRowBackground(Theme.surface)

                Section("数据来源") {
                    ForEach(sources) { source in
                        if let url = URL(string: source.url) {
                            Link(destination: url) {
                                Label(source.title, systemImage: "arrow.up.right.square")
                                    .font(.system(size: 13, weight: .medium))
                            }
                        }
                    }
                }
                .listRowBackground(Theme.surface)

                Section {
                    Text("墨历 1.0.0 · 黑白极简日历")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
                .listRowBackground(Theme.surface)
            }
            .scrollContentBackground(.hidden)
            .background(Theme.background.ignoresSafeArea())
            .navigationTitle("设置")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("完成") {
                        dismiss()
                    }
                }
            }
            .tint(Theme.primary)
        }
    }
}

private struct SourceLink: Identifiable {
    let title: String
    let url: String

    var id: String { title }
}
