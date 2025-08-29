import logging
from datetime import datetime, timezone
import pandas as pd
from src.common.marker import Marker
from src.common.db import get_pg_conn
from src.common.upload_s3 import upload_file
from src.common.load_data import build_query
import os

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s'
                    )

logger = logging.getLogger(__name__)


def lambda_handler(event, context):
    # connect database
    conn = get_pg_conn()
    logger.info(f"connection has establisehd to external database successfully")

    # given table name
    TABLES = [
              "counterparty",
              "currency",
              "department",
              "design",
              "staff",
              "sales_order",
              "address",
              "payment",
              "purchase_order",
              "payment_type",
              "transaction"
              ]
    primary_keys = ['counterparty_id',
                   'currency_id',
                   'department_id',
                   'design_id',
                   'staff_id',
                   'sales_order_id',
                   'address_id',
                   'payment_id',
                   'purchase_order_id',
                   'payment_type_id',
                   'transaction_id']

    returned_result = {}

    # Default dynamodb and s3 bucket name
    default_dynamodb_name = 'etl_marker_tracking'
    default_bucket_name = 'totesys-raw'

    # override with environment variables if available
    dynamodb_name = os.getenv('DYNAMODB_NAME', default_dynamodb_name)
    bucket_name = os.getenv('S3_BUCKET', default_bucket_name)

    for i, table_name in enumerate(TABLES):
      primary_key = primary_keys[i]
      # connect marker
      mk = Marker(dynamodb_name, table_name)
      intake_marker = mk.get_marker_items()
      logger.info(f"successful load marker for {table_name}")
      logger.info(f"{table_name} marker content: {intake_marker}")

      # preparing query
      query = build_query(table_name, intake_marker, primary_key)    
      
      # load table
      df = pd.DataFrame()
      if query:
          df = pd.read_sql_query(query, conn)

      # upload to S3
      if len(df) > 0:
          logger.info(f"new or updated data is found in the table:{table_name}")
          datetime_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
          s3_filename = upload_file(df, str(datetime_now), table_name, bucket_name)
      else:
          logger.info(f"no change is found in the table:{table_name}")
          s3_filename = None
          datetime_now = None

      # update marker
      if s3_filename:
          mk.update_marker_item_values(df, primary_key, datetime_now)
      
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
      returned_result[table_name] = {
                                      "table_name": table_name,
                                      "new_data": True if s3_filename else False,
                                      "file_name": s3_filename,
                                      "updated_data_length": len(df),
                                      "insert_datetime": datetime_now
                                    }
    logger.info(f"lambda ingestion is completed:{returned_result}")
    return returned_result