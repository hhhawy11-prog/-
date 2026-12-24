# 墨历 · MonoCalendar

一款黑白极简风格的 iOS 日历：**不止有月和日，也把该记的日子说清楚。**

![墨历设计预览](docs/preview.png)

> **构建状态**：源码、离线数据、单元测试和构建工作流已完成；当前工作环境是 Windows，无法在本机执行 Xcode 编译和 Apple 签名。真正的 `.ipa` 需要按下方「构建 IPA」在 macOS + Xcode 或 GitHub Actions 上生成。

### 已经验证了什么

- **数据层**：`tools/validate_schedule.py` 用独立的 Python 实现校验了 47 个关键日期（法定假日、农历节日、节气、浮动节日、常见国际节日，以及已删除分类的反向检查）——全部通过。
- **Swift 节日引擎**：在 Compiler Explorer 的 Swift 5.10（Linux）上真实编译并运行了 `Models/` + `Services/`。2025–2027 共 36 个月的节日数量，以及 2026 年全部 365 天每天的节日名称集合（FNV-1a 摘要）与独立 Python 实现完全一致；加上筛选、排序、闰月、复活节等断言，共 **764 项检查全部通过**。XCTest 测试文件也通过了同一编译器的类型检查。
- **尚未验证**：这个 Windows 工作区不能运行 Xcode，所以 SwiftUI 视图的最终编译、模拟器画面、Xcode 归档导出和真机签名还需在 macOS 上首次构建时确认。`docs/preview.png` 是用与 App 同源的数据和同一套设计稿在浏览器中渲染的预览，不是 iOS 模拟器截图。

## 它做什么

- **纯黑白极简界面**：白底黑字、不加彩色；深色模式自动变为黑底白字。大号宋体月份、衬线日期数字、细分隔线。
- **月历 + 节日列表**：月历每格显示一个优先节日的短名；多个节日时附带数量。选中任意一天，下方卡片会列出当天的**全部**节日和纪念日；再往下是整月节日列表。
- **三类筛选**：全部 / 中国 / 国际。切换后，月历标记、当日卡片和本月列表同步更新。
- **真正的中文日历**：支持农历日期（正月、闰月、冬月、腊月……）；春节、端午、中秋等农历节日按真实农历换算；清明、冬至、秋分按天文节气日期显示。
- **可移动节日也会动**：复活节、母亲节、父亲节、感恩节，以及全国助残日、全国中小学生安全教育日这类按星期规则确定的节日都按年份计算，并非写死日期。
- **完全离线**：74 条节日/纪念日数据随 App 打包，无账号、无广告、无网络请求。
- **细节**：左右滑动切换月份、回到今天、周一/周日为一周起始日、VoiceOver 标签、深浅色自适应。

## 交互预览

直接用浏览器打开 [docs/preview.html](docs/preview.html)。这是和 iOS 工程共用同一份 `holidays.json` / `solar_terms.json` 的网页预览：

- 2025–2027 共三年可翻月、点选日期、切换三类筛选；
- 右上角「今天」可按浏览器当前日期跳转；
- 地址后加 `?theme=dark` 可看深色效果；
- 截图 [docs/preview.png](docs/preview.png) 展示了 2026 年 12 月 24 日的默认状态。

> 预览用于确认交互和视觉方向；最终字号、间距、手势与系统术语以 Xcode 运行结果为准。完整 App 的日期范围是 1900–2100。

## 节日覆盖

内置 **74 条**节日与纪念日，全部离线：

| 分类 | 条数 | 说明 |
| --- | ---: | --- |
| 中国法定节假日 | 8 | 元旦、除夕、春节、清明节、国际劳动节、端午节、中秋节、国庆节（依据 2024 年修订、2025 年起施行的《全国年节及纪念日放假办法》） |
| 中国传统节日 | 13 | 元宵、龙抬头、上巳、寒食、七夕、中元、重阳、寒衣、下元、腊八、南北方小年、冬至 |
| 中国纪念日 | 29 | 警察节、爱耳日、植树节、国家安全教育日、航天日、青年节、防灾减灾日、爱眼日、医师节、教师节、国家宪法日、国家公祭日等 |
| 常见国际/西方节日 | 24 | 国际妇女节、情人节、白色情人节、复活节、受难日、母亲节、父亲节、万圣夜、感恩节、平安夜、圣诞节、节礼日等 |

当前版本明确**不包含**联合国国际日、各国国庆日这两类数据；它们已从数据文件、筛选按钮和界面说明中一并移除。

### 数据来源

