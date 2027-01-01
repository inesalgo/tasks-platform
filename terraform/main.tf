module "network" {
  source = "./modules/network"

  project_name      = var.project_name
  availability_zone = "${var.aws_region}a"
}

module "compute" {
  source = "./modules/compute"

  project_name     = var.project_name
  vpc_id           = module.network.vpc_id
  public_subnet_id = module.network.public_subnet_id
}
