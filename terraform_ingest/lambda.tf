# Lambda Layer for dependencies
resource "aws_lambda_layer_version" "lambda_layer" {
  layer_name          = "lambda_layer"
  compatible_runtimes = ["python3.12"]
  s3_bucket           = aws_s3_bucket.lambda_dependencies_bucket.id
  s3_key              = aws_s3_object.lambda_layer_zip.key
}

# Lambda Function
resource "aws_lambda_function" "ingest_lambda" {
  function_name = "ingest-lambda"
  handler       = "src.ingest_lambda.app.lambda_handler"
  runtime       = "python3.12"
  role          = aws_iam_role.lambda_exec_role.arn
  timeout       = 60
  memory_size   = 512
  s3_bucket     = aws_s3_bucket.lambda_bucket.id
  s3_key        = aws_s3_object.ingest_lambda_zip.key

  # Attach layers: custom + optional Pandas layer
  layers = compact([
          aws_lambda_layer_version.lambda_layer.arn,
          var.pandas_layer_arn
        ])

  environment {
    variables = {
      STAGE          = "prod"
      DYNAMODB_NAME  = var.marker_table_name
      S3_BUCKET      = var.ingest_bucket_name
      DB_SECRET_ARN  = var.db_secret_arn
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.lambda_basic_execution,
    aws_iam_role_policy_attachment.attach_dynamodb_policy,
    aws_iam_role_policy_attachment.lambda_s3_rw_attach,
    aws_iam_role_policy_attachment.secretsmanager_access
  ]
}