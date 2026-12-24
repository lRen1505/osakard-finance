resource "aws_sqs_queue_policy" "allow_s3" {
  queue_url = aws_sqs_queue.etl.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"

      Principal = {
        Service = "s3.amazonaws.com"
      }

      Action   = "sqs:SendMessage"
      Resource = aws_sqs_queue.etl.arn

      Condition = {
        ArnEquals = {
          "aws:SourceArn" = aws_s3_bucket.raw.arn
        }
      }
    }]
  })
}

resource "aws_s3_bucket_notification" "raw_events" {
  bucket = aws_s3_bucket.raw.id

  queue {
    queue_arn     = aws_sqs_queue.etl.arn
    events        = ["s3:ObjectCreated:*"]
    filter_prefix = "incoming/"
  }

  depends_on = [
    aws_sqs_queue_policy.allow_s3
  ]
}

resource "aws_lambda_event_source_mapping" "sqs_trigger" {
  event_source_arn = aws_sqs_queue.etl.arn
  function_name    = aws_lambda_function.etl.arn

  batch_size = 1
  enabled    = true

  depends_on = [
    aws_iam_role_policy.etl_permissions,
    aws_iam_role_policy.lambda_logs
  ]
}