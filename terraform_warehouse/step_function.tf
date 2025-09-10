# redefine the existing step function by adding the new lambda function of warehouselambda



locals {
  step_function_definition = jsonencode({
    Comment = "ETL pipeline"
    StartAt = "IngestLambda"
    States = {
      IngestLambda = {
        Type = "Task"
        Resource = "arn:aws:states:::lambda:invoke"
        Parameters = {
          FunctionName = data.aws_lambda_function.ingest_lambda.arn
        }
        Next = "ProcessLambda"
      }
      ProcessLambda = {
        Type = "Task"
        Resource = "arn:aws:states:::lambda:invoke"
        Parameters = {
          FunctionName = data.aws_lambda_function.process_lambda.arn
        }
        Next = "WarehouseLambda"
      }
      WarehouseLambda = {
        Type = "Task"
        Resource = "arn:aws:states:::lambda:invoke"
        Parameters = {
          FunctionName = aws_lambda_function.warehouse_lambda.arn
        }
        End = true
      }
    }
  })
}

 
resource "aws_sfn_state_machine" "totesys_step_function" {
  name       = "totesys-step-function"
  role_arn   = data.aws_iam_role.step_function_role.arn
  definition = local.step_function_definition
  lifecycle {
    create_before_destroy = true
  }
}


