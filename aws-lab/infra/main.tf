resource "awscc_s3_bucket" "data" {
  bucket_name = var.bucket_name

  public_access_block_configuration = {
    block_public_acls       = true
    block_public_policy     = true
    ignore_public_acls      = true
    restrict_public_buckets = true
  }
}

resource "aws_s3_object" "glue_script" {
  bucket = var.bucket_name
  key    = "scripts/glue_job.py"
  source = "${path.module}/../job/glue_job.py"
  etag   = filemd5("${path.module}/../job/glue_job.py")

  depends_on = [awscc_s3_bucket.data]
}

resource "aws_glue_catalog_database" "mercadofacil" {
  name = "mercadofacil_db"
}

resource "aws_glue_job" "etl" {
  name     = "mercadofacil-etl"
  role_arn = var.glue_role_arn

  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  max_retries       = 0
  timeout           = 60

  command {
    name            = "glueetl"
    script_location = "s3://${var.bucket_name}/${aws_s3_object.glue_script.key}"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"                     = "python"
    "--INPUT_PATH"                       = "s3://${var.bucket_name}/raw"
    "--OUTPUT_PATH"                      = "s3://${var.bucket_name}"
    "--enable-metrics"                   = "true"
    "--enable-continuous-cloudwatch-log" = "true"
  }

  depends_on = [aws_s3_object.glue_script]
}

resource "aws_glue_crawler" "gold" {
  name          = "mercadofacil-gold-crawler"
  database_name = aws_glue_catalog_database.mercadofacil.name
  role          = var.glue_role_arn

  s3_target {
    path = "s3://${var.bucket_name}/gold/"
  }

  depends_on = [aws_glue_job.etl]
}