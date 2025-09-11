import boto3
import pandas as pd
from src.common.read_s3 import Read_s3


INGEST_BUCKET = "totesys-raw"
s3_client = boto3.client('s3')

def test_read_csv_from_s3():
   
   file_name = "sales_order/ingest_date=2025-09-05/run_id=dd68392e-75ee-46fd-8967-45ad66418d8f/sales_order_20250905094050.csv" 
   rd = Read_s3(INGEST_BUCKET,file_name,s3_client)
   df = rd.read_csv_from_s3()
   print('\n')
   print(df[:3])
   assert isinstance(df,pd.DataFrame)
   assert len(df) > 0


def test_read_bucket_for_parquet():
    process_bucket = "totesys-process-zl"
    s3 = boto3.client("s3")
    rd = Read_s3(process_bucket,'',s3)
    #table_name = "dim_currency"
    file_name = "dim_currency/ingest_date=2025-09-10/run_id=bddbdc8b-499a-4436-bd0f-7bc7943d01c8/dim_currency_20250910200748.parquet"
    rd.file_name = file_name
    df = rd.read_parquet_from_s3()
    print(f"\n {df}")
    assert len(df) > 0

def test_read_bucket_for_parquet_fact_table():
   process_bucket = "totesys-process-zl"
   s3 = boto3.client("s3")
   rd = Read_s3(process_bucket,'',s3)
   #table_name = "fact_sales_order"
   file_name = "fact_sales_order/ingest_date=2025-09-10/run_id=19a5ee31-e88a-434b-b27b-b4321860d15f/fact_sales_order_20250910212235.parquet"
   rd.file_name = file_name
   df = rd.read_parquet_from_s3()
   print(f"\n {df}")
   assert len(df) > 0