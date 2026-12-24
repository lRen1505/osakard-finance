resource "aws_iam_role" "etl_lambda" {
  name = "osakard-lambda-local"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "lambda.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "etl_permissions" {
  name = "osakard-etl-permissions"
  role = aws_iam_role.etl_lambda.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:GetObject"]
        Resource = "${aws_s3_bucket.raw.arn}/*"
      },
      {
        Effect = "Allow"
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes",
          "sqs:ChangeMessageVisibility"
        ]
        Resource = aws_sqs_queue.etl.arn
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_logs" {
  name = "osakard-lambda-logs"
  role = aws_iam_role.etl_lambda.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"

      Action = [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ]

      Resource = [
        "arn:aws:logs:us-east-1:000000000000:log-group:/aws/lambda/osakard-etl-test",
        "arn:aws:logs:us-east-1:000000000000:log-group:/aws/lambda/osakard-etl-test:*"
      ]
    }]
  })
}