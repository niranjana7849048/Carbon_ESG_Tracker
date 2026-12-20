# Carbon Footprint and ESG Reporting Tracker

## Overview

This Python 3.13 console application implements the complete Carbon Footprint and ESG Reporting Tracker capstone. It uses Microsoft SQL Server with T-SQL and MongoDB for the activity log.

## Technology

- Python 3.13
- pyodbc
- pymongo
- SQL Server 2022
- MongoDB 7
- pytest

## Assumptions

- SQL Server is available on `localhost:1433`, database `CarbonESG`.
- MongoDB is available on `mongodb://localhost:27017`, database `carbon_esg_activity`.
- Credentials and database settings are local-only in `db.properties`; use the example file as a template.
- The SQL scripts create and seed data in a separate `CarbonESG` database.
- `Decimal` is used for quantities, factors, emissions and target values.
- Reports include only records in `Verified` status.
- Database availability is a deployment prerequisite; the unit suite is designed to run without live database services.

## Setup

### Option 1: Docker

```powershell
# Set a strong local-only password (use the same value in db.properties).
$env:MSSQL_SA_PASSWORD = "Choose-A-Strong-Local-Password!"
# If MongoDB is already running on localhost:27017, start only SQL Server:
docker compose up -d sqlserver
# Otherwise use: docker compose up -d
if (-not (Test-Path db.properties)) { Copy-Item db.properties.example db.properties }
py -3.13 -m pip install -r requirements.txt
```

Edit `db.properties` and set `sql.password` to the same value used for `MSSQL_SA_PASSWORD`. The local settings file is ignored by Git. Install the Microsoft ODBC Driver 18 for SQL Server on Windows if it is not already present.

Connect to `localhost,1433` in SQL Server Management Studio using SQL authentication (`sa` and your local password). Run the database scripts in this order:

1. `sql/01_create_tables.sql`
2. `sql/02_sample_data.sql`
3. `sql/03_reports.sql`
4. `sql/04_transaction.sql`

Run the scripts once against a fresh database. They create the schema and sample records.

### Run

```powershell
py -3.13 run_app.py
```

For an end-to-end lifecycle check in the console:

1. Choose **4** to log an activity with a calendar date, facility/type IDs, quantity and submitter.
2. Choose **5** and enter that activity ID and the same submitter to submit it.
3. Choose **8** and verify with a different person's name.
4. Choose **9** to see verified facility emissions grouped by the activity date's year and quarter.
5. Choose **12** to search the MongoDB activity log by record ID or date range and view operation counts.

## Tests

```powershell
py -3.13 -m pytest -q
```

The suite contains 27 tests. Service-level tests exercise factor-year selection, log/submit/verify transitions, business-rule failures, SQL report criteria and input validation without needing database services.

## MongoDB Activity Log

Every successful service operation calls `ActivityLogDAO.insert`. Documents contain:

- `operation_name`
- `record_id`
- `performer`
- `date_time`
- `details`

The menu also supports finding documents by record ID and date range and counts documents by operation type.

## Sprint Evidence

Sprint evidence and tag names are recorded in `sprint_evidence.md`.

## AI Assistance

AI assistance was used to generate and verify the project structure and implementation. The submitter should explain each class and operation before the final demo.
