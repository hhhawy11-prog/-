"""Generate docs/preview.html — an interactive browser preview of the calendar.

The preview reuses the same holidays.json and solar_terms.json as the iOS app.
Python precomputes occurrence ids and lunar captions for 2025–2027 so the page
has no runtime dependencies and works from a local file.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from validate_schedule import occurrences, lunar_parts  # noqa: E402

OUT = ROOT / "docs" / "preview.html"
YEAR_START = 2025
YEAR_END = 2027

LUNAR_MONTHS = ["", "正月", "二月", "三月", "四月", "五月", "六月", "七月", "八月", "九月", "十月", "冬月", "腊月"]
LUNAR_DAYS = [
    "", "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
    "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
    "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十",
]
BADGES = {
    "statutory": "法定",
    "traditional": "传统",
    "chinaDay": "纪念",
    "internationalFestival": "国际",
    "unitedNations": "国际日",
    "nationalDay": "国庆",
}


def build_data() -> dict:
    catalog: dict[str, dict] = {}
    days: dict[str, dict] = {}
    for year in range(YEAR_START, YEAR_END + 1):
        for month in range(1, 13):
            import calendar

            for day in range(1, calendar.monthrange(year, month)[1] + 1):
                current = date(year, month, day)
                key = current.isoformat()
                parts = lunar_parts(current)
                lunar_text = ""
                if parts is not None:
                    lm, ld, leap = parts
                    lunar_text = f"{'闰' if leap else ''}{LUNAR_MONTHS[lm]}{LUNAR_DAYS[ld]}"
                ids: list[str] = []
                for holiday in occurrences(current):
                    catalog[holiday["id"]] = {
                        "name": holiday["name"],
                        "short": holiday["shortName"],
                        "kind": holiday["kind"],
                        "badge": BADGES[holiday["kind"]],
                        "tags": holiday["tags"],
                        "region": holiday["region"],
                    }
                    ids.append(holiday["id"])
                days[key] = {"l": lunar_text, "h": ids}
    return {
        "yearStart": YEAR_START,
        "yearEnd": YEAR_END,
        "defaultDate": "2026-12-24",
        "count": len(json.loads((ROOT / "MonoCalendar" / "Resources" / "holidays.json").read_text(encoding="utf-8"))["holidays"]),
        "holidays": catalog,
        "days": days,
    }


HTML = r"""<!doctype html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>墨历 · 交互预览</title>
<style>
  :root {
    --bg: #ffffff; --surface: #f4f4f1; --primary: #0b0b0b; --secondary: #6f6f6b;
    --tertiary: #a8a8a2; --hairline: #e6e6e1; --on-highlight: #ffffff;
    color-scheme: light;
  }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) {
      --bg: #050505; --surface: #141414; --primary: #f5f5f2; --secondary: #9a9a95;
      --tertiary: #63635f; --hairline: #252525; --on-highlight: #000000;
      color-scheme: dark;
    }
  }
  :root[data-theme="dark"] {
    --bg: #050505; --surface: #141414; --primary: #f5f5f2; --secondary: #9a9a95;
    --tertiary: #63635f; --hairline: #252525; --on-highlight: #000000;
    color-scheme: dark;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    background: var(--bg); color: var(--primary);
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility;
  }
  button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; }
  button:disabled { cursor: default; }
  .app { max-width: 430px; margin: 0 auto; padding: 8px 20px 44px; min-height: 100vh; }
  @media (min-width: 600px) {
    body { background: #d9d9d4; padding: 32px 0; }
    .app { background: var(--bg); border-radius: 38px; min-height: 0; box-shadow: 0 24px 70px rgba(0,0,0,.18); overflow: hidden; }
    :root[data-theme="dark"] body { background: #1c1c1b; }
  }
  .topbar { display: flex; align-items: center; gap: 8px; min-height: 32px; }
  .brand { font-size: 17px; font-weight: 700; letter-spacing: 1.2px; }
  .brand-en { font-size: 8.5px; font-weight: 600; letter-spacing: 1.5px; color: var(--tertiary); }
  .top-spacer { flex: 1; }
  .today-btn { height: 30px; padding: 0 13px; border-radius: 999px; border: 1px solid color-mix(in srgb, var(--primary) 25%, transparent); font-size: 12px; font-weight: 600; }
  .today-btn:disabled { opacity: .35; }
  .icon-btn { width: 36px; height: 30px; display: inline-flex; align-items: center; justify-content: center; }
  .month-head { padding-top: 22px; }
  .month-line { display: flex; align-items: baseline; justify-content: space-between; }
  .month-cn { font-family: "Songti SC", "STSong", "Noto Serif CJK SC", "SimSun", serif; font-size: 40px; font-weight: 600; line-height: 1.15; letter-spacing: 0; }
  .year { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 21px; font-weight: 300; color: var(--secondary); }
  .month-sub { display: flex; align-items: center; gap: 10px; margin-top: 8px; }
  .month-en { flex: 1; font-size: 10px; font-weight: 600; letter-spacing: 2.4px; color: var(--secondary); }
  .arrows { display: flex; gap: 10px; }
  .arrow { width: 32px; height: 32px; display: inline-flex; align-items: center; justify-content: center; border: 1px solid var(--hairline); border-radius: 50%; color: var(--primary); }
  .arrow:disabled { opacity: .3; }
  .arrow svg { width: 12px; height: 12px; }
  .weekdays { display: grid; grid-template-columns: repeat(7, 1fr); margin-top: 24px; }
  .weekdays span { text-align: center; font-size: 11px; font-weight: 600; color: var(--secondary); }
  .weekdays span.weekend { color: var(--tertiary); }
  .rule { height: 1px; background: var(--hairline); margin-top: 10px; }
  .grid { display: grid; grid-template-columns: repeat(7, 1fr); margin-top: 6px; }
  .cell { height: 54px; display: flex; flex-direction: column; align-items: center; gap: 2px; }
  .day-ring { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 16px; font-variant-numeric: tabular-nums; }
  .cell.weekend .day-ring { color: var(--secondary); }
  .cell.out .day-ring { color: var(--tertiary); opacity: .55; }
  .cell.today:not(.selected) .day-ring { border: 1px solid var(--primary); }
  .cell.selected .day-ring { background: var(--primary); color: var(--on-highlight); font-weight: 600; }
  .caption { height: 13px; display: flex; align-items: center; justify-content: center; gap: 1px; max-width: 100%; overflow: hidden; white-space: nowrap; font-size: 8.5px; line-height: 1; font-weight: 500; color: var(--secondary); }
  .cell.selected .caption { color: var(--primary); }
  .cell.out .caption { color: transparent; }
  .caption .more { font-size: 7px; font-weight: 600; }
  .dot { width: 3px; height: 3px; border-radius: 50%; background: currentColor; }
  .day-card { margin-top: 16px; padding: 20px; border-radius: 24px; background: var(--surface); border: 1px solid var(--hairline); }
  .card-top { display: flex; align-items: flex-start; gap: 14px; }
  .card-day { width: 56px; flex: none; font-family: "Songti SC", "STSong", "Noto Serif CJK SC", "SimSun", serif; font-size: 42px; line-height: 1.15; font-variant-numeric: tabular-nums; }
  .card-meta { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px; padding-top: 3px; }
  .card-date { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; }
  .today-pill { display: inline-block; padding: 3px 7px; border-radius: 999px; background: var(--primary); color: var(--on-highlight); font-size: 9px; font-weight: 700; line-height: 1; }
  .lunar { font-size: 11px; color: var(--secondary); }
  .card-year { font-size: 10px; font-weight: 500; letter-spacing: .8px; color: var(--tertiary); }
  .card-rule { height: 1px; background: var(--hairline); margin: 14px 0; }
  .holiday-row { display: grid; grid-template-columns: 32px minmax(0, 1fr) auto; align-items: baseline; column-gap: 8px; }
  .badge { font-size: 9px; font-weight: 600; letter-spacing: .4px; color: var(--secondary); }
  .hname { font-size: 13px; line-height: 1.45; font-weight: 500; overflow-wrap: anywhere; }
  .region { font-size: 9.5px; color: var(--tertiary); white-space: nowrap; }
  .card-holidays { display: flex; flex-direction: column; gap: 10px; }
  .card-empty { font-size: 13px; color: var(--secondary); }
  .filters { display: flex; gap: 8px; align-items: center; margin-top: 28px; }
  .chip { height: 30px; padding: 0 13px; border-radius: 999px; border: 1px solid var(--hairline); font-size: 12px; color: var(--secondary); white-space: nowrap; }
  .chip.active { background: var(--primary); color: var(--on-highlight); border-color: transparent; font-weight: 600; }
  .month-list { margin-top: 18px; }
  .list-head { display: flex; align-items: baseline; gap: 8px; }
  .section-title { font-family: "Songti SC", "STSong", "Noto Serif CJK SC", "SimSun", serif; font-size: 21px; font-weight: 600; }
  .section-count { font-size: 10px; font-weight: 500; letter-spacing: .6px; color: var(--tertiary); }
  .list-body { margin-top: 4px; }
  .list-row { width: 100%; display: grid; grid-template-columns: 34px minmax(0, 1fr); column-gap: 14px; padding: 13px 0; text-align: left; }
  .list-row + .list-row { border-top: 1px solid var(--hairline); }
  .date-col { display: flex; flex-direction: column; align-items: flex-start; gap: 3px; }
  .date-num { font-family: "Songti SC", "STSong", "Noto Serif CJK SC", "SimSun", serif; font-size: 25px; line-height: 1.1; color: var(--secondary); font-variant-numeric: tabular-nums; }
  .list-row.selected .date-num { color: var(--primary); }
  .date-wd { font-size: 9px; font-weight: 500; letter-spacing: .4px; color: var(--tertiary); }
  .list-holidays { display: flex; flex-direction: column; gap: 7px; min-width: 0; }
  .list-holiday { display: grid; grid-template-columns: 32px minmax(0, 1fr); column-gap: 8px; align-items: baseline; }
  .empty { padding: 24px 0; text-align: center; font-size: 13px; color: var(--secondary); }
  .footer { margin-top: 30px; text-align: center; font-size: 9.5px; font-weight: 500; letter-spacing: .4px; color: var(--tertiary); }
  .preview-note { margin: 12px 0 0; text-align: center; font-size: 9px; color: var(--tertiary); opacity: .8; }
  .toast { position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%) translateY(20px); max-width: 330px; padding: 10px 16px; border-radius: 999px; background: var(--primary); color: var(--on-highlight); font-size: 11px; opacity: 0; pointer-events: none; transition: .18s ease; text-align: center; }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
</style>
</head>
<body>
<main class="app" aria-label="墨历日历预览">
  <header class="topbar">
    <span class="brand">墨历</span>
    <span class="brand-en">MONO CALENDAR</span>
    <span class="top-spacer"></span>
    <button class="today-btn" id="today-btn" type="button">今天</button>
    <button class="icon-btn" id="gear-btn" type="button" aria-label="设置预览">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">
        <path d="M3 7h10M17 7h4M3 17h3M10 17h11"/><circle cx="15" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>
      </svg>
    </button>
  </header>
  <section class="month-head" aria-live="polite">
    <div class="month-line"><span class="month-cn" id="month-cn"></span><span class="year" id="year"></span></div>
    <div class="month-sub">
      <span class="month-en" id="month-en"></span>
      <span class="arrows">
        <button class="arrow" id="prev-btn" type="button" aria-label="上个月"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg></button>
        <button class="arrow" id="next-btn" type="button" aria-label="下个月"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg></button>
      </span>
    </div>
  </section>
  <div class="weekdays" id="weekdays" aria-hidden="true"></div>
  <div class="rule"></div>
  <div class="grid" id="grid" role="grid" aria-label="月历"></div>
  <section id="day-card"></section>
  <div class="filters" id="filters" role="group" aria-label="节日筛选"></div>
  <section class="month-list" id="month-list"></section>
  <div class="footer" id="footer"></div>
  <p class="preview-note">交互预览（2025–2027） · 完整 App 的日期范围为 1900–2100</p>
</main>
<div class="toast" id="toast"></div>
<script id="preview-data" type="application/json">__DATA__</script>
<script>
(() => {
  const RAW = JSON.parse(document.getElementById("preview-data").textContent);
  const HOLIDAYS = RAW.holidays;
  const DAYS = RAW.days;
  const MONTHS_CN = ["一月","二月","三月","四月","五月","六月","七月","八月","九月","十月","十一月","十二月"];
  const MONTHS_EN = ["JANUARY","FEBRUARY","MARCH","APRIL","MAY","JUNE","JULY","AUGUST","SEPTEMBER","OCTOBER","NOVEMBER","DECEMBER"];
  const WEEK_SHORT = ["周日","周一","周二","周三","周四","周五","周六"];
  const WEEK_LONG = ["星期日","星期一","星期二","星期三","星期四","星期五","星期六"];
  const WEEK_HEAD = ["日","一","二","三","四","五","六"];
  const FILTERS = [
    { id: "all", title: "全部" },
    { id: "china", title: "中国" },
    { id: "international", title: "国际" }
  ];
  const pad = n => String(n).padStart(2, "0");
  const keyOf = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  const parseKey = key => {
    const [y, m, d] = key.split("-").map(Number);
    return new Date(Date.UTC(y, m - 1, d));
  };
  const monthKeyOf = key => key.slice(0, 7);
  const monthParts = key => { const [y, m] = key.split("-").map(Number); return { year: y, month: m }; };
  const daysInMonth = key => { const { year, month } = monthParts(key); return new Date(Date.UTC(year, month, 0)).getUTCDate(); };
  const monthIndex = key => { const { year, month } = monthParts(key); return year * 12 + (month - 1); };
  const monthFromIndex = i => `${Math.floor(i / 12)}-${pad((i % 12) + 1)}`;
  const esc = value => String(value ?? "").replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
  const actualToday = keyOf(new Date());
  const todayKey = DAYS[actualToday] ? actualToday : null;
  const fallback = RAW.defaultDate;
  const rangeMin = `${RAW.yearStart}-01`;
  const rangeMax = `${RAW.yearEnd}-12`;
  const initialSelected = todayKey || fallback;
  const state = { month: monthKeyOf(initialSelected), selected: initialSelected, filter: "all" };
  const $ = selector => document.querySelector(selector);

  function holidayList(ids, filter = state.filter) {
    return ids.map(id => HOLIDAYS[id]).filter(h => h && (filter === "all" || h.tags.includes(filter)));
  }

  function renderWeekdays() {
    $("#weekdays").innerHTML = WEEK_HEAD.map((symbol, index) => `<span class="${index === 0 || index === 6 ? "weekend" : ""}">${symbol}</span>`).join("");
  }

  function renderMonthHead() {
    const { year, month } = monthParts(state.month);
    $("#month-cn").textContent = MONTHS_CN[month - 1];
    $("#year").textContent = String(year);
    $("#month-en").textContent = MONTHS_EN[month - 1];
    $("#prev-btn").disabled = state.month === rangeMin;
    $("#next-btn").disabled = state.month === rangeMax;
    $("#today-btn").disabled = !todayKey;
  }

  function renderGrid() {
    const { year, month } = monthParts(state.month);
    const first = new Date(Date.UTC(year, month - 1, 1));
    const start = new Date(first);
    start.setUTCDate(start.getUTCDate() - first.getUTCDay());
    const cells = [];
    for (let i = 0; i < 42; i++) {
      const current = new Date(start);
      current.setUTCDate(start.getUTCDate() + i);
      const key = `${current.getUTCFullYear()}-${pad(current.getUTCMonth() + 1)}-${pad(current.getUTCDate())}`;
      const inMonth = current.getUTCMonth() === month - 1;
      const isSelected = key === state.selected;
      const isToday = key === todayKey;
      const weekday = current.getUTCDay();
      const weekend = weekday === 0 || weekday === 6;
      let caption = "";
      if (inMonth) {
        const day = DAYS[key];
        if (day) {
          const items = holidayList(day.h);
          if (items.length > 0) {
            const firstHoliday = items[0];
            if (firstHoliday.short) {
              caption = `<span>${esc(firstHoliday.short)}</span>${items.length > 1 ? `<span class="more">+${items.length - 1}</span>` : ""}`;
            } else {
              caption = `<span class="dot"></span>${items.length > 1 ? `<span class="more">${items.length}</span>` : ""}`;
            }
          }
        }
      }
      const classes = ["cell", inMonth ? "" : "out", isSelected ? "selected" : "", isToday ? "today" : "", weekend ? "weekend" : ""].filter(Boolean).join(" ");
      const label = `${month}月${current.getUTCDate()}日，${WEEK_LONG[weekday]}${isToday ? "，今天" : ""}${isSelected ? "，已选中" : ""}`;
      cells.push(`<button class="${classes}" data-day="${key}" type="button" aria-label="${esc(label)}" ${inMonth ? "" : 'aria-disabled="true"'}><span class="day-ring">${current.getUTCDate()}</span><span class="caption">${caption}</span></button>`);
    }
    $("#grid").innerHTML = cells.join("");
  }

  function renderDayCard() {
    const d = parseKey(state.selected);
    const day = DAYS[state.selected];
    const items = day ? holidayList(day.h) : [];
    const weekday = d.getUTCDay();
    const isToday = state.selected === todayKey;
    const rows = items.length > 0
      ? `<div class="card-holidays">${items.map(h => `<div class="holiday-row"><span class="badge">${esc(h.badge)}</span><span class="hname">${esc(h.name)}</span><span class="region">${esc(h.region)}</span></div>`).join("")}</div>`
      : `<div class="card-empty">这一天没有节日记录</div>`;
    $("#day-card").innerHTML = `<div class="day-card">
      <div class="card-top">
        <div class="card-day">${d.getUTCDate()}</div>
        <div class="card-meta">
          <div class="card-date"><span>${d.getUTCMonth() + 1}月 · ${WEEK_LONG[weekday]}</span>${isToday ? '<span class="today-pill">今天</span>' : ""}</div>
          ${day && day.l ? `<div class="lunar">农历 ${esc(day.l)}</div>` : ""}
          <div class="card-year">${d.getUTCFullYear()}年</div>
        </div>
      </div>
      <div class="card-rule"></div>
      ${rows}
    </div>`;
  }

  function renderFilters() {
    $("#filters").innerHTML = FILTERS.map(f => `<button class="chip ${state.filter === f.id ? "active" : ""}" data-filter="${f.id}" type="button" aria-pressed="${state.filter === f.id}">${f.title}</button>`).join("");
  }

  function renderMonthList() {
    const total = daysInMonth(state.month);
    const rows = [];
    let count = 0;
    for (let day = 1; day <= total; day++) {
      const key = `${state.month}-${pad(day)}`;
      const info = DAYS[key];
      const items = info ? holidayList(info.h) : [];
      if (items.length === 0) continue;
      count += items.length;
      const d = parseKey(key);
      rows.push(`<button class="list-row ${key === state.selected ? "selected" : ""}" data-day="${key}" type="button">
        <span class="date-col"><span class="date-num">${day}</span><span class="date-wd">${WEEK_SHORT[d.getUTCDay()]}</span></span>
        <span class="list-holidays">${items.map(h => `<span class="list-holiday"><span class="badge">${esc(h.badge)}</span><span class="hname">${esc(h.name)}</span></span>`).join("")}</span>
      </button>`);
    }
    const body = rows.length > 0 ? `<div class="list-body">${rows.join("")}</div>` : `<div class="empty">本月没有符合条件的节日</div>`;
    $("#month-list").innerHTML = `<div class="list-head"><span class="section-title">本月节日</span><span class="section-count">${count} 项</span></div>${body}`;
  }

  function render() {
    renderMonthHead();
    renderGrid();
    renderDayCard();
    renderFilters();
    renderMonthList();
    $("#footer").textContent = `内置 ${RAW.count} 条节日与纪念日 · 全部离线`;
  }

  function selectDay(key) {
    const targetMonth = monthKeyOf(key);
    if (monthIndex(targetMonth) < monthIndex(rangeMin) || monthIndex(targetMonth) > monthIndex(rangeMax)) return;
    state.month = targetMonth;
    state.selected = key;
    render();
  }

  function stepMonth(direction) {
    const next = monthFromIndex(monthIndex(state.month) + direction);
    if (monthIndex(next) < monthIndex(rangeMin) || monthIndex(next) > monthIndex(rangeMax)) return;
    state.month = next;
    state.selected = todayKey && todayKey.startsWith(next) ? todayKey : `${next}-01`;
    render();
  }

  function showToast(message) {
    const toast = $("#toast");
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(() => toast.classList.remove("show"), 2200);
  }

  $(".app").addEventListener("click", event => {
    const dayButton = event.target.closest("[data-day]");
    if (dayButton) { selectDay(dayButton.dataset.day); return; }
    const filterButton = event.target.closest("[data-filter]");
    if (filterButton) { state.filter = filterButton.dataset.filter; render(); return; }
    if (event.target.closest("#prev-btn")) { stepMonth(-1); return; }
    if (event.target.closest("#next-btn")) { stepMonth(1); return; }
    if (event.target.closest("#today-btn") && todayKey) { selectDay(todayKey); return; }
    if (event.target.closest("#gear-btn")) {
      showToast("完整 App 中可在这里设置每周起始日并查看数据来源");
    }
  });

  // Allow ?theme=dark / ?theme=light for deterministic screenshots and docs.
  const theme = new URLSearchParams(location.search).get("theme");
  if (theme === "dark" || theme === "light") document.documentElement.dataset.theme = theme;

  renderWeekdays();
  render();
})();
</script>
</body>
</html>
"""


def main() -> None:
    data = build_data()
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(HTML.replace("__DATA__", data_json), encoding="utf-8")
    print("Wrote", OUT, f"({OUT.stat().st_size:,} bytes)")
    print("Days:", len(data["days"]), "holidays:", len(data["holidays"]))


if __name__ == "__main__":
    main()
