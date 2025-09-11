# totesys-data-platform-analysis

Extract, Transform, and Load data from a prepared source into an AWS data lake and warehouse, with infrastructure as code and analytics.

## Status & Tech

- **Language:** Python
- **Infrastructure as Code:** Terraform
- **AWS:** DynamoDB, S3, Secrets Manager (plus orchestration with EventBridge / Step Functions; CloudWatch Logs/Alarms; SNS)

## Design
![ToteSys Service Processing Diagram](diagram/ToteSys_service_diagram.png)

## Repository Structure

```text
totesys-data-platform-analysis/
├── src/
│   ├── common/
│   │   ├── __pycache__/
│   │   │   ├── __init__.cpython-313.pyc
│   │   │   ├── read_s3.cpython-313.pyc
│   │   │   ├── secrets.cpython-313.pyc
│   │   │   └── upload_s3.cpython-313.pyc
│   │   ├── json/
│   │   │   └── currency_names.json
│   │   ├── __init__.py
│   │   ├── db.py
│   │   ├── filter_dates.py
│   │   ├── get_currency.py
│   │   ├── load_data.py
│   │   ├── marker.py
│   │   ├── read_s3.py
│   │   ├── schema.py
│   │   ├── schema_warehouse.py
│   │   ├── secrets.py
│   │   ├── split.py
│   │   ├── transform.py
│   │   ├── trigger_functions.py
│   │   ├── update_table.py
│   │   ├── upload_parquet.py
│   │   ├── upload_s3.py
│   │   └── utils.py
│   ├── ingest_lambda/
│   │   ├── app.py
│   │   ├── ingest_dimension_tables_lambda.py
│   │   ├── ingest_load_sales_order_lambda.py
│   │   ├── ingest_payment_lambda.py
│   │   └── ingest_purchase_order_lambda.py
│   ├── transform_lambda/
│   │   ├── __pycache__/
│   │   │   └── app.cpython-313.pyc
│   │   ├── app.py
│   │   ├── test.py
│   │   └── transform-lambda.py
│   └── warehouse_lambda/
│       └── app.py
├── terraform/
│   ├── cloudwatch.tf
│   ├── dynamodb.tf
│   ├── eventbridge.tf
│   ├── iam.tf
│   ├── lambda.tf
│   ├── layers.tf
│   ├── outputs.tf
│   ├── provider.tf
│   ├── requirements-lambda.txt
│   ├── s3.tf
│   ├── sns.tf
│   ├── terraform.tfvars
│   └── vars.tf
├── terraform_ingest/
│   ├── cloudwatch.tf
│   ├── dynamodb.tf
│   ├── eventbridge.tf
│   ├── iam.tf
│   ├── ingest_lambda_lib.sh
│   ├── ingest_lambda_package.zip
│   ├── lambda.tf
│   ├── lambda_layer.zip
│   ├── main.tf
│   ├── s3.tf
│   ├── secrets.tf
│   └── vars.tf
├── terraform_process/
│   ├── cloudwatch.tf
│   ├── eventbridge.tf
│   ├── iam.tf
│   ├── lambda.tf
│   ├── lambda_layer.zip
│   ├── main.tf
│   ├── process_lambda_lib.sh
│   ├── process_lambda_package.zip
│   ├── s3.tf
│   ├── step_function.tf
│   └── vars.tf
├── tests/
│   ├── __pycache__/
│   │   ├── test_process_app.cpython-313-pytest-8.4.1.pyc
│   │   ├── test_read_s3.cpython-313-pytest-8.4.1.pyc
│   │   └── test_upload_s3.cpython-313-pytest-8.4.1.pyc
│   ├── test_con_dt_warehouse.py
│   ├── test_filter_dates.py
│   ├── test_ingest.py
│   ├── test_ingest_payment_lambda.py
│   ├── test_load_data.py
│   ├── test_load_payment.py
│   ├── test_load_purchase_order.py
│   ├── test_load_sales_order.py
│   ├── test_load_transaction.py
│   ├── test_marker.py
│   ├── test_process_app.py
│   ├── test_read_s3.py
│   ├── test_schema_warehouse.py
│   ├── test_transform.py
│   ├── test_update_table.py
│   └── test_upload_s3.py
├── README.md
├── requirements-lambda.txt
└── requirements.txt
```

