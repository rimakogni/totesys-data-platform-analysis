import pandas as pd
import numpy as np
import numbers
from datetime import date, datetime, time
import logging
import re
from src.common.schema_warehouse import create_table

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def get_designed_table_columns(table_name):
    table_sql = create_table(table_name)["ddl"]
    columns_part = re.search(r"\((.*)\)", table_sql, re.S).group(1)
    columns = []
    for line in columns_part.splitlines():
        line = line.strip().rstrip(",")
        if not line or line.upper().startswith("FOREIGN KEY"):
            continue
        col_name = line.split()[0]
        columns.append(col_name)
    return columns

def execute_sql(conn, sql):
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        result = cursor.fetchall() if cursor.description else None
        conn.commit()
        return result
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()

def format_value_for_sql(value):
    import pandas as pd
    if pd.isna(value):
        return "NULL"
    elif isinstance(value, (bool, np.bool_)):
        return "TRUE" if value else "FALSE"
    elif isinstance(value, (numbers.Number)):
        if isinstance(value, float):
            return format(value, ".2f")
        return str(value)
    elif isinstance(value, (date, datetime, time)):
        return f"'{value.strftime('%Y-%m-%d')}'" if isinstance(value, (date, datetime)) else f"'{value}'"
    else:
        s = str(value)
        if s.lower() in ["true", "false"]:
            s = s.upper()
        return f"'{s.replace('\'', '\'\'')}'"

def build_update_query(table_name: str, primary_key: str, primary_index, actual_primary_key, row_data: pd.Series) -> str:
    exclude_cols = [primary_key]
    if isinstance(actual_primary_key, str):
        exclude_cols.append(actual_primary_key)
    
    expected_cols = get_designed_table_columns(table_name)
    set_clauses = []
    for col, val in row_data.items():
        if col in expected_cols and col not in exclude_cols:
            set_clauses.append(f"{col} = {format_value_for_sql(val)}")
    
    # Build WHERE clause
    if isinstance(primary_index, (date, datetime)):
        where_clause = f"{primary_key} = '{primary_index.strftime('%Y-%m-%d')}'"
    else:
        where_clause = f"{primary_key} = {format_value_for_sql(primary_index)}"
    
    return f"UPDATE {table_name} SET {', '.join(set_clauses)} WHERE {where_clause};"

def build_insert_query(table_name: str, actual_primary_key: str, prim_key: str, df: pd.DataFrame) -> str:
    expected_cols = get_designed_table_columns(table_name)
    if isinstance(prim_key, str):
        insert_cols = [c for c in df.columns if c != actual_primary_key]
    else:
        insert_cols = list(df.columns)
    
    insert_cols_str = f"({', '.join(insert_cols)})"
    rows = []
    for _, row in df.iterrows():
        values = [format_value_for_sql(row[col]) for col in insert_cols if col in expected_cols]
        rows.append(f"({', '.join(values)})")
    
    return f"INSERT INTO {table_name} {insert_cols_str} VALUES {', '.join(rows)};"

def update_table(conn, table_name: str, df: pd.DataFrame, primary_key: dict = {}):
    try:
        output = {table_name: {'Updates': {}, 'Inserts': {}}}
        if not primary_key:
            logger.warning(f"[WARNING] the table: {table_name}'s primary key NOT FOUND")
            return {}
        
        prim_key = list(primary_key.keys())[0]
        actual_primary_key = primary_key[prim_key]
        non_insert_prim_key = prim_key
        if isinstance(actual_primary_key, str):
            prim_key = actual_primary_key
        
        
        logger.info(f"[INFOR] the table: {table_name}'s primary key is: {prim_key}")

        # Format primary keys for SQL
        if pd.api.types.is_datetime64_any_dtype(df[prim_key]):
            primary_keys_values = tuple(df[prim_key].dt.strftime('%Y-%m-%d'))
            primary_keys_values_sql = "(" + ", ".join(f"'{v}'" for v in primary_keys_values) + ")"
        else:
            primary_keys_values = tuple(df[prim_key].tolist())
            primary_keys_values_sql = str(primary_keys_values)
        
        sql = f"SELECT {prim_key} FROM {table_name} WHERE {prim_key} IN {primary_keys_values_sql}"
        logger.info(f"[INFOR] LOOK UP SQL: {sql}")
        existing = execute_sql(conn, sql)
        indx = [x[0] for x in existing] if existing else []
        logger.info(f"[INFOR] table: {table_name} found existing primary keys: {indx}")

        # Update existing rows
        output[table_name] = {}
        if indx:
            for i in indx:
                row_to_update = df.loc[df[prim_key] == i].iloc[0]
                logger.info(f"[INFOR] Start to Update {table_name} for {prim_key}: {i}")
                sql_update = build_update_query(table_name, prim_key, i, non_insert_prim_key, row_to_update)
                logger.info(f"[INFOR] UPDATE SQL: {sql_update}")
                execute_sql(conn, sql_update)
            output[table_name]['Updates'] = {prim_key: indx, 'number of updates': len(indx)}
        
        # Insert remaining rows
        remaining_idx = [v for v in primary_keys_values if v not in indx]
        if remaining_idx:
            df_to_insert = df[df[prim_key].isin(remaining_idx)].copy()
            logger.info(f"[INFOR] Start to Insert {table_name} for non_insert_prim_key: {prim_key} actual_primary_key: {actual_primary_key}")
            sql_insert = build_insert_query(table_name, non_insert_prim_key, actual_primary_key, df_to_insert)
            logger.info(f"[INFOR] INSERT SQL: {sql_insert}")
            execute_sql(conn, sql_insert)
            output[table_name]['Inserts'] = {prim_key: remaining_idx, 'number of inserts': len(remaining_idx)}
        
        return output
    except Exception as e:
        logger.error(e)
        return {}
