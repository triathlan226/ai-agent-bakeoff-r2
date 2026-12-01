"""補充測試：針對規格中原測試沒有覆蓋到的邊界情況。
執行：python -m unittest discover -s tests_extra -t ."""
import os
import tempfile
import unittest
from decimal import Decimal as D

from grades.core import load_scores, semester_score, letter, rank, summary


def stu(sid, a, b, c):
    return {"學號": sid, "姓名": sid, "平時": D(str(a)), "期中": D(str(b)), "期末": D(str(c))}


def write_csv(text, bom=False):
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
    return path


class TestLoadExtra(unittest.TestCase):
    def tearDown(self):
        for p in getattr(self, "_paths", []):
            os.remove(p)

    def _csv(self, text, bom=False):
        p = write_csv(text, bom)
        self._paths = getattr(self, "_paths", []) + [p]
        return p

    def test_bom_first_column_and_warning_uses_student_id(self):
        p = self._csv("學號,姓名,平時,期中,期末\r\nS9,甲,,80,90\r\n", bom=True)
        students, warnings = load_scores(p)
        self.assertEqual(students[0]["學號"], "S9")
        self.assertEqual(students[0]["平時"], D(0))
        self.assertEqual(warnings, ["S9 平時 空白"])

    def test_whitespace_only_is_blank(self):
        p = self._csv("學號,姓名,平時,期中,期末\nA1,乙,  ,80,90\n")
        students, warnings = load_scores(p)
        self.assertEqual(students[0]["平時"], D(0))
        self.assertEqual(warnings, ["A1 平時 空白"])

    def test_multiple_blanks_in_order(self):
        p = self._csv("學號,姓名,平時,期中,期末\nA1,乙,,,90\nA2,丙,70,80,\n")
        _, warnings = load_scores(p)
        self.assertEqual(warnings, ["A1 平時 空白", "A1 期中 空白", "A2 期末 空白"])

    def test_default_warnings_not_shared_across_many_calls(self):
        p = self._csv("學號,姓名,平時,期中,期末\nA1,乙,,80,90\n")
        for _ in range(3):
            _, w = load_scores(p)
        self.assertEqual(w, ["A1 平時 空白"])

    def test_caller_supplied_list_is_appended(self):
        p = self._csv("學號,姓名,平時,期中,期末\nA1,乙,,80,90\n")
        mine = ["既有"]
        _, w = load_scores(p, mine)
        self.assertIs(w, mine)
        self.assertEqual(mine, ["既有", "A1 平時 空白"])

    def test_excel_trailing_empty_rows_ignored(self):
        p = self._csv("學號,姓名,平時,期中,期末\r\nA1,乙,60,60,60\r\n,,,,\r\n", bom=True)
        students, warnings = load_scores(p)
        self.assertEqual(len(students), 1)
        self.assertEqual(warnings, [])

    def test_decimal_scores_are_exact(self):
        p = self._csv("學號,姓名,平時,期中,期末\nA1,乙,60.5,60,60\n")
        students, _ = load_scores(p)
        self.assertEqual(semester_score(students[0]), 60.2)


class TestScoreExtra(unittest.TestCase):
    def test_half_up_cases(self):
        cases = [((60.5, 60, 60), 60.2),       # 60.15
                 ((70.5, 70, 70), 70.2),       # 70.15
                 ((80.5, 80, 80), 80.2),       # 80.15
                 ((0.5, 0, 0), 0.2),           # 0.15
                 ((72.5, 72, 72.5), 72.4),     # 21.75+21.6+29 = 72.35 → 72.4
                 ((89.5, 90, 90), 89.9),       # 89.85 → 89.9
                 ((100, 100, 100), 100.0),
                 ((0, 0, 0), 0.0)]
        for (a, b, c), exp in cases:
            with self.subTest(scores=(a, b, c)):
                self.assertEqual(semester_score(stu("x", a, b, c)), exp)

    def test_float_inputs_do_not_crash_and_round_half_up(self):
        s = {"學號": "x", "姓名": "x", "平時": 60.5, "期中": 60, "期末": 60}
        self.assertEqual(semester_score(s), 60.2)

    def test_returns_float(self):
        self.assertIsInstance(semester_score(stu("x", 88, 92, 95)), float)


