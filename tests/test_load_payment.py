import json
import pytest
import boto3
from moto import mock_aws
from unittest.mock import patch, MagicMock
import pandas as pd
from src.common.load_payment import LoadTables

SECRET_NAME = "test-secret"

@pytest.fixture(scope="function")
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    import os
    os.environ["AWS_ACCESS_KEY_ID"] = "test"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "test"
    os.environ["AWS_SECURITY_TOKEN"] = "test"
    os.environ["AWS_SESSION_TOKEN"] = "test"
    os.environ["AWS_DEFAULT_REGION"] = "eu-west-2"

@pytest.fixture(scope="function")
def mock_secret(aws_credentials):
    with mock_aws():
        client = boto3.client("secretsmanager", region_name="eu-west-2")
        secret_data = {
            "host": "localhost",
            "username": "test_user",
            "password": "test_pass",
            "dbname": "test_db"
        }
        client.create_secret(Name=SECRET_NAME, SecretString=json.dumps(secret_data))
        yield

def test_connect_database(mock_secret):
    with patch("psycopg2.connect") as mock_connect:
        ld = LoadTables(secret_name=SECRET_NAME)
        mock_connect.assert_called_once()

        _, kwargs = mock_connect.call_args
        print(kwargs)

        # Assert
        assert isinstance(ld.conn, MagicMock)
        assert kwargs["host"] == "localhost"
        assert kwargs["user"] == "test_user"
        assert kwargs["password"] == "test_pass"
        assert kwargs["database"] == "test_db"

def test_get_data_from_database(mock_secret):
    with patch("psycopg2.connect") as mock_connect:
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        
        # Mock pandas.read_sql
        with patch("pandas.read_sql") as mock_read_sql:
            mock_read_sql.return_value = pd.DataFrame({"id": [1, 2], "name": ["Alice", "Bob"]})
            
            loader = LoadTables(secret_name=SECRET_NAME)
            loader.put_query("SELECT * FROM payments")
            df = loader.get_data_from_database()
            
            assert isinstance(df, pd.DataFrame)
            assert df.shape == (2, 2)
            mock_read_sql.assert_called_once_with("SELECT * FROM payments", mock_conn)
