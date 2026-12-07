variable "aws_region" {
  description = "Região AWS"
  type        = string
  default     = "us-east-1"
}

variable "bucket_name" {
  description = "Nome globalmente único do bucket S3"
  type        = string
}

variable "glue_role_arn" {
  description = "ARN da role LabRole"
  type        = string
}