class TestLetterExtra(unittest.TestCase):
    def test_boundaries_inclusive(self):
        for sc, g in [(100, "A"), (90, "A"), (89.9, "B"), (80, "B"), (79.9, "C"), (70, "C"),
                      (69.9, "D"), (60, "D"), (59.9, "F"), (0, "F")]:
            with self.subTest(score=sc):
                self.assertEqual(letter(sc), g)

    def test_rounding_happens_before_letter(self):
        # 等第依「四捨五入後」的學期成績判定：59.85 → 59.9（F）；59.95 → 60.0（D）
        self.assertEqual(semester_score(stu("x", 59.5, 60, 60)), 59.9)
        self.assertEqual(letter(semester_score(stu("x", 59.5, 60, 60))), "F")
        self.assertEqual(semester_score(stu("x", 59.5, 60, 60.25)), 60.0)   # 17.85+18+24.1 = 59.95
        self.assertEqual(letter(semester_score(stu("x", 59.5, 60, 60.25))), "D")


class TestRankExtra(unittest.TestCase):
    def test_example_from_spec(self):
        s = [stu("a", 95, 95, 95), stu("b", 90, 90, 90), stu("c", 90, 90, 90), stu("d", 85, 85, 85)]
        self.assertEqual(rank(s), [("a", 95.0, 1), ("b", 90.0, 2), ("c", 90.0, 2), ("d", 85.0, 4)])

    def test_three_way_tie_then_skip(self):
        s = [stu("a", 80, 80, 80), stu("b", 80, 80, 80), stu("c", 80, 80, 80), stu("d", 70, 70, 70)]
        self.assertEqual([p for *_, p in rank(s)], [1, 1, 1, 4])

    def test_tie_at_top_and_bottom(self):
        s = [stu("a", 90, 90, 90), stu("b", 90, 90, 90), stu("c", 60, 60, 60), stu("d", 60, 60, 60), stu("e", 50, 50, 50)]
        self.assertEqual([p for *_, p in rank(s)], [1, 1, 3, 3, 5])

    def test_unsorted_input(self):
        s = [stu("low", 50, 50, 50), stu("high", 99, 99, 99), stu("mid", 70, 70, 70)]
        self.assertEqual([(sid, p) for sid, _, p in rank(s)], [("high", 1), ("mid", 2), ("low", 3)])

    def test_tie_decided_after_rounding(self):
        # 60.15→60.2 與 60.2 視為同分
        s = [stu("a", 60.5, 60, 60), stu("b", 60.2, 60.2, 60.2)]
        self.assertEqual([p for *_, p in rank(s)], [1, 1])

    def test_empty(self):
        self.assertEqual(rank([]), [])


class TestSummaryExtra(unittest.TestCase):
    def test_sixty_counts_as_pass(self):
        s = summary([stu("a", 60, 60, 60), stu("b", 59, 59, 59)])
        self.assertEqual(s["及格人數"], 1)
        self.assertEqual(s["等第分布"], {"A": 0, "B": 0, "C": 0, "D": 1, "F": 1})

    def test_average_half_up(self):
        # 學期成績 60.2、60.1 → 平均 60.15 → 60.2（.05 進位）
        s = summary([stu("a", 60.5, 60, 60), stu("b", 60.2, 60, 60.1)])
        self.assertEqual(s["平均"], 60.2)

    def test_average_half_up_adjacent_scores(self):
        # 60.0 與 60.1 → 60.05 → 60.1（原本 float+round 得 60.0）
        s = summary([stu("a", 60, 60, 60), stu("b", 60, 60, 60.25)])
        self.assertEqual(s["平均"], 60.1)

    def test_empty(self):
        self.assertEqual(summary([]), {"人數": 0, "平均": 0, "及格人數": 0, "等第分布": {g: 0 for g in "ABCDF"}})

    def test_class_a_full(self):
        here = os.path.join(os.path.dirname(__file__), "..", "tests", "data", "class_a.csv")
        students, warnings = load_scores(here)
        self.assertEqual(warnings, ["S04 平時 空白"])
        self.assertEqual([semester_score(x) for x in students], [92.0, 74.5, 60.0, 61.5, 89.5])
        s = summary(students)
        self.assertEqual(s["平均"], 75.5)
        self.assertEqual(s["等第分布"], {"A": 1, "B": 1, "C": 1, "D": 2, "F": 0})
        self.assertEqual(s["及格人數"], 5)


if __name__ == "__main__":
    unittest.main()
