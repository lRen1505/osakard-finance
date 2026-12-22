resource "aws_s3_bucket" "raw" {
  bucket = "osakard-raw-local"

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_sqs_queue" "etl" {
  name                       = "osakard-etl-local"
  visibility_timeout_seconds = 180
  message_retention_seconds  = 345600
}