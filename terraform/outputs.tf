# Lambdas
output "ingest_lambda_name" {
  description = "Ingest Lambda function name"
  value       = aws_lambda_function.ingest.function_name
}

output "transform_lambda_name" {
  description = "Transform Lambda function name"
  value       = aws_lambda_function.transform.function_name
}

# Buckets
output "ingest_bucket_name" {
  description = "Raw ingest S3 bucket"
  value       = aws_s3_bucket.ingest.bucket
}

output "processed_bucket_name" {
  description = "Processed S3 bucket"
  value       = aws_s3_bucket.processed.bucket
}

# DynamoDB marker table
output "marker_table_name" {
  description = "DynamoDB table for watermarks"
  value       = aws_dynamodb_table.markers.name
}

# SNS alerts
output "alerts_topic_arn" {
  description = "SNS alerts topic ARN"
  value       = aws_sns_topic.alerts.arn
}
