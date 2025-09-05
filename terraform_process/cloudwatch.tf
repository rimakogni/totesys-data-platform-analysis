resource "aws_sns_topic" "process_error_alarm" {
  name = "lambda-error-monitoring-alerts-for-totesys-transformation-process"
}

resource "aws_sns_topic_subscription" "user_updates_sqs_target" {
  topic_arn = aws_sns_topic.process_error_alarm.arn
  protocol  = "email"
  endpoint  = "*****@hotmail.com"
}

resource "aws_cloudwatch_metric_alarm" "process_lambda_errors_alarm" {
  alarm_name          = "ProcessLambdaErrorsAlarm"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Lambda"
  period              = 60
  statistic           = "Sum"
  threshold           = 0
  alarm_description   = "Alarm if Lambda errors exceed 0 in the last minute"
  alarm_actions       = [aws_sns_topic.process_error_alarm.arn]

  dimensions = {
    FunctionName = aws_lambda_function.process_lambda.function_name
  }
}