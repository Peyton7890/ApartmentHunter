# API Gateway URL for the apartmentHunter API endpoint
output "api_gateway_url" {
  value = "https://${aws_api_gateway_rest_api.apartmentHunter_api.id}.execute-api.us-east-1.amazonaws.com/prod/api"
}