# Two-bucket, immutable lake pattern is explicitly required; versioning + encryption = good practice.
# Lifecycle rules to transition old versions to cheaper storage classes. 
        # [transition to IA/Glacier after N days, expire old versions]
# Block public access to ensure data is not accidentally exposed.

# S3 bucket: Raw Ingest
resource "aws_s3_bucket" "ingest" {
  bucket = var.ingest_bucket_name

  tags = {
    Project = var.project
    Purpose = "raw-ingest"
  }
}

# S3 bucket: Processed
resource "aws_s3_bucket" "processed" {
  bucket = var.processed_bucket_name

  tags = {
    Project = var.project
    Purpose = "processed-data"
  }
}

# Versioning for both buckets
resource "aws_s3_bucket_versioning" "ingest" {
  bucket = aws_s3_bucket.ingest.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_versioning" "processed" {
  bucket = aws_s3_bucket.processed.id
  versioning_configuration {
    status = "Enabled"
  }
}

# Default encryption for both
resource "aws_s3_bucket_server_side_encryption_configuration" "ingest" {
  bucket = aws_s3_bucket.ingest.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "processed" {
  bucket = aws_s3_bucket.processed.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Block public access
resource "aws_s3_bucket_public_access_block" "ingest" {
  bucket                  = aws_s3_bucket.ingest.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_public_access_block" "processed" {
  bucket                  = aws_s3_bucket.processed.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Lifecycle rules (optional but good practice)
resource "aws_s3_bucket_lifecycle_configuration" "ingest" {
  bucket = aws_s3_bucket.ingest.id

  rule {
    id     = "transition-old-versions"
    status = "Enabled"

    # apply to ALL objects
    filter {}

    noncurrent_version_transition {
      noncurrent_days = 30
      storage_class   = "STANDARD_IA"
    }
    noncurrent_version_transition {
      noncurrent_days = 90
      storage_class   = "GLACIER"
    }
    noncurrent_version_expiration {
      noncurrent_days = 365
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "processed" {
  bucket = aws_s3_bucket.processed.id

  rule {
    id     = "transition-old-versions"
    status = "Enabled"

    # apply to ALL objects
    filter {}

    noncurrent_version_transition {
      noncurrent_days = 30
      storage_class   = "STANDARD_IA"
    }
    noncurrent_version_transition {
      noncurrent_days = 90
      storage_class   = "GLACIER"
    }
    noncurrent_version_expiration {
      noncurrent_days = 365
    }
  }
}


# Allow S3 to invoke the transform Lambda
resource "aws_lambda_permission" "allow_s3_invoke_transform" {
  statement_id  = "AllowS3InvokeTransform"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.transform.function_name
  principal     = "s3.amazonaws.com"
  source_arn    = aws_s3_bucket.ingest.arn
}

# S3 -> Lambda notification (trigger transform when new files are created in ingest bucket)
resource "aws_s3_bucket_notification" "ingest_to_transform" {
  bucket = aws_s3_bucket.ingest.id

  lambda_function {
    lambda_function_arn = aws_lambda_function.transform.arn
    events              = ["s3:ObjectCreated:*"]

    # optional: only trigger on files in "payment/" prefix
    filter_prefix = "payment/"
  }

  depends_on = [aws_lambda_permission.allow_s3_invoke_transform]
}
# Note: if you want to trigger on all new files, remove the filter_prefix line.