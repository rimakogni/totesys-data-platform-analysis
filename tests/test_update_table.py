import pytest
import logging
import re
import pandas as pd
from unittest.mock import MagicMock
from src.common.update_table import *
from src.common.schema_warehouse import create_table

class MockCursor:
    def __init__(self, conn):
        self.conn = conn
        self.last_result = []

    def execute(self, sql):
        self.conn.runs.append(sql)   # Store SQL
        self.last_result = self.conn.run(sql)

    @property
    def description(self):
        # Always return a description matching the columns returned
        if self.last_result:
            return [('payment_id',)]
        return [('payment_id',)]  # <-- ensures fetchall() is called even if empty

    def fetchall(self):
        return self.last_result

    def close(self):
        pass


class MockConnection:
    def __init__(self, existing_data=None, columns=None):
        self.existing_data = existing_data or []
        self.columns = columns or [{'name': 'payment_id'}]
        self.runs = []

    def cursor(self):
        return MockCursor(self)

    def commit(self):
        pass

    def rollback(self):
        pass

    def run(self, sql):
        # Only filter existing_data for SELECT ... IN (...) queries
        if "SELECT" in sql.upper() and "WHERE" in sql.upper() and "IN" in sql.upper():
            match = re.search(r"in\s*\((.*?)\)", sql, re.IGNORECASE)
            if match:
                ids_str = match.group(1)
                ids = []
                for x in ids_str.split(","):
                    x = x.strip().strip("'")
                    try:
                        ids.append(int(x))
                    except ValueError:
                        ids.append(x)
                return [row for row in self.existing_data if row[0] in ids]
        # For all other queries, return empty list
        return []
        

@pytest.fixture
def mock_conn():
    # Default mock with no existing data
    return MockConnection(existing_data=[], columns=[{'name': 'payment_id'}])

@pytest.fixture
def mock_sample_payment_df():
    df = pd.DataFrame()
    df['payment_record_id'] = [None,None,None,None,None]
    df['payment_id'] = [1,2,3,4,5]
    df['created_date'] = ['03/11/2022', '03/11/2022', '03/11/2022', '03/11/2022', '03/11/2022']
    df['created_time'] = ['14:20:52', '14:20:52', '14:20:52', '14:20:52', '14:20:52']
    df['last_updated_date'] = ['07/11/2022', '03/11/2022', '03/11/2022', '07/11/2022', '03/11/2022']
    df['last_updated_time'] = ['07:55:12', '14:20:52', '14:20:52', '07:55:12', '14:20:52']
    df['transaction_id'] = [1,2,3,4,5]
    df['counterparty_id'] = [17,15,18,11,17]
    df['payment_amount'] = [56925.44,552548.62,205952.22,134075.69,57067.2]
    df['currency_id'] = [2,2,3,2,2]
    df['payment_type_id'] = [3,3,1,3,3]
    df['paid'] = [True,False,False,True,False]
    df['payment_date'] = ['07/11/2022','04/11/2022','03/11/2022','07/11/2022','06/11/2022']

    df_exist = pd.DataFrame({
        "payment_record_id": [1, 2],
        'payment_id': [1,3],
        'created_date': ['03/11/2022',  '03/11/2022'],
        'created_time': ['14:20:52', '14:20:52'],
        'last_updated_date': ['07/11/2024', '03/11/2024'],
        'last_updated_time': ['237:55:12', '23:20:52'],
        'transaction_id': [1,3],
        'counterparty_id': [17,18],
        'payment_amount': [56925.44,205952.22],
        'currency_id': [2,3],
        'payment_type_id': [3,1],
        'paid': [True,False],
        'payment_date': ['07/11/2024','03/11/2024']
        })
    return df, df_exist

@pytest.fixture
def mock_sample_date_df():
    df = pd.DataFrame({
        "date_id": [20250907, 20250908],
        'date': ['2025-09-07','2025-09-08'],
        'year': [2025, 2025],
        'month': [9, 9],
        'day': [7, 8],
        'day_of_week': [7, 1],
        'day_name': ['Sunday', 'Monday'],
        'month_name': ['September','September'],
        'quarter': [3, 3]
        })
    return df

@pytest.fixture
def mock_sample_dim_currency_df():
    df = pd.DataFrame()
    df['currency_id']	= [1,2,3]
    df['currency_code']	= ['GBP','USD','EUR']
    df['created_at']	= ['03/11/2022  14:20:50','03/11/2022  14:20:50','03/11/2022  14:20:50']
    df['last_updated']  = ['03/11/2022  14:20:50','03/11/2022  14:20:50','03/11/2022  14:20:50']
    return df

def test_getting_primary_key_from_schema_none_given_primary_key(mock_conn, mock_sample_payment_df, caplog):
    data_df, _ = mock_sample_payment_df
    table_name = 'fact_payment'
    pr_key = create_table(table_name)
    pr_key = pr_key['primary_key']
    print(f"\nprimary_key: {pr_key}")
    with caplog.at_level(logging.INFO):
        output = update_table(mock_conn, table_name, data_df, pr_key)
        print(f"caplog: \n{caplog.text}\n")
        print(f"update_table output: \n{output}")
        assert "payment_id" in caplog.text
        assert output[table_name]['Inserts']['number of inserts'] == 5

