# Project prefix (used for naming resources consistently)
variable "project" {
  description = "Project prefix for resource naming"
  type        = string
  default     = "totesys"
}

# AWS region (default to eu-west-2)
variable "region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "eu-west-2"
}

# S3 bucket names
variable "ingest_bucket_name" {
  description = "Name of the raw ingest bucket"
  type        = string
}

variable "processed_bucket_name" {
  description = "Name of the processed bucket"
  type        = string
}

# DynamoDB marker table
variable "marker_table_name" {
  description = "Name of the DynamoDB table used for ETL watermarks"
  type        = string
  default     = "etl_marker_tracking"
}

# Alarm email for SNS notifications
variable "alarm_email" {
  description = "Email address for CloudWatch alarm notifications"
  type        = string
}

# EventBridge schedule expression
variable "schedule_expression" {
  description = "Schedule expression for triggering the ingest Lambda"
  type        = string
  default     = "rate(5 minutes)"
}

# Database secret ARN
variable "db_secret_arn" {
  description = "ARN of /totesys/prod/db secret"
  type        = string
}
