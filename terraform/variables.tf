variable "aws_region" {
  default = "ap-south-1"
}

variable "project_name" {
  default = "netsentry"
}

variable "db_password" {
  description = "Password for the RDS Postgres instance"
  type        = string
  sensitive   = true
}

variable "container_image" {
  description = "Full image URI for the API container (e.g. ghcr.io/you/netsentry-api:latest)"
  type        = string
  default     = "ghcr.io/CHANGE_ME/netsentry-api:latest"
}