def test_getting_primary_key_from_schema_given_primary_key(mock_conn, mock_sample_dim_currency_df, caplog):
    data_df = mock_sample_dim_currency_df
    table_name = 'dim_currency'
    pr_key = create_table(table_name)
    pr_key = pr_key['primary_key']
    print(f"\nprimary_key: {pr_key}")
    with caplog.at_level(logging.INFO):
        output = update_table(mock_conn, table_name, data_df, pr_key)
        print(f"caplog: \n{caplog.text}\n")
        print(f"update_table output: \n{output}")
        assert "currency_id" in caplog.text

def test_update_table_retrieves_existing_data(mock_sample_payment_df, caplog):
    data_df, df_exist = mock_sample_payment_df
    table_name = 'fact_payment'
    #pr_key = {'payment_id': None}
    pr_key = create_table(table_name)['primary_key']
    with caplog.at_level(logging.INFO):
        mock_conn = MockConnection(existing_data=[(x,) for x in df_exist['payment_id'].tolist()], columns=[{'name': 'payment_id'}])

        output = update_table(mock_conn, table_name, data_df, pr_key)

        # Check that SQL was constructed correctly
        sql_called = mock_conn.runs[0]
        print(f"\nsql_called: \n{sql_called}\n")
        print(f"caplog: \n{caplog.text}\n")
        print(f"update_table output: \n{output}")
        assert "SELECT payment_id FROM fact_payment" in sql_called
        #assert "[{'payment_id': 1}, {'payment_id': 3}]" in caplog.text
        assert "[1, 3]" in caplog.text

def test_update_table_retrieves_none_existing_data(mock_sample_payment_df, caplog):
    data_df, df_exist = mock_sample_payment_df
    data_df = data_df.query('payment_id not in [1, 3]')
    print('\n',data_df)
    table_name = 'fact_payment'
    # pr_key = {'payment_id': None}
    pr_key = create_table(table_name)['primary_key']
    print(f"pr_key: {pr_key}")
    with caplog.at_level(logging.INFO):
        mock_conn = MockConnection(existing_data=[(x,) for x in df_exist['payment_id'].tolist()], columns=[{'name': 'payment_id'}])
        print(f"\nmock table: {mock_conn.run('SELECT payment_id FROM fact_payment')}")
        update_table(mock_conn, table_name, data_df, pr_key)

        sql_called = mock_conn.runs[0]
        print(sql_called)
        print(caplog.text)
        assert "SELECT payment_id FROM fact_payment" in sql_called
        assert "[]" in caplog.text 

def test_get_query_output_for_none_output(mock_sample_payment_df):
    data_df, df_exist = mock_sample_payment_df
    data_df = data_df.query('payment_id not in [1, 3]')
    table_name = 'fact_payment'
    prim_key = 'payment_id'
    prim_id = tuple(data_df[prim_key].tolist())
    print('\n',data_df)
    mock_conn = MockConnection(existing_data=[(x,) for x in df_exist[prim_key].tolist()], columns=[{'name': prim_key}])
    sql = f"SELECT {prim_key} FROM {table_name} WHERE {prim_key} in {prim_id}"
    query_out = execute_sql(mock_conn, sql)
    print(f"query outputs: {query_out}")
    assert query_out == []

def test_build_update_query(mock_sample_payment_df):
    data_df, _ = mock_sample_payment_df
    table_name = 'fact_payment'
    primary_key = 'payment_id'
    actual_primary_key = 'payment_record_id'
    indx = 4
    primary_val = tuple(data_df[primary_key].tolist())[indx]
    row_data = data_df.loc[indx,:]
    out_query = build_update_query(table_name, primary_key, primary_val, actual_primary_key, row_data)
    print('\n',out_query)
    assert isinstance(out_query,str)

def test_build_update_query_with_given_primary_key(mock_sample_date_df):
    df = mock_sample_date_df
    table_name = 'dim_date'
    primary_key = 'date_id'
    actual_primary_key = True
    print('\n')
    for indx in range(len(df)):
        primary_val = tuple(df[primary_key].tolist())[indx]
        row_data = df.loc[indx,:]
        out_query = build_update_query(table_name, primary_key, primary_val, actual_primary_key, row_data)
        print(out_query)
    assert isinstance(out_query,str)

def test_build_insert_query_with_given_primary_key(mock_sample_date_df):
    df = mock_sample_date_df
    table_name = 'dim_date'
    actual_primary_key = True
    print('\n')
    out_query = build_insert_query(table_name, actual_primary_key, True,df)
    print(out_query)
    assert isinstance(out_query,str)