- [国务院关于修改《全国年节及纪念日放假办法》的决定（国令第 795 号）](https://www.gov.cn/zhengce/content/202411/content_6986380.htm)
- 中国传统节日、常见国际节日及中国纪念日由人工整理；具体条目在 `MonoCalendar/Resources/holidays.json` 可直接搜索核对。

### 范围与边界

- **只保留四个分类**：中国法定节假日、中国传统节日、中国纪念日、常见国际/西方节日。联合国国际日、各国国庆日、各国州/省/邦的地方节日，以及伊斯兰历/希伯来历等需按宗教观测变化的节日均不在当前版本中。这样手机上自己用更清爽，月列表不会被冷门纪念日刷屏。
- **不含调休安排**：中国法定节假日只标节日当天，不逐年同步国务院通知中的调休放假区间、补班日。
- **国际妇女节**：它同时是中国部分公民放假的节日和常见国际节日，因此同时出现在「中国」与「国际」筛选中。

### 想补充节日？

编辑 `tools/curated_holidays.py` 后运行：

```bash
python -m pip install -r tools/requirements.txt   # 仅数据维护工具需要，App 本身零依赖
python tools/build_holiday_dataset.py
python tools/validate_schedule.py
```

第一条命令生成新的 `MonoCalendar/Resources/holidays.json`；第二条用独立实现核对 47 个关键日期。`tools/` 下的 Python 脚本只是数据维护工具，App 本体不依赖 Python。

## 在 Mac 上运行

环境：macOS 13 或更新版本、Xcode 15 或更新版本、iOS 16 或更新版本的 iPhone/模拟器。

1. 解压源码（或把本仓库放到 Mac 上），双击打开 `MonoCalendar.xcodeproj`。
2. 左侧选中 `MonoCalendar` 工程 → `TARGETS` → `MonoCalendar` → **Signing & Capabilities**。
3. 选择你的 **Team**（自己的 Apple ID「Personal Team」也可以），把 Bundle Identifier 改成唯一的反向域名，例如 `com.yourname.monocalendar`（当前默认值是 `com.example.monocalendar`）。
4. 顶部选择 `MonoCalendar` scheme、一个模拟器或已连接的 iPhone，按 `⌘R` 运行。

免费 Apple ID 也能安装到自己的 iPhone，但签名有效期较短（约 7 天）；正式分发需要 Apple Developer Program 账号，并遵守 Apple 的审核规则。

## 构建 IPA

### 方式一：Xcode（签名完整、可安装到真机）

在 Xcode 里选好 Team 和设备，`Product → Archive`，再点 `Distribute App`：

- **Development**：安装到已注册的开发设备；
- **Ad Hoc**：分发给已登记 UDID 的设备；
- **App Store Connect**：上传给 TestFlight / App Store（需要付费开发者账号）。

### 方式二：命令行生成未签名 IPA

在 Mac 上、工程根目录执行：

```bash
bash scripts/build-unsigned-ipa.sh
```

会生成根目录下的 `MonoCalendar-unsigned.ipa`。这是未签名产物，**普通 iPhone 不能直接安装**，需要你再使用自己的证书/Apple ID 签名（例如 Xcode 或你信任的重签名工具）。

### 方式三：GitHub Actions 云构建（无需本地 Mac）

仓库已带 [.github/workflows/build-ipa.yml](.github/workflows/build-ipa.yml)：

1. 在 GitHub 新建一个仓库，把本工程（保持 `MonoCalendar.xcodeproj` 在仓库根目录）上传到 `main` 分支；
2. 打开仓库的 **Actions → Build iOS IPA → Run workflow**；
3. 运行结束后在该次运行的 **Artifacts** 下载 `MonoCalendar-unsigned-ipa`，解压即得到 `MonoCalendar-unsigned.ipa`。

工作流同时会跑节日引擎单元测试。它不需要任何 secret；它产出的是未签名 IPA。要得到能直接在普通 iPhone 上安装的包，仍需用自己的 Apple 开发者/Apple ID 证书签名。

## 运行测试

工程包含 14 个 XCTest，覆盖数据集加载、精简后的四类范围、2025 闰六月、2026 农历节日、清明/冬至/秋分、复活节、母亲节/父亲节/感恩节、筛选和月份排序：

```bash
xcodebuild test \
  -project MonoCalendar.xcodeproj \
  -scheme MonoCalendar \
  -destination 'platform=iOS Simulator,name=iPhone 16'
```

也可以直接运行数据侧的独立校验（不依赖 Xcode）：

```bash
python tools/validate_schedule.py
```

`tools/validate_schedule.py` 使用 `lunar_python` 作为农历/节气第二实现；第二实现与 Swift 引擎的校验记录放在 `research/`，App 运行不依赖其中的 Python 文件。

## 项目结构

```text
MonoCalendar.xcodeproj/          Xcode 工程与共享 scheme
MonoCalendar/
  App/                           入口与主界面
  Models/                        日期/节日数据模型
  Services/                      公历、农历、节气与节日规则引擎
  Views/                         日历单元格、当日卡片、月列表、设置
  Resources/
    holidays.json                74 条离线节日数据（App 与测试共用）
    solar_terms.json             1900–2100 年清明/冬至/秋分日期表
    Assets.xcassets/             App 图标与 AccentColor
MonoCalendarTests/               XCTest 单元测试
.github/workflows/build-ipa.yml  macOS CI：测试 + 未签名 IPA
scripts/                         macOS 命令行打包脚本
docs/preview.html                可交互网页预览（2025–2027）
docs/preview.png                 设计预览图
tools/                           节日数据生成、校验、资源与预览生成脚本
research/                        农历第二实现与 Swift 引擎校验记录
```

App 无第三方 Swift Package 依赖；最低部署目标 iOS 16.0，界面语言为简体中文，仅 iPhone 竖屏。

## 设计取舍

- **为什么月历格子只显示一个节日短名？** 七列格子的单格空间有限。设计上把「所有」分成两层：格子负责「这个月哪天有节日」，卡片和月列表负责「具体有哪些」；月格还会用 `+n` 或圆点+数量标出同一天的其他项，不会漏掉。较长的正式名称不会截断在格子里，卡片中始终显示全名。
- **为什么日期运算用北京时间？** 农历、二十四节气是依据北京时间定义的中国日历系统；把纯日期运算固定在 `Asia/Shanghai`，可以避免设备时区不同导致的农历日期错位。但「今天」仍按设备当前时区判断。
- **为什么深色不是简单反色？** 黑白也不等于刺眼纯白纯黑：背景为 `#FFFFFF` / `#050505`，正文为 `#0B0B0B` / `#F5F5F2`，卡片表面另有 `#F4F4F1` / `#141414` 的微妙区分，全程无彩色。

## 许可

[MIT](LICENSE)。节日数据来自公开官方来源；地名、节名和官方名单的最终解释权归原作者/机构所有。欢迎按需修改和分发。
