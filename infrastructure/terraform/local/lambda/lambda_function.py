import json
from urllib.parse import unquote_plus


def lambda_handler(event, context):
    processed = 0

    for message in event.get("Records", []):
        body = json.loads(message["body"])

        if body.get("Event") == "s3:TestEvent":
            print("S3 test event ignored")
            continue

        for record in body["Records"]:
            bucket = record["s3"]["bucket"]["name"]
            key = unquote_plus(record["s3"]["object"]["key"])

            print(f"ETL event received: s3://{bucket}/{key}")

            processed += 1

    return {
        "statusCode": 200,
        "processed": processed
    }