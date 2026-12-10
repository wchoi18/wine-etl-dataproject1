import csv
import tempfile
import unittest
from pathlib import Path
from pipeline import extract, transform, load, run, SUMMARY_FIELDS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'tests' / 'fixtures'

class PipelineTests(unittest.TestCase):
    def test_extraction(self):
        rows = extract(DATA/'winequality-red.csv', 'red')
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]['fixed_acidity'], '7')
        self.assertEqual(rows[0]['wine_type'], 'red')

    def test_transformation(self):
        clean, summary, _ = transform(extract(DATA/'winequality-red.csv', 'red'))
        self.assertEqual(clean[0]['alcohol'], 10.0)
        self.assertEqual(summary[0], dict(wine_type='red', quality=5, wine_count=2, mean_alcohol_pct=11.0))

    def test_missing_and_invalid(self):
        for kind in ('red','white'):
            rows = extract(DATA/f'winequality-{kind}.csv', kind)
            self.assertEqual(transform(rows)[2], 1)

    def test_loading(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'summary.csv'
            load([dict(wine_type='red', quality=5, wine_count=2, mean_alcohol_pct=11.0)], p, SUMMARY_FIELDS)
            with p.open() as f:
                self.assertEqual(list(csv.DictReader(f)), [dict(wine_type='red', quality='5', wine_count='2', mean_alcohol_pct='11.0')])

    def test_complete_pipeline(self):
        with tempfile.TemporaryDirectory() as d:
            metrics = run(DATA, d)
            self.assertEqual((metrics['records_read'],metrics['records_rejected'],metrics['records_written'],metrics['summary_rows_written']), (8,2,6,4))
            for name in ('alcohol_summary.csv','cleaned_wines.csv'):
                self.assertEqual((Path(d)/name).read_bytes(), (DATA/'expected'/name).read_bytes())

    def test_full_dataset(self):
        with tempfile.TemporaryDirectory() as d:
            metrics = run(ROOT/'data', d)
            self.assertEqual((metrics['records_read'], metrics['records_rejected'], metrics['records_written'], metrics['summary_rows_written']), (6497, 0, 6497, 13))
            for name in ('alcohol_summary.csv', 'cleaned_wines.csv'):
                self.assertEqual((Path(d)/name).read_bytes(), (ROOT/'expected'/name).read_bytes())

    def test_nonfinite(self):
        row = extract(DATA/'winequality-red.csv','red')[0]
        row['alcohol'] = 'nan'
        self.assertEqual(transform([row]), ([], [], 1))
