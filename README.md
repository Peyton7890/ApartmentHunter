# ApartmentHunter

A serverless AWS backend for tracking apartment listings and contacts. Built with API Gateway, Lambda, and PostgreSQL (RDS).

## Architecture

- **API Gateway** — REST API routes requests to the API Lambda
- **RDS (PostgreSQL)** — Private VPC-isolated database

## Project Structure

```
ApartmentHunter/
├── build_scripts/
│   └── build.py                  # Build and deploy script
├── terraform/
│   ├── main.tf                   # AWS provider and module wiring
│   ├── rds/
│   │   └── rds.tf                # VPC, subnets, security groups, RDS instance
│   └── lambdas/
│       ├── apiLambda/
│       │   ├── api.py            # Lambda handler and API logic
│       │   └── db.py             # Database connection helper
│       └── databasePopulationLambda/
│           ├── populate_database.py  # Schema creation and demo data
│           └── schema.md             # Entity relationship diagram
```

## Setup

1. Copy `.env.example` to `.env` and fill in your values:
```
AWS_TAG=ApartmentHunter
DB_NAME=apartmenthunter
DB_USERNAME=apartmenthunter
DB_PASSWORD=your_password
```

2. Build Lambda packages and deploy infrastructure:
```bash
python build_scripts/build.py --lambd   # Build Lambda packages
python build_scripts/build.py --backend # Deploy infrastructure
python build_scripts/build.py           # Build and deploy everything
```

3. The API Gateway URL is output after deployment:
```bash
python build_scripts/build.py --show
```

## Teardown

```bash
python build_scripts/build.py --destroy
```
