import pandas as pd
import io
import logging
import os

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
for handler in logger.handlers:
    handler.setFormatter(formatter)

class Read_s3:
    def __init__(self,bucket: str, file_name: str, s3):
        self.bucket = bucket
        self.file_name = file_name
        self.s3 = s3
        self.obj = None
    
    def get_file(self):
        logger.info(f"[INFO] get_file: bucket: {self.bucket} and file_name: {self.file_name}")
        obj = self.s3.get_object(Bucket=self.bucket, Key=self.file_name)
        self.obj = obj
        return obj
    
    def read_csv_from_s3(self) -> pd.DataFrame:
        """
        Lee un CSV desde S3 y lo devuelve como DataFrame.
        """
        obj = self.s3.get_object(Bucket=self.bucket, Key=self.file_name)
        return pd.read_csv(io.BytesIO(obj["Body"].read()))

    def read_parquet_from_s3(self):
        if self.file_name:
            self.get_file()
            #logger.info(f"[INFO] Object: {self.obj}")
            df = pd.read_parquet(io.BytesIO(self.obj["Body"].read()))
            
            # Drop unwanted columns if present
            for col in ("run_id", "ingest_date"):
                if col in df.columns:
                    df.drop(col, axis=1, inplace=True)
            return df
        else:
            return pd.DataFrame()