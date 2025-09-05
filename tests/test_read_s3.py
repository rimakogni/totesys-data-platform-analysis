import boto3
import boto3.s3
import pandas as pd
from src.common.read_s3 import Read_s3


INGEST_BUCKET = "totesys-raw-javi"
s3_client = boto3.client('s3')

def test_read_csv_from_s3():
   
   file_name = "sales_order/ingest_date=2025-09-05/run_id=dd68392e-75ee-46fd-8967-45ad66418d8f/sales_order_20250905094050.csv" 
   rd = Read_s3(INGEST_BUCKET,file_name,s3_client)
   df = rd.read_csv_from_s3()
   print('\n')
   print(df[:3])
   assert isinstance(df,pd.DataFrame)
   assert len(df) > 0
