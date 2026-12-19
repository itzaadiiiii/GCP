terraform {
  required_version = ">= 1.6.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

module "storage" {
  source     = "./modules/storage"
  project_id = var.project_id
  region     = var.region
  prefix     = var.prefix
}

module "sql_mysql" {
  source        = "./modules/sql_mysql"
  project_id    = var.project_id
  region        = var.region
  instance_name = "${var.prefix}-mysql"
  db_name       = "restaurant_db"
  db_user       = "django_app"
  db_password   = var.db_password
}
