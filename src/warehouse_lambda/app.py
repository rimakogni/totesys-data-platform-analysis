from src.common.read_s3 import Read_s3
from src.common.db import get_conn
from src.common.utils import check_create_dim_tables
from src.common.schema_warehouse import create_table
from src.common.update_table import update_table
import boto3
import os
import logging
from botocore.exceptions import ClientError
import pandas as pd

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

for handler in logger.handlers:
    handler.setFormatter(formatter)

def get_file_names(event):
    dim_files = {}
    fact_files = {}
    other_files = {}

    for key, val in event.items():
        if key.startswith('dim_'):
            dim_files[key] = val['file_name']
        elif key.startswith('fact_'):
            fact_files[key] = val['file_name']
        # else:
        #     other_files[key] = val['file_name']

    # Combine dictionaries in the desired order
    ordered_files = {**dim_files, **other_files, **fact_files}
    return ordered_files

def lambda_handler(event, context):
    warehouse_name = "warehouse_secret"
    # STEP 1: create connection to the data warehouse
    secret_id = os.getenv("WH_SECRET_NAME", warehouse_name)
    conn = get_conn(secret_id)
    output = {}
    # STEP 2: connect to s3 process bucket using event['record']
    PROCESSED_BUCKET_NAME = "totesys-processed"
    process_bucket = os.getenv('PROCESS_BUCKET',PROCESSED_BUCKET_NAME)
    s3 = boto3.client("s3")

    try:
        s3.head_bucket(Bucket=process_bucket)
    except ClientError as e:
        logger.error(f"[ERROR] Bucket {process_bucket} does not exist or is not accessible: {str(e)}")
        return {"error": f"Bucket {process_bucket} not found"}

    # STEP 3: get schema and primary key
    # check and create dim tables
    check_create_dim_tables(conn)
    
    # STEP 4: load all file names
    files = get_file_names(event)
    logger.info(f"[INFO] process bucket files: {files}")
    rd = Read_s3(process_bucket,'',s3)
    logger.info(f"[INFO] Initiate read s3 bucket class successfully")
    tables = create_table()
    all_tables_names = list(tables['ddl'].keys())
    for table_name, file_name in files.items():
        if file_name is None:
            continue
        if table_name in all_tables_names:
            if file_name:
                logger.info(f"[INFO] Start to prepare data for {table_name} from {file_name}")
                # load table info
                table_info = create_table(table_name)
                logger.info(f"[INFO] Table Infor for {table_name}: {table_info}")
                # STEP 5: create table if not exist
                logger.info(f"[INFO] Check/Create {table_name}: {table_info["ddl"]}")
                conn.run(table_info["ddl"])
                # STEP 6: load parquet file to df  
                logger.info(f"[INFO] start to load data from {file_name}") 
                rd.file_name = file_name
                df = rd.read_parquet_from_s3()
                logger.info(f"[INFO] data loaded from {file_name}, length is {len(df)}, columns: {list(df.columns)}") 
                # STEP 7: upsert table
                primary_key = table_info['primary_key']
                logger.info(f"[INFO] update/insert table for {file_name}: {primary_key}") 
                table_output = update_table(conn, table_name, df, primary_key)
                logger.info(f"[INFO] update/insert table for {file_name} completed") 
                #table_output_key = list(table_output.keys())[0]
                output[table_name] = table_output[table_name]
                logger.info(f"[INFO] update table: {table_name} from {file_name} is completed: {table_output[table_name]}")
    conn.close()
    logger.info(f"[INFO] Warehouse Lambda Function is completed") 
    return output

    