from datetime import datetime, timezone
import logging
import boto3
import pandas as pd
import os
from botocore.exceptions import ClientError
from src.common.filter_dates import build_dim_date_from_series
from src.common.read_s3 import Read_s3
from src.common.transform import Transform
from src.common.upload_parquet import upload_file
from src.common.utils import get_process_table_name

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
for handler in logger.handlers:
    handler.setFormatter(formatter)

def get_file_names(event):
    files = {}
    for key, val in event.items():
        files[key] = val['file_name']
    return files

def lambda_handler(event, context):
    
    INGEST_BUCKET_NAME = "totesys-raw"         
    PROCESSED_BUCKET_NAME = "totesys-processed" 

    ingest_bucket = os.getenv('INGEST_BUCKET', INGEST_BUCKET_NAME)
    process_bucket = os.getenv('PROCESS_BUCKET',PROCESSED_BUCKET_NAME)
    logger.info(f"[INFO] ingest_bucket = {ingest_bucket},process_bucket = {process_bucket}")
    result = {}
    
    s3 = boto3.client("s3")

    # Validate buckets exist
    for bucket_name in [ingest_bucket, process_bucket]:
        try:
            s3.head_bucket(Bucket=bucket_name)
        except ClientError as e:
            logger.error(f"Bucket {bucket_name} does not exist or is not accessible: {str(e)}")
            return {"error": f"Bucket {bucket_name} not found"}

    # STEP 1: extract file names
    files = get_file_names(event)
    # STEP 2: initiate date series for storing date values 
    date_series = pd.Series()
    # STEP 3: load csv file from s3 bucket to dataframe
    rd = Read_s3(ingest_bucket,'',s3)
    datetime_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    
    for table_name, file_name in files.items():
        process_df = pd.DataFrame()
        target_table_name = get_process_table_name(table_name)
        target_file_name = None
        
        if file_name:
            rd.file_name = file_name
            df = rd.read_csv_from_s3()
            tf = Transform(table_name,df,files,rd)
            process_df, target_table_name = tf.get_transform()
            logger.info(f"[INFO] Start build {target_table_name} ...")
            _date = tf.get_dates()
            date_series = pd.concat([date_series, _date])
            target_file_name = upload_file(process_df, datetime_now,target_table_name, process_bucket)
            logger.info(f"[INFO] complete built successful: {target_table_name}")
        result[target_table_name]={
                                    "table_name": target_table_name,
                                    "new_data": True if target_file_name else False,
                                    "file_name": target_file_name,
                                    "updated_data_length": len(process_df),
                                    "insert_datetime": datetime_now
                                  }
    target_table_name = "dim_date"
    if len(date_series) > 0:
        logger.info(f"[INFO] Start build {target_table_name} ...")
        # logger.info(f"[INFO] date_series =  {date_series}")
        dim_date = build_dim_date_from_series(date_series)
        target_file_name = upload_file(dim_date, datetime_now,target_table_name, process_bucket)
    else:
        dim_date = pd.DataFrame()
        target_file_name = None
    
    result[target_table_name]={
                                "table_name": target_table_name,
                                "new_data": True if target_file_name else False,
                                "file_name": target_file_name,
                                "updated_data_length": len(dim_date),
                                "insert_datetime": datetime_now
                                }
    logger.info(f"[INFO] complete built successful: {target_table_name}")
    logger.info("Processing completed successfully.")
    return  result

