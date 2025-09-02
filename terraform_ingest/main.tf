terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  backend "s3" {
    bucket = "totesys-data-platform-ingest" # create this bucket in advance
    key = "de-s3-file-reader/terraform.tfstate"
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
