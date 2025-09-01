# Variable to switch ON/OFF (true/false) of EventBridge
variable "enable_lambda_schedule" {
  description = "Enable or disable the EventBridge rule for ingest_lambda"
  type        = bool
  default     = false
}

# EventBridge Rule - Runs every 30 minutes
resource "aws_cloudwatch_event_rule" "ingest_lambda_schedule" {
  name                = "ingest-lambda-every-30-mins"
  description         = "Triggers ingest_lambda every 30 minutes"
  schedule_expression = "rate(30 minutes)"
  state               = var.enable_lambda_schedule ? "ENABLED" : "DISABLED"
}

# EventBridge Target - Lambda function
resource "aws_cloudwatch_event_target" "invoke_ingest_lambda" {
  rule      = aws_cloudwatch_event_rule.ingest_lambda_schedule.name
  target_id = "ingest-lambda"
  arn       = aws_lambda_function.ingest_lambda.arn
}

# Permission for EventBridge to invoke Lambda
resource "aws_lambda_permission" "allow_eventbridge_invoke" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.ingest_lambda.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.ingest_lambda_schedule.arn
}