## Python Dependencies

The project uses the following key dependencies (from `requirements.txt`):

```
boto3==1.40.18
botocore==1.40.18
certifi==2025.8.3
cffi==1.17.1
charset-normalizer==3.4.3
colorama==0.4.6
cryptography==45.0.6
dotenv==0.9.9
idna==3.10
iniconfig==2.1.0
Jinja2==3.1.6
jmespath==1.0.1
MarkupSafe==3.0.2
moto==5.1.11
numpy==2.3.2
packaging==25.0
pandas==2.3.2
pluggy==1.6.0
psycopg2-binary==2.9.10
pycparser==2.22
Pygments==2.19.2
PyMySQL==1.1.2
pytest==8.4.1
python-dateutil==2.9.0.post0
python-dotenv==1.1.1
pytz==2025.2
PyYAML==6.0.2
requests==2.32.5
responses==0.25.8
s3transfer==0.13.1
... (truncated)
```

## Environment Variables

Configure the following variables (in the Lambdas or a local `.env`):

- `AWS_REGION` (e.g., `eu-west-2`)
- `DB_SECRET_ARN` / `DB_SECRET_NAME` (source DB credentials)
- `WH_SECRET_NAME` (warehouse credentials, if applicable)
- `DYNAMODB_NAME` (marker table, e.g., `etl_marker_tracking`)
- `S3_BUCKET` / `INGEST_BUCKET` (raw)
- `PROCESS_BUCKET` / `PROCESSED_BUCKET` (processed)
- `RUN_ID` (optional, traceability)
- `LOG_LEVEL` (`INFO`/`DEBUG`)

> Note: some paths use `PROCESS_BUCKET` and others `PROCESSED_BUCKET`. Keep them consistent.

## Terraform Layout

- `terraform/` — **shared base**: S3 (raw/processed), DynamoDB (markers), IAM roles/policies, CloudWatch Logs/Alarms, SNS, dependency layer, EventBridge rules, and S3 notifications → Transform.
- `terraform_ingest/` — **ingestion** stack (specific Lambdas + related permissions/resources).
- `terraform_process/` — **processing** stack (Transform + Step Functions + wiring).

## Getting Started

### 1) Create and activate a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Set up AWS credentials
Use an AWS named profile with least-privileged IAM access. For local runs:
```bash
export AWS_PROFILE=default
export AWS_REGION=eu-west-2
aws sts get-caller-identity
```

### 4) Configure secrets
Store database credentials in **AWS Secrets Manager** and reference them via env (e.g., `DB_SECRET_ARN` or `DB_SECRET_NAME`).

### 5) Deploy infrastructure (Terraform)
```bash
# 1) INGEST: package and deploy
cd terraform_ingest
chmod +x ./ingest_lambda_lib.sh
./ingest_lambda_lib.sh        # creates lambda_layer.zip and ingest_lambda_package.zip
terraform init
terraform apply -auto-approve
cd -

# 2) PROCESS: package and deploy
cd terraform_process
chmod +x ./process_lambda_lib.sh
./process_lambda_lib.sh       # creates lambda_layer.zip and process_lambda_package.zip
terraform init
terraform apply -auto-approve
cd -

# 3) WAREHOUSE: package and deploy
cd terraform_warehouse
chmod +x ./warehouse_lambda_lib.sh
./warehouse_lambda_lib.sh     # creates lambda_layer.zip and warehouse_lambda_package.zip (as per your script)
terraform init
terraform apply -auto-approve
cd -
```

## Architecture Overview

