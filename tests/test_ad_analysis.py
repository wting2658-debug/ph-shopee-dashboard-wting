import unittest

from process_ad_analysis import FIELDS, METRICS, aggregate


class AdAnalysisTest(unittest.TestCase):
    header = FIELDS + METRICS
    row = ['2026-12-01', '护肤', '面霜', '产品', '目录', '合创广告', '销量', '拉新']

    def test_totals_before_roas(self):
        result = aggregate([self.header, self.row + ['1.11', '6.00', '', ''],
                            self.row + ['8.89', '24.00', '20.00', '2']])
        self.assertEqual(result, [self.row + [1000, 3000, 2000, 2]])

    def test_preserves_audience_goal_and_date(self):
        rows = [self.row, self.row[:-1] + ['再营销'], self.row[:-2] + ['流量', '拉新'],
                ['2026/12/02'] + self.row[1:]]
        self.assertEqual(len(aggregate([self.header] + [row + ['1', '2', '1', '1'] for row in rows])), 4)

    def test_invalid_source_rejected(self):
        for records in [[self.header], [self.header[:-1]], [self.header, self.row + ['1', '#REF!', '', '']]]:
            with self.assertRaises(ValueError):
                aggregate(records)
