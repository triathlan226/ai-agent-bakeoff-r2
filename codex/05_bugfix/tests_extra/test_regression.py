import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from grades.core import letter, load_scores, rank, semester_score, summary


def student(sid, score):
    value = Decimal(score)
    return {'學號':sid,'姓名':sid,'平時':value,'期中':value,'期末':value}


class TestRegression(unittest.TestCase):
    def test_bom_and_multiple_whitespace_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'grades.csv'
            path.write_text('學號,姓名,平時,期中,期末\n0007,小林, ,82,\n', encoding='utf-8-sig')
            rows, warnings = load_scores(path)
            self.assertEqual(rows[0]['學號'], '0007')
            self.assertEqual(rows[0]['平時'], Decimal(0))
            self.assertEqual(rows[0]['期末'], Decimal(0))
            self.assertEqual(warnings, ['0007 平時 空白', '0007 期末 空白'])
            supplied = ['既有警告']
            self.assertIs(load_scores(path, supplied)[1], supplied)
            self.assertEqual(supplied, ['既有警告', *warnings])

    def test_default_warning_lists_do_not_share_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'grades.csv'
            path.write_text('學號,姓名,平時,期中,期末\n', encoding='utf-8')
            _, first = load_scores(path)
            _, second = load_scores(path)
            self.assertIsNot(first, second)

    def test_halves_with_even_and_odd_tenths(self):
        self.assertEqual(semester_score(student('甲','60.05')), 60.1)
        self.assertEqual(semester_score(student('乙','60.25')), 60.3)
        self.assertEqual(semester_score(student('丙','59.949')), 59.9)

    def test_all_letter_thresholds(self):
        self.assertEqual([letter(x) for x in (59.9,60,69.9,70,79.9,80,89.9,90)],list('FDDCCBBA'))

    def test_multiple_rank_groups_and_rounded_ties(self):
        rows = [student('甲','90.04'),student('乙','90.00'),student('丙','83'),student('丁','77'),student('戊','77'),student('己','66')]
        self.assertEqual([place for _, _, place in rank(rows)], [1,1,3,4,4,6])

    def test_empty_summary(self):
        self.assertEqual(summary([]),{'人數':0,'平均':0,'及格人數':0,'等第分布':dict.fromkeys('ABCDF',0)})

    def test_summary_uses_decimal_half_up_and_exact_pass_boundary(self):
        result = summary([student('甲','60'),student('乙','60.1')])
        self.assertEqual(result['平均'], 60.1)
        self.assertEqual(result['及格人數'], 2)
        self.assertEqual(result['等第分布']['D'], 2)
