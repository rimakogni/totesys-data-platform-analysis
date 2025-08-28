from src.common.marker import *
import pytest
from unittest.mock import patch, MagicMock
import pandas as pd

def test_marker_dynamodb_and_table_name_cannot_none():
    
    with pytest.raises(ValueError) as excinfo:
        Marker()
        print(excinfo)
        assert "dynamodb_name" in excinfo.value
        assert "table_name" in excinfo.value

def test_marker_loading_marker_items(caplog):
    table_name = 'payment'
    dynamodb_name = 'etl_marker_tracking'
    with caplog.at_level(logging.INFO):
        mk = Marker(dynamodb_name, table_name)
        marker_items = mk.get_marker_items()
        print(f"caplog: {caplog.text}")
        assert "marker_items have been successfully loaded" in caplog.text
        essential_keys = ['table_name','last_marker', 'latest_updated', 'latest_created_at', 'latest_id']
        assert all(True for i in essential_keys if i in list(marker_items.keys()))

def test_marker_update_marker_item_values_and_update(caplog):
    with patch("src.common.marker.boto3.resource") as mock_dynamodb:
        # arrange
        # mock resource table's returned value (dynamodb)
        mock_table = MagicMock()
        mock_table.get_item.return_value = {
            'Item': {
                    'table_name': 'payment', 
                    'last_marker': '2025-08-27 13:56:14', 'last_run_status': True, 
                    'latest_id': 100, 
                    'latest_updated': '2025-08-27 13:52:09', 
                    'latest_created_at': '2025-08-27 13:52:09', 'total_length': 100}
        }

        mock_dynamodb.return_value.Table.return_value = mock_table

        table_name = 'payment'
        dynamodb_name = 'etl_marker_tracking'

        # mock dataframe data
        df = pd.DataFrame({
                            'created_at': [datetime(2025, 8, 20), datetime(2025, 8, 21)],
                            'last_updated': [datetime(2025, 8, 25), datetime(2025, 8, 26)],
                            'payment_id': [101, 102]
                        })
        
        #act
        with caplog.at_level(logging.INFO):
            mk = Marker(dynamodb_name, table_name)
            marker_items_original = mk.get_marker_items()
            mk.update_marker_item_values(df, 'payment_id')

            assert mock_table.put_item.called, "put_item should be called"
            print(f"logging: {caplog.text}")
            assert "marker_items have been successfully loaded" in caplog.text
            assert f"the marker: {table_name} has been updated" in caplog.text

            marker_items = mk.get_marker_items()
            assert marker_items['total_length'] == marker_items_original['total_length'] + len(df)
            assert mk.marker['latest_id'] == 102