import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from process_subsidy_data import METRIC_HEADERS, _monthly_rollup, _trend_records


class SubsidyTemplateTests(unittest.TestCase):
    def parse(self, rows, *, daily=True, as_of=date(2026, 12, 7)):
        header = ['年', '日' if daily else '月', 'Country', 'Brand']
        header += [aliases[0] for aliases in METRIC_HEADERS.values()]
        if not daily:
            header.append('货架占比')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'subsidy.csv'
            with path.open('w', encoding='utf-8', newline='') as output:
                writer = csv.writer(output)
                writer.writerow(header)
                writer.writerows(rows)
            warnings = []
            result = _trend_records(path, daily=daily, as_of=as_of, warnings=warnings)
            return result, warnings

    def row(self, year, period, total='100'):
        return [str(year), period, '菲律宾', 'SKINTIFIC', total, '60', '40', '4', '10%', '50', '5', '10%', '10']

    def test_future_formula_errors_are_null_and_current_rollup_is_preserved(self):
        future = self.row(2027, '1/1', '#N/A')
        future[5] = '#REF!'
        rows, warnings = self.parse([self.row(2026, '12/1'), future])
        self.assertIsNone(rows[1]['total'])
        self.assertIsNone(rows[1]['shelf'])
        self.assertEqual(rows[1]['tt_gmv'], 40)
        self.assertEqual([(item['period'], item['field']) for item in warnings],
                         [('2027-01-01', 'total'), ('2027-01-01', 'shelf')])
        rollup = _monthly_rollup(rows, as_of=date(2026, 12, 7))
        self.assertEqual(len(rollup), 1)
        self.assertEqual(rollup[0]['month'], '2026-12')
        self.assertEqual(rollup[0]['tt_gmv'], 40)

    def test_new_year_pending_cells_do_not_block_yesterday(self):
        today = date(2027, 1, 1)
        pending = self.row(2027, '1/1', '#N/A')
        pending[5] = pending[-1] = '#N/A'
        rows, warnings = self.parse([self.row(2026, '12/31'), pending], as_of=today)
        self.assertEqual([item['field'] for item in warnings], ['total', 'shelf', 'lz_gmv'])
        self.assertIsNone(rows[1]['total'])
        self.assertEqual(rows[1]['sp_gmv'], 50)
        self.assertEqual(_monthly_rollup(rows, as_of=today)[-1]['end'], '2026-12-31')

    def test_historical_errors_and_bad_current_data_still_fail(self):
        with self.assertRaisesRegex(ValueError, '#N/A'):
            self.parse([self.row(2026, '12/6', '#N/A')])
        with self.assertRaisesRegex(ValueError, 'bad'):
            self.parse([self.row(2026, '12/7', 'bad')])
        with self.assertRaisesRegex(ValueError, '#N/A'):
            self.parse([self.row(2026, '11', '#N/A') + ['60%']], daily=False)

    def test_new_year_monthly_placeholder_keeps_previous_month_and_valid_fields(self):
        rows, warnings = self.parse([
            self.row(2026, '12') + ['60%'],
            self.row(2027, '1', '#N/A') + ['#DIV/0!'],
        ], daily=False, as_of=date(2027, 1, 1))
        self.assertEqual(rows[0]['total'], 100)
        self.assertIsNone(rows[1]['total'])
        self.assertEqual(rows[1]['tt_gmv'], 40)
        self.assertEqual([item['field'] for item in warnings], ['total', 'shelf_share'])

    def test_future_unrecognized_bad_values_still_fail(self):
        with self.assertRaisesRegex(ValueError, 'bad'):
            self.parse([self.row(2027, '1/1', 'bad')])

    def test_future_month_formula_errors_are_null(self):
        rows, warnings = self.parse([self.row(2027, '1', '#N/A') + ['#DIV/0!']], daily=False)
        self.assertIsNone(rows[0]['total'])
        self.assertIsNone(rows[0]['shelf_share'])
        self.assertEqual(len(warnings), 2)


if __name__ == '__main__':
    unittest.main()
