import boto3
import json
import pandas as pd
from sqlalchemy import create_engine
import logging


SECRET_NAME = "grimsargh"
DYNAMODB_TABLE = "etl_marker_tracking"


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def get_db_engine():
    client = boto3.client("secretsmanager")
    secret = json.loads(client.get_secret_value(SecretId=SECRET_NAME)["SecretString"])
    user = secret.get("user") or secret.get("username")
    dbname = secret.get("database") or secret.get("dbname")
    return create_engine(
        f"postgresql+psycopg2://{user}:{secret['password']}@{secret['host']}:{secret.get('port',5432)}/{dbname}"
    )

def get_watermark(table):
    dynamo = boto3.client("dynamodb")
    resp = dynamo.get_item(TableName=DYNAMODB_TABLE, Key={"table_name": {"S": table}})
    if "Item" not in resp:
        return {
            "latest_id": 0,
            "last_marker": "",
            "latest_created_at": "",
            "latest_updated": ""
        }
    return {
        "latest_id": int(resp["Item"].get("latest_id", {}).get("N", 0)),
        "last_marker": resp["Item"].get("last_marker", {}).get("S", ""),
        "latest_created_at": resp["Item"].get("latest_created_at", {}).get("S", ""),
        "latest_updated": resp["Item"].get("latest_updated", {}).get("S", "")
    }

def update_watermark(table, latest_id, latest_created_at, latest_updated):
    boto3.client("dynamodb").put_item(
        TableName=DYNAMODB_TABLE,
        Item={
            "table_name": {"S": table},
            "latest_id": {"N": str(latest_id)},
            "last_marker": {"S": "exists"},
            "latest_created_at": {"S": latest_created_at},
            "latest_updated": {"S": latest_updated}
        }
    )


def append_condition(query: str, condition: str) -> str:
    return query + (" WHERE " if "WHERE" not in query else " AND ") + condition

def build_query(table_name: str, intake_marker: dict, primary_key: str) -> str:
    try:
        query = f"SELECT DISTINCT ON ({primary_key}) * FROM {table_name}"

        latest_id = intake_marker.get("latest_id", 0)
        latest_created_at = intake_marker.get("latest_created_at", "")
        latest_updated = intake_marker.get("latest_updated", "")
        latest_marker = intake_marker.get("last_marker", "")

        if latest_marker:
            if latest_id:
                query = append_condition(query, f"{primary_key} > {latest_id}")
            if latest_created_at:
                query = append_condition(query, f"created_at > '{latest_created_at}'")
            if latest_updated:
                query = append_condition(query, f"last_updated > '{latest_updated}'")

        query += f" ORDER BY {primary_key} ASC"

        logger.info("Extraction query built successfully: %s", query)
        return query

    except Exception as e:
        logger.error("Error building query: %s", e)
        return None


def fetch_incremental(engine, table):
    marker = get_watermark(table)
    query = build_query(table, marker)
    if not query:
        return pd.DataFrame()
    return pd.read_sql_query(query, engine)


def lambda_handler(event, context):
    engine = get_db_engine()
    table = event.get("table_name", "payment")  # default to "payment"
    df = fetch_incremental(engine, table)

    if df.empty:
        logger.info(f"No new rows for {table}")
        return {"status": "no_updates"}

    
    latest_id = int(df["payment_id"].max())
    latest_created_at = pd.to_datetime(df["created_at"].max()).strftime("%Y-%m-%d %H:%M:%S.%f")
    latest_updated = pd.to_datetime(df["last_updated"].max()).strftime("%Y-%m-%d %H:%M:%S.%f")

    update_watermark(table, latest_id, latest_created_at, latest_updated)

    logger.info(f"Ingested {len(df)} rows from {table}")
    return {"status": "success", "rows": len(df)}