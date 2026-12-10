# Automated Financial & Sales ETL Pipeline

A Flask + Pandas academic data-engineering prototype. It ingests CSV/Excel sales records, validates and cleans the data, loads transactions into SQLite or PostgreSQL, and displays financial KPIs and charts.

## Features
- CSV and Excel ingestion
- Required-column checks, missing-value filtering, duplicate transaction removal
- Numeric/date conversion and clean database loading
- Revenue, profit, orders and units KPIs
- Monthly revenue/profit chart and category revenue breakdown
- Transaction table, pipeline run history and JSON API

## Local setup
Requires Python 3.11 or newer.
```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python run.py
```
Open http://127.0.0.1:5000. SQLite tables are created automatically.

Upload `data/raw_sales_data.csv` from the dashboard to test the ETL.

## Required input columns
`Transaction_ID`, `Order_Date`, `Customer_Name`, `Category`, `Product_Name`, `Sales`, `Quantity`, `Profit`.

## PostgreSQL
Create a PostgreSQL database and set `DATABASE_URL` to its connection string before starting the app. For example:
```bash
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DATABASE"
```
On Windows PowerShell:
```powershell
$env:DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DATABASE"
```

## API
- `GET /api/health`
- `GET /api/summary`
- `GET /api/monthly`
- `GET /api/categories`
- `GET /api/transactions`
- `GET /api/runs`
- `POST /api/etl/run` (multipart form field: `file`)

## Render deployment
Push this directory's contents to GitHub. Create a Render Web Service with build command `pip install -r requirements.txt` and start command `gunicorn run:app`. For persistent hosted data, attach managed PostgreSQL and configure `DATABASE_URL`. Free-instance local disk is not durable, so do not rely on SQLite for permanent hosted storage.

## Project structure
`app/` contains Flask models, ETL logic, routes, templates and static assets. `data/raw_sales_data.csv` is the sample dataset. `run.py` starts the web application and `etl_pipeline.py` runs ETL from the command line.

## Academic prototype limitations
This is a demonstration, not a production finance platform. It does not include user authentication, role-based access, scheduled orchestration, accounting-system integration, database migrations, or automated test coverage. Production deployment should add these controls, robust upload limits and monitoring.
