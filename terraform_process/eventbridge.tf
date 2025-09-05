# Variable to switch ON/OFF (true/false) of EventBridge
variable "enable_step_function_schedule" {
  description = "Enable or disable the EventBridge rule for totesys_step_function"
  type        = bool
  default     = false
}

# EventBridge Rule - Runs every 30 minutes
resource "aws_cloudwatch_event_rule" "totesys_step_function_schedule" {
  name                = "totesys-step-function-every-30-mins"
  description         = "Triggers totesys_step_function every 30 minutes"
  schedule_expression = "rate(30 minutes)"
  state               = var.enable_step_function_schedule ? "ENABLED" : "DISABLED"
}

# EventBridge Rule - Runs every 30 minutes
resource "aws_cloudwatch_event_rule" "totesys_step_function_schedule" {
  name                = "totesys-step-function-every-30-mins"
  description         = "Triggers totesys_step_function every 30 minutes"
  schedule_expression = "rate(30 minutes)"
  state               = var.enable_step_function_schedule ? "ENABLED" : "DISABLED"
}

# EventBridge Target - step function
resource "aws_cloudwatch_event_target" "invoke_totesys_step_function" {
  rule      = aws_cloudwatch_event_rule.totesys_step_function_schedule.name
  target_id = "totesys-step-function"
  arn       = aws_sfn_state_machine.totesys_step_function.arn
  role_arn  = aws_iam_role.eventbridge_invoke_stepfunction_role.arn
}