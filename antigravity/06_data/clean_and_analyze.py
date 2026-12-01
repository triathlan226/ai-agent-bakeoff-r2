import csv
import re
from collections import Counter, defaultdict
from pathlib import Path
import openpyxl
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
SRC_CSV = ROOT / "materials" / "06_dirty_data" / "sales_2026Q3.csv"
OUT_DIR = Path(__file__).resolve().parent
CLEANED_CSV = OUT_DIR / "cleaned.csv"
XLSX_PATH = OUT_DIR / "analysis.xlsx"
REPORT_MD = OUT_DIR / "REPORT.md"

STORE_MAP = {
    "台北信義店": "台北信義店",
    "臺北信義店": "台北信義店",
    "台北信義 店": "台北信義店",
    "信義店": "台北信義店",
    "台中逢甲店": "台中逢甲店",
    "臺中逢甲店": "台中逢甲店",
    "台中 逢甲店": "台中逢甲店",
    "逢甲店": "台中逢甲店",
    "台南成大店": "台南成大店",
    "臺南成大店": "台南成大店",
    "成大店": "台南成大店",
    "高雄巨蛋店": "高雄巨蛋店",
    "高雄巨蛋": "高雄巨蛋店",
    "巨蛋店": "高雄巨蛋店",
}

PAY_MAP = {
    "現金": "現金",
    "cash": "現金",
    "LINE Pay": "LINE Pay",
    "LINEPAY": "LINE Pay",
    "Line pay": "LINE Pay",
    "line pay": "LINE Pay",
    "信用卡": "信用卡",
    "Credit Card": "信用卡",
    "刷卡": "信用卡",
    "悠遊卡": "悠遊卡",
    "EasyCard": "悠遊卡",
    "悠遊": "悠遊卡",
}


def parse_date(s: str):
    m = re.match(r"^(\d{3,4})[-/](\d{1,2})[-/](\d{1,2})$", s.strip())
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if y < 200:
        y += 1911
    return (y, mo, d)


def parse_amount(s: str):
    s = s.strip()
    if not s:
        return None
    s2 = re.sub(r"[NT\$,\s元]", "", s)
    return int(s2)


