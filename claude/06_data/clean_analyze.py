# -*- coding: utf-8 -*-
"""「茶語時光」2026Q3 銷售資料清理與分析。
輸入：../materials/06_dirty_data/sales_2026Q3.csv（唯讀）
輸出：cleaned.csv、analysis.xlsx（公式＋快取值＋原生圖表）、_results.json（供 REPORT 與驗證使用）

清理順序（各規則之間經檢查沒有重疊，所以順序不影響計數）：
  0. 全空白列（所有欄位皆空）→ 排除（非銷售資料，不屬於 8 條規則，另外列示）
  2. 與先前某列「所有欄位完全相同」→ 保留第一筆，其餘排除
  1. 日期不在 2026/7/1～2026/9/30（民國年 +1911）→ 排除
  3. 門市為「總部測試」→ 排除
  4. 數量 > 50 → 排除並列出訂單編號
  之後：5 退貨（負數量）保留並自然扣減；6 金額空白以 數量×單價 補；7 門市名稱統一；8 付款方式統一
"""
import csv, json, os, re, datetime as dt
from collections import Counter, OrderedDict
import xlsxwriter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "materials", "06_dirty_data", "sales_2026Q3.csv")
START, END = dt.date(2026, 7, 1), dt.date(2026, 9, 30)
STORES = ["台北信義店", "台中逢甲店", "台南成大店", "高雄巨蛋店"]
PAYS = ["現金", "LINE Pay", "信用卡", "悠遊卡"]


def norm_store(s):
    s = re.sub(r"\s+", "", s).replace("臺", "台")
    if "信義" in s: return "台北信義店"
    if "逢甲" in s: return "台中逢甲店"
    if "成大" in s: return "台南成大店"
    if "巨蛋" in s: return "高雄巨蛋店"
    return s


def norm_pay(s):
    k = re.sub(r"\s+", "", s).lower()
    if k in ("現金", "cash"): return "現金"
    if k in ("linepay",): return "LINE Pay"
    if k in ("信用卡", "creditcard", "刷卡"): return "信用卡"
    if k in ("悠遊卡", "悠遊", "easycard"): return "悠遊卡"
    raise ValueError(f"未知付款方式：{s!r}")


def parse_date(s):
    m = re.match(r"^\s*(\d{2,4})[-/](\d{1,2})[-/](\d{1,2})\s*$", s)
    if not m: raise ValueError(f"無法解析日期：{s!r}")
    y, mo, d = map(int, m.groups())
    if y < 1911: y += 1911  # 民國年
    return dt.date(y, mo, d)


def parse_amount(s):
    t = s.strip().replace("NT$", "").replace("元", "").replace(",", "").strip()
    return None if t == "" else int(t)


