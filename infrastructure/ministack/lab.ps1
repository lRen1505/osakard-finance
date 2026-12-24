# Dot-source in a dedicated PowerShell session from the repository root.
$ErrorActionPreference = 'Stop'
$labDir = $PSScriptRoot
$bundle = (Resolve-Path '.lambda-build/cloud-etl.zip').Path
$runtime = (Get-Content "$labDir/runtime-image.txt" -Raw).Trim()
$mini = 'ministackorg/ministack@sha256:4c4a2538c44e7c15e1547f21ab3f3d42c744ca7756f06d7e7ebd01942e0e0ef7'
$runtimeAlias = '127.0.0.1:1/public.ecr.aws/lambda/python:3.11'
$compose = @('compose', '--env-file', "$labDir/compose.defaults", '-f', "$labDir/compose.yaml")
$queueArn = 'arn:aws:sqs:us-east-1:000000000000:osakard-etl-local'
$queueUrl = 'http://127.0.0.1:4566/000000000000/osakard-etl-local'
$functionName = 'osakard-etl-test'
$bucket = 'osakard-raw-local'
$env:AWS_ACCESS_KEY_ID = 'test'
$env:AWS_SECRET_ACCESS_KEY = 'test'
$env:AWS_SESSION_TOKEN = $null
$env:AWS_PROFILE = $null
$env:AWS_CONFIG_FILE = 'NUL'
$env:AWS_SHARED_CREDENTIALS_FILE = 'NUL'
$env:AWS_EC2_METADATA_DISABLED = 'true'
$env:NO_PROXY = '127.0.0.1'
$env:AWS_PAGER = ''

function Invoke-LabDocker {
    & docker @args
    if ($LASTEXITCODE) { throw 'Docker command failed. Stop here.' }
}

function Invoke-LabAws {
    if ($args -match '^--(endpoint-url|profile|region|cli-input)') { throw 'Unexpected override' }
    & aws --endpoint-url http://127.0.0.1:4566 --region us-east-1 --no-cli-pager @args
    if ($LASTEXITCODE) { throw 'Local API command failed. Stop here.' }
}

function Test-LabInventory {
    $roleName = Invoke-LabAws iam get-role --role-name osakard-lambda-local --query Role.RoleName --output text
    $url = Invoke-LabAws sqs get-queue-url --queue-name osakard-etl-local --query QueueUrl --output text
    $mapping = Invoke-LabAws lambda list-event-source-mappings --function-name $functionName --query 'EventSourceMappings[].[State,EventSourceArn]' --output json | ConvertFrom-Json
    $notifyArn = Invoke-LabAws s3api get-bucket-notification-configuration --bucket $bucket --query 'QueueConfigurations[0].QueueArn' --output text
    $config = Invoke-LabAws lambda get-function-configuration --function-name $functionName --query '[Runtime,Handler,Architectures[0],State,Environment.Variables.OSAKARD_LOCAL_MODE,CodeSha256]' --output json | ConvertFrom-Json
    $sha = [Convert]::ToBase64String([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes($bundle)))
    if ($roleName -ne 'osakard-lambda-local' -or $url -ne $queueUrl -or $notifyArn -ne $queueArn -or
        @($mapping).Count -ne 1 -or $mapping[0][0] -ne 'Enabled' -or $mapping[0][1] -ne $queueArn -or
        $config[0] -ne 'python3.11' -or $config[1] -ne 'pipelines.cloud.worker.lambda_handler' -or
        $config[2] -ne 'x86_64' -or $config[3] -ne 'Active' -or $config[4] -ne 'docker' -or $config[5] -cne $sha) {
        throw 'Inventory or ZIP mismatch. Stop here.'
    }
    'Local inventory and ZIP OK'
    Invoke-LabAws sqs get-queue-attributes --queue-url $queueUrl --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible --query Attributes
}

function Test-LabRuntime {
    Invoke-LabDocker @compose config --quiet
    $probeArgs = @('run','--rm','--pull','never','--platform','linux/amd64',
        '--entrypoint','/var/lang/bin/python3.11','--mount',"type=bind,source=$labDir/probe.py,target=/probe.py,readonly",
        '--mount',"type=bind,source=$bundle,target=/bundle.zip,readonly")
    Invoke-LabDocker @probeArgs --network none $runtime -I -S -B /probe.py
    Invoke-LabDocker @probeArgs -e OSAKARD_LOCAL_MODE=docker $runtime -I -S -B /probe.py --local-network
}

function Get-LabResults {
    Invoke-LabDocker exec osakard-postgres-test psql -X -U postgres -d osakard_test -v ON_ERROR_STOP=1 -c "SELECT run_id,status,records_inserted,records_rejected FROM etl_runs WHERE pipeline_name LIKE 'local_s3:%' ORDER BY run_id DESC LIMIT 5; SELECT c.slug,c.is_active,v.validation_status,v.etl_run_id FROM credit_cards c JOIN banks b USING(bank_id) JOIN card_versions v USING(card_id) WHERE b.slug='fixture-bank';"
}
