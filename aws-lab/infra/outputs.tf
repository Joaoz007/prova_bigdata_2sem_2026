output "bucket_name" {
  value = var.bucket_name
}

output "glue_job_name" {
  value = aws_glue_job.etl.name
}

output "glue_database_name" {
  value = aws_glue_catalog_database.mercadofacil.name
}

output "glue_crawler_name" {
  value = aws_glue_crawler.gold.name
}