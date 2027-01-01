terraform {
  backend "s3" {
    bucket       = "tasks-platform-tfstate-499704846521"
    key          = "projet-2/terraform.tfstate"
    region       = "eu-north-1"
    encrypt      = true
    use_lockfile = true
  }
}