- **Ingestion (Raw) Zone:** Lambdas extract from ToteSys (Postgres) and write partitioned CSV/JSONL to S3 using `ingest_date=YYYY-MM-DD/run_id=<uuid>`.
- **Processed Zone:** Transform Lambdas convert to **Parquet** and remodel into a star schema (facts & dims).
- **Warehouse:** Final query/load layer with RDS Postgres.

### Incremental Ingestion
Per-table watermarks are stored in **DynamoDB** (`etl_marker_tracking`) with `last_marker`, `last_run_status`, totals, and latest IDs/timestamps. Each run filters by the last marker and updates the control record atomically.

## Testing

We use `pytest` for unit tests.

## Example `.env`

```dotenv
AWS_REGION=eu-west-2
DB_SECRET_ARN=
DB_SECRET_NAME=
WH_SECRET_NAME=warehouse_secret
DYNAMODB_NAME=etl_marker_tracking
S3_BUCKET=totesys-raw
INGEST_BUCKET=totesys-raw
PROCESS_BUCKET=totesys-processed
PROCESSED_BUCKET=totesys-processed
LOG_LEVEL=INFO
```

## Orchestration & Scheduling

- **EventBridge** schedules the **ingest** Lambda (default every 5 minutes).
- **S3 Notification** triggers **transform** on new object creation.
- **Step Functions** orchestrates per-table loads or chains `Ingest → Transform → Warehouse`.
- **CloudWatch** provides logs, metrics, and alarms (Lambda errors, duration, throttles).

## Data Layout Conventions

S3 key pattern for raw/processed:
```
<table_name>/ingest_date=YYYY-MM-DD/run_id=<UUID>/<table_name>_<YYYYMMDDHHMMSS>.{csv|parquet}
```
**Examples**
- Raw (CSV): `payment/ingest_date=2025-09-10/run_id=6a30ee59-161d-4845-bd91-c86d58b12797/payment_20250910101103.csv`
- Processed (Parquet): `dim_staff/ingest_date=2025-09-10/run_id=203371fd-.../part-0000.parquet`

## Warehouse Schema (tables & PKs)

**Dimensions**
- `dim_date (date_id)`
- `dim_staff (staff_id)`
- `dim_location (location_id)`
- `dim_design (design_id)`
- `dim_currency (currency_id)`
- `dim_transaction (transaction_id)`
- `dim_payment_type (payment_type_id)`
- `dim_counterparty (counterparty_id)`

**Facts**
- `fact_sales_order` (FKs: `staff_id`, `counterparty_id`, `currency_id`, `design_id`; `created_*`/`last_updated_*` → `dim_date`)
- `fact_purchase_order` (similar FKs)
- `fact_payment` (FKs `transaction_id`, `counterparty_id`, `currency_id`; dates → `dim_date`)

> See `src/common/schema_warehouse.py` for full DDL/FKs. Dimensions are auto-created if missing (`check_create_dim_tables`).

## Transform → Warehouse Contract

**Warehouse Lambda** expects an event with the S3 paths produced by **Transform**:

```json
{
  "dim_staff":        { "file_name": "dim_staff/ingest_date=2025-09-10/run_id=UUID/part-0000.parquet" },
  "dim_currency":     { "file_name": "dim_currency/ingest_date=2025-09-10/run_id=UUID/part-0000.parquet" },
  "fact_sales_order": { "file_name": "fact_sales_order/ingest_date=2025-09-10/run_id=UUID/part-0000.parquet" }
}
```

## Security, Access & Secrets

- **Secrets Manager** — recommended secret shape:
```json
{
  "user": "postgres",
  "password": "******",
  "host": "db.example.rds.amazonaws.com",
  "port": 5432,
  "database": "totesys"
}
```
- **Security Groups** — restrict **5432** to your IP (/32) or a trusted CIDR (avoid `0.0.0.0/0` in production).
- **Least Privilege** — Lambda IAM: Logs, Secrets read, DynamoDB RW, S3 RW.

## License
MIT (unless otherwise noted). See `LICENSE` if present.
