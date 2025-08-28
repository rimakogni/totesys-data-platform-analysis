# Build ZIPs with archive_file for ingest and transform [implement one for load later]
data "archive_file" "ingest_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../src"
  output_path = "${path.module}/../dist/ingest.zip"
}

data "archive_file" "transform_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../src"
  output_path = "${path.module}/../dist/transform.zip"
}

# Lambda: Ingest
resource "aws_lambda_function" "ingest" {
  function_name    = "totesys-ingest"
  role             = aws_iam_role.ingest_lambda_role.arn
  handler          = "ingest_lambda.app.handler"                # src/ingest_lambda/app.py -> def handler(...)
  runtime          = "python3.12"
  filename         = data.archive_file.ingest_zip.output_path
  source_code_hash = data.archive_file.ingest_zip.output_base64sha256

  layers = [aws_lambda_layer_version.dependencies.arn]

  environment {
    variables = {
      DB_SECRET_ARN = var.db_secret_arn
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.ingest_logs,
    aws_iam_role_policy_attachment.ingest_secrets
  ]
}


# Lambda: Transform
resource "aws_lambda_function" "transform" {
  function_name    = "totesys-transform"
  role             = aws_iam_role.transform_lambda_role.arn
  handler          = "transform_lambda.app.handler"                 # src/transform_lambda/app.py -> def handler(...)
  runtime          = "python3.12"
  filename         = data.archive_file.transform_zip.output_path
  source_code_hash = data.archive_file.transform_zip.output_base64sha256

  layers = [aws_lambda_layer_version.dependencies.arn]

  environment {
    variables = {
      DB_SECRET_ARN = var.db_secret_arn
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.ingest_logs,
    aws_iam_role_policy_attachment.ingest_secrets
  ]
}
