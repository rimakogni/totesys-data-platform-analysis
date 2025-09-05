from src.transform_lambda.app import *
import pytest
@pytest.fixture
def sample_injest_response():
    response = {
        "counterparty": {
            "table_name": "counterparty",
            "new_data": False,
            "file_name": None,
            "updated_data_length": 0,
            "insert_datetime": None
        },
        "currency": {
            "table_name": "currency",
            "new_data": False,
            "file_name": None,
            "updated_data_length": 0,
            "insert_datetime": None
        },
        "department": {
            "table_name": "department",
            "new_data": False,
            "file_name": None,
            "updated_data_length": 0,
            "insert_datetime": None
        },
        "design": {
            "table_name": "design",
            "new_data": True,
            "file_name": "design/ingest_date=2025-09-05/run_id=95d6751a-582c-4220-940b-57d573df01ac/design_20250905110028.csv",
            "updated_data_length": 1,
            "insert_datetime": "2025-09-05 11:00:28"
        },
        "staff": {
            "table_name": "staff",
            "new_data": False,
            "file_name": None,
            "updated_data_length": 0,
            "insert_datetime": None
        },
        "sales_order": {
            "table_name": "sales_order",
            "new_data": True,
            "file_name": "sales_order/ingest_date=2025-09-05/run_id=84783116-7783-4b39-b2c1-5de334ca0d2d/sales_order_20250905110029.csv",
            "updated_data_length": 16,
            "insert_datetime": "2025-09-05 11:00:29"
        },
        "address": {
            "table_name": "address",
            "new_data": False,
            "file_name": None,
            "updated_data_length": 0,
            "insert_datetime": None
        },
        "payment": {
            "table_name": "payment",
            "new_data": True,
            "file_name": "payment/ingest_date=2025-09-05/run_id=475da38e-9282-4139-b864-97ca2b5cbd75/payment_20250905110029.csv",
            "updated_data_length": 47,
            "insert_datetime": "2025-09-05 11:00:29"
        },
        "purchase_order": {
            "table_name": "purchase_order",
            "new_data": True,
            "file_name": "purchase_order/ingest_date=2025-09-05/run_id=f5f79169-ba9d-459d-9d31-cea9d8136b18/purchase_order_20250905110030.csv",
            "updated_data_length": 12,
            "insert_datetime": "2025-09-05 11:00:30"
        },
        "payment_type": {
            "table_name": "payment_type",
            "new_data": False,
            "file_name": None,
            "updated_data_length": 0,
            "insert_datetime": None
        },
        "transaction": {
            "table_name": "transaction",
            "new_data": True,
            "file_name": "transaction/ingest_date=2025-09-05/run_id=90d592fe-ba75-41f9-9ca9-7a7562c5ad8d/transaction_20250905110030.csv",
            "updated_data_length": 28,
            "insert_datetime": "2025-09-05 11:00:30"
        }
        }
    return response

def test_get_file_names(sample_injest_response):
    event = sample_injest_response
    files = get_file_names(event)
    print(files)
    assert len(files) == 11
    
