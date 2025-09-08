
# IAM Role for Lambda
# resource "aws_iam_role" "lambda_exec_role" {
#   name = "lambda_exec_role"

#   assume_role_policy = jsonencode({
#     Version = "2012-10-17"
#     Statement = [
#       {
#         Action = "sts:AssumeRole"
#         Effect = "Allow"
#         Principal = {
#           Service = "lambda.amazonaws.com"
#         }
#       }
#     ]
#   })
# }
data "aws_iam_role" "lambda_exec_role" {
  name = "lambda_exec_role"  # existing IAM role name
}

# iam role for s3 bucket process
resource "aws_iam_policy" "lambda_s3_process_rw_policy" {
  name        = "lambda-s3-process-rw-policy"
  description = "Allow Lambda to read/write to S3 bucket process"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:GetObject",
          "s3:DeleteObject",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.process_bucket.arn,
          "${aws_s3_bucket.process_bucket.arn}/*"
        ]
      }
    ]
  })
}
# Attach to Lambda role
resource "aws_iam_role_policy_attachment" "lambda_process_bucket_attach" {
  role       = data.aws_iam_role.lambda_exec_role.name
  policy_arn = aws_iam_policy.lambda_s3_process_rw_policy.arn
}
data "aws_iam_policy" "lambda_s3_rw_policy" {
  name = "lambda-s3-rw-policy"  # existing IAM policy
}



# IAM Role for Step Function
resource "aws_iam_role" "step_function_role" {
  name = "step_function_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "states.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })
}

# Attach IAM Policies for lambda function
# resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
#   role       = aws_iam_role.lambda_exec_role.name
#   policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
# }
# resource "aws_iam_role_policy_attachment" "lambda_s3_rw_attach" {
#   role       = aws_iam_role.lambda_exec_role.name
#   policy_arn = aws_iam_policy.lambda_s3_rw_policy.arn
# }
# resource "aws_iam_role_policy_attachment" "s3_full_access" {
#   role       = aws_iam_role.lambda_exec_role.name
#   policy_arn = "arn:aws:iam::aws:policy/AmazonS3FullAccess"
# }

# Attach IAM Policies for step function
resource "aws_iam_role_policy" "step_function_policy" {
  name = "step_function_policy"
  role = aws_iam_role.step_function_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "lambda:InvokeFunction"
        ]
        Resource = [
          data.aws_lambda_function.ingest_lambda.arn,
          aws_lambda_function.process_lambda.arn
        ]
      }
    ]
  })
}

# IAM Role for EventBridge to Start Step Function Execution
resource "aws_iam_role" "eventbridge_invoke_stepfunction_role" {
  name = "eventbridge-invoke-stepfunction-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "events.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

# Attach IAM Policies for eventbridge invoke step function
resource "aws_iam_role_policy" "eventbridge_invoke_stepfunction_policy" {
  name = "eventbridge-invoke-stepfunction-policy"
  role = aws_iam_role.eventbridge_invoke_stepfunction_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = "states:StartExecution"
        Resource = aws_sfn_state_machine.totesys_step_function.arn
      }
    ]
  })
}