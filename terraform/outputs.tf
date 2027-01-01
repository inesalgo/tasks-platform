output "vpc_id" {
  description = "ID du VPC"
  value       = module.network.vpc_id
}

output "ec2_instance_id" {
  description = "ID de l'instance EC2"
  value       = module.compute.instance_id
}

output "ec2_public_ip" {
  description = "IP publique de l'instance EC2"
  value       = module.compute.public_ip
}
