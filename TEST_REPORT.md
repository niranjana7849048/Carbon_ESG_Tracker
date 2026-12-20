# Test Report

## Command

```text
python -m pytest
```

## Status

Validation run completed: **27 tests passed** (latest local run).

The tests cover:

- BR1: yearly factor and CO2e calculation
- BR2: verified-only report filtering
- BR3: target year validation
- BR4: self-verification rejection
- Draft → Submitted → Verified lifecycle and rejected transitions
- Activity-date quarter grouping and verified-only report criteria
- SQL service behavior, exceptions and input validation

The activity-log insert, record lookup, date-range lookup and aggregation were checked against the local MongoDB instance. SQL Server integration remains unverified because no server is listening on `localhost:1433`. See the README setup and end-to-end check steps.
