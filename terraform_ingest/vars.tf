variable "marker_table_name" {
  type        = string
  default     = "etl_marker_tracking"
  description = "DynamoDB table name for ETL markers"
}

variable "ingest_bucket_name" {
  type        = string
  default     = "totesys-raw"
  description = "S3 bucket for ingest"
}

variable "db_secret_arn" {
  type        = string
  default     = "/totesys/prod/db"
  description = "Secrets Manager ARN for Postgres creds"
}