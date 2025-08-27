import boto3
import json
import psycopg2
import pandas as pd

class LoadTables:

    def __init__(self, secret_name: str = "<we need to create a secret in aws>"):
        self.secret_name = secret_name
        self.conn = self.connect_database()
        self.query = None

    def put_query(self, query: str):
        self.query = query

    def connect_database(self):
        client = boto3.client('secretsmanager')

        response = client.get_secret_value(SecretId=self.secret_name)
        secret = json.loads(response['SecretString'])

        conn = psycopg2.connect(
            host=self.secret['host'],
            user=self.secret['username'],
            password=self.secret['password'],
            database=self.secret['dbname'],
            port=self.secret.get('port', 5432),
            sslmode='require'
        )

        return conn

    def get_data_from_database(self):
        if self.query:
            df = pd.read_sql(self.query, self.conn)
            return df
        return None
    
    def close_connection(self):
        if self.conn:
            self.conn.close()

def lambda_handler(event, context):
    pass