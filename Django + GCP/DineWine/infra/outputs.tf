output "media_bucket"           { value = module.storage.media_bucket_name }
output "docs_bucket"            { value = module.storage.docs_bucket_name }
output "sql_connection_name"    { value = module.sql_mysql.instance_connection_name }
