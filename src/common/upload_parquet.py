import boto3
import logging
from datetime import datetime
from botocore.exceptions import ClientError
import pandas as pd
import io
import uuid

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def generate_file_name(now :str, table_name :str) -> str:
    # expect file name format:
    # example: s3://{bucket_name}/{table_name}/ingest_date=YYYY-MM-DD/run_id={UUID}/part-0000.parquet
    try:
        new_uuid = uuid.uuid4()

        dt = datetime.strptime(now, "%Y-%m-%d %H:%M:%S")
        ingest_date = dt.strftime("%Y-%m-%d")
        formatted_str = dt.strftime("%Y%m%d%H%M%S")
        file = f"{table_name}_{formatted_str}.parquet"
        file_name = f"{table_name}/ingest_date={ingest_date}/run_id={new_uuid}/{file}"
        return file_name
    except Exception as e:
        logging.error(e)

def upload_file(df: pd.DataFrame, now_datetime: str, table_name: str, bucket_name: str = "totesys-process"):
    # Upload the file
    try:
        s3_client = boto3.client('s3')
        file_name = generate_file_name(now_datetime, table_name)
        buf = io.BytesIO()
        df.to_parquet(buf, engine="pyarrow", compression=None, index=False)
        buf.seek(0)
        s3_client.put_object(
                Bucket = bucket_name, 
                Key = file_name, 
                Body=buf.getvalue()
        )
        logging.info(f"File uploaded successfully: s3://{bucket_name}/{file_name}")
        return file_name
    except ClientError as e:
        logging.error(e)
        return None
