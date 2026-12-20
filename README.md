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
- Credentials and database settings are placeholders in `db.properties` and must be replaced locally.
- The SQL scripts create and seed data in a separate `CarbonESG` database.
- `Decimal` is used for quantities, factors, emissions and target values.
- Reports include only records in `Verified` status.
- Database availability is a deployment prerequisite; the unit suite is designed to run without live database services.

## Setup

### Option 1: Docker

```powershell
docker compose up -d
python -m pip install -r requirements.txt
```

Copy `db.properties.example` to `db.properties` and edit the local SQL Server password or host. The local `db.properties` is ignored by Git.

Create the database objects in this order with SQL Server Management Studio or `sqlcmd`:

1. `sql/01_create_tables.sql`
2. `sql/02_sample_data.sql`
3. `sql/03_reports.sql`
4. `sql/04_transaction.sql`

### Run

```powershell
python run_app.py
```

## Tests

```powershell
python -m pytest
```

The suite contains 19 tests for entity state, BR1-BR4 scenarios, lifecycle, calculation, reports, exceptions and validation.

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