def test_build_insert_query_without_given_primary_key(mock_sample_payment_df):
    data_df, _ = mock_sample_payment_df
    table_name = 'fact_payment'
    actual_primary_key = 'payment_record_id'
    print('\n')
    out_query = build_insert_query(table_name, actual_primary_key, table_name, data_df)
    print(out_query)
    assert isinstance(out_query,str)

def test_build_sample_dim_date_data_in_update_table(mock_sample_date_df, mock_conn, caplog):
    df = mock_sample_date_df
    table_name = 'dim_date'
    pr_key = create_table(table_name)
    pr_key = pr_key['primary_key']
    print(f"\n pr_key: {pr_key}")
    print('\n')
    with caplog.at_level(logging.INFO):
        output = update_table(mock_conn, table_name, df, pr_key)
        print(f"caplog: \n {caplog.text}")
        print(f"update table output: \n {output}")
        assert isinstance(output,dict)

def test_build_sample_dim_date_data_in_single_line(mock_sample_date_df, mock_conn, caplog):
    df = mock_sample_date_df.loc[[0]].copy()
    print(df)
    table_name = 'dim_date'
    pr_key = create_table(table_name)
    pr_key = pr_key['primary_key']
    print(f"\n pr_key: {pr_key}")
    print('\n')
    with caplog.at_level(logging.INFO):
        output = update_table(mock_conn, table_name, df, pr_key)
        print(f"caplog: \n {caplog.text}")
        print(f"update table output: \n {output}")
        assert isinstance(output,dict)

def test_build_sample_fact_payment_in_single_line(mock_sample_payment_df, mock_conn, caplog):
    data_df, _ = mock_sample_payment_df
    df = data_df.loc[[0]].copy()
    print(df)
    table_name = 'fact_payment'
    pr_key = create_table(table_name)
    pr_key = pr_key['primary_key']
    print(f"\n pr_key: {pr_key}")
    print('\n')
    with caplog.at_level(logging.INFO):
        output = update_table(mock_conn, table_name, df, pr_key)
        print(f"caplog: \n {caplog.text}")
        print(f"update table output: \n {output}")
        assert isinstance(output,dict)

def test_get_designed_table_columns():
    table_names = create_table()
    table_names = list(table_names['ddl'].keys())
    desired_cols = {"dim_date":  ['date_id','year','month','day','day_of_week','day_name',     'month_name','quarter'],
                    "dim_staff": ['staff_id' ,
                        'first_name' ,
                        'last_name' ,
                        'department_name' ,
                        'location' ,
                        'email_address'],
                    "dim_location":  [
                        'location_id' ,
                        'address_line_1' ,
                        'address_line_2' ,
                        'district' ,
                        'city' ,
                        'postal_code' ,
                        'country' ,
                        'phone' ],
                    "dim_design":  ['design_id',
                        'design_name',
                        'file_location',
                        'file_name'],
                    "dim_currency":  ['currency_id',
                        'currency_code',
                        'currency_name'],
                    "dim_transaction":  ['transaction_id',
                        'transaction_type',
                        'sales_order_id',
                        'purchase_order_id'],
                    "dim_payment_type": [
                        'payment_type_id',
                        'payment_type_name'],
                    "dim_counterparty": [
                        'counterparty_id',
                        'counterparty_legal_name',
                        'counterparty_legal_address_line_1',
                        'counterparty_legal_address_line_2',
                        'counterparty_legal_district',
                        'counterparty_legal_city',
                        'counterparty_legal_postal_code',
                        'counterparty_legal_country',
                        'counterparty_legal_phone_number'],
                    "fact_purchase_order": [
                        'purchase_record_id',
                        'purchase_order_id',
                        'created_date',
                        'created_time',
                        'last_updated_date',
                        'last_updated_time',
                        'staff_id',
                        'counterparty_id',
                        'item_code',
                        'item_quantity',
                        'item_unit_price',
                        'currency_id',
                        'agreed_delivery_date',
                        'agreed_payment_date',
                        'agreed_delivery_location_id'],
                    "fact_payment":  ['payment_record_id',
                        'payment_id',
                        'created_date',
                        'created_time',
                        'last_updated_date',
                        'last_updated_time',
                        'transaction_id',
                        'counterparty_id',
                        'payment_amount',
                        'currency_id',
                        'payment_type_id',
                        'paid',
                        'payment_date'],
                    "fact_sales_order": [
                        'sales_record_id',
                        'sales_order_id',
                        'created_date',
                        'created_time',
                        'last_updated_date',
                        'last_updated_time',
                        'sales_staff_id',
                        'counterparty_id',
                        'units_sold',
                        'unit_price',
                        'currency_id',
                        'design_id',
                        'agreed_payment_date',
                        'agreed_delivery_date',
                        'agreed_delivery_location_id']
                }
    for table_name in table_names:
        cols = get_designed_table_columns(table_name)
        target_cols = desired_cols[table_name]
        print(f"{table_name}: {cols}")
        assert cols == target_cols