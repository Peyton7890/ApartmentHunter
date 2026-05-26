# Get current AWS region for API Gateway URL construction
data "aws_region" "current" {}

################################
# User Preferences Lambda
################################

# Create ZIP archive of Lambda function code
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/apiLambda/package"
  output_path = "${path.module}/apiLambda/function.zip"
}

# Lambda function for user preferences API
# Handles CRUD operations for user data with PostgreSQL database
resource "aws_lambda_function" "apartmentHunter_api" {
  filename         = data.archive_file.lambda_zip.output_path
  function_name    = "apartmentHunter-api"
  role            = aws_iam_role.lambda_role.arn
  handler         = "api.lambda_handler"
  runtime         = "python3.11"
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  # Database connection environment variables
  # TODO: Replace hardcoded password with AWS Secrets Manager for production
  # Steps: 1) Create secret in AWS Secrets Manager
  #        2) Update IAM role with secretsmanager:GetSecretValue permission
  #        3) Replace DB_PASSWORD with data.aws_secretsmanager_secret_version reference
  environment {
    variables = {
      DB_HOST     = split(":", var.db_endpoint)[0]  # Extract hostname from RDS endpoint
      DB_PORT     = split(":", var.db_endpoint)[1]  # Extract port from RDS endpoint
      DB_NAME     = var.db_name
      DB_USER     = var.db_username
      DB_PASSWORD = "changeme123!" # TODO SECURITY RISK: Replace with Secrets Manager
    }
  }

  # VPC configuration enables Lambda to access RDS in private subnets
  # Note: Lambda loses internet access when placed in VPC
  vpc_config {
    subnet_ids         = var.subnet_ids
    security_group_ids = [var.lambda_security_group_id]
  }
}

################################
# Database Population Lambda
################################

# Database population Lambda for database schema initialization
# Runs once on deployment to create tables and indexes
resource "aws_lambda_function" "db_migration" {
  filename         = "${path.module}/databasePopulationLambda/populate_database.zip"
  function_name    = "apartmentHunter-db-migration"
  role            = aws_iam_role.migration_lambda_role.arn
  handler         = "populate_database.lambda_handler"
  runtime         = "python3.9"
  timeout         = 60  # Extended timeout for schema operations
  source_code_hash = filebase64sha256("${path.module}/databasePopulationLambda/populate_database.zip")
  
  # Same VPC configuration as main Lambda for database access
  vpc_config {
    subnet_ids         = var.subnet_ids
    security_group_ids = [var.lambda_security_group_id]
  }
  
  # Database connection variables for schema migration
  # TODO: Use same Secrets Manager approach as main Lambda
  environment {
    variables = {
      DB_HOST     = split(":", var.db_endpoint)[0]
      DB_PORT     = split(":", var.db_endpoint)[1]
      DB_NAME     = var.db_name
      DB_USER     = var.db_username
      DB_PASSWORD = "changeme123!" # TODO SECURITY RISK: Replace with Secrets Manager
    }
  }
}

# Automatically run population Lambda when schema changes
# Triggers re-run when populate_database.py file content changes
resource "aws_lambda_invocation" "run_migration" {
  function_name = aws_lambda_function.db_migration.function_name
  input = jsonencode({
    action = "migrate"
  })
  
  # Re-run if Python file changes (detected by file hash)
  triggers = {
    schema_hash = filemd5("${path.module}/databasePopulationLambda/populate_database.py")
  }
}