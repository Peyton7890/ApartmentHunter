# RDS Outputs

# Database connection details
output "db_endpoint" {
  value = aws_db_instance.apartmentHunter_postgres.endpoint
}

output "db_name" {
  value = aws_db_instance.apartmentHunter_postgres.db_name
}

output "db_username" {
  value = aws_db_instance.apartmentHunter_postgres.username
}

# VPC networking details for Lambda
output "vpc_id" {
  value = aws_vpc.apartmentHunter_vpc.id
}

output "subnet_ids" {
  value = [aws_subnet.private_a.id, aws_subnet.private_b.id]
}

output "lambda_security_group_id" {
  value = aws_security_group.lambda_sg.id
}