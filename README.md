# Sales Data Pipeline
**Technical Test — Data Engineer Intern | Marketing IT PT Pharos Indonesia**

A simple ETL (Extract → Transform → Load) pipeline that processes a sales dataset from CSV into a PostgreSQL database, with data cleaning, table design, and analytical querying.

---

## Project Structure

```
data_pipeline/
├── data/
│   └── sales_data.csv                   # Input dataset
├── pipeline/
│   ├── __init__.py
│   ├── extract.py                       # Load raw CSV into DataFrame
│   ├── transform.py                     # Clean and validate data
│   └── load.py                          # Push cleaned data to PostgreSQL
├── migrations/
│   └── 001_create_sales_table.sql       # Table schema & indexes
├── scripts/
│   └── analytics_monthly_sales.sql      # Bonus analytics query
├── main.py                              # Pipeline entry point
├── db_config.py                         # Database connection config
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Setup Instructions

### Prerequisites
- Python 3.10+
- PostgreSQL (any version)
- pip

### 1. Clone the repository
```bash
git clone https://github.com/dimassbaskara/sales-data-pipeline.git
cd data_pipeline
```

### 2. Create and activate a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create the database
```bash
psql -U postgres
```
```sql
CREATE DATABASE sales_pipeline;
\q
```

### 5. Configure environment variables
Create a `.env` file in the root folder:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=sales_pipeline
DB_USER=postgres
DB_PASSWORD=(your_password_here)
```

### 6. Place the dataset
Put the provided `sales_data.csv` file inside the `data/` folder.

---

## How to Run

```bash
python main.py
```

### Expected output
```
==================================================
   SALES DATA PIPELINE STARTING
==================================================
[EXTRACT] Reading file: data/sales_data.csv
[EXTRACT] Loaded 91 rows | Columns: [...]

[TRANSFORM] Starting transformation...
[TRANSFORM] Removed 1 row(s) with null qty and zero actual_sales.
[TRANSFORM] Dropped 2 row(s) with null critical fields.
[TRANSFORM] Done. 88 clean rows ready to load.

[LOAD] Connecting to database...
[LOAD] Running migration: 001_create_sales_table.sql
[LOAD] Loading 88 rows into table 'sales'...
[LOAD] Done! Table 'sales' now has 88 rows.

==================================================
   PIPELINE COMPLETED SUCCESSFULLY
==================================================
```

### Optional arguments
```bash
# Custom file, table name, or load mode
python main.py --file data/sales_data.csv --table sales --mode replace

# Incremental load (keeps existing rows, appends new ones)
python main.py --mode append
```

---

## SQL Migrations

Migrations are stored in the `migrations/` folder and run automatically when the pipeline executes. The migration creates the `sales` table with appropriate column types and indexes:

```sql
CREATE TABLE IF NOT EXISTS sales (
    id              SERIAL PRIMARY KEY,
    sales_period    DATE            NOT NULL,
    period          CHAR(6)         NOT NULL,
    outlet_code     VARCHAR(20)     NOT NULL,
    outlet_name     VARCHAR(255)    NOT NULL,
    product_code    INTEGER,
    product_name    VARCHAR(255)    NOT NULL,
    qty             INTEGER,
    product_price   INTEGER         NOT NULL,
    actual_sales    INTEGER         NOT NULL
);
```

**Indexes created for query efficiency:**

| Index | Column(s) | Purpose |
|---|---|---|
| `idx_sales_period` | `period` | Fast filtering/grouping by month |
| `idx_sales_outlet` | `outlet_code` | Outlet-level queries |
| `idx_sales_product` | `product_code` | Product-level queries |
| `idx_sales_period_outlet` | `period, outlet_code` | Composite index for monthly-per-outlet analytics |

---

## Data Cleaning & Transformation

### Dataset Overview
- **Raw rows:** 91
- **Clean rows loaded:** 88
- **Columns:** sales_period, outlet_code, outlet_name, product_code, product_name, qty, product_price, actual_sales

A derived column `period` (YYYYMM format) was added to support the analytics query.

---

### Issues Found & How They Were Handled

#### 1. Scientific Notation in `outlet_code` — Manual Correction (2 rows)

**Issue:** Excel corrupted two outlet codes into scientific notation when the CSV was generated.

