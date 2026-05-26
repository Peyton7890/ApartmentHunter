# Database Schema

```mermaid
erDiagram
    Apartment {
        SERIAL id PK
        INTEGER bedrooms
        INTEGER bathrooms
        NUMERIC rent
        BOOLEAN availability
        VARCHAR apartment_type
        BOOLEAN in_unit_laundry
        BOOLEAN off_street_parking
    }

    Contact {
        SERIAL id PK
        INTEGER apartment_id FK
        VARCHAR name
        VARCHAR email
        VARCHAR phone
        VARCHAR role
    }

    Application {
        SERIAL id PK
        INTEGER apartment_id FK
        VARCHAR status
        TIMESTAMP submitted_at
        TEXT notes
    }

    Apartment ||--o{ Contact : "has contact"
    Apartment ||--o{ Application : "has application"
```
