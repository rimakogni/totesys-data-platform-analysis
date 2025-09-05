import pandas as pd
import io


def read_csv_from_s3(bucket: str, file_name: str, s3) -> pd.DataFrame:
    """
    Lee un CSV desde S3 y lo devuelve como DataFrame.
    """
    obj = s3.get_object(Bucket=bucket, Key=file_name)
    return pd.read_csv(io.BytesIO(obj["Body"].read()))

def read_parquet_from_s3():
    pass