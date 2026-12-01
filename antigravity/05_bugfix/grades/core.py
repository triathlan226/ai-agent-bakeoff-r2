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


def _round_half_up_1(val: Decimal) -> float:
    return float(val.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def load_scores(path, warnings=None):
    """讀取成績檔，回傳 (學生清單, 警告清單)。每次呼叫的警告彼此獨立。"""
    if warnings is None:
        warnings = []
    students = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            scores = {}
            for col in WEIGHTS:
                raw = (row.get(col) or "").strip()
                if raw == "":
                    warnings.append(f"{row['學號']} {col} 空白")
                    scores[col] = Decimal(0)
                else:
                    scores[col] = Decimal(raw)
            students.append({"學號": row["學號"], "姓名": row["姓名"], **scores})
    return students, warnings


def semester_score(student):
    total = sum(Decimal(str(student[c])) * w for c, w in WEIGHTS.items())
    return _round_half_up_1(total)


def letter(score):
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def rank(students):
    """回傳 [(學號, 學期成績, 名次)]，依成績由高到低。"""
    scored = sorted(((s["學號"], semester_score(s)) for s in students), key=lambda x: -x[1])
    result, prev, place = [], None, 0
    for idx, (sid, sc) in enumerate(scored, start=1):
        if sc != prev:
            place = idx
            prev = sc
        result.append((sid, sc, place))
    return result


def summary(students):
    scores = [semester_score(s) for s in students]
    passed = sum(1 for x in scores if letter(x) != "F")
    if scores:
        total = sum(Decimal(str(x)) for x in scores)
        avg = _round_half_up_1(total / Decimal(len(scores)))
    else:
        avg = 0
    return {
        "人數": len(scores),
        "平均": avg,
        "及格人數": passed,
        "等第分布": {g: sum(1 for x in scores if letter(x) == g) for g in "ABCDF"},
    }
