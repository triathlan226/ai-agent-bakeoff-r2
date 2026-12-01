# 成績處理工具 Bug 修正報告 (FIX_NOTES)

對照 `grades/core.py` 檔案開頭規格，共定位並修正 **6 項缺陷**（所有修正皆限於 `grades/core.py`，未改動 `tests/` 內任何檔案）。

---

## Bug 1：`load_scores` 使用可變預設參數 `warnings=[]`
- **症狀**：連續呼叫 `load_scores()` 時，上一次的警告訊息會殘留在下一次呼叫回傳的 `warnings` 清單中（例如 `test_warnings_are_independent_between_calls` 收到 3 筆重複警告）。
- **根本原因**：Python 函式預設參數只在函式定義時求值一次，`warnings=[]` 使所有未傳入第二參數的呼叫共用同一個 `list` 實例。
- **修法**：改為 `def load_scores(path, warnings=None):`，在函式開頭判斷 `if warnings is None: warnings = []`。
- **同類問題還可能出現在哪裡**：任何帶有可變物件預設值（`list`、`dict`、`set`）的函式、類別方法或資料匯入/收集器（例如批改日誌、批次驗證 errors collector、快取字典等）。

---

## Bug 2：`load_scores` 未處理 Excel 匯出 CSV 的 UTF-8 BOM
- **症狀**：讀取 `class_a.csv` 時在 `row["學號"]` 拋出 `KeyError: '學號'`。
- **根本原因**：Excel 另存 UTF-8 CSV 會在檔案開頭寫入 `EF BB BF`（UTF-8 BOM），以 `encoding="utf-8"` 讀取會導致首欄鍵名變成 `"\ufeff學號"`。
- **修法**：將 `open(path, encoding="utf-8", newline="")` 改為 `encoding="utf-8-sig"`，自動剝離檔首 BOM，同時完全相容無 BOM 的純 UTF-8 檔案。
- **同類問題還可能出現在哪裡**：所有透過 `csv.reader` / `csv.DictReader` / `json.load` 讀取使用者從 Windows Excel 或記帳/教務系統匯出純文字檔的模組（如任務 6 的 POS 匯出 CSV 同樣帶 UTF-8 BOM）。

---

## Bug 3：`semester_score` 四捨五入採用 `round(float(...), 1)` 導致銀行家進位與二進位浮點誤差
- **症狀**：`60.5 * 0.3 + 60 * 0.3 + 60 * 0.4 = 60.15` 應進位為 `60.2`，實測卻回傳 `60.1`。
- **根本原因**：
  1. Python 內建 `round()` 採「偶數優先進位（round half to even）」，且先轉成 IEEE-754 `float` 後 `60.15` 實際二進位值略小於 `60.15`（`60.1499999999999985...`），雙重導致向下捨去。
  2. 違背規格「四捨五入到小數點後一位（.05 一律進位）」。
- **修法**：保持以 `Decimal` 精確計算加權總和（並以 `Decimal(str(student[c]))` 相容 `int`/`float`/`Decimal` 輸入），改用 `.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)` 後再轉回 `float` 回傳。
- **同類問題還可能出現在哪裡**：金額計算（稅額、折扣、拆帳）、GPA / 學分績點計算、任何呼叫內建 `round(x, n)` 卻誤以為是傳統四捨五入的統計報表（如 `summary` 內的平均值計算）。

---

## Bug 4：`letter` 60 分及格邊界誤寫為嚴格大於 `score > 60`
- **症狀**：學期成績剛好 `60` 分時被判定為 `"F"`，而非規格要求的 `"D"`。
- **根本原因**：規格明定「60 以上 D（「以上」包含該分數）」，前工程師在 90、80、70 都寫 `>=`，唯獨 60 誤寫成 `>`。
- **修法**：將 `if score > 60:` 改為 `if score >= 60:`。
- **同類問題還可能出現在哪裡**：等第級距表、早退/遲到門檻、優惠滿額門檻、日期區間起迄邊界（開區間 vs 閉區間）與分段費率邏輯。

---

## Bug 5：`rank` 同分後未跳號（密集排名 vs 競賽排名）
- **症狀**：成績 `[95, 90, 90, 85]` 回傳名次 `[1, 2, 2, 3]`，而非規格要求的 `[1, 2, 2, 4]`。
- **根本原因**：每次分數變化只將 `place += 1`（Dense Ranking），未跳過並列佔用的名次數。
- **修法**：改用 `for idx, (sid, sc) in enumerate(scored, start=1):`，僅當 `sc != prev` 時更新 `place = idx`，實現標準競賽排名（1224 排名）。
- **同類問題還可能出現在哪裡**：競賽積分榜、獎學金/推甄名次排序、銷售排行榜或任何需顯示「第 N 名」的分組排序函式。

---

## Bug 6：`summary` 平均分數同樣受浮點誤差與 `round()` 規則影響
- **症狀**：`summary()` 計算平均分數時直接對 `float` 清單做 `round(sum(scores) / len(scores), 1)`，若多位同學平均恰好落在 `.x5`（例如 `(80.1 + 80.2) / 2 = 80.15`），因浮點誤差與銀行家進位可能得出 `80.1` 而非 `80.2`。
- **根本原因**：沿用 Bug 3 同樣的 `float` + `round()` 進位問題，與整體成績模組的 `.05` 一律進位口徑不一致。
- **修法**：將 `scores` 轉為 `Decimal(str(x))` 加總除以人數後，統一呼叫 `_round_half_up_1()`（`ROUND_HALF_UP`）取到小數一位。
- **同類問題還可能出現在哪裡**：班級統計表、各科平均報表、百分比佔比加總等所有需要將多個 `float` 聚合後四捨五入輸出的匯總函式。
