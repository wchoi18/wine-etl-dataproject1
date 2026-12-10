"""Combine wine quality CSVs, validate measurements and summarize alcohol content."""
import argparse
import csv
import json
import math
import os
import time
from collections import defaultdict
from pathlib import Path

MEASUREMENTS = ('fixed_acidity', 'volatile_acidity', 'citric_acid', 'residual_sugar', 'chlorides', 'free_sulfur_dioxide', 'total_sulfur_dioxide', 'density', 'ph', 'sulphates', 'alcohol')
CLEAN_FIELDS = ('wine_type', *MEASUREMENTS, 'quality')
SUMMARY_FIELDS = ('wine_type', 'quality', 'wine_count', 'mean_alcohol_pct')

def normalize(name):
    """Standardize a column name."""
    return name.strip().lower().replace(' ', '_')

def extract(path, wine_type):
    """Read semicolon-separated UCI-format data and attach its source type."""
    with Path(path).open(newline='', encoding='utf-8-sig') as source:
        reader = csv.DictReader(source, delimiter=';')
        if not set(CLEAN_FIELDS[1:]) <= {normalize(n) for n in reader.fieldnames or []}:
            raise ValueError(f'Missing required columns in {path}')
        return [{**{normalize(k): v for k, v in row.items() if k is not None}, 'wine_type': wine_type} for row in reader]

def _is_valid(kind, quality, values):
    """Check that wine type, quality, and measurements are valid."""
    return (
        kind in ('red', 'white')
        and 0 <= quality <= 10
        and all(math.isfinite(v) and v >= 0 for v in values.values())
        and 0 < values['alcohol'] <= 100
        and 0 < values['ph'] <= 14
        and values['density'] > 0
    )

def transform(rows):
    """Convert measurements to numbers, reject invalid rows, and aggregate."""
    cleaned, rejected = [], 0
    groups = defaultdict(list)
    for row in rows:
        try:
            kind = row['wine_type']
            quality = int(row['quality'])
            values = {k: float(row[k]) for k in MEASUREMENTS}
            if not _is_valid(kind, quality, values):
                raise ValueError('Invalid measurement')
        except (ValueError, TypeError, KeyError):
            rejected += 1
            continue
        cleaned.append(dict(wine_type=kind, **values, quality=quality))
        groups[kind, quality].append(values['alcohol'])
    summary = [dict(wine_type=k, quality=q, wine_count=len(a), mean_alcohol_pct=round(math.fsum(a)/len(a), 3)) for (k,q), a in sorted(groups.items())]
    return cleaned, summary, rejected


def load(rows, path, fields):
    """Write a CSV to persistent storage."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_database(rows):
    """Upsert summary groups into a dedicated MongoDB collection."""
    from pymongo import MongoClient
    with MongoClient(os.environ['MONGODB_URI'], serverSelectionTimeoutMS=10000) as client:
        collection = client[os.getenv('MONGODB_DATABASE', 'wine_etl')]['alcohol_summary']
        keys = []
        for row in rows:
            key = f"{row['wine_type']}:{row['quality']}"
            collection.replace_one({'_id': key}, {'_id': key, **row}, upsert=True)
            keys.append(key)
        collection.delete_many({'_id': {'$nin': keys}})
    return len(rows)


def run(input_dir, output_dir, database=False):
    """Run the ETL pipeline, save output files, and report metrics."""
    start = time.perf_counter()
    rows = [row for kind in ('red', 'white') for row in extract(Path(input_dir)/f'winequality-{kind}.csv', kind)]
    cleaned, summary, rejected = transform(rows)
    output = Path(output_dir)
    load(cleaned, output/'cleaned_wines.csv', CLEAN_FIELDS)
    load(summary, output/'alcohol_summary.csv', SUMMARY_FIELDS)
    metrics = dict(records_read=len(rows), records_rejected=rejected, records_accepted=len(cleaned), records_written=len(cleaned), summary_rows_written=len(summary))
    if database:
        metrics['database_records_written'] = load_database(summary)
    metrics['elapsed_seconds'] = round(time.perf_counter()-start, 6)
    (output/'metrics.json').write_text(json.dumps(metrics, indent=2)+'\n')
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default='data')
    parser.add_argument('--output', default='output')
    parser.add_argument('--database', action='store_true')
    args = parser.parse_args()
    run(args.input, args.output, args.database)
