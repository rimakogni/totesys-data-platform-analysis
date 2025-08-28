import logging
from src.common.marker import Marker
from src.common.db import get_pg_conn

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
    table_name = 'payment'
    conn = get_pg_conn()
    logger.info(f"connection has establisehd to external database successfully")

    # connect marker
    dynamodb_name = 'etl_marker_tracking'
    mk = Marker(dynamodb_name, table_name)
    intake_marker = mk.get_marker_items()
    logger.info(f"successful load marker for {table_name}")
    logger.info(f"{table_name} marker content: {intake_marker}")

    # preparing query
    query = bulid_query(table_name, intake_marker)    
    
    # load table
    if query:
        pass

    # upload to S3


    # update marker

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
    return None