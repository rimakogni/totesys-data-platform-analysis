import logging
from datetime import datetime, timezone
import pandas as pd
from src.common.marker import Marker
from src.common.db import get_pg_conn
from src.common.upload_s3 import upload_file


logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s'
                    )

logger = logging.getLogger(__name__)

def append_query(query):
    if "WHERE" not in query:
        query += " WHERE "
    else:
        query += " OR "
    return query

def bulid_query(table_name :str, intake_marker) -> str:
    try:
        query = f"SELECT DISTINCT ON (payment_id) * FROM {table_name}"
        latest_id = intake_marker['latest_id']
        latest_marker = intake_marker['last_marker']
        latest_created_at = intake_marker['latest_created_at'] 
        latest_updated = intake_marker['latest_updated']
        if latest_marker != "":
            if latest_id != 0:
                query = append_query(query)
                query += f"payment_id > {latest_id}"
            if latest_created_at != "":
                query = append_query(query)
                query += f"created_at > '{latest_created_at}'"
            if latest_updated != "":
                query = append_query(query)
                query += f"last_updated > '{latest_updated}'"
        query += " ORDER BY payment_id ASC"
        logger.info(f"extraction query build successfully")
        return query
    except Exception as e:
        logger.error(e)
        return None

def lambda_handler(event, context):
    # connect database
    conn = get_pg_conn()
    logger.info(f"connection has establisehd to external database successfully")

    # given table name
    table_name = 'payment'

    # connect marker
    dynamodb_name = 'etl_marker_tracking'
    mk = Marker(dynamodb_name, table_name)
    intake_marker = mk.get_marker_items()
    logger.info(f"successful load marker for {table_name}")
    logger.info(f"{table_name} marker content: {intake_marker}")

    # preparing query
    query = bulid_query(table_name, intake_marker)    
    
    # load table
    df = pd.DataFrame()
    if query:
        pass

    # upload to S3
    bucket_name = "totesys-raw"
    if len(df) > 0:
        datetime_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        s3_filename = upload_file(df, str(datetime_now), table_name, bucket_name)
    else:
        s3_filename = None
        datetime_now = None

    # update marker
    if s3_filename:
        mk.update_marker_item_values(df, 'payment_id', datetime_now)

    # return so process lambda could run
    # lambda will return dict:
    # {
    #    payment: {
    #    table_name: STR
    #    new_data: BOOL
    #    file_name: STR
    #    data_length: INT
    #    }
    # }
    returned_result = {
        table_name: {
            "table_name": table_name,
            "new_data": True if s3_filename else False,
            "file_name": s3_filename,
            "updated_data_length": len(df),
            "insert_datetime": datetime_now
       }
    }
    return returned_result