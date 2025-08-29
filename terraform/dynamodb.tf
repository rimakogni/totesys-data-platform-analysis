resource "aws_dynamodb_table" "markers" {
  name         = var.marker_table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "table_name"

  attribute {
    name = "table_name"
    type = "S"
  }
}
