resource "aws_sfn_state_machine" "totesys_step_function" {
  name     = "totesys-step-function"
  role_arn = aws_iam_role.step_function_role.arn

  definition = jsonencode({
    Comment = "Step function with two lambdas"
    StartAt = "Ingest"
    States = {
      Ingest = {
        Type     = "Task"
        Resource = data.aws_lambda_function.ingest_lambda.arn
        Next     = "Process"
      }
      Process = {
        Type     = "Task"
        Resource = aws_lambda_function.process_lambda.arn
        End      = true
      }
    }
  })
}