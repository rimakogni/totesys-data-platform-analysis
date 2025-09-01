resource "aws_lambda_function" "ingest_lambda" {
  function_name = "ingest-lambda"
  handler       = "src.ingest_lambda.app.lambda_handler"
  runtime       = "python3.13"
  role          = aws_iam_role.lambda_exec_role.arn

  s3_bucket = aws_s3_bucket.lambda_bucket.id
  s3_key    = aws_s3_object.ingest_lambda_zip.key

  source_code_hash = filebase64sha256("${path.module}/ingest_lambda_package.zip")

  environment {
    variables = {
      STAGE          = "prod"
      DYNAMO_TABLE   = var.marker_table_name
      S3_BUCKET      = var.ingest_bucket_name
      DB_SECRET_ARN  = var.db_secret_arn
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.lambda_basic_execution,
    aws_iam_role_policy_attachment.dynamodb_access,
    aws_iam_role_policy_attachment.s3_access,
    aws_iam_role_policy_attachment.lambda_s3_rw_attach,
    aws_iam_role_policy_attachment.secretsmanager_access,
    aws_iam_role_policy_attachment.attach_dynamodb_policy
  ]
}
