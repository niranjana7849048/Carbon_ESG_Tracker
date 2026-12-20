# ER Diagram

```mermaid
erDiagram
    FACILITY ||--o{ ACTIVITY_RECORD : records
    ACTIVITY_TYPE ||--o{ ACTIVITY_RECORD : categorizes
    ACTIVITY_TYPE ||--o{ EMISSION_FACTOR : has
    FACILITY ||--o{ REDUCTION_TARGET : targets
    INITIATIVE }o--o{ FACILITY : "links through InitiativeFacility"
    INITIATIVE ||--o{ INITIATIVE_FACILITY : contains
    FACILITY ||--o{ INITIATIVE_FACILITY : participates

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
        int initiative_id PK_FK
        int facility_id PK_FK
    }
```
