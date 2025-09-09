#from src.common.schema_warehouse import create_table
from src.common.update_table import update_table

def lambda_handler(event, context):
    # STEP 1: create connection to the data warehouse

    # STEP 2: connect to s3 process bucket using event['record']

    # STEP 3: load parquet file to df

    # STEP 4: get schema and primary key
    # table_info = create_table(table_name)

    # STEP 5: create table if not exist
    # conn.run(table_info["ddl"])

    # STEP 6: upsert table
    #primary_key = table_info['primary_key']
    #output = update_table(conn, table_name, df, primary_key)
    
    #conn.close()

    pass