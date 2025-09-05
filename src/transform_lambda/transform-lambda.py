import os
import io
import uuid
from datetime import date
import boto3
import pandas as pd

# ==============================
# CONFIG
# ==============================
INGEST_BUCKET = "totesys-raw-javi"         # Bucket de ingestión (raw)
PROCESSED_BUCKET = "totesys-processed-javi"  # Bucket processed (star schema)

LOAD_DATE = date.today().strftime("%Y-%m-%d")
RUN_ID = os.getenv("RUN_ID") or str(uuid.uuid4())

s3 = boto3.client("s3")

# ==============================
# DEPENDENCIAS DEL STAR SCHEMA
# ==============================
DEPENDENCIES = {
    # === DIMENSIONS ===
    "dim_staff":        ["staff", "department", "address"],
    "dim_counterparty": ["counterparty", "address"],
    "dim_currency":     ["currency"],
    "dim_location":     ["address"],
    "dim_design":       ["design"],
    "dim_payment_type": ["payment_type"],
    "dim_transaction":  ["transaction"],
    "dim_date":         [],  # se genera artificialmente

    # === FACTS ===
    "fact_sales_order":    ["sales_order"],
    "fact_purchase_order": ["purchase_order"],
    "fact_payment":        ["payment"],
}

# ==============================
# UTILIDADES
# ==============================
def get_latest_files_per_table(bucket: str, tables=None) -> dict[str, str]:
    """
    Devuelve {tabla: key_del_último_archivo} en base al LastModified de S3.
    """
    s3c = boto3.client("s3")
    paginator = s3c.get_paginator("list_objects_v2")

    if tables is None:
        tables = [
            "address","counterparty","currency","department","design",
            "payment_type","payment","purchase_order","sales_order",
            "staff","transaction"
        ]

    latest = {}
    for table in tables:
        prefix = f"{table}/"
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            for obj in page.get("Contents", []):
                key = obj["Key"]
                if key.endswith("/"):
                    continue
                lm = obj["LastModified"]
                if (table not in latest) or (lm > latest[table][1]):
                    latest[table] = (key, lm)

    return {t: k for t, (k, _) in latest.items()}


def read_csv_from_s3(bucket: str, key: str) -> pd.DataFrame:
    """
    Lee un CSV desde S3 y lo devuelve como DataFrame.
    """
    obj = s3.get_object(Bucket=bucket, Key=key)
    return pd.read_csv(io.BytesIO(obj["Body"].read()))


def write_parquet_no_compression(df: pd.DataFrame, bucket: str, table: str) -> str:
    """
    Escribe un DataFrame en formato Parquet SIN compresión en el bucket processed.
    Ruta:
      {table}/load_date=YYYY-MM-DD/run_id=<uuid>/part-0000.parquet
    Devuelve la key escrita en S3.
    """
    if df is None or df.empty:
        raise ValueError(f"{table}: DataFrame vacío, no se escribe nada.")

    buf = io.BytesIO()
    df.to_parquet(buf, engine="pyarrow", compression=None, index=False)
    buf.seek(0)

    key = f"{table}/load_date={LOAD_DATE}/run_id={RUN_ID}/part-0000.parquet"
    s3.put_object(Bucket=bucket, Key=key, Body=buf.getvalue())
    return key


def load_deps(bucket: str, latest_map: dict, tables: list[str]) -> dict[str, pd.DataFrame]:
    """
    Carga las dependencias requeridas para una dimensión o fact.
    """
    data = {}
    for t in tables:
        key = latest_map[t]
        data[t] = read_csv_from_s3(bucket, key)
    return data

