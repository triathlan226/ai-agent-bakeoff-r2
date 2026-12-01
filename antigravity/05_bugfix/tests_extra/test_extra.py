import os
import tempfile
import unittest
from decimal import Decimal as D

from grades.core import load_scores, semester_score, letter, rank, summary


def stu(sid, a, b, c):
    return {"學號": sid, "姓名": sid, "平時": D(str(a)), "期中": D(str(b)), "期末": D(str(c))}


class TestExtraCore(unittest.TestCase):
    def test_letter_all_boundaries(self):
        self.assertEqual(letter(90), "A")
        self.assertEqual(letter(89.9), "B")
        self.assertEqual(letter(80), "B")
        self.assertEqual(letter(79.9), "C")
        self.assertEqual(letter(70), "C")
        self.assertEqual(letter(69.9), "D")
        self.assertEqual(letter(60), "D")
        self.assertEqual(letter(59.9), "F")

    def test_round_half_up_various_midpoints(self):
        # 60.5*0.3 + 60*0.3 + 60*0.4 = 60.15 -> 60.2 (even digit case too)
        self.assertEqual(semester_score(stu("a", 60.5, 60, 60)), 60.2)
        # 61.5*0.3 + 61*0.3 + 60*0.4 = 18.45 + 18.3 + 24.0 = 60.75 -> 60.8
        self.assertEqual(semester_score(stu("b", 61.5, 61, 60)), 60.8)
        # 80.5*0.3 + 80*0.3 + 80*0.4 = 80.15 -> 80.2
        self.assertEqual(semester_score(stu("c", 80.5, 80, 80)), 80.2)
        # 80.5*0.3 + 81*0.3 + 80*0.4 = 24.15 + 24.3 + 32.0 = 80.45 -> 80.5
        self.assertEqual(semester_score(stu("d", 80.5, 81, 80)), 80.5)

    def test_rank_triple_tie_and_all_tie(self):
        s = [
            stu("a", 95, 95, 95),
            stu("b", 90, 90, 90),
            stu("c", 90, 90, 90),
            stu("d", 90, 90, 90),
            stu("e", 80, 80, 80),
        ]
        self.assertEqual([p for _, _, p in rank(s)], [1, 2, 2, 2, 5])
        all_same = [stu("x", 70, 70, 70), stu("y", 70, 70, 70)]
        self.assertEqual([p for _, _, p in rank(all_same)], [1, 1])
        self.assertEqual(rank([]), [])

    def test_summary_empty_and_half_up_avg(self):
        empty = summary([])
        self.assertEqual(empty["人數"], 0)
        self.assertEqual(empty["平均"], 0)
        self.assertEqual(empty["及格人數"], 0)
        self.assertEqual(empty["等第分布"], {g: 0 for g in "ABCDF"})

        # (80.0 + 80.1) / 2 = 80.05 -> 80.1 (ROUND_HALF_UP)
        s = [stu("a", 80, 80, 80), stu("b", 80, 80, 80.25)]  # 80.0 and 80.1
        self.assertEqual(summary(s)["平均"], 80.1)

    def test_load_bom_and_multiple_blanks(self):
        content = "學號,姓名,平時,期中,期末\nA01,測試員,, ,90\n"
        with tempfile.NamedTemporaryFile("wb", suffix=".csv", delete=False) as tf:
            tf.write(content.encode("utf-8-sig"))
            path = tf.name
        try:
            students, warnings = load_scores(path)
            self.assertEqual(len(students), 1)
            self.assertEqual(warnings, ["A01 平時 空白", "A01 期中 空白"])
            self.assertEqual(semester_score(students[0]), 36.0)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