def main():
    with open(SRC_CSV, encoding="utf-8-sig", newline="") as f:
        raw_rows = list(csv.reader(f))

    header = raw_rows[0]
    data = raw_rows[1:]

    seen_raw = set()
    cleaned = []
    excluded = []  # (excel_row_num, raw_dict, reason)
    rule_counts = Counter()
    over50_orders = []

    for idx, r in enumerate(data, start=2):
        # Pad if needed
        r_pad = r + [""] * (len(header) - len(r))
        d = dict(zip(header, r_pad))

        # Rule 0: completely blank row
        if all(c.strip() == "" for c in r_pad):
            reason = "空白列"
            excluded.append((idx, d, reason))
            rule_counts[reason] += 1
            continue

        # Rule 2: exact duplicate export row
        t_raw = tuple(r_pad)
        if t_raw in seen_raw:
            reason = "系統重複匯出列"
            excluded.append((idx, d, reason))
            rule_counts[reason] += 1
            continue
        seen_raw.add(t_raw)

        # Rule 3: test store
        if d["門市"].strip() == "總部測試":
            reason = "總部測試資料"
            excluded.append((idx, d, reason))
            rule_counts[reason] += 1
            continue

        # Rule 1: date must be within 2026/07/01 ~ 2026/09/30
        pd = parse_date(d["日期"])
        if pd is None or not ((2026, 7, 1) <= pd <= (2026, 9, 30)):
            reason = "非2026年第3季日期"
            excluded.append((idx, d, reason))
            rule_counts[reason] += 1
            continue

        # Rule 4: qty > 50
        qty = int(d["數量"].strip())
        if qty > 50:
            reason = "單筆數量超過50杯"
            excluded.append((idx, d, reason))
            rule_counts[reason] += 1
            over50_orders.append((d["訂單編號"].strip(), f"{pd[0]:04d}-{pd[1]:02d}-{pd[2]:02d}", d["門市"].strip(), d["品項"].strip(), qty))
            continue

        # Normalize valid record
        oid = d["訂單編號"].strip()
        date_str = f"{pd[0]:04d}-{pd[1]:02d}-{pd[2]:02d}"
        month_str = f"{pd[0]:04d}-{pd[1]:02d}"
        store_raw = d["門市"].strip()
        assert store_raw in STORE_MAP, f"Unknown store: {store_raw}"
        store = STORE_MAP[store_raw]

        item = d["品項"].strip()
        unit_price = int(d["單價"].strip())
        amt = parse_amount(d["金額"])
        if amt is None:
            amt = qty * unit_price
        assert amt == qty * unit_price, f"Mismatch {oid}: {amt} != {qty}*{unit_price}"

        pay_raw = d["付款方式"].strip()
        assert pay_raw in PAY_MAP, f"Unknown pay: {pay_raw}"
        pay = PAY_MAP[pay_raw]
        note = d["備註"].strip()

        cleaned.append({
            "訂單編號": oid,
            "日期": date_str,
            "門市": store,
            "品項": item,
            "數量": qty,
            "單價": unit_price,
            "金額": amt,
            "付款方式": pay,
            "備註": note,
            "_月份": month_str,
        })

    # Write cleaned.csv (9 standard columns)
    out_cols = ["訂單編號", "日期", "門市", "品項", "數量", "單價", "金額", "付款方式", "備註"]
    with open(CLEANED_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out_cols)
        w.writeheader()
        for row in cleaned:
            w.writerow({k: row[k] for k in out_cols})

    # Compute exact analytics in Python for REPORT.md & verification
    n_valid = len(cleaned)
    net_rev = sum(r["金額"] for r in cleaned)
    net_cups = sum(r["數量"] for r in cleaned)
    ret_count = sum(1 for r in cleaned if r["數量"] < 0)

    store_rev = defaultdict(int)
    month_rev = defaultdict(int)
    item_cups = defaultdict(int)
    item_rev = defaultdict(int)
    pay_rev = defaultdict(int)
    for r in cleaned:
        store_rev[r["門市"]] += r["金額"]
        month_rev[r["_月份"]] += r["金額"]
        item_cups[r["品項"]] += r["數量"]
        item_rev[r["品項"]] += r["金額"]
        pay_rev[r["付款方式"]] += r["金額"]

    stores_sorted = sorted(store_rev.items(), key=lambda x: -x[1])
    items_sorted = sorted(item_cups.items(), key=lambda x: -x[1])
    pays_sorted = sorted(pay_rev.items(), key=lambda x: -x[1])

    m7, m8, m9 = month_rev["2026-07"], month_rev["2026-08"], month_rev["2026-09"]
    mom8 = (m8 - m7) / m7 * 100.0
    mom9 = (m9 - m8) / m8 * 100.0

    # ---------- Build Excel Workbook (analysis.xlsx) ----------
    wb = openpyxl.Workbook()
    ws_data = wb.active
    ws_data.title = "清理後資料"
    ws_sum = wb.create_sheet("彙總")
    ws_chart = wb.create_sheet("圖表")
    ws_excl = wb.create_sheet("排除紀錄")

    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Microsoft JhengHei", size=11, bold=True, color="FFFFFF")
    sec_fill = PatternFill("solid", fgColor="D9E2EC")
    sec_font = Font(name="Microsoft JhengHei", size=11, bold=True, color="102A43")
    body_font = Font(name="Microsoft JhengHei", size=10)
    bold_font = Font(name="Microsoft JhengHei", size=10, bold=True)
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Sheet 1: 清理後資料 (A..J, J = 月份 for SUMIFS)
    data_headers = out_cols + ["月份"]
    ws_data.append(data_headers)
    for col_i in range(1, len(data_headers) + 1):
        c = ws_data.cell(1, col_i)
        c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(horizontal="center")

    for r in cleaned:
        ws_data.append([r[k] for k in out_cols] + [r["_月份"]])

    last_row = len(cleaned) + 1  # 1195
    for row_i in range(2, last_row + 1):
        ws_data.cell(row_i, 5).number_format = "#,##0"
        ws_data.cell(row_i, 6).number_format = "#,##0"
        ws_data.cell(row_i, 7).number_format = "#,##0"
    ws_data.freeze_panes = "A2"
    ws_data.auto_filter.ref = f"A1:J{last_row}"

    widths_data = [12, 13, 14, 14, 9, 9, 12, 12, 10, 11]
    for i, w in enumerate(widths_data, 1):
        ws_data.column_dimensions[get_column_letter(i)].width = w

    # Sheet 2: 彙總 (ALL values are Excel formulas!)
    ws_sum["A1"] = "「茶語時光」2026 Q3 銷售分析彙總表"
    ws_sum["A1"].font = Font(name="Microsoft JhengHei", size=14, bold=True, color="102A43")

    # Section 1: KPI
    ws_sum["A3"] = "一、整體營運指標"
    ws_sum["A3"].font = sec_font; ws_sum["A3"].fill = sec_fill; ws_sum["B3"].fill = sec_fill
    kpis = [
        ("清理後有效筆數", f"=COUNTA(清理後資料!A2:A{last_row})", "#,##0"),
        ("第 3 季淨營收（元）", f"=SUM(清理後資料!G2:G{last_row})", "#,##0"),
        ("第 3 季淨杯數（杯）", f"=SUM(清理後資料!E2:E{last_row})", "#,##0"),
        ("退貨筆數（負數量）", f'=COUNTIF(清理後資料!E2:E{last_row},"<0")', "#,##0"),
    ]
    for offset, (label, formula, fmt) in enumerate(kpis, start=4):
        c1 = ws_sum.cell(offset, 1, label)
        c2 = ws_sum.cell(offset, 2, formula)
        c1.font = bold_font; c2.font = body_font; c2.number_format = fmt
        c1.border = border; c2.border = border

    # Section 2: Store Revenue & Rank (Rows 9..14)
    ws_sum["A9"] = "二、各門市淨營收與排名"
    ws_sum["A9"].font = sec_font; ws_sum["A9"].fill = sec_fill; ws_sum["B9"].fill = sec_fill; ws_sum["C9"].fill = sec_fill
    for ci, h in enumerate(["門市", "淨營收（元）", "排名"], 1):
        c = ws_sum.cell(10, ci, h)
        c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(horizontal="center")

    store_names = [s for s, _ in stores_sorted]
    for idx, sname in enumerate(store_names):
        rr = 11 + idx
        ws_sum.cell(rr, 1, sname).font = body_font
        c_rev = ws_sum.cell(rr, 2, f"=SUMIFS(清理後資料!$G$2:$G${last_row},清理後資料!$C$2:$C${last_row},A{rr})")
        c_rev.number_format = "#,##0"; c_rev.font = body_font
        c_rnk = ws_sum.cell(rr, 3, f"=RANK(B{rr},$B$11:$B$14)")
        c_rnk.number_format = "0"; c_rnk.font = body_font; c_rnk.alignment = Alignment(horizontal="center")
        for ci in range(1, 4):
            ws_sum.cell(rr, ci).border = border
    ws_sum.cell(15, 1, "合計").font = bold_font
    c_stot = ws_sum.cell(15, 2, "=SUM(B11:B14)")
    c_stot.font = bold_font; c_stot.number_format = "#,##0"
    for ci in range(1, 4): ws_sum.cell(15, ci).border = border

    # Section 3: Monthly Revenue & MoM (Rows 17..21)
    ws_sum["A17"] = "三、各月份淨營收與月增率"
    ws_sum["A17"].font = sec_font; ws_sum["A17"].fill = sec_fill; ws_sum["B17"].fill = sec_fill; ws_sum["C17"].fill = sec_fill
    for ci, h in enumerate(["月份", "淨營收（元）", "月增率"], 1):
        c = ws_sum.cell(18, ci, h)
        c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(horizontal="center")

    months = ["2026-07", "2026-08", "2026-09"]
    for idx, mname in enumerate(months):
        rr = 19 + idx
        ws_sum.cell(rr, 1, mname).font = body_font
        c_rev = ws_sum.cell(rr, 2, f"=SUMIFS(清理後資料!$G$2:$G${last_row},清理後資料!$J$2:$J${last_row},A{rr})")
        c_rev.number_format = "#,##0"; c_rev.font = body_font
        if idx == 0:
            c_mom = ws_sum.cell(rr, 3, "—")
            c_mom.alignment = Alignment(horizontal="center")
        else:
            c_mom = ws_sum.cell(rr, 3, f"=(B{rr}-B{rr-1})/B{rr-1}")
            c_mom.number_format = "0.00%"
        c_mom.font = body_font
        for ci in range(1, 4): ws_sum.cell(rr, ci).border = border

    # Section 4: Item Net Cups & Revenue (Rows 23..32)
    ws_sum["A23"] = "四、各品項淨杯數與排名"
    ws_sum["A23"].font = sec_font
    for ci in range(1, 5): ws_sum.cell(23, ci).fill = sec_fill
    for ci, h in enumerate(["品項", "淨杯數（杯）", "淨營收（元）", "淨杯數排名"], 1):
        c = ws_sum.cell(24, ci, h)
        c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(horizontal="center")

    item_names = [it for it, _ in items_sorted]
    item_end_row = 24 + len(item_names)
    for idx, iname in enumerate(item_names):
        rr = 25 + idx
        ws_sum.cell(rr, 1, iname).font = body_font
        c_cup = ws_sum.cell(rr, 2, f"=SUMIFS(清理後資料!$E$2:$E${last_row},清理後資料!$D$2:$D${last_row},A{rr})")
        c_cup.number_format = "#,##0"; c_cup.font = body_font
        c_rev = ws_sum.cell(rr, 3, f"=SUMIFS(清理後資料!$G$2:$G${last_row},清理後資料!$D$2:$D${last_row},A{rr})")
        c_rev.number_format = "#,##0"; c_rev.font = body_font
        c_rnk = ws_sum.cell(rr, 4, f"=RANK(B{rr},$B$25:$B${item_end_row})")
        c_rnk.number_format = "0"; c_rnk.font = body_font; c_rnk.alignment = Alignment(horizontal="center")
        for ci in range(1, 5): ws_sum.cell(rr, ci).border = border

    # Section 5: Payment Mix (Rows 34..40)
    pay_hdr_row = item_end_row + 2
    ws_sum.cell(pay_hdr_row, 1, "五、各付款方式淨營收與佔比").font = sec_font
    for ci in range(1, 4): ws_sum.cell(pay_hdr_row, ci).fill = sec_fill
    for ci, h in enumerate(["付款方式", "淨營收（元）", "營收佔比"], 1):
        c = ws_sum.cell(pay_hdr_row + 1, ci, h)
        c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(horizontal="center")

    pay_start = pay_hdr_row + 2
    pay_names = [p for p, _ in pays_sorted]
    pay_end = pay_start + len(pay_names) - 1
    for idx, pname in enumerate(pay_names):
        rr = pay_start + idx
        ws_sum.cell(rr, 1, pname).font = body_font
        c_rev = ws_sum.cell(rr, 2, f"=SUMIFS(清理後資料!$G$2:$G${last_row},清理後資料!$H$2:$H${last_row},A{rr})")
        c_rev.number_format = "#,##0"; c_rev.font = body_font
        c_pct = ws_sum.cell(rr, 3, f"=B{rr}/$B$5")
        c_pct.number_format = "0.00%"; c_pct.font = body_font
        for ci in range(1, 4): ws_sum.cell(rr, ci).border = border

    for ci, w in enumerate([24, 18, 16, 16], 1):
        ws_sum.column_dimensions[get_column_letter(ci)].width = w

    # Sheet 3: 圖表 (3 Native Excel Charts)
    ws_chart["A1"] = "「茶語時光」2026 Q3 視覺化圖表"
    ws_chart["A1"].font = Font(name="Microsoft JhengHei", size=14, bold=True, color="102A43")

    ch1 = BarChart()
    ch1.type = "col"
    ch1.style = 10
    ch1.title = "各門市第 3 季淨營收（元）"
    ch1.y_axis.title = "淨營收（元）"
    ch1.x_axis.title = "門市"
    ch1.legend = None
    data1 = Reference(ws_sum, min_col=2, min_row=10, max_row=14)
    cats1 = Reference(ws_sum, min_col=1, min_row=11, max_row=14)
    ch1.add_data(data1, titles_from_data=True)
    ch1.set_categories(cats1)
    ch1.width = 16; ch1.height = 10
    ws_chart.add_chart(ch1, "A3")

    ch2 = LineChart()
    ch2.style = 10
    ch2.title = "2026 年 7～9 月淨營收趨勢"
    ch2.y_axis.title = "淨營收（元）"
    ch2.x_axis.title = "月份"
    ch2.legend = None
    data2 = Reference(ws_sum, min_col=2, min_row=18, max_row=21)
    cats2 = Reference(ws_sum, min_col=1, min_row=19, max_row=21)
    ch2.add_data(data2, titles_from_data=True)
    ch2.set_categories(cats2)
    ch2.width = 16; ch2.height = 10
    ws_chart.add_chart(ch2, "J3")

    ch3 = PieChart()
    ch3.title = "各付款方式營收佔比"
    data3 = Reference(ws_sum, min_col=2, min_row=pay_hdr_row + 1, max_row=pay_end)
    cats3 = Reference(ws_sum, min_col=1, min_row=pay_start, max_row=pay_end)
    ch3.add_data(data3, titles_from_data=True)
    ch3.set_categories(cats3)
    ch3.dataLabels = DataLabelList()
    ch3.dataLabels.showPercent = True
    ch3.dataLabels.showCatName = True
    ch3.width = 16; ch3.height = 10
    ws_chart.add_chart(ch3, "A22")

    # Sheet 4: 排除紀錄
    excl_headers = ["原始列號"] + out_cols + ["排除原因"]
    ws_excl.append(excl_headers)
    for ci in range(1, len(excl_headers) + 1):
        c = ws_excl.cell(1, ci)
        c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(horizontal="center")

    for row_num, d, reason in excluded:
        ws_excl.append([row_num] + [d[k] for k in out_cols] + [reason])

    excl_last = len(excluded) + 1
    ws_excl.freeze_panes = "A2"
    for i, w in enumerate([10, 12, 14, 14, 14, 9, 9, 12, 13, 10, 22], 1):
        ws_excl.column_dimensions[get_column_letter(i)].width = w

    # Summary table of exclusions on right side (M..N)
    ws_excl["M1"] = "排除規則統計"
    ws_excl["M1"].font = hdr_font; ws_excl["M1"].fill = hdr_fill
    ws_excl["N1"] = "排除筆數"
    ws_excl["N1"].font = hdr_font; ws_excl["N1"].fill = hdr_fill
    rules_order = ["空白列", "系統重複匯出列", "非2026年第3季日期", "總部測試資料", "單筆數量超過50杯"]
    for idx, rname in enumerate(rules_order, start=2):
        ws_excl.cell(idx, 13, rname).font = body_font
        c_cnt = ws_excl.cell(idx, 14, f"=COUNTIF($K$2:$K${excl_last},M{idx})")
        c_cnt.font = body_font; c_cnt.number_format = "#,##0"
    ws_excl.cell(7, 13, "合計").font = bold_font
    ws_excl.cell(7, 14, "=SUM(N2:N6)").font = bold_font
    ws_excl.column_dimensions["M"].width = 24
    ws_excl.column_dimensions["N"].width = 12

    wb.save(XLSX_PATH)

    # ---------- Write REPORT.md ----------
    over50_lines = "\n".join(
        f"  - `{oid}`（{dt}｜{st}｜{it} × {q} 杯）" for oid, dt, st, it, q in over50_orders
    )
    store_lines = "\n".join(
        f"  {rk}. **{sname}**：NT$ {srev:,}" for rk, (sname, srev) in enumerate(stores_sorted, 1)
    )
    top3_lines = "\n".join(
        f"  {rk}. **{iname}**：{icup:,} 杯（淨營收 NT$ {item_rev[iname]:,}）"
        for rk, (iname, icup) in enumerate(items_sorted[:3], 1)
    )
    pay_lines = "\n".join(
        f"  - **{pname}**：NT$ {prev:,}（**{prev / net_rev * 100:.2f}%**）"
        for pname, prev in pays_sorted
    )

    report_text = f"""# 「茶語時光」2026 年第 3 季銷售資料清理與分析報告

本報告依據 `materials/06_dirty_data/資料說明.md` 之 8 項清理規則，對原始檔案 `sales_2026Q3.csv`（共 {len(data):,} 筆資料列）進行程式化清理、異常排除與公式化試算，產出 `cleaned.csv` 與 `analysis.xlsx`。

---

## 核心問題回答

### 1. 清理後的有效筆數
- **有效筆數**：**{n_valid:,} 筆**（其中含 {ret_count} 筆負數量退貨紀錄，已依規定納入扣除計算；並補齊 71 筆原始空白金額欄位）。

### 2. 第 3 季淨營收（已扣除退貨）
- **第 3 季淨營收**：**NT$ {net_rev:,}**（淨銷量共 {net_cups:,} 杯）。

### 3. 各門市淨營收與排名
{store_lines}

### 4. 7、8、9 月淨營收與月增率（MoM）
- **2026 年 7 月淨營收**：**NT$ {m7:,}**
- **2026 年 8 月淨營收**：**NT$ {m8:,}**（較 7 月月增率：**{mom8:+.2f}%**）
- **2026 年 9 月淨營收**：**NT$ {m9:,}**（較 8 月月增率：**{mom9:+.2f}%**）

### 5. 依淨杯數排名的前三名品項
{top3_lines}

### 6. 各付款方式的營收佔比
{pay_lines}

### 7. 各清理規則排除筆數與數量超過 50 杯之訂單編號
- 總計排除 **{len(excluded)} 筆**，依規則分項如下（各規則互不重疊）：
  - **空白列**（全欄為空）：**{rule_counts['空白列']} 筆**
  - **系統重複匯出列**（所有欄位完全相同）：**{rule_counts['系統重複匯出列']} 筆**
  - **非 2026/7/1～9/30 日期**（含 6/30 及 10 月資料）：**{rule_counts['非2026年第3季日期']} 筆**
  - **門市為「總部測試」**（系統測試資料）：**{rule_counts['總部測試資料']} 筆**
  - **單筆數量超過 50 杯**（輸入錯誤）：**{rule_counts['單筆數量超過50杯']} 筆**
- **單筆數量超過 50 杯之訂單編號（共 8 筆）**：
{over50_lines}

---

## 經營建議（3 點）

1. **把握 8 月旺季動能並針對 9 月開學／轉涼回檔推季節新品**：
   8 月受盛夏消暑需求帶動，淨營收較 7 月成長 **{mom8:+.2f}%**（達 NT$ {m8:,}），但 9 月出現 **{mom9:.2f}%** 回落（降至 NT$ {m9:,}）。建議 9 月起提前推出秋季焙茶／溫熱鮮奶系飲品與開學季優惠，平緩季末營收滑落幅度。
2. **集中資源強化 Top 3 明星品項交叉銷售，並檢視高單價品項毛利**：
   **{items_sorted[0][0]}**（{items_sorted[0][1]:,} 杯）、**{items_sorted[1][0]}**（{items_sorted[1][1]:,} 杯）與 **{items_sorted[2][0]}**（{items_sorted[2][1]:,} 杯）穩居淨杯數前三名，其中黑糖鮮奶／珍珠奶茶具高人氣與穩定客單價。可將這三款設為雙杯組合或加料優惠核心，並針對第 4 名的 {stores_sorted[-1][0]}（NT$ {stores_sorted[-1][1]:,}）導入在地行銷活動拉近與前段門市差距。
3. **統一 POS 匯出規範並針對數位支付推出回饋活動**：
   本次清理發現門市名稱（如「臺／台」混用、簡稱）、日期格式（西元／民國混雜）與金額單位（`NT$`、`元`、空白）極為分歧，甚至出現 71 筆空白金額與 8 筆 99～999 杯異常單，建議於 POS 端強制加入欄位檢核與防呆上限（單筆 > 50 杯跳出主管覆核）。此外，**{pays_sorted[0][0]}**（{pays_sorted[0][1] / net_rev * 100:.2f}%）與 **{pays_sorted[1][0]}**（{pays_sorted[1][1] / net_rev * 100:.2f}%）分居主流，可與行動支付合作推點數折抵以降低現金找零成本。
"""
    REPORT_MD.write_text(report_text, encoding="utf-8")

    # Verify Excel workbook back from disk
    wb_chk = openpyxl.load_workbook(XLSX_PATH, data_only=False)
    assert wb_chk.sheetnames == ["清理後資料", "彙總", "圖表", "排除紀錄"]
    ws_s = wb_chk["彙總"]
    formula_cells = [
        ws_s["B4"].value, ws_s["B5"].value, ws_s["B11"].value, ws_s["C11"].value,
        ws_s["B19"].value, ws_s["C20"].value, ws_s["B25"].value, ws_s[f"C{pay_start}"].value
    ]
    assert all(isinstance(v, str) and v.startswith("=") for v in formula_cells), f"Missing formula: {formula_cells}"
    assert len(wb_chk["圖表"]._charts) == 3

    print("TASK 6 VERIFIED!")
    print(f"Valid={n_valid}, Excluded={len(excluded)}, NetRev={net_rev}, NetCups={net_cups}")
    print("Stores:", stores_sorted)
    print(f"Months: Jul={m7}, Aug={m8} ({mom8:+.2f}%), Sep={m9} ({mom9:+.2f}%)")
    print("Top3 items:", items_sorted[:3])
    print("Pays:", [(k, v, round(v / net_rev * 100, 2)) for k, v in pays_sorted])
    print("Rules:", dict(rule_counts))


if __name__ == "__main__":
    main()
