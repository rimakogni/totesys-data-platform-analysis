resource "aws_lambda_function" "ingest" {
  function_name    = "totesys-ingest"
  role             = aws_iam_role.ingest_lambda_role.arn
  handler          = "ingest_lambda.app.handler"
  runtime          = "python3.12"
  filename         = "${path.module}/../dist/ingest.zip"
  source_code_hash = filebase64sha256("${path.module}/../dist/ingest.zip")

  environment {
    variables = {
      DB_SECRET_ARN = var.db_secret_arn
    }
  }
}

resource "aws_lambda_function" "transform" {
  function_name    = "totesys-transform"
  role             = aws_iam_role.transform_lambda_role.arn
  handler          = "transform_lambda.app.handler"
  runtime          = "python3.12"
  filename         = "${path.module}/../dist/transform.zip"
  source_code_hash = filebase64sha256("${path.module}/../dist/transform.zip")

  environment {
    variables = {
      DB_SECRET_ARN = var.db_secret_arn
    }
  }
}
