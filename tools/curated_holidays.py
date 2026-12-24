"""Hand-curated Chinese festivals, international festivals and Chinese days.

The UN international days and the MFA national days are generated from the
saved source pages; this file contains the editorial additions.  Weekday
numbers follow the same convention as Foundation Calendar.weekday:
1 = Sunday, 2 = Monday, ... 7 = Saturday.
"""

from __future__ import annotations


def fixed(month: int, day: int) -> dict:
    return {"type": "fixed", "month": month, "day": day}


def lunar(month: int, day: int) -> dict:
    return {"type": "lunar", "month": month, "day": day}


def nth_weekday(month: int, weekday: int, nth: int) -> dict:
    return {"type": "nthWeekday", "month": month, "weekday": weekday, "nth": nth}


def easter(offset: int) -> dict:
    return {"type": "easter", "offset": offset}


def solar_term(term: str, offset: int = 0) -> dict:
    return {"type": "solarTerm", "term": term, "offset": offset}


def holiday(
    identifier: str,
    name: str,
    short_name: str | None,
    kind: str,
    tags: list[str],
    region: str,
    rule: dict,
) -> dict:
    return {
        "id": identifier,
        "name": name,
        "shortName": short_name,
        "kind": kind,
        "tags": tags,
        "region": region,
        "rule": rule,
    }


CHINA = ["china"]
INTL = ["international"]
CHINA_INTL = ["china", "international"]


