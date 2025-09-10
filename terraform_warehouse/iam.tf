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

resource "aws_iam_role_policy" "step_function_policy" {
  name = "step_function_policy"
  role = data.aws_iam_role.step_function_role.name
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
          data.aws_lambda_function.process_lambda.arn,
          aws_lambda_function.warehouse_lambda.arn
        ]
      }
    ]
  })
}

resource "aws_lambda_permission" "allow_sfn_invoke_warehouse" {
  statement_id  = "AllowSFNInvokeWarehouse"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.warehouse_lambda.function_name
  principal     = "states.amazonaws.com"
  source_arn    = aws_sfn_state_machine.totesys_step_function.arn
}