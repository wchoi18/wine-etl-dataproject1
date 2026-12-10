# Wine Quality ETL

This pipeline combines red and white Vinho Verde wine measurements and compares mean alcohol percentage by wine type and quality score. It standardizes column names, adds wine type, converts measurements to numeric values, rejects missing or invalid values, and aggregates valid rows. Identical measurements are retained because the source has no unique wine ID.

## Data source and sample

UCI Wine Quality, Cortez et al. (2009), https://doi.org/10.24432/C56S3T (CC BY 4.0). Dataset: https://archive.ics.uci.edu/dataset/186/wine+quality. Both original CSV files are bundled in `data/` (1,599 red and 4,898 white observations), along with the original dataset documentation. No download is needed. The separate `tests/fixtures/` directory contains eight synthetic records, including two intentionally invalid rows, for repeatable tests.

## Architecture

![ETL architecture](assets/architecture.svg)

## Build and run (WSL/Linux)

```bash
docker build -t wine-etl:1.0.0 .
mkdir -p output
docker run --rm -v "$(pwd)/output:/app/output" wine-etl:1.0.0
```

Run all seven automated tests inside Docker:

```bash
docker run --rm wine-etl:1.0.0 python -m unittest discover -s tests -v
```

No host Python dependencies or credentials are needed for CSV processing. The image installs pinned dependencies for optional MongoDB loading. Output persists in the mounted host directory: `cleaned_wines.csv`, `alcohol_summary.csv`, and `metrics.json`. Metrics report read, rejected, accepted, cleaned records written, summary rows written and elapsed seconds. The sample expected files are in `expected/`.

Expected full-data summary (6,497 accepted, zero rejected, 13 groups):

| wine_type | quality | wine_count | mean_alcohol_pct |
|---|---:|---:|---:|
| red | 3 | 10 | 9.955 |
| red | 4 | 53 | 10.265 |
| red | 5 | 681 | 9.9 |
| red | 6 | 638 | 10.63 |
| red | 7 | 199 | 11.466 |
| red | 8 | 18 | 12.094 |
| white | 3 | 20 | 10.345 |
| white | 4 | 163 | 10.152 |
| white | 5 | 1457 | 9.809 |
| white | 6 | 2198 | 10.575 |
| white | 7 | 880 | 11.368 |
| white | 8 | 175 | 11.636 |
| white | 9 | 5 | 12.18 |

## Bonus

See [BONUS.md](BONUS.md) for metrics, GHCR, EC2 and optional MongoDB Atlas. No database credentials are needed for the default run. Local Python tests passed; Docker, cloud, registry and live database execution still require verification. Code is MIT licensed; initial implementation assisted by ChatGPT. Review and adapt before submission.
