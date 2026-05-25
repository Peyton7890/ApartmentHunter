# Database Schema

```mermaid
erDiagram
    Apartment {
        SERIAL id
        INTEGER bedrooms
        INTEGER bathrooms
        NUMERIC rent
        BOOLEAN availability
        VARCHAR apartment_type
        BOOLEAN in_unit_laundry
        BOOLEAN off_street_parking
    }

    Contact {
        SERIAL id
        INTEGER apartment_id
        VARCHAR name
        VARCHAR email
        VARCHAR phone
        VARCHAR role
    }

    Apartment ||--o{ Contact : "has contact"
```
