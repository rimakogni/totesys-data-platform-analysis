import pandas as pd
import logging
import os
import numbers
import numpy as np
import re
from src.common.utils import get_data_to_dict
from src.common.schema_warehouse import create_table
from datetime import date, time, datetime

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
for handler in logger.handlers:
    handler.setFormatter(formatter)

def execute_sql(conn, sql):
    cursor = conn.cursor()
    try:
        cursor.execute(sql)

        # If the query returns rows (like SELECT), fetch them
        if cursor.description is not None:
            result = cursor.fetchall()
        else:
            result = None

        conn.commit()
        return result
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()

def get_designed_table_columns(table_name):
    table_sql = create_table(table_name)["ddl"]
    columns_part = re.search(r"\((.*)\)", table_sql, re.S).group(1)

    columns = []
    for line in columns_part.splitlines():
        line = line.strip().rstrip(",")  # remove spaces + trailing commas
        if not line or line.upper().startswith("FOREIGN KEY"):  
            continue  # skip empty lines & foreign key constraints
        col_name = line.split()[0]  # first token = column name
        columns.append(col_name)
    return columns

def build_update_query(table_name: str, primary_key: str, primary_index, actual_primary_key, row_data: dict) -> str:
    # filter out None values and the primary key (we don't want to update the primary key)
    logger.info(f"[INFOR] the table: {table_name} drop columns:{primary_key}, {actual_primary_key}")
    if isinstance(actual_primary_key, str):
        exclude_columns = [primary_key, actual_primary_key]
    else:
        exclude_columns = [primary_key]
    
    update_data = {k: v for k, v in row_data.items() if k not in exclude_columns}
    expected_cols = get_designed_table_columns(table_name)
    # build SET clause
    set_clauses = []
    for column, value in update_data.items():
        if column in expected_cols:
            if value is None:
                set_clauses.append(f"{column} = NULL")
            elif isinstance(value, (bool, np.bool_)):
                set_clauses.append(f"{column} = {'TRUE' if value else 'FALSE'}")
            elif isinstance(value, (numbers.Number)):
                if isinstance(value, float):
                    value = format(value, '.2f')
                set_clauses.append(f"{column} = {value}")
            elif isinstance(value, (date, time, datetime)):
                set_clauses.append(f"{column} = '{value}'")
            else:
                # Escape single quotes in string values
                str_value = str(value) if value is not None else ""
                if str_value.lower() == "true" or str_value.lower() == "false":
                    str_value = str_value.upper()
                escaped_value = str_value.replace("'", "''")
                set_clauses.append(f"{column} = '{escaped_value}'")
    
    # build WHERE clause
    if isinstance(primary_index, (numbers.Number, bool)):
        where_clause = f"{primary_key} = {primary_index}"
    elif isinstance(primary_index, (date, time, datetime)):
        where_clause = f"{primary_key} = '{primary_index}'"
    else:
        escaped_primary = str(primary_index).replace("'", "''")
        where_clause = f"{primary_key} = '{escaped_primary}'"
    
    query = f"UPDATE {table_name} SET {', '.join(set_clauses)} WHERE {where_clause};"
    return query

