# Wine Quality ETL

This pipeline combines red and white Vinho Verde wine measurements and compares mean alcohol percentage by wine type and quality score. It standardizes column names, adds wine type, converts measurements to numeric values, rejects missing or invalid values, and aggregates valid rows. Identical measurements are retained because the source has no unique wine ID.

## Data Source

The data comes from the UCI Wine Quality dataset (Cortez et al., 2009).

https://archive.ics.uci.edu/dataset/186/wine+quality

Both original CSV files are included in `data/`, along with the original dataset documentation.

- Red wine: 1,599 records
- White wine: 4,898 records
- Total: 6,497 records

The `tests/fixtures/` directory contains eight synthetic records, including two intentionally invalid rows, for repeatable testing.

## Architecture

![ETL architecture](assets/architecture.svg)

## Build and Run

Build the Docker image:

```bash
docker build -t wine-etl:0.1.1 .
```

Run the pipeline:

```bash
mkdir -p output
docker run --rm -v "$(pwd)/output:/app/output" wine-etl:0.1.1
```

The sample datasets are bundled in the Docker image, so no additional downloads are required. No host Python dependencies or credentials are needed for CSV processing. The `pymongo` and `dnspython` dependencies listed in `requirements.txt` support the optional MongoDB loading step.

## Automated Tests

Run the seven automated tests inside the container:

```bash
docker run --rm wine-etl:0.1.1 python -m unittest discover -s tests -v
```

The tests cover:

- Extraction and column normalization
- Numeric conversion and aggregation
- Missing and invalid data rejection
- CSV loading
- Complete pipeline execution using test fixtures
- Complete pipeline execution using the full dataset
- Non-finite measurement rejection

All seven tests passed during local Docker execution using version `0.1.1`.

Test results are available in [evidence/local-tests.txt](evidence/local-tests.txt).

## Output

The pipeline writes three files to the mounted `output/` directory:

- `cleaned_wines.csv`: Combined and cleaned wine measurements.
- `alcohol_summary.csv`: Wine counts and mean alcohol percentage grouped by wine type and quality score.
- `metrics.json`: Record counts and pipeline execution time.

The output files remain available after the container exits. Expected results are included in `expected/`.

| wine_type | quality | wine_count | mean_alcohol_pct |
|---|---:|---:|---:|
| red | 3 | 10 | 9.955 |
| red | 4 | 53 | 10.265 |
| red | 5 | 681 | 9.900 |
| red | 6 | 638 | 10.630 |
| red | 7 | 199 | 11.466 |
| red | 8 | 18 | 12.094 |
| white | 3 | 20 | 10.345 |
| white | 4 | 163 | 10.152 |
| white | 5 | 1457 | 9.809 |
| white | 6 | 2198 | 10.575 |
| white | 7 | 880 | 11.368 |
| white | 8 | 175 | 11.636 |
| white | 9 | 5 | 12.180 |

## Run Metrics

The pipeline records the number of records read, accepted, rejected, and written, along with the number of summary rows and total execution time.

Results from the AWS EC2 run using version `0.1.0`:

| Metric | Result |
|---|---:|
| Records read | 6,497 |
| Records accepted | 6,497 |
| Records rejected | 0 |
| Cleaned records written | 6,497 |
| Summary rows written | 13 |
| Elapsed time | 0.154263 seconds |

Execution time may vary depending on the environment. Version `0.1.1` produces the same cleaned records and summary results.

## GitHub Container Registry

The Docker image is publicly available through GitHub Container Registry with the version tag `0.1.1`. The pipeline can be run without building the image locally.

```bash
mkdir -p output
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/wchoi18/wine-etl:0.1.1
```

Version `0.1.0` also remains available as the original release used for AWS EC2 execution.

## AWS EC2 Execution

The pipeline was successfully executed on an AWS EC2 `t3.micro` instance running Amazon Linux 2023 using version `0.1.0` from GHCR. Version `0.1.1` includes improved code documentation, validation readability, and automated tests without changing the cleaned data or summary results.

```bash
sudo docker pull ghcr.io/wchoi18/wine-etl:0.1.0
mkdir -p output
sudo docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/wchoi18/wine-etl:0.1.0
```

All 6,497 records were processed successfully, and all three output files remained available on the EC2 instance after the container exited.

![EC2 execution and saved output](evidence/ec2-run.png)

## Database Loading

The pipeline also supports loading the summary into MongoDB Atlas using the `--database` flag.

Copy `.env.example` to `.env` and configure the MongoDB connection settings:

```bash
cp .env.example .env
```

Run the pipeline with database loading enabled:

```bash
mkdir -p output
docker run --rm --env-file .env -v "$(pwd)/output:/app/output" wine-etl:0.1.1 python pipeline.py --database
```

Keep `.env` out of Git to protect database credentials. Use a dedicated collection because the `alcohol_summary` collection is synchronized with the current pipeline results and stale groups are removed.

Live database execution was not tested.

## Credits

- Dataset: Cortez et al. (2009), UCI Wine Quality, https://doi.org/10.24432/C56S3T (CC BY 4.0).
- Code licensed under the MIT License.