################################
# RDS Configuration 
# Purpose: PostgreSQL database setup
################################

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

# DB subnet group for RDS instance (requires subnets in different AZs)
resource "aws_db_subnet_group" "apartmentHunter_db_subnet_group" {
  name       = "apartmenthunter-db-subnet-group"
  subnet_ids = [aws_subnet.private_a.id, aws_subnet.private_b.id]
}

# VPC for database and Lambda function isolation
# Provides network isolation for RDS and Lambda resources
resource "aws_vpc" "apartmentHunter_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true  # Required for RDS endpoint resolution
  enable_dns_support   = true  # Required for DNS resolution
}



# Private subnet in first availability zone
# Hosts RDS instance and Lambda functions (no direct internet access)
resource "aws_subnet" "private_a" {
  vpc_id            = aws_vpc.apartmentHunter_vpc.id
  cidr_block        = "10.0.2.0/24"
  availability_zone = "us-east-1a"
}

# Private subnet in second availability zone
# Required for RDS Multi-AZ deployment (high availability)
resource "aws_subnet" "private_b" {
  vpc_id            = aws_vpc.apartmentHunter_vpc.id
  cidr_block        = "10.0.3.0/24"
  availability_zone = "us-east-1b"
}

# Security group for RDS - restricts database access to Lambda only
# Implements principle of least privilege for database security
resource "aws_security_group" "rds_sg" {
  name_prefix = "apartmentHunter-rds-"
  vpc_id      = aws_vpc.apartmentHunter_vpc.id

  # Allow PostgreSQL access only from Lambda security group
  # No direct internet or other service access to database
  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.lambda_sg.id]
  }

  # Allow all outbound traffic (standard for RDS)
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# Internet gateway
resource "aws_internet_gateway" "apartmentHunter_igw" {
  vpc_id = aws_vpc.apartmentHunter_vpc.id
}



# Route table for private subnets (no internet access)
# Lambda functions in these subnets cannot reach internet
# This improves security but may break Lambda functions requiring external APIs
resource "aws_route_table" "private_rt" {
  vpc_id = aws_vpc.apartmentHunter_vpc.id
}



# Associate private route table with first private subnet
resource "aws_route_table_association" "private_a" {
  subnet_id      = aws_subnet.private_a.id
  route_table_id = aws_route_table.private_rt.id
}

# Associate private route table with second private subnet
resource "aws_route_table_association" "private_b" {
  subnet_id      = aws_subnet.private_b.id
  route_table_id = aws_route_table.private_rt.id
}

# Security group for Lambda function
# Allows Lambda to connect to RDS and external services (if NAT Gateway added)
resource "aws_security_group" "lambda_sg" {
  name_prefix = "apartmentHunter-lambda-"
  vpc_id      = aws_vpc.apartmentHunter_vpc.id

  # Allow all outbound traffic for database connections and external APIs
  # Note: Without NAT Gateway, external API calls will fail
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# RDS parameter group for PostgreSQL
resource "aws_db_parameter_group" "postgres17" {
  family = "postgres17"
  name   = "apartmenthunter-postgres17"

  parameter {
    name  = "rds.force_ssl"
    value = "1"
  }
}

# PostgreSQL RDS instance
resource "aws_db_instance" "apartmentHunter_postgres" {
  identifier     = "apartmenthunter-postgres"
  engine         = "postgres"
  engine_version = "17.2"
  instance_class = "db.t3.micro"  # Free tier eligible
  
  allocated_storage = 20  # Minimum storage
  storage_type      = "gp2"
  
  db_name  = var.db_name
  username = var.db_username
  password = var.db_password
  
  vpc_security_group_ids = [aws_security_group.rds_sg.id]
  db_subnet_group_name   = aws_db_subnet_group.apartmentHunter_db_subnet_group.name
  parameter_group_name   = aws_db_parameter_group.postgres17.name
  
  skip_final_snapshot = true  # For development - remove in production
}

