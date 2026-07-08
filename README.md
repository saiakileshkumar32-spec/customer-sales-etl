# Customer Sales ETL Pipeline

A production-quality, end-to-end **ETL (Extract → Transform → Load)** pipeline
that ingests messy daily retail sales CSV files, cleans them according to
well-defined business rules, and loads the result into a SQLite database ready
for business reporting.

Built with pure Python + Pandas + SQLite — **no Docker, Kafka, Spark, Airflow
or cloud services required.**

---

## Project Overview

Retail stores submit daily sales extracts as CSV files. In practice these files
are inconsistent and dirty. This project automates the ingestion and cleansing
of that data and produces both a clean CSV and a query-ready SQLite database,
along with a library of SQL analytics queries for reporting.

## Business Problem

A retail company receives daily sales CSV files from multiple stores. The files
are inconsistent and contain:

- Duplicate records
- Missing values and blank customer names
- Invalid (negative / zero) quantities
- Invalid (negative / zero) prices
- Different date formats
- Extra whitespace
- Mixed uppercase / lowercase customer names

The company needs an automated pipeline that cleans the data and loads it into a
SQL database for reliable business reporting.

## Solution

A modular Python ETL pipeline that:

1. **Extracts** the raw CSV into a DataFrame (with validation and logging).
2. **Transforms** it by applying a series of deterministic cleaning rules.
3. **Loads** the clean data into `output/clean_sales.csv` and a SQLite database
   (`database/sales.db`), replacing any existing table.

Every stage is logged to `logs/pipeline.log`, covered by automated tests, and
wired into GitHub Actions CI.

## Architecture

```
             +------------------+
  Raw CSV -->|     EXTRACT      |  scripts/extract.py
             +------------------+
                      |
                      v
             +------------------+
             |    TRANSFORM     |  scripts/transform.py
             |  (cleaning rules)|
             +------------------+
                      |
                      v
             +------------------+     output/clean_sales.csv
             |      LOAD        | --> database/sales.db (table: sales)
             +------------------+
                      |
                      v
             +------------------+
             |  SQL ANALYTICS   |  sql/analysis.sql
             +------------------+

  Orchestrated by main.py  |  Logged to logs/pipeline.log
```

## Project Structure

```
customer-sales-etl/
├── data/
│   └── raw/
│       └── sales.csv            # Generated dirty source dataset (~1,000 rows)
├── output/
│   └── clean_sales.csv          # Cleaned output (generated)
├── database/
│   └── sales.db                 # SQLite database (generated)
├── logs/
│   └── pipeline.log             # Pipeline run log (generated)
├── sql/
│   └── analysis.sql             # Business analytics queries
├── scripts/
│   ├── __init__.py
│   ├── generate_data.py         # Realistic dirty-data generator
│   ├── extract.py               # Extract stage
│   ├── transform.py             # Transform / cleaning stage
│   └── load.py                  # Load stage
├── tests/
│   ├── conftest.py
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
├── .github/workflows/ci.yml     # GitHub Actions CI
├── config.py                    # Central paths + logging
├── main.py                      # Pipeline orchestrator
├── requirements.txt
├── pytest.ini
├── .gitignore
├── LICENSE                      # MIT
└── README.md
```

## Technology Stack

| Component      | Technology            |
| -------------- | --------------------- |
| Language       | Python 3.12+          |
| Data wrangling | Pandas, NumPy         |
| Storage        | SQLite3 (stdlib)      |
| Logging        | `logging` (stdlib)    |
| Paths          | `pathlib` (stdlib)    |
| Testing        | pytest                |
| CI             | GitHub Actions        |

## ETL Workflow

1. **Generate** (bootstrap) — if no raw dataset exists, a reproducible dirty
   dataset of ~1,000 records is generated.
2. **Extract** — validate the file exists, read it as strings (to preserve
   messy values), and return a DataFrame.
3. **Transform** — apply the cleaning rules below, deriving `TotalAmount` and
   sorting by `OrderDate`.
4. **Load** — write the clean CSV and (re)create the `sales` table in SQLite.

## Data Cleaning Rules

| # | Rule                        | Behaviour                                             |
| - | --------------------------- | ----------------------------------------------------- |
| 1 | Remove duplicates           | Drop fully duplicated rows                             |
| 2 | Trim whitespace             | Strip leading/trailing spaces on all text columns     |
| 3 | Normalize customer names    | Title-case names                                      |
| 4 | Fill missing names          | Blank / null names → `Unknown`                        |
| 5 | Coerce numeric columns      | `Quantity` and `UnitPrice` → numeric; drop if invalid |
| 6 | Remove invalid quantities   | Drop rows where `Quantity <= 0`                       |
| 7 | Remove invalid prices       | Drop rows where `UnitPrice <= 0`                       |
| 8 | Standardize dates           | Parse mixed formats → `YYYY-MM-DD`; drop invalid      |
| 9 | Derive `TotalAmount`        | `Quantity × UnitPrice` (rounded to 2 dp)              |
| 10| Sort                        | Sort ascending by `OrderDate`                         |

## SQL Analysis

`sql/analysis.sql` contains ready-to-run reporting queries:

- Total Revenue
- Monthly Revenue
- Top 10 Customers
- Top Products
- Revenue by State
- Revenue by Category
- Average Order Value
- Payment Method Distribution

Run them with:

```bash
sqlite3 database/sales.db < sql/analysis.sql
```

## How to Install

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd customer-sales-etl

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## How to Run

```bash
# Run the full pipeline (generates the dataset on first run)
python main.py

# (Optional) regenerate the dirty source dataset
python -m scripts.generate_data

# Run the test suite
pytest
```

## Expected Output

Running `python main.py` prints friendly status to the console:

```
Customer Sales ETL Pipeline
----------------------------------------
[1/3] Extracting raw data...
      -> 1,040 raw rows read
[2/3] Transforming and cleaning data...
      -> 8xx clean rows produced
[3/3] Loading data to CSV and SQLite...
      -> CSV : .../output/clean_sales.csv
      -> DB  : .../database/sales.db
----------------------------------------
Pipeline completed successfully.
```

Artifacts produced:

- `output/clean_sales.csv` — cleaned dataset
- `database/sales.db` — SQLite database with the `sales` table
- `logs/pipeline.log` — full run log

## Sample Screenshots

> _Placeholders — add your own screenshots here._

- `docs/screenshot_pipeline_run.png` — pipeline console output
- `docs/screenshot_clean_csv.png` — cleaned CSV preview
- `docs/screenshot_sql_analytics.png` — SQL analytics results

## Future Improvements

- Support incremental / multi-file ingestion (glob a `data/raw/` folder).
- Add data-quality reporting (row-level rejection reasons).
- Parameterise via a config file / CLI arguments (`argparse`).
- Swap SQLite for PostgreSQL for larger volumes.
- Add schema validation with `pandera` or `pydantic`.
- Add scheduling (cron) and alerting on failures.

## License

Released under the [MIT License](LICENSE).
