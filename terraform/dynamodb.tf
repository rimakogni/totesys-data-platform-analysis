resource "aws_dynamodb_table" "markers" {
  name         = var.marker_table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "table_name"

  attribute {
    name = "table_name"
    type = "S"
  }
}

# List of tables to populate
locals {
  tables = [
    "counterparty",
    "currency",
    "department",
    "design",
    "staff",
    "sales_order",
    "address",
    "payment",
    "purchase_order",
    "payment_type",
    "transaction"
  ]
}

# Create initial rows in DynamoDB
resource "aws_dynamodb_table_item" "etl_marker_tracking_rows" {
  for_each = toset(local.tables)

  table_name = var.marker_table_name
  hash_key   = "table_name"
  item = jsonencode({
    table_name       = each.key
    last_marker      = ""
    last_run_status  = ""
    total_length     = 0
    latest_updated   = ""
    latest_created_at = ""
    latest_id        = 0
  })
}
