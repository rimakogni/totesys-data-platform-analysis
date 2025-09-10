data "aws_iam_role" "lambda_exec_role" {
  name = "lambda_exec_role"  # existing IAM role name
}

# Attach to Lambda role

data "aws_iam_policy" "lambda_s3_rw_policy" {
  name = "lambda-s3-rw-policy"  # existing IAM policy
}

data "aws_iam_role" "step_function_role" {
    name = "step_function_role"
}