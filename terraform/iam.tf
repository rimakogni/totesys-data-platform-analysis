# so far we have roles + basic logs + Secrets Manager. 
    # Lambda roles & logs
    # Secrets Manager policy
    # DynamoDB Read/Write policy
    # S3 Read/Write policy
    # Attachments: both ingest and transform Lambdas have all needed policies.
################################

data "aws_iam_policy_document" "lambda_assume" {
  statement {
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }

    actions = ["sts:AssumeRole"]
  }
}

resource "aws_iam_role" "ingest_lambda_role" {
  name               = "ingest-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}
resource "aws_iam_role" "transform_lambda_role" {
  name               = "transform-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

# CloudWatch Logs basic perms
resource "aws_iam_role_policy_attachment" "ingest_logs" {
  role       = aws_iam_role.ingest_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}
resource "aws_iam_role_policy_attachment" "transform_logs" {
  role       = aws_iam_role.transform_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}


# Allow Lambdas to read the one secret ARN we passed in via var.db_secret_arn [in vars.tf]
data "aws_iam_policy_document" "secrets_read" {
  statement {
    actions   = ["secretsmanager:GetSecretValue", "secretsmanager:DescribeSecret"]
    resources = [var.db_secret_arn]
  }
}

resource "aws_iam_policy" "secrets_read" {
  name   = "secrets-read-totesys"
  policy = data.aws_iam_policy_document.secrets_read.json
}

resource "aws_iam_role_policy_attachment" "ingest_secrets" {
  role       = aws_iam_role.ingest_lambda_role.name
  policy_arn = aws_iam_policy.secrets_read.arn
}

resource "aws_iam_role_policy_attachment" "transform_secrets" {
  role       = aws_iam_role.transform_lambda_role.name
  policy_arn = aws_iam_policy.secrets_read.arn
}

# --- DynamoDB RW Policy for marker table ---
data "aws_iam_policy_document" "dynamo_rw" {
  statement {
    actions   = ["dynamodb:GetItem", "dynamodb:PutItem"]
    resources = [aws_dynamodb_table.markers.arn]
  }
}

resource "aws_iam_policy" "dynamo_rw" {
  name   = "${var.project}-dynamo-rw"
  policy = data.aws_iam_policy_document.dynamo_rw.json
}

resource "aws_iam_role_policy_attachment" "ingest_dynamo" {
  role       = aws_iam_role.ingest_lambda_role.name
  policy_arn = aws_iam_policy.dynamo_rw.arn
}

resource "aws_iam_role_policy_attachment" "transform_dynamo" {
  role       = aws_iam_role.transform_lambda_role.name
  policy_arn = aws_iam_policy.dynamo_rw.arn
}

# --- S3 RW Policy for ingest & processed buckets ---
data "aws_iam_policy_document" "s3_rw" {
  statement {
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.ingest.arn}/*"]
  }

  statement {
    actions   = ["s3:GetObject"]
    resources = ["${aws_s3_bucket.ingest.arn}/*", "${aws_s3_bucket.processed.arn}/*"]
  }

  statement {
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.processed.arn}/*"]
  }
}

resource "aws_iam_policy" "s3_rw" {
  name   = "${var.project}-s3-rw"
  policy = data.aws_iam_policy_document.s3_rw.json
}

resource "aws_iam_role_policy_attachment" "ingest_s3" {
  role       = aws_iam_role.ingest_lambda_role.name
  policy_arn = aws_iam_policy.s3_rw.arn
}

resource "aws_iam_role_policy_attachment" "transform_s3" {
  role       = aws_iam_role.transform_lambda_role.name
  policy_arn = aws_iam_policy.s3_rw.arn
}
