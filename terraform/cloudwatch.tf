# CloudWatch log groups with retention
resource "aws_cloudwatch_log_group" "ingest" {
  name              = "/aws/lambda/${aws_lambda_function.ingest.function_name}"
  retention_in_days = 14
}

resource "aws_cloudwatch_log_group" "transform" {
  name              = "/aws/lambda/${aws_lambda_function.transform.function_name}"
  retention_in_days = 14
}

# Alarms for ingest Lambda
resource "aws_cloudwatch_metric_alarm" "ingest_errors" {
  alarm_name          = "${var.project}-ingest-errors"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Lambda"
  period              = 60
  statistic           = "Sum"
  threshold           = 0

  dimensions = {
    FunctionName = aws_lambda_function.ingest.function_name
  }

  alarm_description = "Triggers if ingest Lambda reports any errors"
  alarm_actions     = [aws_sns_topic.alerts.arn]
}

# Alarms for transform Lambda
resource "aws_cloudwatch_metric_alarm" "transform_errors" {
  alarm_name          = "${var.project}-transform-errors"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Lambda"
  period              = 60
  statistic           = "Sum"
  threshold           = 0

  dimensions = {
    FunctionName = aws_lambda_function.transform.function_name
  }

  alarm_description = "Triggers if transform Lambda reports any errors"
  alarm_actions     = [aws_sns_topic.alerts.arn]
}
