variable "process_bucket_name" {
  type        = string
  default     = "totesys-process-zl"
  description = "S3 bucket for process"
}

variable "ingest_bucket_name" {
  type        = string
  default     = "totesys-raw" # chage to your ingest bucket
  description = "S3 bucket for ingest"
}

# Pandas layer variable
variable "pandas_layer_arn" {
  description = "Optional ARN of AWS SDK for pandas layer (region-specific)"
  type        = string
  default     = "arn:aws:lambda:eu-west-2:336392948345:layer:AWSSDKPandas-Python313:3"
}

# Pydantic layer variable
variable "pydantic_layer_arn" {
  description = "Optional ARN of AWS SDK for pydantic layer (region-specific)"
  type        = string
  default     = "arn:aws:lambda:eu-west-2:770693421928:layer:Klayers-p312-pydantic"
}

# ingest lambda arn
data "aws_lambda_function" "ingest_lambda" {
  function_name = "ingest-lambda"
}
