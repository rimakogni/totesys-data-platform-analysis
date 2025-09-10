import os, json, boto3
from botocore.exceptions import ClientError
import logging

try:
    from dotenv import load_dotenv  # local dev only
    load_dotenv()
except Exception:
    pass

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

_cache = {}

def get_db_creds():
    secret_id = os.getenv("DB_SECRET_ARN") or os.getenv("DB_SECRET_NAME")
    if not secret_id:
        logging.error("DB secret id not set in env (DB_SECRET_ARN or DB_SECRET_NAME).")
        raise RuntimeError("DB secret id not set in env (DB_SECRET_ARN or DB_SECRET_NAME).")
    if secret_id in _cache:
        return _cache[secret_id]
    try:
        resp = boto3.client("secretsmanager").get_secret_value(SecretId=secret_id)
    except ClientError as e:
        logging.error(f"Unable to read DB secret: {e}")
        raise RuntimeError(f"Unable to read DB secret: {e}") from e
    creds = json.loads(resp["SecretString"])
    _cache[secret_id] = creds
    return creds

def pg_conn_str():
    c = get_db_creds()
    return f"postgresql://{c['username']}:{c['password']}@{c['host']}:{c['port']}/{c['database']}"

def get_creds(secret_id=None):
    _cache = {}
   
    if not secret_id:
        logging.error("DB secret id not set in env (DB_SECRET_ARN or DB_SECRET_NAME).")
        raise RuntimeError("DB secret id not set in env (DB_SECRET_ARN or DB_SECRET_NAME).")
    if secret_id in _cache:
        return _cache[secret_id]
    try:
        resp = boto3.client("secretsmanager").get_secret_value(SecretId=secret_id)
    except ClientError as e:
        logging.error(f"Unable to read DB secret: {e}")
        raise RuntimeError(f"Unable to read DB secret: {e}") from e
    creds = json.loads(resp["SecretString"])
    _cache[secret_id] = creds
    return creds
