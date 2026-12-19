output "instance_connection_name" { value = google_sql_database_instance.mysql.connection_name }
output "private_or_public_ip"       { value = google_sql_database_instance.mysql.public_ip_address }
