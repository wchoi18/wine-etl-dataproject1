import csv
import tempfile
import unittest
from pathlib import Path
from pipeline import extract, transform, load, run, SUMMARY_FIELDS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'tests' / 'fixtures'


class PipelineTests(unittest.TestCase):
    def test_extraction(self):
        """Check that the red CSV returns four rows with normalized columns."""
        rows = extract(DATA/'winequality-red.csv', 'red')
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]['fixed_acidity'], '7')
        self.assertEqual(rows[0]['wine_type'], 'red')

    def test_transformation(self):
        """Check numeric conversion and average alcohol for the red wine fixture."""
        clean, summary, _ = transform(extract(DATA/'winequality-red.csv', 'red'))
        self.assertEqual(clean[0]['alcohol'], 10.0)
        self.assertEqual(summary[0], dict(
            wine_type='red',
            quality=5,
            wine_count=2,
            mean_alcohol_pct=11.0
        ))

    def test_missing_and_invalid(self):
        """Check that blank alcohol and quality 11 are rejected."""
        red_rows = extract(DATA/'winequality-red.csv', 'red')
        white_rows = extract(DATA/'winequality-white.csv', 'white')

        missing = [row for row in red_rows if row['alcohol'] == '']
        invalid = [row for row in white_rows if row['quality'] == '11']

        self.assertEqual(len(missing), 1)
        self.assertEqual(len(invalid), 1)

        self.assertEqual(transform(missing), ([], [], 1))
        self.assertEqual(transform(invalid), ([], [], 1))

        for rows in (red_rows, white_rows):
            cleaned, _, rejected = transform(rows)
            self.assertEqual(rejected, 1)
            self.assertEqual(len(cleaned), 3)

    def test_loading(self):
        """Write a summary row to CSV and check that its contents match."""
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'summary.csv'
            load([dict(
                wine_type='red',
                quality=5,
                wine_count=2,
                mean_alcohol_pct=11.0
            )], p, SUMMARY_FIELDS)

            with p.open() as f:
                self.assertEqual(list(csv.DictReader(f)), [dict(
                    wine_type='red',
                    quality='5',
                    wine_count='2',
                    mean_alcohol_pct='11.0'
                )])

    def test_complete_pipeline(self):
        """Process eight fixture records and compare the outputs to expected files."""
        with tempfile.TemporaryDirectory() as d:
            metrics = run(DATA, d)
            self.assertEqual((
                metrics['records_read'],
                metrics['records_rejected'],
                metrics['records_written'],
                metrics['summary_rows_written']
            ), (8, 2, 6, 4))

            for name in ('alcohol_summary.csv', 'cleaned_wines.csv'):
                self.assertEqual(
                    (Path(d)/name).read_bytes(),
                    (DATA/'expected'/name).read_bytes()
                )

    def test_full_dataset(self):
        """Process all 6497 records and verify the 13 summary groups and output files."""
        with tempfile.TemporaryDirectory() as d:
            metrics = run(ROOT/'data', d)
            self.assertEqual((
                metrics['records_read'],
                metrics['records_rejected'],
                metrics['records_written'],
                metrics['summary_rows_written']
            ), (6497, 0, 6497, 13))

            for name in ('alcohol_summary.csv', 'cleaned_wines.csv'):
                self.assertEqual(
                    (Path(d)/name).read_bytes(),
                    (ROOT/'expected'/name).read_bytes()
                )

    def test_nonfinite(self):
        """Check that a row containing NaN alcohol is rejected."""
        row = extract(DATA/'winequality-red.csv', 'red')[0]
        row['alcohol'] = 'nan'
        self.assertEqual(transform([row]), ([], [], 1))