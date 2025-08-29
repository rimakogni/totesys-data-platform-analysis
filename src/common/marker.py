import boto3
from datetime import datetime, timezone
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

class Marker:
    def __init__(self, dynamodb_name :str = None, table_name :str = None):
        if not dynamodb_name:
            logging.error("Initialization failed: 'dynamodb_name' cannot be None or empty.")
            raise ValueError("'dynamodb_name' cannot be None or empty.")
        
        if not table_name:
            logging.error("Initialization failed: 'table_name' cannot be None or empty.")
            raise ValueError("'table_name' cannot be None or empty.")

        self.table_name = table_name
        self.dynamodb = boto3.resource('dynamodb')
        self.marker_table = self.dynamodb.Table(dynamodb_name)
        self.marker = self.get_marker()

    def get_marker(self):
        response = self.marker_table.get_item(Key={'table_name': self.table_name})
        marker = response.get('Item').copy()
        logging.info("marker_items have been successfully loaded")
        return marker

    def get_marker_items(self):
        return self.marker.copy()

    def update_marker_item_values(self, df :pd.DataFrame, primary_key: str, datetime_now = None):
        try:
            if len(df) > 0:
                self.marker['last_run_status'] = True
                self.marker['total_length'] =  int(self.marker['total_length']) + len(df)
                #max_dt = max(df['created_at'])
                max_dt = max(pd.to_datetime(df['created_at'], format="%Y-%m-%d %H:%M:%S.%f"))
                self.marker['latest_created_at'] = max_dt.strftime("%Y-%m-%d %H:%M:%S.%f")
                #max_dt = max(df['last_updated'])
                max_dt = max(pd.to_datetime(df['last_updated'], format="%Y-%m-%d %H:%M:%S.%f"))
                self.marker['latest_updated'] = max_dt.strftime("%Y-%m-%d %H:%M:%S.%f")
                self.marker['latest_id'] = max(df[primary_key].astype(int))
                self.update_marker(datetime_now)
                logging.info(f"the marker: {self.table_name} has been updated to: {self.marker['latest_created_at']} with last id: {self.marker['latest_id']} and last updated entry at: {self.marker['latest_created_at']}, where the total datalength = {self.marker['total_length']}")
        except Exception as e:
            logging.error(e)

    def update_marker(self, datetime_now = None):
        try:
            if not datetime_now:
              datetime_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            self.marker_table.put_item(Item={
                                            'table_name': self.table_name,
                                            'last_marker': str(datetime_now),
                                            'last_run_status': self.marker['last_run_status'],
                                            'total_length': self.marker['total_length'],
                                            'latest_updated': str(self.marker['latest_updated']),
                                            'latest_created_at': str(self.marker['latest_created_at']),
                                            'latest_id': self.marker['latest_id']
                                            }
                                        )
            self.marker = self.get_marker()
        except Exception as e:
            logging.error(e)

