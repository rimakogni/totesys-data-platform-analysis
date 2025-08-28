import pytest
from unittest.mock import patch, MagicMock
import json
from src.ingest_lambda.ingest_payment_lambda import *
from src.common.db import get_pg_conn
from src.common.marker import Marker
import pandas as pd

# mock fake connection
@pytest.fixture
def mock_pg_conn():
    with patch("src.ingest_lambda.ingest_payment_lambda.get_pg_conn") as mock_conn:
        mock_connection = MagicMock()
        mock_conn.return_value = mock_connection
        yield mock_conn

# fixture mock secret
@pytest.fixture(autouse=True)
def set_db_secret_name(monkeypatch):
    # Set your secret name for the test
    # **NOTE** you need to create secret called: '/totesys/prod/db' in the secret manager
    monkeypatch.setenv("DB_SECRET_NAME", "/totesys/prod/db") 

# create fixture marker
@pytest.fixture
def mock_marker():
    with patch("src.ingest_lambda.ingest_payment_lambda.Marker") as mock_marker_cls:
        mock_marker_instance = MagicMock()
        mock_marker_instance.get_marker_items.return_value = {
            'table_name': "payment",
            'last_marker': '2024-08-27 13:56:14',
            'last_run_status': True,
            'total_length': 3,
            'latest_updated': '2022-11-03 14:20:52.187000',
            'latest_created_at': '2022-11-03 14:20:52.188000',
            "latest_id": 3
        }
        mock_marker_cls.return_value = mock_marker_instance
        yield mock_marker_cls

def test_lambda_load_conn(set_db_secret_name, caplog):
    with caplog.at_level(logging.INFO):
        lambda_handler({},{})
        print(caplog.text)
        assert "connection has establisehd to external database successfully" in caplog.text

# **NOTE** you need to create secret called: '/totesys/prod/db' in the secret manager
def test_lambda_load_conn_for_loading_external_database_table(set_db_secret_name):
    lambda_handler({},{})
    conn = get_pg_conn()
    cur = conn.cursor()
    limit = 3
    cur.execute(f"SELECT * FROM payment limit {limit}", ())
    print(f"cur description: {cur.description}")
    print(f"cur cols title: {[d[0] for d in cur.description]}")
    data = cur.fetchall()
    print(f"cur data: {data}")
    assert len(data) == limit

def test_lambda_load_marker(mock_pg_conn, caplog):
    with caplog.at_level(logging.INFO):
        lambda_handler({},{})
        print(caplog.text)
        assert "successful load marker" in caplog.text
    
def test_lambda_handler_generating_query(caplog):
    # arrange
    table_name = 'payment'
    dynamodb_name = 'etl_marker_tracking'
    mk = Marker(dynamodb_name, table_name)
    intake_marker = mk.get_marker_items()
    with caplog.at_level(logging.INFO):
        query = bulid_query(table_name, intake_marker)
        print(f"query: {query}")
        assert isinstance(query, str)
        assert "extraction query build successfully" in caplog.text

def test_lambda_handler_use_query_load_data(set_db_secret_name, mock_marker, caplog):
    with caplog.at_level(logging.INFO):
        conn = get_pg_conn()
        cur = conn.cursor()
        query= "select * from payment ORDER BY payment_id ASC limit 20"
        cur.execute(query, ())
        data_20rows = list(cur.fetchall())
        cols = [d[0] for d in cur.description]
        df_20rows = pd.DataFrame(data=data_20rows, columns=cols)
        print(f"query: {query}")
        print(f"cur top 20 rows: \n{df_20rows} \n")
        table_name = 'payment'
        intake_marker = mock_marker.return_value.get_marker_items()

        # print(f"\nlatest_created_at: >{intake_marker['latest_created_at']}")
        # print(df_20rows[df_20rows['created_at']>intake_marker['latest_created_at']])

        # print(f"\nlatest_updated: >{intake_marker['latest_updated']}")
        # print(df_20rows[df_20rows['last_updated']>intake_marker['latest_updated']])

        # print(f"\nlatest_created_at: >{intake_marker['latest_created_at']} payment_id: >{intake_marker['latest_id']}")
        # print(df_20rows[df_20rows['payment_id']>intake_marker['latest_id']])

        print(f"\nlatest_created_at: >{intake_marker['latest_created_at']} OR latest_updated: >{intake_marker['latest_updated']} OR payment_id: >{intake_marker['latest_id']}")
        print(df_20rows[(df_20rows['created_at']>intake_marker['latest_created_at']) | (df_20rows['last_updated']>intake_marker['latest_updated']) | (df_20rows['payment_id']>intake_marker['latest_id'])])
        print(f"intake_marker: {intake_marker}")
        query = bulid_query(table_name, intake_marker)
        query = query + " limit 3"
        cur.execute(query, ())
        print(f"cur cols title: {cols} \n")
        data = list(cur.fetchall())
        df_filtered = pd.DataFrame(data=data, columns=cols)
        print(f"query: {query} \n")
        print(f"cur data: \n{df_filtered}")
        assert len(data) > 0

# def test_lambda_handler_for_upload_data_to_s3_bucket():
#     bucket_name = "totesys-ingest-test-only"
