# Build ZIPs with archive_file for ingest and transform [implement one for load later]
data "archive_file" "ingest_zip" {
type = "zip"
source_dir = "${path.module}/../src"
output_path = "${path.module}/../dist/ingest.zip"
}


data "archive_file" "transform_zip" {
type = "zip"
source_dir = "${path.module}/../src"
output_path = "${path.module}/../dist/transform.zip"
}


# Lambda: Ingest
resource "aws_lambda_function" "ingest" {
function_name = "${var.project}-ingest"
role = aws_iam_role.ingest_lambda_role.arn
handler = "ingest_lambda.app.handler"
runtime = "python3.12"
filename = data.archive_file.ingest_zip.output_path
source_code_hash = data.archive_file.ingest_zip.output_base64sha256
timeout = 60
memory_size = 512


layers = [aws_lambda_layer_version.dependencies.arn]


environment {
variables = {
DB_SECRET_ARN = var.db_secret_arn
MARKER_TABLE = var.marker_table_name
INGEST_BUCKET = aws_s3_bucket.ingest.bucket
PROCESSED_BUCKET = aws_s3_bucket.processed.bucket
}
}


depends_on = [
aws_iam_role_policy_attachment.ingest_logs,
aws_iam_role_policy_attachment.ingest_secrets,
aws_iam_role_policy_attachment.ingest_dynamo,
aws_iam_role_policy_attachment.ingest_s3
]
}


# Lambda: Transform
resource "aws_lambda_function" "transform" {
function_name = "${var.project}-transform"
role = aws_iam_role.transform_lambda_role.arn
handler = "transform_lambda.app.handler"
runtime = "python3.12"
filename = data.archive_file.transform_zip.output_path
source_code_hash = data.archive_file.transform_zip.output_base64sha256
timeout = 120
memory_size = 1024


layers = [aws_lambda_layer_version.dependencies.arn]


environment {
variables = {
DB_SECRET_ARN = var.db_secret_arn
MARKER_TABLE = var.marker_table_name
INGEST_BUCKET = aws_s3_bucket.ingest.bucket
PROCESSED_BUCKET = aws_s3_bucket.processed.bucket
}
}


depends_on = [
aws_iam_role_policy_attachment.transform_logs,
aws_iam_role_policy_attachment.transform_secrets,
aws_iam_role_policy_attachment.transform_dynamo,
aws_iam_role_policy_attachment.transform_s3
]
}