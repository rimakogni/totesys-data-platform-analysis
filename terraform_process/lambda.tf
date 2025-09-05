# Lambda Layer for dependencies
resource "aws_lambda_layer_version" "lambda_layer" {
  layer_name          = "lambda_layer"
  compatible_runtimes = ["python3.12"]
  s3_bucket           = aws_s3_bucket.lambda_dependencies_bucket.id
  s3_key              = aws_s3_object.lambda_layer_zip.key
}

# Lambda Function
resource "aws_lambda_function" "process_lambda" {
  function_name = "process_lambda"
  handler       = "src.transform_lambda.app.lambda_handler"
  runtime       = "python3.12"
  role          = data.aws_iam_role.lambda_exec_role.arn
  timeout       = 60
  memory_size   = 512
  s3_bucket     = aws_s3_bucket.lambda_bucket.id
  s3_key        = aws_s3_object.process_lambda_zip.key

  # Attach layers: custom + optional Pandas layer
  layers = compact([
          aws_lambda_layer_version.lambda_layer.arn,
          var.pandas_layer_arn,
          var.pydantic_layer_arn
        ])

  environment {
    variables = {
      STAGE          = "prod"
      INGEST_BUCKET = var.ingest_bucket_name
      PROCESS_BUCKET = var.process_bucket_name
    }
  }

#  depends_on = [
#     aws_iam_role_policy_attachment.lambda_basic_execution,
#     aws_iam_role_policy_attachment.lambda_s3_rw_attach
#   ]
}