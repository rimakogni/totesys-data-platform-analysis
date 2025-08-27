import boto3
import json
import psycopg2
import pandas as pd
from datetime import datetime, timezone

class LoadTables:

    def __init__(self, table_name :str):
        self.table_name = table_name
        self.secret_name = "grimsargh"
        self.conn = self.connect_database()
        self.query = None
        self.secret = None
        self.dynamodb = boto3.resource('dynamodb')
        self.marker_table = self.dynamodb.Table('etl_marker_tracking')
        self.marker_items = self.get_marker()

    def put_query(self, query: str):
        self.query = query

    def connect_database(self):
        session = boto3.session.Session()
        client = session.client('secretsmanager')

        response = client.get_secret_value(SecretId=self.secret_name)
        self.secret = json.loads(response['SecretString'])

        conn = psycopg2.connect(
            #host="nc-data-eng-totesys-production.chpsczt8h1nu.eu-west-2.rds.amazonaws.com",
            host=self.secret['host'],
            user=self.secret['user'],
            password=self.secret['password'],
            database=self.secret['database'],
            port=self.secret.get('port', 5432),
            sslmode='require'
        )

        return conn

    def get_data_from_database(self):
        if self.query:
            latest_id = self.marker_items['latest_id']
            latest_marker = self.marker_items['last_marker']
            if latest_marker != "":
                #if latest_id 
                self.query += f" WHERE "
            df = pd.read_sql(self.query, self.conn)
            return df
        return None
    
    def close_connection(self):
        if self.conn:
            self.conn.close()

    def get_marker(self):
        response = self.marker_table.get_item(Key={'table_name': self.table_name})
        print(f"response: {response}")
        self.marker_items = response.get('Item')
        return self.marker_items.copy()
        
    
    def update_marker(self, last_marker, status, total_length, latest_created_at, latest_sales_order_id):
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        self.marker_table.put_item(Item={
                                        'table_name': self.table_name,
                                        'last_marker': last_marker,
                                        'last_run_status': status,
                                        'total_length': total_length,
                                        'last_updated': now,
                                        'latest_created_at': latest_created_at,
                                        'latest_id': latest_sales_order_id
                                        }
                                )

def lambda_handler(event, context):
    pass