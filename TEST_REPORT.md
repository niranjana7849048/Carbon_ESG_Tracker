# Test Report

## Command

```text
.\.venv\Scripts\python.exe -m pytest -q
```

## Status

Validation run completed: **27 tests passed** on Python 3.13.

The four T-SQL scripts applied successfully to a fresh local SQL Server database. Seed verification returned 5 facilities, 5 activity types, 15 activity records and 10 initiative-facility links.

The live console workflow successfully logged activity record 16, calculated `0.039000` CO2e using the 2024 factor, submitted it, verified it as a different user, and showed it in R1 under 2024 Q2. R2 and R3 also ran; R3 returned five verified source categories.

The tests cover:

- BR1: yearly factor and CO2e calculation
- BR2: verified-only report filtering
- BR3: target year validation
- BR4: self-verification rejection
- Draft → Submitted → Verified lifecycle and rejected transitions
- Activity-date quarter grouping and verified-only report criteria
- SQL service behavior, exceptions and input validation

The activity-log insert, record lookup, date-range lookup and aggregation were checked against the local MongoDB instance. See the README setup and end-to-end check steps to reproduce the live workflow.