# ==============================
# BUILDERS DE DIMENSIONES
# ==============================
def build_dim_staff(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    staff = dep["staff"].copy()
    dept  = dep["department"].copy()
    addr  = dep["address"].copy()

    out = staff.merge(dept, on="department_id", how="left")
    if "address_id" in staff.columns and "address_id" in addr.columns:
        out = out.merge(addr.add_prefix("loc_"),
                        left_on="address_id", right_on="loc_address_id", how="left")

    rename_map = {
        "staff_id": "staff_id",
        "first_name": "first_name",
        "last_name": "last_name",
        "department_name": "department_name",
        "email_address": "email_address",
        "loc_city": "location_city",
        "loc_country": "location_country",
        "loc_postal_code": "location_postal_code",
    }
    cols_present = [c for c in rename_map if c in out.columns]
    return out[cols_present].rename(columns=rename_map)


def build_dim_counterparty(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    cp = dep["counterparty"].copy()
    addr = dep["address"].copy()

    if "legal_address_id" in cp.columns and "address_id" in addr.columns:
        out = cp.merge(addr.add_prefix("legal_"),
                       left_on="legal_address_id", right_on="legal_address_id", how="left")
    else:
        out = cp

    rename_map = {
        "counterparty_id": "counterparty_id",
        "counterparty_legal_name": "counterparty_legal_name",
        "legal_city": "counterparty_legal_city",
        "legal_country": "counterparty_legal_country",
        "legal_postal_code": "counterparty_legal_postal_code",
        "legal_phone": "counterparty_legal_phone_number",
    }
    cols_present = [c for c in rename_map if c in out.columns]
    return out[cols_present].rename(columns=rename_map)


def build_dim_currency(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    cur = dep["currency"].copy()
    keep = [c for c in ["currency_id","currency_code","currency_name"] if c in cur.columns]
    return cur[keep]


def build_dim_location(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    addr = dep["address"].copy()
    rename_map = {
        "address_id": "location_id",
        "city": "city",
        "country": "country",
        "postal_code": "postal_code",
        "address_line_1": "address_line_1",
        "address_line_2": "address_line_2",
    }
    cols_present = [c for c in rename_map if c in addr.columns]
    return addr[cols_present].rename(columns=rename_map)


def build_dim_design(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    des = dep["design"].copy()
    keep = [c for c in ["design_id","design_name","design_description","unit_price"] if c in des.columns]
    return des[keep] if keep else des


def build_dim_payment_type(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    p = dep["payment_type"].copy()
    keep = [c for c in ["payment_type_id","payment_type_name"] if c in p.columns]
    return p[keep] if keep else p


def build_dim_transaction(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    t = dep["transaction"].copy()
    keep = [c for c in ["transaction_id","transaction_type"] if c in t.columns]
    return t[keep] if keep else t


def build_dim_date(start="2020-01-01", end="2030-12-31") -> pd.DataFrame:
    rng = pd.date_range(start=start, end=end, freq="D")
    df = pd.DataFrame({"date": rng})
    df["date_id"] = df["date"].dt.strftime("%Y%m%d").astype(int)
    df["year"] = df["date"].dt.year
    df["quarter"] = df["date"].dt.quarter
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    df["day_of_week"] = df["date"].dt.dayofweek + 1
    return df[["date_id","date","year","quarter","month","day","day_of_week"]]

# ==============================
# BUILDERS DE FACTS
# ==============================
def build_fact_sales_order(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    so = dep["sales_order"].copy()
    keep = [c for c in [
        "sales_order_id","order_date","counterparty_id","staff_id",
        "currency_id","design_id","unit_price","quantity",
        "agreed_delivery_date","agreed_payment_date"
    ] if c in so.columns]
    return so[keep]


def build_fact_purchase_order(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    po = dep["purchase_order"].copy()
    keep = [c for c in [
        "purchase_order_id","created_date","counterparty_id","staff_id",
        "currency_id","design_id","unit_price","item_quantity",
        "agreed_delivery_date","agreed_payment_date"
    ] if c in po.columns]
    return po[keep]


def build_fact_payment(dep: dict[str, pd.DataFrame]) -> pd.DataFrame:
    pay = dep["payment"].copy()
    keep = [c for c in [
        "payment_id","payment_date","counterparty_id","staff_id",
        "currency_id","payment_type_id","paid","transaction_amount"
    ] if c in pay.columns]
    return pay[keep]

# ==============================
# MAPA DE BUILDERS
# ==============================
BUILDERS = {
    "dim_staff": build_dim_staff,
    "dim_counterparty": build_dim_counterparty,
    "dim_currency": build_dim_currency,
    "dim_location": build_dim_location,
    "dim_design": build_dim_design,
    "dim_payment_type": build_dim_payment_type,
    "dim_transaction": build_dim_transaction,
    "dim_date": lambda deps: build_dim_date(),
    "fact_sales_order": build_fact_sales_order,
    "fact_purchase_order": build_fact_purchase_order,
    "fact_payment": build_fact_payment,
}

# ==============================
# ORQUESTADOR
# ==============================
def run_transform():
    latest = get_latest_files_per_table(INGEST_BUCKET)

    for table, deps in DEPENDENCIES.items():
        print(f"== Construyendo {table} ==")
        dep_dfs = load_deps(INGEST_BUCKET, latest, deps) if deps else {}
        df_out = BUILDERS[table](dep_dfs)
        key = write_parquet_no_compression(df_out, PROCESSED_BUCKET, table)
        print(f"✅ Escrito: s3://{PROCESSED_BUCKET}/{key}")

def read_parquet_via_boto3(bucket: str, key: str) -> pd.DataFrame:
    obj = s3.get_object(Bucket=bucket, Key=key)
    return pd.read_parquet(io.BytesIO(obj["Body"].read()), engine="pyarrow")

if __name__ == "__main__":
    #run_transform()

    s3 = boto3.client("s3")

    df = read_parquet_via_boto3(
        "totesys-processed-javi",
        "dim_staff/load_date=2025-09-04/run_id=203371fd-.../part-0000.parquet"
    )
    print(df.head())