################################
# Main Configuration
# Purpose: Defines core AWS provider settings
################################

variable "tag_value" {
  description = "Tag value to apply to all resources"
  type        = string
}

variable "db_name" {
  description = "Database name"
  type        = string
}

variable "db_username" {
  description = "Database username"
  type        = string
}

variable "db_password" {
  description = "Database password"
  type        = string
  sensitive   = true
}

locals {
  common_tags = {
    Project = var.tag_value
  }
}

provider "aws" {
  region = "us-east-1"
  default_tags {
    tags = local.common_tags
  }
}

data "aws_region" "current" {}

module "rds" {
  source = "./rds"
  db_name     = var.db_name
  db_username = var.db_username
  db_password = var.db_password
}

module "lambda" {
  source = "./lambdas"
  
  db_endpoint              = module.rds.db_endpoint
  db_name                  = module.rds.db_name
  db_username              = module.rds.db_username
  vpc_id                   = module.rds.vpc_id
  subnet_ids               = module.rds.subnet_ids
  lambda_security_group_id = module.rds.lambda_security_group_id
}