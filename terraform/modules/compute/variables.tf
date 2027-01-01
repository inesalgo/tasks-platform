variable "project_name" {
  description = "Nom du projet utilisé pour nommer les ressources"
  type        = string
}

variable "vpc_id" {
  description = "ID du VPC dans lequel créer le Security Group"
  type        = string
}

variable "public_subnet_id" {
  description = "ID du sous-réseau public pour l'instance EC2"
  type        = string
}

variable "instance_type" {
  description = "Type d'instance EC2"
  type        = string
  default     = "t3.micro"
}

variable "app_port" {
  description = "Port exposé par l'application (conteneur Docker)"
  type        = number
  default     = 8000
}
