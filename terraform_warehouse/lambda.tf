# Lambda Layer for dependencies
resource "aws_lambda_layer_version" "lambda_layer" {
  layer_name          = "lambda_layer"
  compatible_runtimes = ["python3.13"]
  s3_bucket           = aws_s3_bucket.lambda_dependencies_bucket.id
  s3_key              = aws_s3_object.lambda_layer_zip.key
}

# Lambda Function
resource "aws_lambda_function" "warehouse_lambda" {
  function_name = "warehouse_lambda"
  handler       = "src.warehouse_lambda.app.lambda_handler"
  runtime       = "python3.13"
  role          = data.aws_iam_role.lambda_exec_role.arn
  timeout       = 300
  memory_size   = 1536
  s3_bucket     = aws_s3_bucket.lambda_bucket.id
  s3_key        = aws_s3_object.warehouse_lambda_zip.key

  # Attach layers: custom + optional Pandas layer
  layers = compact([
          aws_lambda_layer_version.lambda_layer.arn,
          var.pandas_layer_arn
        ])

  environment {
    variables = {
      STAGE          = "prod"
      PROCESS_BUCKET = var.process_bucket_name
      WH_SECRET_NAME = var.warehouse_secret
      LOG_LEVEL       = "INFO"
    }
  }
}