def build_insert_query(table_name: str, actual_primary_key: str, prim_key :str,df: pd.DataFrame) -> str:
    cols = list(df.columns)
    expected_cols = get_designed_table_columns(table_name)
    if isinstance(prim_key, str):
        insert_cols = [k for k in cols if k != actual_primary_key]
        #df = df.drop(actual_primary_key, axis=1, inplace=True)
    else:
        insert_cols = cols
    logger.info(f"[INFOR] the table: {table_name} columns: {insert_cols} where the primary_key = {actual_primary_key}")
    insert_cols_str = "(" + ", ".join(insert_cols) + ")"
    rows = []
    for _, row in df.iterrows():
        values = []
        for col in insert_cols:
            if col in expected_cols:
                value = row[col]
                # Handle different data types
                if value is None:
                    values.append(f"NULL")
                elif isinstance(value, (bool, np.bool_)):
                    values.append(f"'TRUE' if value else 'FALSE'")
                elif isinstance(value, (numbers.Number)):
                    if isinstance(value, float):
                        value = format(value, '.2f')
                    values.append(f"value")
                elif isinstance(value, (date, time, datetime)):
                    values.append(f"'value'")
                else:
                    # Escape single quotes in string values
                    str_value = str(value) if value is not None else ""
                    if str_value.lower() == "true" or str_value.lower() == "false":
                        str_value = str_value.upper()
                    escaped_value = str_value.replace("'", "''")
                    values.append(f"'{escaped_value}'")

                # if pd.isna(value):
                #     values.append('NULL')
                # elif isinstance(value, (bool, np.bool_)):
                #     values.append('TRUE' if value else 'FALSE')
                # elif isinstance(value, int):
                #     values.append(str(value))
                # elif isinstance(value, float):
                #     values.append(format(value, '.2f'))
                # elif isinstance(value, str):
                #     if value.lower() == "true" or value.lower() == "false":
                #         value = value.upper()
                #     escaped_value = value.replace("'", "''")
                #     values.append(f"'{escaped_value}'")
                # elif isinstance(value, pd.Timestamp):
                #     values.append(f"'{value.strftime('%Y-%m-%d')}'")
                # else: 
                #     # Fallback: convert to string, escape single quotes, and quote
                #     escaped_value = str(value).replace("'", "''")
                #     values.append(f"'{escaped_value}'")
        rows.append(f"({', '.join(values)})")
    rows_str = ", ".join(rows)
    query = f"INSERT INTO {table_name} {insert_cols_str} VALUES {rows_str};"
    return query


def update_table(conn, table_name :str, df :pd.DataFrame, primary_key: dict = {}):
    try:
        # using primary key to check if data exist
        output = {table_name: {'Updates': {}, 'Inserts': {}}}
        if primary_key != {}:
            #table_schema = create_table(table_name)["ddl"]
            prim_key = list(primary_key.keys())[0]
            non_insert_prim_key = prim_key
            actual_primary_key = primary_key[prim_key] # True or string
            if isinstance(actual_primary_key, str):
                prim_key = actual_primary_key
            logger.info(f"[INFOR] the table: {table_name}'s primary key is: {prim_key}")

            # get return from table for primary key values
            primary_keys_values = tuple(df[prim_key].tolist())
            # check if primary keys from incoming table exists in the exising table
            sql = f"SELECT {prim_key} FROM {table_name} WHERE {prim_key} in {primary_keys_values}"
            existing = execute_sql(conn, sql)
            logger.info(f"[INFOR] table: {table_name} wish query: {sql} check if existing: {existing}")
            if existing:
                # existing = get_data_to_dict(conn, existing)
                # indx = [x[prim_key] for x in existing]  
                indx = [x[0] for x in existing]  
            else:
                indx = None
            logger.info(f"[INFOR] the table: {table_name} with primary key: {prim_key} found items: {indx}")

            # update table according to primary_key values which is indx
            output[table_name] = {}
            if indx:
                for i in indx:
                    sql = build_update_query(table_name, prim_key, i, non_insert_prim_key, df.loc[df[prim_key] == i].iloc[0])
                    logger.info(f"[INFOR] the table: {table_name} has updated: {sql}")
                    # conn.run(sql)
                    execute_sql(conn, sql)
                output[table_name]['Updates']={prim_key: indx, 'number of updates': len(indx)} 
                remaining_idx = list(filter(lambda x: x not in indx, primary_keys_values))
            else:
                remaining_idx = list(primary_keys_values)
            
            if len(remaining_idx) > 0:
                df = df.loc[df[prim_key].isin(remaining_idx), :].copy()
                logger.info(f"[INFOR] insert the table: {table_name} length: {len(df)}, non_insert_prim_key: {non_insert_prim_key}, prim_key: {actual_primary_key}")
                sql = build_insert_query(table_name, non_insert_prim_key, actual_primary_key, df)
                logger.info(f"[INFOR] the table: {table_name} has inserted: {sql}")
                # conn.run(sql)
                execute_sql(conn, sql)
                output[table_name]['Inserts']={prim_key: remaining_idx, 'number of inserts': len(remaining_idx)} 
            return output
        else:
            logger.warning(f"[WARNING] the table: {table_name}'s primary key NOT FOUND")
            return {}
    except Exception as e:
        logger.error(e)
        return {}
