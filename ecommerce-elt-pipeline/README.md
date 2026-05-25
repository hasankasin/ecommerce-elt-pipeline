# E-commerce ELT Pipeline

> Building a production-quality ELT (Extract, Load, Transform) pipeline that ingests raw e-commerce data from multiple sources, loads it into PostgreSQL, and transforms it into clean analytical tables using dbt.

![Architecture](docs/images/architecture.png)

---

## What This Project Demonstrates

This is a complete end-to-end data engineering project that mirrors what a real analytics engineering team would build at a mid-sized e-commerce company. It demonstrates:

- **Multi-source ingestion** — handling CSV and JSON files with different schemas
- **Idempotent loading** — safely re-runnable without duplicating data
- **The medallion architecture** — raw → staging → marts pattern
- **dbt for transformations** — modular SQL with tests and documentation
- **Data quality testing** — uniqueness, referential integrity, business rules
- **Docker Compose for local development** — one command starts everything
- **CI/CD with GitHub Actions** — tests run on every push

## The Business Problem

Imagine a mid-sized e-commerce company that has data scattered across multiple systems:

- **Orders** are exported daily as CSV from the OMS (Order Management System)
- **Products** come from a product info API as JSON
- **Customers** are exported from the CRM as CSV
- **Web events** (page views, clicks) stream out as JSON from the analytics platform

The analytics team needs clean, reliable tables they can query in their BI tool: "How much revenue did each customer segment generate last month?" "What's the average time from cart-add to purchase?" "Which products have the highest return rate?"

Without a proper data pipeline, every analyst writes their own ad-hoc joins and gets different numbers. With this pipeline, **everyone queries the same well-defined tables**.

## Why ELT (not ETL)?

This pipeline follows the **ELT pattern** rather than traditional ETL:

- **Extract** raw data from sources
- **Load** it into the warehouse as-is (raw tables)
- **Transform** with SQL inside the warehouse using dbt

Why ELT wins for modern data work:

1. **Raw data is preserved** — you can re-transform if business logic changes
2. **SQL is a universal skill** — analysts can read and contribute
3. **The warehouse is powerful** — Postgres/BigQuery/Snowflake do transforms faster than Python
4. **Debugging is easier** — you can query intermediate results
5. **dbt makes it production-grade** — tests, docs, lineage built in

## Tool Selection — Why Each Choice

This is the core of any data engineering project. Here's why each tool is in the stack:

### Python — Ingestion Layer

**Why:** Python is the universal language of data engineering. Every data tool has a Python SDK. The ingestion code uses:
- `pandas` for CSV handling and basic transformations
- `requests` for hypothetical API calls
- `psycopg2` for PostgreSQL connections
- `python-dotenv` for environment variable management

**Why not Airbyte/Fivetran?** For production at scale, yes — use them. But for learning ELT fundamentals, writing the ingestion in Python teaches you what those tools do under the hood. Our `ingest.py` is ~150 lines and does exactly what you need.

### PostgreSQL — Storage Layer

**Why:** PostgreSQL is the most-used open source relational database in the world. It's:
- Free and runs anywhere
- Has excellent dbt adapter support
- Performant enough for medium-scale analytics (millions of rows)
- A good stand-in for production warehouses (Snowflake, BigQuery, Redshift) — same SQL, same dbt patterns

**Why not BigQuery/Snowflake for the demo?** Both cost money and require cloud accounts. Postgres runs locally in Docker. The SQL we write is portable — to run this on BigQuery, you'd change the dbt profile and a few SQL functions.

### dbt — Transformation Layer