CURATED: list[dict] = [
    # ── 中国法定节假日（自 2025 年修订的《全国年节及纪念日放假办法》）─────────────
    holiday("cn-new-year", "元旦", "元旦", "statutory", CHINA, "中国", fixed(1, 1)),
    holiday("cn-spring-eve", "除夕", "除夕", "statutory", CHINA, "中国", {"type": "lunarNewYearEve"}),
    holiday("cn-spring-festival", "春节", "春节", "statutory", CHINA, "中国", lunar(1, 1)),
    holiday("cn-qingming", "清明节", "清明", "statutory", CHINA, "中国", solar_term("qingming")),
    holiday("cn-labor-day", "国际劳动节", "劳动节", "statutory", CHINA_INTL, "中国", fixed(5, 1)),
    holiday("cn-dragon-boat", "端午节", "端午", "statutory", CHINA, "中国", lunar(5, 5)),
    holiday("cn-mid-autumn", "中秋节", "中秋", "statutory", CHINA, "中国", lunar(8, 15)),
    holiday("cn-national-day", "国庆节", "国庆", "statutory", CHINA, "中国", fixed(10, 1)),
    # ── 中国传统节日 ─────────────────────────────────────────────────────────
    holiday("cn-lantern-festival", "元宵节", "元宵", "traditional", CHINA, "中国", lunar(1, 15)),
    holiday("cn-longtaitou", "龙抬头", "龙抬头", "traditional", CHINA, "中国", lunar(2, 2)),
    holiday("cn-shangsi", "上巳节", "上巳", "traditional", CHINA, "中国", lunar(3, 3)),
    holiday("cn-hanshi", "寒食节", "寒食", "traditional", CHINA, "中国", solar_term("qingming", -1)),
    holiday("cn-qixi", "七夕节", "七夕", "traditional", CHINA, "中国", lunar(7, 7)),
    holiday("cn-zhongyuan", "中元节", "中元", "traditional", CHINA, "中国", lunar(7, 15)),
    holiday("cn-chongyang", "重阳节", "重阳", "traditional", CHINA, "中国", lunar(9, 9)),
    holiday("cn-hanyi", "寒衣节", "寒衣", "traditional", CHINA, "中国", lunar(10, 1)),
    holiday("cn-xiayuan", "下元节", "下元", "traditional", CHINA, "中国", lunar(10, 15)),
    holiday("cn-laba", "腊八节", "腊八", "traditional", CHINA, "中国", lunar(12, 8)),
    holiday("cn-xiaonian-north", "小年（北方）", "小年", "traditional", CHINA, "中国北方", lunar(12, 23)),
    holiday("cn-xiaonian-south", "小年（南方）", "小年", "traditional", CHINA, "中国南方", lunar(12, 24)),
    holiday("cn-dongzhi", "冬至", "冬至", "traditional", CHINA, "中国", solar_term("dongzhi")),
    # ── 中国纪念日与其它节日 ──────────────────────────────────────────────────
    holiday("cn-police-day", "中国人民警察节", "警察节", "chinaDay", CHINA, "中国", fixed(1, 10)),
    holiday("cn-ear-day", "全国爱耳日", "爱耳日", "chinaDay", CHINA, "中国", fixed(3, 3)),
    holiday("cn-arbor-day", "植树节", "植树节", "chinaDay", CHINA, "中国", fixed(3, 12)),
    holiday("cn-national-security-day", "全民国家安全教育日", "国家安全日", "chinaDay", CHINA, "中国", fixed(4, 15)),
    holiday("cn-space-day", "中国航天日", "航天日", "chinaDay", CHINA, "中国", fixed(4, 24)),
    holiday("cn-youth-day", "五四青年节", "青年节", "chinaDay", CHINA, "中国", fixed(5, 4)),
    holiday("cn-brand-day", "中国品牌日", "品牌日", "chinaDay", CHINA, "中国", fixed(5, 10)),
    holiday("cn-disaster-prevention-day", "全国防灾减灾日", "防灾减灾日", "chinaDay", CHINA, "中国", fixed(5, 12)),
    holiday("cn-tourism-day", "中国旅游日", "中国旅游日", "chinaDay", CHINA, "中国", fixed(5, 19)),
    holiday("cn-science-workers-day", "全国科技工作者日", "科技工作者", "chinaDay", CHINA, "中国", fixed(5, 30)),
    holiday("cn-disabled-assistance-day", "全国助残日", "助残日", "chinaDay", CHINA, "中国", nth_weekday(5, 1, 3)),
    holiday("cn-childrens-day", "国际儿童节", "儿童节", "internationalFestival", CHINA_INTL, "国际", fixed(6, 1)),
    holiday("cn-love-eyes-day", "全国爱眼日", "爱眼日", "chinaDay", CHINA, "中国", fixed(6, 6)),
    holiday("cn-land-day", "全国土地日", "土地日", "chinaDay", CHINA, "中国", fixed(6, 25)),
    holiday("cn-lugou-bridge", "七七事变纪念日", "七七事变", "chinaDay", CHINA, "中国", fixed(7, 7)),
    holiday("cn-army-day", "中国人民解放军建军节", "建军节", "chinaDay", CHINA, "中国", fixed(8, 1)),
    holiday("cn-ecology-day", "全国生态日", "生态日", "chinaDay", CHINA, "中国", fixed(8, 15)),
    holiday("cn-doctors-day", "中国医师节", "医师节", "chinaDay", CHINA, "中国", fixed(8, 19)),
    holiday("cn-victory-day", "中国人民抗日战争胜利纪念日", "抗战胜利日", "chinaDay", CHINA, "中国", fixed(9, 3)),
    holiday("cn-teachers-day", "教师节", "教师节", "chinaDay", CHINA, "中国", fixed(9, 10)),
    holiday("cn-mukden", "九一八事变纪念日", "九一八事变", "chinaDay", CHINA, "中国", fixed(9, 18)),
    holiday("cn-love-teeth-day", "全国爱牙日", "爱牙日", "chinaDay", CHINA, "中国", fixed(9, 20)),
    holiday("cn-farmers-harvest-festival", "中国农民丰收节", "丰收节", "chinaDay", CHINA, "中国", solar_term("qiufen")),
    holiday("cn-martyrs-day", "烈士纪念日", "烈士纪念日", "chinaDay", CHINA, "中国", fixed(9, 30)),
    holiday("cn-journalists-day", "记者节", "记者节", "chinaDay", CHINA, "中国", fixed(11, 8)),
    holiday("cn-fire-day", "全国消防日", "消防日", "chinaDay", CHINA, "中国", fixed(11, 9)),
    holiday("cn-traffic-safety-day", "全国交通安全日", "交通安全日", "chinaDay", CHINA, "中国", fixed(12, 2)),
    holiday("cn-constitution-day", "国家宪法日", "宪法日", "chinaDay", CHINA, "中国", fixed(12, 4)),
    holiday("cn-nanjing-massacre", "南京大屠杀死难者国家公祭日", "国家公祭日", "chinaDay", CHINA, "中国", fixed(12, 13)),
    holiday("cn-school-safety-day", "全国中小学生安全教育日", "安全教育日", "chinaDay", CHINA, "中国", nth_weekday(3, 2, -1)),
    # ── 国际与西方常见节日（非联合国国际日）───────────────────────────────────
    holiday("intl-orthodox-christmas", "东正教圣诞节", "东正教圣诞", "internationalFestival", INTL, "东正教传统", fixed(1, 7)),
    holiday("intl-valentine", "情人节", "情人节", "internationalFestival", INTL, "国际", fixed(2, 14)),
    holiday("intl-womens-day", "国际妇女节", "妇女节", "internationalFestival", CHINA_INTL, "国际", fixed(3, 8)),
    holiday("intl-white-day", "白色情人节", "白色情人节", "internationalFestival", INTL, "国际", fixed(3, 14)),
    holiday("intl-st-patrick", "圣帕特里克节", "圣帕特里克", "internationalFestival", INTL, "爱尔兰", fixed(3, 17)),
    holiday("intl-prank", "愚人节", "愚人节", "internationalFestival", INTL, "国际", fixed(4, 1)),
    holiday("intl-songkran", "宋干节（泰国新年）", "宋干节", "internationalFestival", INTL, "泰国", fixed(4, 13)),
    holiday("intl-good-friday", "耶稣受难日", "受难日", "internationalFestival", INTL, "基督教传统", easter(-2)),
    holiday("intl-easter", "复活节", "复活节", "internationalFestival", INTL, "基督教传统", easter(0)),
    holiday("intl-easter-monday", "复活节星期一", "复活节周一", "internationalFestival", INTL, "基督教传统", easter(1)),
    holiday("intl-mothers-day", "母亲节", "母亲节", "internationalFestival", INTL, "国际", nth_weekday(5, 1, 2)),
    holiday("intl-nurses-day", "国际护士节", "护士节", "internationalFestival", CHINA_INTL, "国际", fixed(5, 12)),
    holiday("intl-museum-day", "国际博物馆日", "博物馆日", "internationalFestival", INTL, "国际", fixed(5, 18)),
    holiday("intl-fathers-day", "父亲节", "父亲节", "internationalFestival", INTL, "国际", nth_weekday(6, 1, 3)),
    holiday("intl-animal-day", "世界动物日", "动物日", "internationalFestival", INTL, "国际", fixed(10, 4)),
    holiday("intl-thanksgiving-canada", "加拿大感恩节", "感恩节", "internationalFestival", INTL, "加拿大", nth_weekday(10, 2, 2)),
    holiday("intl-halloween", "万圣夜", "万圣夜", "internationalFestival", INTL, "国际", fixed(10, 31)),
    holiday("intl-all-saints", "万圣节", "万圣节", "internationalFestival", INTL, "国际", fixed(11, 1)),
    holiday("intl-thanksgiving-us", "感恩节", "感恩节", "internationalFestival", INTL, "美国", nth_weekday(11, 5, 4)),
    holiday("intl-christmas-eve", "平安夜", "平安夜", "internationalFestival", INTL, "国际", fixed(12, 24)),
    holiday("intl-christmas", "圣诞节", "圣诞节", "internationalFestival", INTL, "国际", fixed(12, 25)),
    holiday("intl-boxing-day", "节礼日", "节礼日", "internationalFestival", INTL, "英联邦", fixed(12, 26)),
    holiday("intl-new-years-eve", "跨年夜", "跨年夜", "internationalFestival", INTL, "国际", fixed(12, 31)),
]
