terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  backend "s3" {
    bucket = "totesys-data-platform-warehouse" # create this bucket in advance
    key = "terraform.tfstate"
    region = "eu-west-2"
  }
}

provider "aws" {
  region = "eu-west-2"
  default_tags {
    tags = {
      ProjectName = "totesys-data-platform-analysis"
      Team = "Data Engineering"
      DeployedFrom = "Terraform"
      Repository = "totesys-data-platform-analysis"
    }
  }
}
import {
  to = aws_sfn_state_machine.totesys_step_function
  id = "arn:aws:states:eu-west-2:175261507981:stateMachine:totesys-step-function"
}
# variable "sfn_arn" {
#   description = "Existing Step Functions State Machine ARN to adopt"
#   type        = string
# }

# import {
#   to = aws_sfn_state_machine.totesys_step_function
#   id = var.sfn_arn
# }