| Row | Original Value | Corrected Value | Outlet Name |
|---|---|---|---|
| 12 | `3.02E+47` | `302E4700` | PELITA RELIANCE INTERNATIONAL HOSPITAL |
| 20 | `2.11E+04` | `21100000` | KIMIA FARMA, APT (KF 42) |

**Action:** Manually corrected in `transform.py` via a correction dictionary.

**Reason:** Both rows contain fully valid transaction data (qty, price, sales all present). Dropping them would lose real sales records. The corruption is clearly an Excel display artifact, not a data integrity issue.

**Assumption:** The corrected codes follow the alphanumeric pattern used by other outlet codes in the dataset. Since neither outlet appears elsewhere in the data, the codes cannot be cross-referenced — corrections are best-effort based on the original values.

---

#### 2. Missing `outlet_name` — Filled with Placeholder (1 row)

**Issue:** Row with `outlet_code = 004G2011` had a null `outlet_name`, but all other fields were valid (qty = 2, actual_sales = 35,066).

**Action:** Filled `outlet_name` with `"UNKNOWN OUTLET (004G2011)"`.

**Reason:** The transaction data is valid and contributes real sales value. Dropping it would discard a legitimate record. The outlet code is retained so the record can be corrected later if the outlet name is identified.

**Assumption:** Since no other row shares this outlet code, the name cannot be inferred from the dataset. A placeholder was used instead of dropping the row.

---

#### 3. Missing `product_code` — Auto-filled from Product Name (1 row)

**Issue:** One row had `product_name = 'POLYSILANE TABLET'` but a null `product_code`.

**Action:** The correct product code (`552185`) was looked up from other rows in the dataset that share the same `product_name` and backfilled automatically.

**Reason:** The product name uniquely identifies the product. Other rows confirm the correct code. This is a safe and accurate correction that avoids losing a valid sales record.

**Assumption:** Product names in this dataset are unique identifiers for products (i.e., the same product name always maps to the same product code). This holds true across all other rows in the dataset.

---

#### 4. Null `qty` with Zero `actual_sales` — Removed (1 row)

**Issue:** One row (outlet: PERMATA PALEMBANG, RS) had a null `qty` and `actual_sales = 0`.

**Action:** Row was removed.

**Reason:** A transaction with no quantity and zero sales has no analytical value and cannot be corrected — there is no way to derive a meaningful sales figure without the quantity. Keeping it would introduce a zero-value record that distorts aggregations.

**Assumption:** A record with both null qty and zero actual_sales represents an incomplete or cancelled transaction with no recoverable data.

---

#### 5. Duplicate Rows — None Found

A full duplicate check was performed. No exact duplicate rows were found in the dataset.

---

## Analytics Query (Bonus)

Monthly sales per outlet — output format: **Period (YYYYMM) | Outlet Code | Outlet Name | Sales**

```sql
SELECT
    period              AS "Period (YYYYMM)",
    outlet_code         AS "Outlet Code",
    outlet_name         AS "Outlet Name",
    SUM(actual_sales)   AS "Sales"
FROM sales
GROUP BY period, outlet_code, outlet_name
ORDER BY period ASC, outlet_code ASC;
```

To run from file:
```bash
psql -U postgres -d sales_pipeline -f scripts/analytics_monthly_sales.sql
```

To export to CSV:
```sql
COPY (
    SELECT
        period          AS "Period (YYYYMM)",
        outlet_code     AS "Outlet Code",
        outlet_name     AS "Outlet Name",
        SUM(actual_sales) AS "Sales"
    FROM sales
    GROUP BY period, outlet_code, outlet_name
    ORDER BY period, outlet_code
) TO '/your/path/monthly_sales_report.csv' WITH CSV HEADER;
```

---

## Docker Setup (Bonus)

Runs the full pipeline including PostgreSQL in containers — no local database setup needed.

```bash
docker-compose up --build
```

To verify data inside the container:
```bash
docker exec -it sales_postgres psql -U postgres -d sales_pipeline
```
```sql
SELECT COUNT(*) FROM sales;   -- Expected: 88
```

---

## Additional Notes

- All data cleaning logic is documented inline in `pipeline/transform.py`
- The `period` column (YYYYMM) is derived at transform time, not stored in the source — this avoids redundancy while enabling fast period-based grouping
- The pipeline supports both full refresh (`--mode replace`) and incremental loads (`--mode append`) via command-line argument
- Migrations run automatically on each pipeline execution using `CREATE TABLE IF NOT EXISTS`, making them safe to re-run
