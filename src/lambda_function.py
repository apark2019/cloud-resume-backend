import os, json
import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.client("dynamodb")
TABLE_NAME = os.environ.get("TABLE_NAME", "ResumeVisitorCountsIaC")
PARTITION_KEY = os.environ.get("PARTITION_KEY", "pk")
SITE_ID = os.environ.get("SITE_ID", "default")
CORS = os.environ.get("CORS_ORIGIN", "*")

def lambda_handler(event, context):
    method = (event.get("requestContext", {}).get("http", {}).get("method", "GET"))
    try:
        if method == "POST":
            resp = dynamodb.update_item(
                TableName=TABLE_NAME,
                Key={PARTITION_KEY: {"S": SITE_ID}},
                UpdateExpression="ADD #c :inc",
                ExpressionAttributeNames={"#c": "count"},
                ExpressionAttributeValues={":inc": {"N": "1"}},
                ReturnValues="ALL_NEW",
            )
            count = int(resp["Attributes"]["count"]["N"])
        else:
            resp = dynamodb.get_item(
                TableName=TABLE_NAME,
                Key={PARTITION_KEY: {"S": SITE_ID}},
            )
            count = int(resp.get("Item", {}).get("count", {}).get("N", "0"))

        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": CORS,
                "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type",
            },
            "body": json.dumps({"visits": count}),
        }
    except ClientError as e:
        return {
            "statusCode": 500,
            "headers": {"Access-Control-Allow-Origin": CORS},
            "body": json.dumps({"error": str(e)}),
        }
