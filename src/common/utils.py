import pandas as pd
import logging
from src.common.schema import Tables
from src.common.schema_warehouse import create_table

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s'
                    )

logger = logging.getLogger(__name__)

def to_boolean(series):
    if pd.api.types.is_bool_dtype(series):
        # Already boolean, return the original seires
        return series.astype('boolean')
    elif pd.api.types.is_integer_dtype(series):
        # if Integers: 0/1
        return series.astype(bool).astype('boolean')
    elif pd.api.types.is_object_dtype(series):
        # Strings: 'TRUE'/'FALSE', 'true'/'false', '1'/'0'
        series_lower = series.str.lower()
        return series_lower.map({'true': True, 'false': False, '1': True, '0': False}).astype('boolean')
    else:
        # fallback: attempt conversion
        return series.astype('boolean')
    
def get_process_table_name(table_name):
    try:
        if hasattr(Tables, table_name):
            transform_tb = list(getattr(Tables, table_name).keys())[0]
            return transform_tb
        else:
            logging.warning(f"Table '{table_name}' not found in Tables.")
            return f"{table_name}-None"   
    except Exception as e:
        logger.error(e)
        return None
    
def get_data_to_dict(db, query_results):
    keys = [c['name'] for c in db.columns]
    results = [dict(zip(keys, row)) for row in query_results]
    return results

def check_create_dim_tables(conn):
    
    table_info = create_table()
    create_tables = table_info["ddl"]
    dim_table_names = list(create_tables.keys())
    dim_table_names = [x for x in dim_table_names if 'dim_' in x]
    logging.info(f"[INFO] check and create dim tables: {dim_table_names}")
    for table_name in dim_table_names:
        try:
            logging.info(f"[INFO] check and create tables: {table_name}")
            sql = create_tables[table_name]
            logging.info(f"[INFO] attempt execute sql: {sql}")
            cursor = conn.cursor()
            cursor.execute(sql)
            conn.commit()
            logging.info(f"[INFO] executed {table_name} succesfull")
            cursor.close()
        except Exception as e:
            logging.error(f'[ERROR] execute {table_name} failed: {e}')

