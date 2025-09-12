# totesys-data-platform-analysis

Extract, Transform, and Load data from a prepared source into an AWS data lake and warehouse, with infrastructure as code and analytics.

## Status & Tech

- **Language:** Python
- **Infrastructure as Code:** Terraform
- **AWS:** DynamoDB, S3, Secrets Manager (plus orchestration with EventBridge / Step Functions; CloudWatch Logs/Alarms; SNS)

## Requirement
![Requirement Diagram](diagram/Design_Architecture.png)

- input database architecture: [here](https://dbdiagram.io/d/6332fecf7b3d2034ffcaaa92)
- required architecture: [here](https://dbdiagram.io/d/63a19c5399cb1f3b55a27eca)

## Design
![ToteSys Service Processing Diagram](diagram/ToteSys_service_diagram.png)

## Design Features:
 ### Secure and Modular Setup
- **Secure Database Connection:** Database credentials and connection strings are securely stored and managed using AWS Secrets Manager. Retrieval is handled at runtime, ensuring no sensitive data is hardcoded or exposed.

- **Terraform-Driven Modular Deployment:** Infrastructure-as-code (IaC) via Terraform supports the ability to independently reset or redeploy each zone (Ingestion, Processing, Configuration) without affecting the entire pipeline.

 ### Incremental and Efficient Data Handling
 **Ingestion Zone - Delta Data Only:**
 - Only new or updated files are ingested, avoiding full reprocessing of historical data.
 - Ensures optimized resource usage and reduced processing time.
 - Incremental ingestion with markers in DynamoDB
   
 **Process Zone - Expandable Schema:**
 - The schema is defined centrally in a schema.py file.
 - Automatically adapts to new tables and relationships when the schema is updated, requiring no manual code changes to ingest new table structures.
   
 **Configuration/Warehouse Zone - Consistency & Idempotent**
 - Automatically creates new tables in the data warehouse if they do not exist.
 - Updates existing tables and inserts new data based on delta detection.
 - Ensures schema consistency and idempotent operations - prevent duplicates and support retries.
 
 ### Event-Driven, Scalable Orchestration
 **Step Function Pipeline - Event Schedule & Pipeline**
 - A single AWS Step Function orchestrates the entire pipeline: Ingestion → Processing → Configuration.
 - Step is triggered via EventBridge on a 20-minute schedule, with the option to enable/disable the trigger dynamically.
 
 **Update-Aware Execution - Scalability & Efficiency**
 - Each execution only processes new or modified data, ensuring scalability and efficiency.
 
 ### Logging, Observability, and Manual Control
 **Structured Lambda Outputs - Structured & Easy for Tracking & Reprocessing**
 - Each Lambda function returns structured metadata, including:
   - Number of new/updated records processed.
   - Data source paths or identifiers.
 - Enables manual retrieval and reprocessing of specific data slices if needed.
   
 **Comprehensive Logging - Tracking Process History & Debugging**
 - Detailed logs per Lambda and support function allow:
   - End-to-end traceability via AWS CloudWatch.
   - Easy debugging and root cause analysis.
   - Historical process audit for compliance and validation.

## Repository Structure

```text
totesys-data-platform-analysis/
├── src/
│   ├── common/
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
│   ├── transform_lambda/
│   │   ├── app.py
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
│   ├── lambda.tf
│   ├── main.tf
│   ├── s3.tf
│   ├── secrets.tf
│   └── vars.tf
├── terraform_process/
│   ├── cloudwatch.tf
│   ├── eventbridge.tf
│   ├── iam.tf
│   ├── lambda.tf
│   ├── main.tf
│   ├── process_lambda_lib.sh
│   ├── s3.tf
│   ├── step_function.tf
│   └── vars.tf
├── terraform_warehouse/
│   ├── db.tf
│   ├── iam.tf
│   ├── lambda.tf
│   ├── main.tf
│   ├── warehouse_lambda_lib.sh
│   ├── s3.tf
│   ├── secrets.tf
│   ├── step_function.tf
│   ├── vpc.tf
│   └── vars.tf
├── tests/
│   ├── test_con_dt_warehouse.py
│   ├── test_filter_dates.py
│   ├── test_ingest_payment_lambda.py
│   ├── test_load_payment.py
│   ├── test_load_purchase_order.py
│   ├── test_marker.py
│   ├── test_process_app.py
│   ├── test_read_s3.py
│   ├── test_schema_warehouse.py
│   ├── test_transform.py
│   ├── test_update_table.py
│   └── test_upload_s3.py
├── visualisation.ipynb
├── README.md
├── Makefile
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
- `terraform_ingest/` — **ingestion** stack (Ingest Lambdas + related permissions/resources + DynamoBD (markers) + Eventbridge).
- `terraform_process/` — **processing** stack (Process Lambda + Step Functions + wiring).
- `terraform_warehouse/` — **configuring** stack (Warehouse Lambda + Update Step Functions + RDS Database).

> Note: terraform/ contains the complete building blocks; terraform_ingest/, terraform_process/, terraform_warehouse/ are for each step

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
# 1.1) Preparation:
# 1.1.1) manually create a bucket in s3 & replace backend "s3": bucket = "totesys-data-platform-ingest"
# 1.1.2) in vars.tf give an unique s3 bucket name for storing ingest data (default = "totesys-raw")
# 1.1.3) in s3.tf give an unique name for storing ingest-lambda ("totesys-lambda-deployments") and the lambda_layer ("totesys-lambda-deployment-dependencies") zips
# 1.1.4) create a secret in secret manager for the given input data source
# 1.2) Packaging:
cd terraform_ingest
chmod +x ./ingest_lambda_lib.sh
./ingest_lambda_lib.sh        # creates lambda_layer.zip and ingest_lambda_package.zip
# 1.3) Deployment:
terraform init
terraform apply -auto-approve
cd -

# 2) PROCESS: package and deploy
# 2.1) Preparation:
# 2.1.1) manually create a bucket in s3 & replace backend "s3": bucket = "totesys-data-platform-process"
# 2.1.2) in vars.tf give an unique s3 bucket name for storing processed data (default = "totesys-process")
# 2.1.3) in vars.tf ensure s3 bucket name for retrieving ingest data (default = "totesys-raw")
# 2.1.4) in s3.tf give an unique name for storing process-lambda ("totesys-lambda-deployments-process") and the lambda_layer ("totesys-lambda-deployment-dependencies-process") zips
# 2.2) Packaging:
cd terraform_process
chmod +x ./process_lambda_lib.sh
./process_lambda_lib.sh       # creates lambda_layer.zip and process_lambda_package.zip
# 2.3) Deployment:
terraform init
terraform apply -auto-approve
cd -

# 3) WAREHOUSE: package and deploy
# 3.1) Preparation:
# 3.1.1) manually create a bucket in s3 & replace backend "s3": bucket = "totesys-data-platform-warehouse"
# 3.1.2) navigate to AWS Console Step-Function and take a copy of arn from the step function created in step2 and replace the import id in main.tf (id = "arn:aws:states:eu-west-2:******:stateMachine:totesys-step-function") - this will allow terraform to update the step-function by adding the warehouse lambda function
# 3.1.3) create a secret in secret manager (default = "warehouse_secret"), like:
"""
{"engine":"postgres",
"host":"data-warehouse-db.********.eu-west-2.rds.amazonaws.com",
"user":"postgres",
"password": <provide your own password>,
"database":"totesysdatawarehouse",
"port":"5432"}
"""
# 3.1.4) in vars.tf ensure s3 bucket name for retrieving process data (default = "totesys-process")
# 3.1.5) in s3.tf give an unique name for storing warehouse-lambda ("totesys-lambda-deployments-warehouse") and the lambda_layer ("totesys-lambda-deployment-dependencies-warehouse") zips
# 3.2) Packaging:
cd terraform_warehouse
chmod +x ./warehouse_lambda_lib.sh
./warehouse_lambda_lib.sh     # creates lambda_layer.zip and warehouse_lambda_package.zip (as per your script)
# 3.3) Deployment:
terraform init
terraform apply -auto-approve
# 3.4) first time run requires to replace the host in the scecret by the arn provided by the newly created RDS Database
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
