variable "process_bucket_name" {
  type        = string
  default     = "totesys-process"
  description = "S3 bucket for process"
}

# Pandas layer variable
variable "pandas_layer_arn" {
  description = "Optional ARN of AWS SDK for pandas layer (region-specific)"
  type        = string
  default     = "arn:aws:lambda:eu-west-2:336392948345:layer:AWSSDKPandas-Python313:3"
}

# ingest lambda arn
data "aws_lambda_function" "ingest_lambda" {
  function_name = "ingest-lambda"
}
# process lambda arn
data "aws_lambda_function" "process_lambda" {
  function_name = "process_lambda"
}

# # step function lambda arn
# data "aws_sfn_state_machine" "totesys-step-function" {
#   name = "totesys-step-function"
# }

# data warehouse arn 
variable "db_name" {
  type = string
  default = "totesysdatawarehouse"
  description = "this is data warehouse name"
}

# variable for data warehouse secret
variable "warehouse_secret" {
  type = string
  default = "warehouse_secret"
  description = "this is the secret in secretmanager for connecting data warehouse, create before "
}

variable "vpc_cidr" {
  type        = string
  default     = "10.0.0.0/16"
  description = "VPC CIDR block"
}

