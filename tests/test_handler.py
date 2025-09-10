import os, json, importlib, sys, pathlib
import boto3
from moto import mock_aws

# Ensure project root is on path
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))

TABLE = "ResumeVisitorCountsIaC"
PK = "pk"
SITE = "default"
REGION = "us-east-2"

def make_event(method):
    return {"requestContext": {"http": {"method": method}}}

def _setup_env():
    os.environ["AWS_DEFAULT_REGION"] = REGION
    os.environ["TABLE_NAME"] = TABLE
    os.environ["PARTITION_KEY"] = PK
    os.environ["SITE_ID"] = SITE
    os.environ["CORS_ORIGIN"] = "https://d2kzek0wwu1dnf.cloudfront.net"

def _create_table():
    ddb = boto3.client("dynamodb", region_name=REGION)
    ddb.create_table(
        TableName=TABLE,
        BillingMode="PAY_PER_REQUEST",
        AttributeDefinitions=[{"AttributeName": PK, "AttributeType": "S"}],
        KeySchema=[{"AttributeName": PK, "KeyType": "HASH"}],
    )

@mock_aws
def test_get_returns_zero_when_no_item():
    _setup_env(); _create_table()
    lf = importlib.import_module("src.lambda_function")
    importlib.reload(lf)
    resp = lf.lambda_handler(make_event("GET"), None)
    assert resp["statusCode"] == 200
    body = json.loads(resp["body"])
    assert body["visits"] == 0

@mock_aws
def test_post_increments_and_get_reads():
    _setup_env(); _create_table()
    lf = importlib.import_module("src.lambda_function")
    importlib.reload(lf)

    r1 = lf.lambda_handler(make_event("POST"), None)
    assert r1["statusCode"] == 200
    assert json.loads(r1["body"])["visits"] == 1

    r2 = lf.lambda_handler(make_event("GET"), None)
    assert json.loads(r2["body"])["visits"] == 1

    r3 = lf.lambda_handler(make_event("POST"), None)
    assert json.loads(r3["body"])["visits"] == 2