**Why dbt is the right choice** is covered in detail in [the dbt deep dive article](https://data-engineering-notes.netlify.app/articles/dbt.html). The short version:

- **Version-controlled SQL** — every transformation is in git
- **Tests as first-class citizens** — schema tests + custom assertions
- **Automatic documentation** — `dbt docs generate` produces a browsable site
- **Dependency management** — `ref()` builds the DAG automatically
- **Incremental models** — fast updates without full rebuilds

Without dbt, this project would be a folder of `.sql` files run in some order. With dbt, it's an engineered system.

### Docker Compose — Local Development

**Why:** One command (`docker compose up`) starts:
- A Postgres instance
- The Python ingestion environment
- A pgAdmin web UI for inspection

Anyone can clone this repo, run that command, and have an identical environment to mine. No "works on my machine" problems.

### GitHub Actions — CI/CD

Every push runs:
1. Python linting (`ruff`)
2. dbt parsing (`dbt parse`) to catch syntax errors
3. dbt model tests on a sample dataset

Catches broken changes before they hit main.

## Architecture Walkthrough

![Architecture](docs/images/architecture.png)

The pipeline has four layers:

### Layer 1: Sources

Raw files in `data/`:
- `orders.csv` — 10,000 orders with `order_id`, `customer_id`, `created_at`, `total_amount`, `status`
- `products.json` — 200 products with nested category data
- `customers.csv` — 1,500 customers with name, email, country, signup date
- `web_events.json` — 50,000 page view / click events

In production, these would come from S3, an API, or a CDC tool. For this project, they're committed to the repo for reproducibility.

### Layer 2: Ingestion (Python)

`ingestion/ingest.py` does:
- Reads each source file
- Validates required columns exist
- Casts types where needed
- Loads into PostgreSQL `raw` schema with `to_sql(if_exists='replace')`

This is intentionally simple. Real ingestion would have:
- Incremental loads (only new data)
- Idempotency via merge/upsert
- Schema evolution handling
- Retry logic and dead letter queues

For learning ELT, this is enough. The dbt layer is where the engineering rigor goes.

### Layer 3: Raw Schema (Postgres)

After ingestion, you have four raw tables:
```sql
raw.orders        -- 10,000 rows
raw.products      -- 200 rows
raw.customers     -- 1,500 rows
raw.web_events    -- 50,000 rows
```

These are the unmodified truth. dbt transforms them; nothing else writes here.

### Layer 4: dbt Models

The dbt project has two layers, following the standard pattern:

**Staging (`stg_*`)** — Light cleanup. One staging model per source table.
- Type casting (text → timestamp, etc.)
- Column renaming (e.g., `created_at` → `ordered_at`)
- Null filtering on join keys
- Materialized as views (cheap, always fresh)

**Marts (`fct_*`, `dim_*`)** — Business logic and joins.
- `dim_customers` — one row per customer with derived fields (lifetime spend, signup cohort)
- `fct_orders` — one row per order, joined with customer attributes
- `daily_revenue` — aggregated by day for dashboards

Materialized as tables. Full refresh on each run (acceptable at this scale).

## Project Layout

```
ecommerce-elt-pipeline/
├── README.md                    ← This file
├── docker-compose.yml           ← Postgres + pgAdmin + Python container
├── .env.example                 ← Environment variables template
├── data/                        ← Source data files
│   ├── orders.csv
│   ├── products.json
│   ├── customers.csv
│   └── web_events.json
├── ingestion/
│   ├── ingest.py                ← Main ingestion script
│   ├── requirements.txt
│   └── utils.py                 ← DB connection helpers
├── dbt_project/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   ├── models/
│   │   ├── staging/
│   │   │   ├── stg_orders.sql
│   │   │   ├── stg_products.sql
│   │   │   ├── stg_customers.sql
│   │   │   ├── stg_web_events.sql
│   │   │   ├── sources.yml      ← Source declarations
│   │   │   └── schema.yml       ← Tests for staging models
│   │   └── marts/
│   │       ├── dim_customers.sql
│   │       ├── fct_orders.sql
│   │       ├── daily_revenue.sql
│   │       └── schema.yml       ← Tests for marts
│   └── tests/
│       └── revenue_consistency.sql   ← Custom test
├── tests/
│   └── test_ingestion.py        ← Python unit tests
└── docs/
    └── images/
        └── architecture.png
```

## How to Run It

### Prerequisites
- Docker and Docker Compose installed
- About 2 GB of free RAM

### Step 1 — Clone and Configure
```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-elt-pipeline.git
cd ecommerce-elt-pipeline
cp .env.example .env
# Edit .env if you want to change default ports/passwords
```

### Step 2 — Start the Stack
```bash
docker compose up -d
```
This starts:
- PostgreSQL on `localhost:5432` (user/password in `.env`)
- pgAdmin on `localhost:5050` for browsing tables

### Step 3 — Run Ingestion
```bash
docker compose exec ingestion python ingest.py
```
Output:
```
[2026-05-23 10:30:01] Loading orders.csv → raw.orders
[2026-05-23 10:30:02] Loaded 10000 rows
[2026-05-23 10:30:02] Loading products.json → raw.products
[2026-05-23 10:30:03] Loaded 200 rows
[2026-05-23 10:30:03] Loading customers.csv → raw.customers
[2026-05-23 10:30:04] Loaded 1500 rows
[2026-05-23 10:30:04] Loading web_events.json → raw.web_events
[2026-05-23 10:30:08] Loaded 50000 rows
[2026-05-23 10:30:08] Ingestion complete.
```

### Step 4 — Run dbt
```bash
docker compose exec ingestion bash -c "cd dbt_project && dbt run"
docker compose exec ingestion bash -c "cd dbt_project && dbt test"
```
Expected output:
```
Running with dbt=1.7.0
Found 7 models, 23 tests, 0 snapshots, 0 analyses

1 of 7 START sql view model dbt.stg_orders ............ [RUN]
1 of 7 OK created sql view model dbt.stg_orders ....... [CREATE VIEW]
...
Completed successfully. PASS=7 WARN=0 ERROR=0 SKIP=0 TOTAL=7
```

### Step 5 — Explore
Open pgAdmin at `localhost:5050` (login: `admin@admin.com` / `admin`).
Query the marts:
```sql
SELECT * FROM marts.daily_revenue ORDER BY order_date DESC LIMIT 10;

SELECT country, COUNT(*) AS customers, SUM(lifetime_spend) AS revenue
FROM marts.dim_customers
GROUP BY country
ORDER BY revenue DESC;
```

## Sample Queries the Pipeline Enables

Once the marts are built, here are analytical questions any analyst can answer with a single query:

**1. Daily revenue trend**
```sql
SELECT order_date, total_revenue, n_orders, avg_order_value
FROM marts.daily_revenue
WHERE order_date >= CURRENT_DATE - INTERVAL '30 days'
ORDER BY order_date;
```

**2. Top customers by lifetime value**
```sql
SELECT customer_id, name, country, n_orders, lifetime_spend
FROM marts.dim_customers
WHERE n_orders >= 5
ORDER BY lifetime_spend DESC
LIMIT 50;
```

**3. Revenue by signup cohort**
```sql
SELECT
    signup_month,
    COUNT(*) AS customers_in_cohort,
    SUM(lifetime_spend) AS cohort_revenue,
    AVG(lifetime_spend) AS avg_per_customer
FROM marts.dim_customers
GROUP BY signup_month
ORDER BY signup_month;
```

## The dbt Tests

Tests catch broken data before it reaches dashboards. This project includes:

**Schema tests** (built-in dbt tests):
- `unique` on every primary key
- `not_null` on critical columns
- `accepted_values` on `status` (must be one of: pending, shipped, delivered, cancelled)
- `relationships` on foreign keys (every `order.customer_id` must exist in `dim_customers`)

**Custom test** (`tests/revenue_consistency.sql`):
- Validates that `SUM(daily_revenue)` equals `SUM(fct_orders.amount)` — catches double-counting bugs

Total: **23 tests**. Every dbt run validates the entire pipeline.

## What Would Be Different in Production

This project is a learning artifact. In real production, you'd add:

- **Incremental loading** — only process new rows since last run
- **Airflow orchestration** — schedule, monitor, retry the pipeline (see [my Airflow project](https://github.com/YOUR_USERNAME/airflow-data-warehouse))
- **A cloud warehouse** — Postgres works at 10k rows; for 10M+ use BigQuery/Snowflake
- **Secret management** — credentials in AWS Secrets Manager or similar
- **Monitoring** — DataDog/Grafana for pipeline health
- **CI for dbt** — Slim CI that only rebuilds changed models
- **Source freshness checks** — alert if data hasn't arrived

But the patterns demonstrated here scale up. The dbt models look the same on BigQuery. The Python is the same. The architecture is the same.

## Related Articles

These data engineering articles deep-dive into the concepts used here:

- [ETL vs ELT](https://data-engineering-notes.netlify.app/articles/etl.html) — the foundational pattern
- [dbt Deep Dive](https://data-engineering-notes.netlify.app/articles/dbt.html) — everything about dbt
- [Data Quality](https://data-engineering-notes.netlify.app/articles/data-quality.html) — testing patterns
- [Docker](https://data-engineering-notes.netlify.app/articles/docker.html) — containerization

## License

MIT — feel free to use this as a starting point for your own projects.

---

**Built by [Hasan](https://github.com/YOUR_USERNAME) · Part of a 5-project end-to-end data engineering portfolio.**
