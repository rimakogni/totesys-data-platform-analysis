# Secrets Manager ARN for Postgres creds
db_secret_arn = "arn:aws:secretsmanager:eu-west-2:312771224953:secret:/totesys/prod/db-Vn1cC1"

# Project name / prefix
project = "totesys"

# AWS region
region = "eu-west-2"

# S3 buckets
ingest_bucket_name   = "totesys-raw"
processed_bucket_name = "totesys-processed"

# DynamoDB marker table
marker_table_name = "etl_marker_tracking"

# Alarm email
alarm_email = "alerts-team@example.com"

# EventBridge schedule (default 5 minutes)
schedule_expression = "rate(5 minutes)"