"""學期成績處理工具。

規格（以此為準）：
- 成績檔為 CSV，欄位：學號,姓名,平時,期中,期末。檔案可能由 Excel 另存，開頭可能帶 BOM。
- 空白成績視為 0 分，並在 warnings 記下一筆「學號 欄位 空白」。
- 學期成績 = 平時 30% + 期中 30% + 期末 40%，四捨五入到小數點後一位（.05 一律進位）。
- 等第：90 以上 A、80 以上 B、70 以上 C、60 以上 D，其餘 F（「以上」包含該分數）。
- 排名：同分同名次，下一名跳號（例如 95, 90, 90, 85 → 1, 2, 2, 4）。
"""
import csv
from decimal import Decimal, ROUND_HALF_UP

WEIGHTS = {"平時": Decimal("0.3"), "期中": Decimal("0.3"), "期末": Decimal("0.4")}
ONE_DECIMAL = Decimal("0.1")


def _to_decimal(value):
    """把分數轉成 Decimal；float 先轉字串，避免帶入二進位誤差（例如 60.15 → 60.149999…）。"""
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        return Decimal(str(value))
    return Decimal(value)


def _round1(value):
    """四捨五入到小數點後一位，.05 一律進位（ROUND_HALF_UP），回傳 Decimal。"""
    return _to_decimal(value).quantize(ONE_DECIMAL, rounding=ROUND_HALF_UP)


def load_scores(path, warnings=None):
    """讀取成績檔，回傳 (學生清單, 警告清單)。每次呼叫的警告彼此獨立。"""
    # 修正：預設參數不可用可變物件（[]），否則各次呼叫共用同一個 list
    warnings = [] if warnings is None else warnings
    students = []
    # 修正：utf-8-sig 會自動去除 Excel 另存時寫入的 BOM（﻿），否則第一欄名稱會變成「﻿學號」
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            # Excel 常在檔尾留下「,,,,」之類的全空白列；這類列不是學生資料，略過
            if all((v or "").strip() == "" for v in row.values() if not isinstance(v, list)):
                continue
            sid = (row.get("學號") or "").strip()
            scores = {}
            for col in WEIGHTS:
                raw = (row.get(col) or "").strip()
                if raw == "":
                    warnings.append(f"{sid} {col} 空白")
                    scores[col] = Decimal(0)
                else:
                    scores[col] = Decimal(raw)
            students.append({"學號": sid, "姓名": (row.get("姓名") or "").strip(), **scores})
    return students, warnings


def semester_score(student):
    # 修正：全程用 Decimal 計算並以 ROUND_HALF_UP 進位；原本轉 float 後用 round()
    # 會遇到浮點誤差與「銀行家捨入」，例如 60.15 → 60.1
    total = sum(_to_decimal(student[c]) * w for c, w in WEIGHTS.items())
    return float(_round1(total))


def letter(score):
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:  # 修正：規格為「60 以上」含 60，原本寫成 > 60
        return "D"
    return "F"


def rank(students):
    """回傳 [(學號, 學期成績, 名次)]，依成績由高到低。"""
    scored = sorted(((s["學號"], semester_score(s)) for s in students), key=lambda x: -x[1])
    result, prev, place = [], None, 0
    for i, (sid, sc) in enumerate(scored, start=1):
        # 修正：同分同名次、下一名跳號（競賽排名 1,2,2,4）；原本是 place += 1 的密集排名（1,2,2,3）
        if sc != prev:
            place = i
            prev = sc
        result.append((sid, sc, place))
    return result


def summary(students):
    scores = [semester_score(s) for s in students]
    passed = sum(1 for x in scores if letter(x) != "F")
    # 修正：平均同樣以 Decimal 計算、.05 進位，避免 float 加總誤差與銀行家捨入
    avg = float(_round1(sum(_to_decimal(x) for x in scores) / len(scores))) if scores else 0
    return {
        "人數": len(scores),
        "平均": avg,
        "及格人數": passed,
        "等第分布": {g: sum(1 for x in scores if letter(x) == g) for g in "ABCDF"},
    }
