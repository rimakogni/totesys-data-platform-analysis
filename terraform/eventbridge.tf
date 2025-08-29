# EventBridge rule to trigger ingest Lambda on a schedule
resource "aws_cloudwatch_event_rule" "ingest_schedule" {
  name                = "${var.project}-ingest-schedule"
  description         = "Schedule to trigger ingest Lambda"
  schedule_expression = var.schedule_expression
}

# Target: connect the rule to the ingest Lambda
resource "aws_cloudwatch_event_target" "ingest_lambda" {
  rule      = aws_cloudwatch_event_rule.ingest_schedule.name
  target_id = "ingest-lambda"
  arn       = aws_lambda_function.ingest.arn
}

# Permission: allow EventBridge to invoke the ingest Lambda
resource "aws_lambda_permission" "allow_events_to_ingest" {
  statement_id  = "AllowEventsToInvokeIngest"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.ingest.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.ingest_schedule.arn
}
