# Database connection variables
variable "db_endpoint" { type = string }
variable "db_name" { type = string }
variable "db_username" { type = string }

# VPC networking variables
variable "vpc_id" { type = string }
variable "subnet_ids" { type = list(string) }
variable "lambda_security_group_id" { type = string }