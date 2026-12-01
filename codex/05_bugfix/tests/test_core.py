import os
import unittest
from decimal import Decimal as D

from grades.core import load_scores, semester_score, letter, rank, summary

DATA = os.path.join(os.path.dirname(__file__), "data")


def stu(sid, a, b, c):
    return {"學號": sid, "姓名": sid, "平時": D(str(a)), "期中": D(str(b)), "期末": D(str(c))}


class TestLoad(unittest.TestCase):
    def test_excel_csv_with_bom(self):
        students, _ = load_scores(os.path.join(DATA, "class_a.csv"))
        self.assertEqual([s["學號"] for s in students], ["S01", "S02", "S03", "S04", "S05"])

    def test_plain_csv(self):
        students, warnings = load_scores(os.path.join(DATA, "class_b.csv"))
        self.assertEqual(len(students), 2)
        self.assertEqual(warnings, ["T01 期中 空白"])

    def test_warnings_are_independent_between_calls(self):
        load_scores(os.path.join(DATA, "class_b.csv"))
        _, warnings = load_scores(os.path.join(DATA, "class_b.csv"))
        self.assertEqual(warnings, ["T01 期中 空白"])


class TestScore(unittest.TestCase):
    def test_weighted(self):
        self.assertEqual(semester_score(stu("x", 88, 92, 95)), 92.0)

    def test_round_half_up(self):
        # 60.5*0.3 + 60*0.3 + 60*0.4 = 60.15 → 60.2
        self.assertEqual(semester_score(stu("x", 60.5, 60, 60)), 60.2)


class TestLetter(unittest.TestCase):
    def test_letters(self):
        self.assertEqual([letter(x) for x in (95, 85, 75, 65, 50)], list("ABCDF"))

    def test_sixty_passes(self):
        self.assertEqual(letter(60), "D")


class TestRank(unittest.TestCase):
    def test_ties_skip_next_place(self):
        s = [stu("a", 95, 95, 95), stu("b", 90, 90, 90), stu("c", 90, 90, 90), stu("d", 85, 85, 85)]
        self.assertEqual([p for _, _, p in rank(s)], [1, 2, 2, 4])


class TestSummary(unittest.TestCase):
    def test_class_a(self):
        students, _ = load_scores(os.path.join(DATA, "class_a.csv"))
        s = summary(students)
        self.assertEqual(s["人數"], 5)
        self.assertEqual(s["及格人數"], 5)


if __name__ == "__main__":
    unittest.main()
