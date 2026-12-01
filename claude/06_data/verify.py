# -*- coding: utf-8 -*-
"""驗證：(1) 以 formulas 函式庫重新計算 analysis.xlsx 的所有公式，與寫入的快取值比對；
(2) 以 pandas 從 cleaned.csv 獨立重算報告數字；(3) 檢查原生圖表與工作表結構。輸出 verify_result.json。"""
import json, os, zipfile, re
import pandas as pd, openpyxl, formulas
HERE = os.path.dirname(os.path.abspath(__file__))
X = os.path.join(HERE, "analysis.xlsx")
out = {}
# (1) 公式重算
wb_f = openpyxl.load_workbook(X)                    # 公式
wb_v = openpyxl.load_workbook(X, data_only=True)    # 快取值
xl = formulas.ExcelModel().loads(X).finish()
sol = xl.calculate()
def solved(sheet, coord):
    for k, v in sol.items():
        if k.upper().endswith(f"'[ANALYSIS.XLSX]{sheet.upper()}'!{coord}"):
            return v.value[0, 0]
    raise KeyError(coord)
n_f, bad = 0, []
for ws in wb_f.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                n_f += 1
                cached = wb_v[ws.title][c.coordinate].value
                calc = solved(ws.title, c.coordinate)
                if cached is None or abs(float(calc) - float(cached)) > 1e-9:
                    bad.append((ws.title, c.coordinate, c.value[:60], cached, calc))
out["formula_cells"] = n_f; out["formula_mismatch"] = bad
out["summary_sheet_has_hardcoded_numbers"] = [c.coordinate for row in wb_f["彙總"].iter_rows() for c in row
                                              if isinstance(c.value, (int, float))]
# (2) pandas 獨立重算
df = pd.read_csv(os.path.join(HERE, "cleaned.csv"), encoding="utf-8-sig")
df["月"] = pd.to_datetime(df["日期"]).dt.month
out["pandas"] = {
    "valid_rows": len(df), "net_revenue": int(df["金額"].sum()),
    "store": df.groupby("門市")["金額"].sum().sort_values(ascending=False).to_dict(),
    "month": df.groupby("月")["金額"].sum().to_dict(),
    "item_cups": df.groupby("品項")["數量"].sum().sort_values(ascending=False).to_dict(),
    "pay_share": (df.groupby("付款方式")["金額"].sum() / df["金額"].sum() * 100).round(2).to_dict(),
    "amount_equals_qty_x_price": bool((df["金額"] == df["數量"] * df["單價"]).all()),
    "stores": sorted(df["門市"].unique()), "pays": sorted(df["付款方式"].unique()),
    "date_min": df["日期"].min(), "date_max": df["日期"].max(), "max_qty": int(df["數量"].max()),
    "dup_rows": int(df.drop(columns=["原始列號"]).duplicated().sum()),
}
m = out["pandas"]["month"]; out["pandas"]["mom"] = {8: round((m[8] - m[7]) / m[7] * 100, 2), 9: round((m[9] - m[8]) / m[8] * 100, 2)}
# (3) 結構
out["sheets"] = wb_f.sheetnames
with zipfile.ZipFile(X) as z:
    charts = [n for n in z.namelist() if re.match(r"xl/charts/chart\d+\.xml", n)]
    kinds = [re.search(r"<c:(barChart|lineChart|pieChart|areaChart)", z.read(n).decode()).group(1) for n in charts]
out["native_charts"] = kinds
ex = pd.read_excel(X, sheet_name="排除紀錄")
out["excluded_rows"] = len(ex); out["excluded_by_rule"] = ex["排除規則"].value_counts().to_dict()
res = json.load(open(os.path.join(HERE, "_results.json"), encoding="utf-8"))
out["consistent_with_main_script"] = (out["pandas"]["net_revenue"] == res["net_revenue"] and out["pandas"]["valid_rows"] == res["valid_rows"]
    and {k: int(v) for k, v in out["pandas"]["month"].items()} == {int(k): v for k, v in res["month_revenue"].items()}
    and out["pandas"]["pay_share"] == res["pay_share_pct"])
out["pass"] = (not bad and not out["summary_sheet_has_hardcoded_numbers"] and len(kinds) >= 2 and out["consistent_with_main_script"]
               and out["pandas"]["amount_equals_qty_x_price"] and out["pandas"]["dup_rows"] == 0 and out["pandas"]["max_qty"] <= 50)
json.dump(out, open(os.path.join(HERE, "verify_result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
print(json.dumps({k: out[k] for k in ("formula_cells", "formula_mismatch", "summary_sheet_has_hardcoded_numbers", "native_charts", "sheets",
                                      "excluded_by_rule", "consistent_with_main_script", "pass")}, ensure_ascii=False))
print(out["pandas"])
