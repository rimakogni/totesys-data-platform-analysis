# totesys-data-platform-analysis

Extract, Transform, and Load data from a prepared source into an AWS data lake and warehouse, with infra-as-code and analytics.

## Status & Tech

- **Language:** Python
- **Infra-as-Code:** Terraform
- **AWS:** dynamodb, s3, secretsmanager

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
├── Makefile
├── README.md
├── requirements-lambda.txt
└── requirements.txt
```

## Python Dependencies

The project uses the following key dependencies (from `requirements.txt`):

```
﻿boto3==1.40.18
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

## Environment variables

Configure the following environment variables (set in Lambda or a `.env` for local runs):

- `DB_SECRET_ARN`
- `DB_SECRET_NAME`
- `DYNAMODB_NAME`
- `INGEST_BUCKET`
- `LOG_LEVEL`
- `PROCESS_BUCKET`
- `RUN_ID`
- `S3_BUCKET`


## Terraform Layout

- `terraform`
  - terraform/sns.tf — providers: —, resources: 2
  - terraform/outputs.tf — providers: —, resources: 0
  - terraform/layers.tf — providers: —, resources: 1
  - terraform/s3.tf — providers: —, resources: 12
  - terraform/cloudwatch.tf — providers: —, resources: 4
  - terraform/eventbridge.tf — providers: —, resources: 3
  - terraform/lambda.tf — providers: —, resources: 2
  - terraform/iam.tf — providers: —, resources: 13
  - terraform/provider.tf — providers: aws, resources: 0
  - terraform/dynamodb.tf — providers: —, resources: 2
  - terraform/vars.tf — providers: —, resources: 0
- `terraform_process`
  - terraform_process/main.tf — providers: aws, resources: 0
  - terraform_process/s3.tf — providers: —, resources: 5
  - terraform_process/cloudwatch.tf — providers: —, resources: 3
  - terraform_process/step_function.tf — providers: —, resources: 1
  - terraform_process/eventbridge.tf — providers: —, resources: 2
  - terraform_process/lambda.tf — providers: —, resources: 2
  - terraform_process/iam.tf — providers: —, resources: 10
  - terraform_process/vars.tf — providers: —, resources: 0
- `terraform_ingest`
  - terraform_ingest/main.tf — providers: aws, resources: 0
  - terraform_ingest/s3.tf — providers: —, resources: 5
  - terraform_ingest/cloudwatch.tf — providers: —, resources: 3
  - terraform_ingest/eventbridge.tf — providers: —, resources: 3
  - terraform_ingest/lambda.tf — providers: —, resources: 2
  - terraform_ingest/iam.tf — providers: —, resources: 9
  - terraform_ingest/dynamodb.tf — providers: —, resources: 2
  - terraform_ingest/vars.tf — providers: —, resources: 0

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
Store database credentials in **AWS Secrets Manager** and reference them via env (e.g. `DB_SECRET_ARN` or `DB_SECRET_NAME`).

### 5) Deploy infrastructure (Terraform)
```bash
cd terraform
terraform init
terraform validate
terraform plan -out tfplan
terraform apply tfplan
```

### 6) Run ETL locally (optional)
Provide required env vars and run the entrypoint module/script from `src/`.
```bash
python -m src.extract_lambda.app   # or your module of choice
```

## Architecture Overview

- **Ingestion (Raw) Zone:** Lambdas extract from the ToteSys Postgres, write immutable CSV/JSONL partitions in S3 using `ingest_date=YYYY-MM-DD/run_id=<uuid>`.
- **Processed Zone:** Transform Lambdas convert to analytics-friendly **Parquet** and remodel to star-schema (facts & dims).
- **Warehouse:** Query layer via Aurora Postgres *or* (cost‑savvy) **Athena + Glue Catalog**. Dashboards with **QuickSight**.

### Incremental ingestion
We track per-table watermarks in **DynamoDB** (`etl_marker_tracking`) storing `last_marker`, `last_run_status`, totals, and latest IDs/timestamps. On each run, queries filter by the last marker and update the Dynamo record atomically.

## Makefile targets (preview)

- `requirements`
- `venv`
- `init`
- `plan`
- `apply`
- `terraform`
- `package-layer`
- `package-ingest`
- `package-transform`

## Testing

We use `pytest` for unit tests and botocore `Stubber`/`moto` to isolate AWS calls.

```bash
pytest -q
```

For local AWS emulation you can also use `localstack` (optional).

## Example `.env`

```dotenv
DB_SECRET_ARN=
DB_SECRET_NAME=
DYNAMODB_NAME=
INGEST_BUCKET=
LOG_LEVEL=
PROCESS_BUCKET=
RUN_ID=
S3_BUCKET=
```

## Orchestration & Scheduling

- **EventBridge** rules trigger Step Functions/Lambdas (e.g., every 30 minutes).
- **Step Functions** orchestrate parallel loads per table or a single iterating Lambda.
- **CloudWatch** provides logs, metrics, and alarms (e.g., error rates, duration, throttles).

## Data Layout Conventions

S3 key pattern for raw/processed:
```
<table_name>/ingest_date=YYYY-MM-DD/run_id=<UUID>/<table_name>_<YYYYMMDDHHMMSS>.{csv|parquet}
```
Partitions (`ingest_date`, `run_id`) enable reproducibility and incremental processing.

## Code Snippets

**Marker helpers (DynamoDB):**
```python
import boto3
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("etl_marker_tracking")

def get_marker(table_name: str):
    resp = table.get_item(Key={"table_name": table_name})
    return resp.get("Item")

def update_marker(table_name: str, last_marker: str, status: bool,
                  total_length: int, latest_created_at: str, latest_id: int):
    now = datetime.utcnow().isoformat()
    table.put_item(Item={
        "table_name": table_name,
        "last_marker": last_marker,
        "last_run_status": status,
        "total_length": total_length,
        "last_updated": now,
        "latest_created_at": latest_created_at,
        "latest_id": latest_id
    })
```

## Contributing
PRs are welcome. Please run `make run-checks` (or `black`, `ruff`, `pytest`) before opening a PR.

## License
MIT (unless otherwise noted). See `LICENSE` if present.
