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
  default     = "/totesys/prod/db"  # add this secret to secret manager manually in advance before run
  description = "Secrets Manager ARN for Postgres creds"
}

# Pandas layer variable
variable "pandas_layer_arn" {
  description = "Optional ARN of AWS SDK for pandas layer (region-specific)"
  type        = string
  default     = "arn:aws:lambda:eu-west-2:336392948345:layer:AWSSDKPandas-Python312:18"
}