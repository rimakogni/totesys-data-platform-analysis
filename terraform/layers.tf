resource "aws_lambda_layer_version" "dependencies" {
  filename             = "${path.module}/../dist/dependencies.zip"
  layer_name           = "totesys-dependencies"
  compatible_runtimes  = ["python3.12"]
  source_code_hash     = filebase64sha256("${path.module}/../dist/dependencies.zip")
}