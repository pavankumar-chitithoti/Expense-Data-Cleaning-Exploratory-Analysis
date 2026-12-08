"""Normal and boundary tests. Run: python -m unittest -v"""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
import pandas as pd
from expense_analysis import COLUMNS, clean_expenses, analyze_expenses, run

ROOT = Path(__file__).resolve().parent


def frame(rows):
    return pd.DataFrame(rows, columns=COLUMNS)


class ExpenseTests(unittest.TestCase):
    def test_01_sample_dataset_normal(self):
        raw = pd.read_csv(ROOT / 'expenses.csv')
        before = raw.copy(deep=True)
        clean, audit = clean_expenses(raw)
        totals, stats = analyze_expenses(clean)
        self.assertEqual(audit['original_rows'], 18)
        self.assertEqual(audit['invalid_rows_removed'], 2)
        self.assertEqual(audit['duplicates_removed'], 2)
        self.assertEqual(len(clean), 14)
        self.assertEqual(int(clean.isna().sum().sum()), 0)
        self.assertFalse(clean.duplicated().any())
        self.assertEqual(dict(zip(totals.Category, totals.Total_Amount)),
                         {'Bills': 1400, 'Shopping': 1050, 'Education': 550,
                          'Food': 550, 'Transport': 300, 'Uncategorized': 100})
        self.assertAlmostEqual(stats['total'], 3950)
        self.assertAlmostEqual(totals.Total_Amount.sum(), stats['total'])
        pd.testing.assert_frame_equal(raw, before)

    def test_02_missing_fields(self):
        raw = frame([['2026-11-01', None, None, 20],
                     ['2026-11-02', 'Food', 'Snack', None]])
        clean, audit = clean_expenses(raw)
        self.assertEqual(len(clean), 1)
        self.assertEqual(clean.loc[0, 'Category'], 'Uncategorized')
        self.assertEqual(clean.loc[0, 'Description'], 'Not specified')
        self.assertEqual(audit['invalid_rows_removed'], 1)

    def test_03_normalized_duplicates(self):
        raw = frame([['2026-11-01', ' food ', 'Meal ', '20'],
                     ['2026-11-01', 'FOOD', 'Meal', 20]])
        clean, audit = clean_expenses(raw)
        self.assertEqual(len(clean), 1)
        self.assertEqual(audit['duplicates_removed'], 1)

    def test_04_zero_single_row_boundary(self):
        clean, _ = clean_expenses(frame([['2026-11-01', 'Food', 'Coupon', 0]]))
        totals, stats = analyze_expenses(clean)
        self.assertEqual(len(clean), 1)
        self.assertEqual(totals.loc[0, 'Total_Amount'], 0)
        self.assertEqual(stats['std'], 0)

    def test_05_invalid_amount_and_date_boundary(self):
        raw = frame([['2026-11-01', 'Food', 'A', -1],
                     ['2026-11-01', 'Food', 'B', np.inf],
                     ['2026-11-01', 'Food', 'C', 'bad'],
                     ['2026-02-30', 'Food', 'D', 100]])
        clean, audit = clean_expenses(raw)
        self.assertTrue(clean.empty)
        self.assertEqual(audit['invalid_rows_removed'], 4)

    def test_06_empty_dataset_boundary(self):
        clean, audit = clean_expenses(frame([]))
        totals, stats = analyze_expenses(clean)
        self.assertTrue(totals.empty)
        self.assertEqual(audit['cleaned_rows'], 0)
        self.assertEqual(stats['total'], 0)
        self.assertIsNone(stats['mean'])

    def test_07_missing_column_boundary(self):
        with self.assertRaisesRegex(ValueError, 'Amount'):
            clean_expenses(pd.DataFrame({'Date': ['2026-11-01'], 'Category': ['Food'],
                                        'Description': ['Meal']}))

    def test_08_generated_files_normal(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            run(ROOT / 'expenses.csv', folder)
            output = Path(folder)
            for name in ('clean.csv', 'category_totals.csv', 'category_totals.png'):
                self.assertGreater((output / name).stat().st_size, 0)
            self.assertEqual(len(pd.read_csv(output / 'clean.csv')), 14)
            self.assertEqual((output / 'category_totals.png').read_bytes()[:8], b'\x89PNG\r\n\x1a\n')

    def test_09_empty_chart_boundary(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            root = Path(folder)
            frame([]).to_csv(root / 'empty.csv', index=False)
            run(root / 'empty.csv', root)
            self.assertTrue(pd.read_csv(root / 'clean.csv').empty)
            self.assertTrue((root / 'category_totals.png').exists())


if __name__ == '__main__':
    unittest.main()
