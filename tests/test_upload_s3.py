import pandas as pd
from unittest.mock import patch, MagicMock
from src.common.upload_s3 import upload_file, generate_file_name
from datetime import datetime
import logging

def test_generate_file_name():
    now = "2025-08-28 14:30:00"
    table_name = "payment"
    result = generate_file_name(now, table_name)
    print(result)
    assert result.startswith("payment/ingest_date=2025-08-28/run_id=")
    assert result.endswith(".csv")

@patch("boto3.client")
def test_upload_file(mock_boto_client, caplog):
    # Arrange
    mock_s3 = MagicMock()
    mock_boto_client.return_value = mock_s3
    # mock dataframe data
    df = pd.DataFrame({
                        'created_at': [datetime(2025, 8, 20), datetime(2025, 8, 21)],
                        'last_updated': [datetime(2025, 8, 25), datetime(2025, 8, 26)],
                        'payment_id': [101, 102]
                    })
    now = "2025-08-28 14:30:00"
    table_name = "payment"
    bucket_name = "totesys-raw-mock"
    # Act
    with caplog.at_level(logging.INFO):
        result = upload_file(df, now, table_name, bucket_name=bucket_name)

        # Assert
        assert result is not None
        mock_s3.put_object.assert_called_once()
        args, kwargs = mock_s3.put_object.call_args
        print(f"args: {args}")
        print(f"kwargs: {kwargs}")
        print(f"kwargs body: {kwargs["Body"]}")
        assert kwargs["Bucket"] == bucket_name
        assert kwargs["Key"].startswith(f"{table_name}/")
        assert ".csv" in kwargs["Key"]
        assert "101" in kwargs["Body"]
        print(f"logging: {caplog.text}")
        assert "File uploaded successfully" in caplog.text