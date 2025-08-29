# SNS Topic for alerts
resource "aws_sns_topic" "alerts" {
  name = "${var.project}-alerts"
}

# Email subscription to the alerts topic
resource "aws_sns_topic_subscription" "alerts_email" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alarm_email
}
