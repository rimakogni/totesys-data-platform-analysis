
resource "aws_s3_bucket" "lambda_bucket" {
  bucket = "totesys-lambda-deployments-warehouse"  # must be globally unique

  tags = {
    ProjectName = "totesys-data-platform-analysis"
    Team        = "Data Engineering"
  }
}

resource "aws_s3_bucket" "lambda_dependencies_bucket" {
  bucket = "totesys-lambda-deployment-dependencies-warehouse"  # must be globally unique

  tags = {
    ProjectName = "totesys-data-platform-analysis"
    Team        = "Data Engineering"
  }
}

resource "aws_s3_object" "warehouse_lambda_zip" {
  bucket = aws_s3_bucket.lambda_bucket.id
  key    = "warehouse_lambda_package.zip"
  source = "${path.module}/warehouse_lambda_package.zip"
  etag   = filemd5("${path.module}/warehouse_lambda_package.zip")
}

resource "aws_s3_object" "lambda_layer_zip" {
  bucket = aws_s3_bucket.lambda_dependencies_bucket.id
  key    = "lambda_layer.zip"
  source = "${path.module}/lambda_layer.zip"
  etag   = filemd5("${path.module}/lambda_layer.zip")
}