data "archive_file" "etl_package" {
  type        = "zip"
  source_file = "${path.module}/lambda/lambda_function.py"
  output_path = "${path.module}/lambda_package.zip"
}

resource "aws_lambda_function" "etl" {
  function_name = "osakard-etl-test"

  role    = aws_iam_role.etl_lambda.arn
  runtime = "python3.11"
  handler = "lambda_function.lambda_handler"

  filename         = data.archive_file.etl_package.output_path
  source_code_hash = data.archive_file.etl_package.output_base64sha256

  timeout     = 30
  memory_size = 128

  depends_on = [
    aws_iam_role_policy.etl_permissions
  ]
}