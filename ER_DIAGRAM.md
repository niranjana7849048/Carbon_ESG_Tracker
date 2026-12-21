# ER Diagram

## Carbon ESG Tracker Database

```mermaid
erDiagram
    FACILITY ||--o{ ACTIVITY_RECORD : "1:N records"
    ACTIVITY_TYPE ||--o{ ACTIVITY_RECORD : "1:N categorizes"
    ACTIVITY_TYPE ||--o{ EMISSION_FACTOR : "1:N has"
    FACILITY ||--o{ REDUCTION_TARGET : "1:N targets"
    INITIATIVE ||--o{ INITIATIVE_FACILITY : "1:N contains"
    FACILITY ||--o{ INITIATIVE_FACILITY : "1:N participates"

    FACILITY {
        int facility_id PK
        nvarchar name UK
        nvarchar location
        nvarchar facility_type
    }

    ACTIVITY_TYPE {
        int activity_type_id PK
        nvarchar name UK
        nvarchar unit
        nvarchar category
    }

    ACTIVITY_RECORD {
        int activity_record_id PK
        int facility_id FK
        int activity_type_id FK
        date activity_date
        decimal quantity
        decimal co2e
        nvarchar status
        nvarchar submitted_by
    }

    EMISSION_FACTOR {
        int emission_factor_id PK
        int activity_type_id FK
        int factor_year
        decimal factor_value
        nvarchar source
    }

    REDUCTION_TARGET {
        int target_id PK
        int facility_id FK
        int baseline_year
        int target_year
        decimal baseline_co2e
        decimal target_co2e
    }

    INITIATIVE {
        int initiative_id PK
        nvarchar name UK
        nvarchar description
        int start_year
        int end_year
        decimal estimated_reduction
        nvarchar status
    }

    INITIATIVE_FACILITY {
        int initiative_id PK,FK
        int facility_id PK,FK
    }
```

---

## Cardinality Legend

| Symbol | Cardinality | Description |
|--------|-------------|-------------|
| `\|\|` | 1 | Exactly one |
| `o\|` | 0..1 | Zero or one |
| `\|{` | 1..N | One or many |
| `o{` | 0..N | Zero or many |
| 1:1 | One-to-One | One record relates to one record |
| 1:N | One-to-Many | One record relates to multiple records |
| M:N | Many-to-Many | Multiple records relate to multiple records |

---

## Key Legend

| Key | Description |
|-----|-------------|
| PK | Primary Key |
| FK | Foreign Key |
| UK | Unique Key |
| PK, FK | Composite Primary Key component and Foreign Key |

---

## Relationship Legend

| Symbol | Description |
|--------|-------------|
| `--` | Identifying Relationship |
| `..` | Non-Identifying Relationship |

---

## Entity Relationship Summary

| Parent Entity | Child Entity | Cardinality | Relationship |
|---------------|--------------|-------------|--------------|
| FACILITY | ACTIVITY_RECORD | 1:N | Records |
| ACTIVITY_TYPE | ACTIVITY_RECORD | 1:N | Categorizes |
| ACTIVITY_TYPE | EMISSION_FACTOR | 1:N | Has |
| FACILITY | REDUCTION_TARGET | 1:N | Targets |
| INITIATIVE | INITIATIVE_FACILITY | 1:N | Contains |
| FACILITY | INITIATIVE_FACILITY | 1:N | Participates |
| INITIATIVE | FACILITY | M:N | Linked through INITIATIVE_FACILITY |

---

## Notes

1. **FACILITY** stores information about facilities and their locations.

2. **ACTIVITY_TYPE** defines different types of activities and their measurement units.

3. **ACTIVITY_RECORD** stores activity data and corresponding CO2 equivalent emissions.

4. **EMISSION_FACTOR** stores emission factors associated with activity types.

5. **REDUCTION_TARGET** defines emission reduction targets for facilities.

6. **INITIATIVE** stores sustainability initiatives and their estimated emission reductions.

7. **INITIATIVE_FACILITY** is a junction table implementing the many-to-many relationship between INITIATIVE and FACILITY.

8. The combination of `initiative_id` and `facility_id` forms the composite primary key of INITIATIVE_FACILITY.