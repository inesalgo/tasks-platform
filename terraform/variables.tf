variable "aws_region" {
  description = "Région AWS cible"
  type        = string
  default     = "eu-north-1"
}

variable "project_name" {
  description = "Nom du projet utilisé pour préfixer les ressources"
  type        = string
  default     = "tasks-platform"
}
