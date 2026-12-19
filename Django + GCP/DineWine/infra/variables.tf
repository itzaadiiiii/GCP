variable "project_id"  { type = string }
variable "region"      { type = string; default = "asia-south1" }
variable "prefix"      { type = string }
variable "db_password" { type = string; sensitive = true }
