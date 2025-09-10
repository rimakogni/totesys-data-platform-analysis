import pandas as pd
import io

class Read_s3:
    def __init__(self,bucket: str, file_name: str, s3):
        self.bucket = bucket
        self.file_name = file_name
        self.s3 = s3
        self.obj = None
    
    def get_file(self):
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
        if self.file_name != '':
            if not self.obj:
                self.get_file()
            return pd.read_parquet(io.BytesIO(self.obj["Body"].read()))
        else:
            return pd.DataFrame()