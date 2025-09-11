import pg8000
from src.common.utils import check_create_dim_tables
from src.warehouse_lambda.app import *
import pytest
import os

@pytest.fixture
def sample_process_response():
    response = {
        "dim_counterparty": {
            "table_name": "dim_counterparty",
            "new_data": True,
            "file_name": "dim_counterparty/ingest_date=2025-09-10/run_id=326d8196-b8b1-4ef4-8b82-b7a1865ef19e/dim_counterparty_20250910101120.parquet",
            "updated_data_length": 20,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "dim_currency": {
            "table_name": "dim_currency",
            "new_data": True,
            "file_name": "dim_currency/ingest_date=2025-09-10/run_id=489efea3-8490-43ce-a39a-89d410c9d6cf/dim_currency_20250910101120.parquet",
            "updated_data_length": 3,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "null": {
            "table_name": None,
            "new_data": True,
            "file_name": "None/ingest_date=2025-09-10/run_id=1b531ae5-9199-46bf-822e-1136e0aaaaf5/None_20250910101120.parquet",
            "updated_data_length": 0,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "dim_design": {
            "table_name": "dim_design",
            "new_data": True,
            "file_name": "dim_design/ingest_date=2025-09-10/run_id=2347d215-3d78-4641-8d2a-2814934ab2da/dim_design_20250910101120.parquet",
            "updated_data_length": 673,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "dim_staff": {
            "table_name": "dim_staff",
            "new_data": True,
            "file_name": "dim_staff/ingest_date=2025-09-10/run_id=ea67961a-90d8-496e-ad6a-eb770f1e907c/dim_staff_20250910101120.parquet",
            "updated_data_length": 20,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "fact_sales_order": {
            "table_name": "fact_sales_order",
            "new_data": True,
            "file_name": "fact_sales_order/ingest_date=2025-09-10/run_id=70d86351-1df0-43f7-9051-67e2cee3d41a/fact_sales_order_20250910101120.parquet",
            "updated_data_length": 16100,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "dim_location": {
            "table_name": "dim_location",
            "new_data": True,
            "file_name": "dim_location/ingest_date=2025-09-10/run_id=5c0c8a6f-1787-4a4f-a27c-f0c1f7362b30/dim_location_20250910101120.parquet",
            "updated_data_length": 30,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "fact_payment": {
            "table_name": "fact_payment",
            "new_data": True,
            "file_name": "fact_payment/ingest_date=2025-09-10/run_id=d6212cf3-e33a-41d3-9504-21af0167b516/fact_payment_20250910101120.parquet",
            "updated_data_length": 22764,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "fact_purchase_order": {
            "table_name": "fact_purchase_order",
            "new_data": True,
            "file_name": "fact_purchase_order/ingest_date=2025-09-10/run_id=2199fa42-5fb8-4990-bed0-2492c3cd4b5c/fact_purchase_order_20250910101120.parquet",
            "updated_data_length": 6664,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "dim_payment_type": {
            "table_name": "dim_payment_type",
            "new_data": True,
            "file_name": "dim_payment_type/ingest_date=2025-09-10/run_id=d5c994a0-571e-4df3-ba6e-1c90df335827/dim_payment_type_20250910101120.parquet",
            "updated_data_length": 4,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "dim_transaction": {
            "table_name": "dim_transaction",
            "new_data": True,
            "file_name": "dim_transaction/ingest_date=2025-09-10/run_id=30bf4e9f-1b4a-4177-b27b-c30e9b9e4bff/dim_transaction_20250910101120.parquet",
            "updated_data_length": 22764,
            "insert_datetime": "2025-09-10 10:11:20"
        },
        "dim_date": {
            "table_name": "dim_date",
            "new_data": True,
            "file_name": "dim_date/ingest_date=2025-09-10/run_id=f8a8f148-fb89-415a-b3e4-0c67df72b566/dim_date_20250910101120.parquet",
            "updated_data_length": 1049,
            "insert_datetime": "2025-09-10 10:11:20"
        }
    }
    return response

def test_get_file_names(sample_process_response):
    event = sample_process_response
    files = get_file_names(event)
    print(files)
    assert len(files) == 11

@pytest.fixture
def mock_conn():
    host = "tdata-warehouse-db.c3oc2oigcmhp.eu-west-2.rds.amazonaws.com"
    port = 5432
    database = "totesysdatawarehouse"
    user = "postgres"
    password = "2025-06-de-team-grimsargh"
    # Connect to PostgreSQL
    conn = pg8000.connect(
        host=host,
        port=port,
        database=database,
        user=user,
        password=password,
        timeout=20
    )
    return conn

def test_check_create_dim_tables(mock_conn, caplog):
    conn = mock_conn
    with caplog.at_level(logging.INFO):
        check_create_dim_tables(conn)
        print(caplog.text)
        assert "succesfull" in caplog.text
    
def test_conn_warehouse():
    secret_id = "warehouse_secret"
    print(f'secret_id : {secret_id}')
    conn = get_conn(secret_id)
    print(f'[CONNECTION] : {conn}')
    cur = conn.cursor()
    cur.execute("SHOW port;")
    port = cur.fetchone()[0]

    assert port == '5432'