def main():
    with open(SRC, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    header, raw = rows[0], rows[1:]
    seen = set()
    cleaned, excluded = [], []
    for idx, r in enumerate(raw):
        line = idx + 2  # 原始檔案的列號（第 1 列為標題）
        rec = dict(zip(header, r))
        if all(x.strip() == "" for x in r):
            excluded.append((line, r, "空白列", "整列所有欄位皆空白（匯出殘留，不屬於銷售資料）")); continue
        key = tuple(r)
        if key in seen:
            excluded.append((line, r, "規則2 重複匯出", "與先前某列所有欄位完全相同，只保留第一筆")); continue
        seen.add(key)
        d = parse_date(rec["日期"])
        if not (START <= d <= END):
            excluded.append((line, r, "規則1 日期超出範圍", f"日期 {d.isoformat()} 不在 2026-07-01～2026-09-30")); continue
        if rec["門市"].strip() == "總部測試":
            excluded.append((line, r, "規則3 總部測試", "門市為「總部測試」，系統測試資料")); continue
        qty = int(rec["數量"].strip())
        if qty > 50:
            excluded.append((line, r, "規則4 數量超過50杯", f"單筆數量 {qty} 杯 > 50，視為輸入錯誤")); continue
        price = int(rec["單價"].strip())
        amt = parse_amount(rec["金額"])
        filled = amt is None
        if filled: amt = qty * price
        assert amt == qty * price, (line, r)
        store, pay = norm_store(rec["門市"]), norm_pay(rec["付款方式"])
        assert store in STORES and pay in PAYS, (line, r)
        cleaned.append(OrderedDict([
            ("訂單編號", rec["訂單編號"].strip()), ("日期", d), ("月份", d.month), ("門市", store),
            ("品項", rec["品項"].strip()), ("數量", qty), ("單價", price), ("金額", amt), ("付款方式", pay),
            ("備註", rec["備註"].strip()), ("交易類型", "退貨" if qty < 0 else "銷售"),
            ("金額補值", "是" if filled else ""), ("原始列號", line)]))

    # ---------- 分析 ----------
    n = len(cleaned)
    total = sum(c["金額"] for c in cleaned)
    by_store = {s: sum(c["金額"] for c in cleaned if c["門市"] == s) for s in STORES}
    store_rank = sorted(STORES, key=lambda s: -by_store[s])
    by_month = {m: sum(c["金額"] for c in cleaned if c["月份"] == m) for m in (7, 8, 9)}
    mom = {8: (by_month[8] - by_month[7]) / by_month[7] * 100, 9: (by_month[9] - by_month[8]) / by_month[8] * 100}
    items = sorted({c["品項"] for c in cleaned})
    cups = {i: sum(c["數量"] for c in cleaned if c["品項"] == i) for i in items}
    item_rev = {i: sum(c["金額"] for c in cleaned if c["品項"] == i) for i in items}
    by_pay = {p: sum(c["金額"] for c in cleaned if c["付款方式"] == p) for p in PAYS}
    gross_pay = {p: sum(c["金額"] for c in cleaned if c["付款方式"] == p and c["數量"] > 0) for p in PAYS}
    gross_total = sum(gross_pay.values())
    rule_counts = Counter(e[2] for e in excluded)
    big_orders = [(e[1][0], int(e[1][4]), e[0]) for e in excluded if e[2].startswith("規則4")]
    returns = [c for c in cleaned if c["數量"] < 0]
    res = {
        "raw_rows": len(raw), "valid_rows": n, "net_revenue": total, "net_cups": sum(c["數量"] for c in cleaned),
        "sales_rows": n - len(returns), "return_rows": len(returns), "return_amount": sum(c["金額"] for c in returns),
        "return_cups": sum(c["數量"] for c in returns), "gross_sales": total - sum(c["金額"] for c in returns),
        "filled_amount_rows": sum(1 for c in cleaned if c["金額補值"]),
        "store_revenue": by_store, "store_rank": {s: i + 1 for i, s in enumerate(store_rank)},
        "month_revenue": by_month, "mom_pct": {k: round(v, 2) for k, v in mom.items()}, "mom_pct_raw": mom,
        "item_cups": cups, "item_revenue": item_rev, "item_rank": sorted(items, key=lambda i: -cups[i]),
        "pay_revenue": by_pay, "pay_share_pct": {p: round(by_pay[p] / total * 100, 2) for p in PAYS},
        "pay_share_raw": {p: by_pay[p] / total * 100 for p in PAYS},
        "pay_gross": gross_pay, "pay_gross_share_pct": {p: round(gross_pay[p] / gross_total * 100, 2) for p in PAYS},
        "rule_counts": dict(rule_counts), "big_orders": big_orders,
        "store_month": {s: {m: sum(c["金額"] for c in cleaned if c["門市"] == s and c["月份"] == m) for m in (7, 8, 9)} for s in STORES},
        "store_returns": {s: sum(c["金額"] for c in returns if c["門市"] == s) for s in STORES},
        "item_store_cups": {i: {s: sum(c["數量"] for c in cleaned if c["品項"] == i and c["門市"] == s) for s in STORES} for i in items},
        "weekday_rev": {w: sum(c["金額"] for c in cleaned if c["日期"].weekday() == w) for w in range(7)},
        "weekday_days": {w: len({c["日期"] for c in cleaned if c["日期"].weekday() == w}) for w in range(7)},
        "avg_ticket": sum(c["金額"] for c in cleaned if c["數量"] > 0) / (n - len(returns)),
        "large_orders_10plus": sum(1 for c in cleaned if c["數量"] >= 10),
        "large_orders_10plus_rev": sum(c["金額"] for c in cleaned if c["數量"] >= 10),
    }

    # ---------- cleaned.csv ----------
    cols = list(cleaned[0].keys())
    with open(os.path.join(HERE, "cleaned.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(cols)
        for c in cleaned:
            w.writerow([c[k].isoformat() if isinstance(c[k], dt.date) else c[k] for k in cols])

    # ---------- analysis.xlsx ----------
    wb = xlsxwriter.Workbook(os.path.join(HERE, "analysis.xlsx"))
    F = "Microsoft JhengHei"
    fmt = lambda **k: wb.add_format({"font_name": F, "font_size": 11, **k})
    h = fmt(bold=True, bg_color="#1F4E79", font_color="#FFFFFF", border=1, align="center", valign="vcenter")
    title = fmt(bold=True, font_size=16, font_color="#1F4E79")
    sub = fmt(bold=True, font_size=12, font_color="#1F4E79", bottom=2)
    cell = fmt(border=1); num = fmt(border=1, num_format="#,##0"); money = fmt(border=1, num_format="NT$#,##0")
    pct = fmt(border=1, num_format="0.00%"); datef = fmt(border=1, num_format="yyyy-mm-dd")
    note = fmt(font_color="#555555", italic=True, text_wrap=True, valign="top")
    retf = fmt(border=1, font_color="#C00000"); retm = fmt(border=1, num_format="NT$#,##0", font_color="#C00000")

    # 1) 清理後資料
    ws = wb.add_worksheet("清理後資料"); s = wb.add_worksheet("彙總"); c_ws = wb.add_worksheet("圖表"); wx = wb.add_worksheet("排除紀錄")
    ws.freeze_panes(1, 0)
    for j, c in enumerate(cols): ws.write(0, j, c, h)
    for i, c in enumerate(cleaned, start=1):
        isret = c["數量"] < 0
        for j, k in enumerate(cols):
            v = c[k]
            if k == "日期": ws.write_datetime(i, j, dt.datetime.combine(v, dt.time()), datef)
            elif k in ("數量", "單價", "月份", "原始列號"): ws.write_number(i, j, v, retf if isret and k == "數量" else num)
            elif k == "金額": ws.write_number(i, j, v, retm if isret else money)
            else: ws.write(i, j, v, cell)
    ws.set_column(0, 0, 11); ws.set_column(1, 1, 12); ws.set_column(2, 2, 6); ws.set_column(3, 4, 12)
    ws.set_column(5, 7, 9); ws.set_column(8, 8, 10); ws.set_column(9, 12, 9)
    ws.autofilter(0, 0, n, len(cols) - 1)
    last = n + 1  # Excel 最後一列
    R = lambda col: f"清理後資料!${col}$2:${col}${last}"
    A_ID, A_MON, A_STORE, A_ITEM, A_QTY, A_AMT, A_PAY, A_TYPE = R("A"), R("C"), R("D"), R("E"), R("F"), R("H"), R("I"), R("K")

    # 4) 排除紀錄（先建立，彙總要引用）
    xcols = ["原始列號", "排除規則", "排除原因"] + header
    for j, c in enumerate(xcols): wx.write(0, j, c, h)
    for i, (line, r, rule, why) in enumerate(excluded, start=1):
        wx.write_number(i, 0, line, num); wx.write(i, 1, rule, cell); wx.write(i, 2, why, cell)
        for j, v in enumerate(r): wx.write_string(i, 3 + j, v, cell)
    wx.set_column(0, 0, 9); wx.set_column(1, 1, 18); wx.set_column(2, 2, 44); wx.set_column(3, 11, 12)
    wx.freeze_panes(1, 0); wx.autofilter(0, 0, len(excluded), len(xcols) - 1)
    xlast = len(excluded) + 1

    # 2) 彙總（全部為公式，並附快取值）
    s.set_column(0, 0, 22); s.set_column(1, 4, 16); s.set_column(5, 5, 4); s.set_column(6, 6, 60)
    s.write(0, 0, "茶語時光 2026 年第 3 季銷售彙總", title)
    s.write(1, 0, "本表數字皆為 Excel 公式（SUMIFS／COUNTIFS／RANK），引用「清理後資料」與「排除紀錄」工作表。", note)
    r0 = 3
    s.write(r0, 0, "總覽", sub)
    ov = [("有效筆數", f"=COUNTA({A_ID})", n, num),
          ("第 3 季淨營收（已扣退貨）", f"=SUM({A_AMT})", total, money),
          ("淨杯數（已扣退貨）", f"=SUM({A_QTY})", res["net_cups"], num),
          ("銷售筆數", f'=COUNTIFS({A_TYPE},"銷售")', res["sales_rows"], num),
          ("退貨筆數", f'=COUNTIFS({A_TYPE},"退貨")', res["return_rows"], num),
          ("退貨金額", f'=SUMIFS({A_AMT},{A_TYPE},"退貨")', res["return_amount"], money),
          ("銷售總額（未扣退貨）", f'=SUMIFS({A_AMT},{A_TYPE},"銷售")', res["gross_sales"], money)]
    for k, (lab, fml, val, fm) in enumerate(ov):
        s.write(r0 + 1 + k, 0, lab, cell); s.write_formula(r0 + 1 + k, 1, fml, fm, val)
    TOTAL_CELL = f"$B${r0 + 3}"  # 淨營收所在儲存格（Excel 座標）
    # 門市
    r1 = r0 + 10
    s.write(r1, 0, "各門市淨營收與排名", sub)
    for j, c in enumerate(["門市", "淨營收", "排名", "營收佔比", "退貨金額"]): s.write(r1 + 1, j, c, h)
    for k, st in enumerate(STORES):
        rr = r1 + 2 + k; xl = rr + 1
        s.write(rr, 0, st, cell)
        s.write_formula(rr, 1, f'=SUMIFS({A_AMT},{A_STORE},A{xl})', money, by_store[st])
        s.write_formula(rr, 2, f'=RANK(B{xl},$B${r1 + 3}:$B${r1 + 6},0)', num, res["store_rank"][st])
        s.write_formula(rr, 3, f'=B{xl}/{TOTAL_CELL}', pct, by_store[st] / total)
        s.write_formula(rr, 4, f'=SUMIFS({A_AMT},{A_STORE},A{xl},{A_TYPE},"退貨")', money, res["store_returns"][st])
    store_rows = (r1 + 2, r1 + 5)
    # 月份
    r2 = r1 + 8
    s.write(r2, 0, "各月淨營收與月增率", sub)
    for j, c in enumerate(["月份", "淨營收", "月增率"]): s.write(r2 + 1, j, c, h)
    for k, m in enumerate((7, 8, 9)):
        rr = r2 + 2 + k; xl = rr + 1
        s.write(rr, 0, f"{m} 月", cell)
        s.write_formula(rr, 1, f'=SUMIFS({A_AMT},{A_MON},{m})', money, by_month[m])
        if m == 7: s.write(rr, 2, "—", cell)
        else: s.write_formula(rr, 2, f'=(B{xl}-B{xl - 1})/B{xl - 1}', pct, mom[m] / 100)
    month_rows = (r2 + 2, r2 + 4)
    # 品項
    r3 = r2 + 7
    s.write(r3, 0, "各品項淨杯數（依杯數排名）", sub)
    for j, c in enumerate(["品項", "淨杯數", "杯數排名", "淨營收"]): s.write(r3 + 1, j, c, h)
    for k, it in enumerate(res["item_rank"]):
        rr = r3 + 2 + k; xl = rr + 1
        s.write(rr, 0, it, cell)
        s.write_formula(rr, 1, f'=SUMIFS({A_QTY},{A_ITEM},A{xl})', num, cups[it])
        s.write_formula(rr, 2, f'=RANK(B{xl},$B${r3 + 3}:$B${r3 + 2 + len(items)},0)', num, k + 1)
        s.write_formula(rr, 3, f'=SUMIFS({A_AMT},{A_ITEM},A{xl})', money, item_rev[it])
    item_rows = (r3 + 2, r3 + 1 + len(items))
    # 付款方式
    r4 = r3 + 3 + len(items)
    s.write(r4, 0, "各付款方式營收佔比（以淨營收計）", sub)
    for j, c in enumerate(["付款方式", "淨營收", "佔比", "銷售額（未扣退貨）", "銷售額佔比"]): s.write(r4 + 1, j, c, h)
    for k, p in enumerate(PAYS):
        rr = r4 + 2 + k; xl = rr + 1
        s.write(rr, 0, p, cell)
        s.write_formula(rr, 1, f'=SUMIFS({A_AMT},{A_PAY},A{xl})', money, by_pay[p])
        s.write_formula(rr, 2, f'=B{xl}/{TOTAL_CELL}', pct, by_pay[p] / total)
        s.write_formula(rr, 3, f'=SUMIFS({A_AMT},{A_PAY},A{xl},{A_TYPE},"銷售")', money, gross_pay[p])
        s.write_formula(rr, 4, f'=D{xl}/SUM($D${r4 + 3}:$D${r4 + 6})', pct, gross_pay[p] / gross_total)
    pay_rows = (r4 + 2, r4 + 5)
    # 排除統計
    r5 = r4 + 8
    s.write(r5, 0, "各清理規則排除筆數", sub)
    for j, c in enumerate(["排除規則", "筆數"]): s.write(r5 + 1, j, c, h)
    rules = ["規則1 日期超出範圍", "規則2 重複匯出", "規則3 總部測試", "規則4 數量超過50杯", "空白列"]
    for k, ru in enumerate(rules):
        rr = r5 + 2 + k; xl = rr + 1
        s.write(rr, 0, ru, cell)
        s.write_formula(rr, 1, f'=COUNTIFS(排除紀錄!$B$2:$B${xlast},A{xl})', num, rule_counts.get(ru, 0))
    s.write(r5 + 2 + len(rules), 0, "合計", cell)
    s.write_formula(r5 + 2 + len(rules), 1, f"=SUM(B{r5 + 3}:B{r5 + 2 + len(rules)})", num, len(excluded))
    s.write(r5 + 3 + len(rules), 0, "原始資料列數", cell)
    s.write_formula(r5 + 3 + len(rules), 1, f"=B{r5 + 3 + len(rules)}+B{r0 + 2}", num, len(raw))
    s.write(r5 + 4 + len(rules), 0, "數量超過 50 杯的訂單：" + "、".join(f"{o}（{q} 杯）" for o, q, _ in big_orders), note)

    # 3) 圖表（原生 Excel 圖表）
    c_ws.write(0, 0, "原生 Excel 圖表（資料來源：彙總工作表的公式儲存格）", title)
    def cat(rows, col=0): return ["彙總", rows[0], col, rows[1], col]
    def val(rows, col=1): return ["彙總", rows[0], col, rows[1], col]
    ch1 = wb.add_chart({"type": "column"})
    ch1.add_series({"name": "淨營收", "categories": cat(store_rows), "values": val(store_rows), "fill": {"color": "#2E75B6"},
                    "data_labels": {"value": True, "num_format": "#,##0"}})
    ch1.set_title({"name": "各門市第 3 季淨營收", "name_font": {"name": F}}); ch1.set_legend({"none": True})
    ch1.set_y_axis({"num_format": "#,##0", "num_font": {"name": F}}); ch1.set_x_axis({"num_font": {"name": F}})
    c_ws.insert_chart("A3", ch1, {"x_scale": 1.3, "y_scale": 1.2})
    ch2 = wb.add_chart({"type": "line"})
    ch2.add_series({"name": "淨營收", "categories": cat(month_rows), "values": val(month_rows), "marker": {"type": "circle", "size": 8},
                    "line": {"color": "#C55A11", "width": 2.5}, "data_labels": {"value": True, "num_format": "#,##0"}})
    ch2.set_title({"name": "7～9 月淨營收趨勢", "name_font": {"name": F}}); ch2.set_legend({"none": True})
    ch2.set_y_axis({"num_format": "#,##0", "num_font": {"name": F}}); ch2.set_x_axis({"num_font": {"name": F}})
    c_ws.insert_chart("J3", ch2, {"x_scale": 1.3, "y_scale": 1.2})
    ch3 = wb.add_chart({"type": "pie"})
    ch3.add_series({"name": "付款方式佔比", "categories": cat(pay_rows), "values": val(pay_rows),
                    "data_labels": {"percentage": True, "category": True, "leader_lines": True}})
    ch3.set_title({"name": "付款方式營收佔比", "name_font": {"name": F}})
    c_ws.insert_chart("A22", ch3, {"x_scale": 1.3, "y_scale": 1.2})
    ch4 = wb.add_chart({"type": "bar"})
    ch4.add_series({"name": "淨杯數", "categories": cat(item_rows), "values": val(item_rows), "fill": {"color": "#548235"},
                    "data_labels": {"value": True}})
    ch4.set_title({"name": "各品項淨杯數", "name_font": {"name": F}}); ch4.set_legend({"none": True})
    ch4.set_y_axis({"reverse": True, "num_font": {"name": F}}); ch4.set_x_axis({"num_font": {"name": F}})
    c_ws.insert_chart("J22", ch4, {"x_scale": 1.3, "y_scale": 1.2})

    # 工作表順序：清理後資料、彙總、圖表、排除紀錄
    wb.get_worksheet_by_name("彙總").activate()
    wb.close()

    res_out = json.loads(json.dumps(res, default=str, ensure_ascii=False))
    json.dump(res_out, open(os.path.join(HERE, "_results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({k: res_out[k] for k in ("valid_rows", "net_revenue", "net_cups", "store_revenue", "store_rank", "month_revenue", "mom_pct",
                                              "item_rank", "item_cups", "pay_share_pct", "pay_gross_share_pct", "rule_counts", "big_orders",
                                              "filled_amount_rows", "return_rows", "return_amount")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
