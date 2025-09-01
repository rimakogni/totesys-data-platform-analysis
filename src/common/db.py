from common.db import fetch_all
from common.secrets import get_db_creds
import pg8000

def get_pg_conn():
    c = get_db_creds()
    return pg8000.connect(
        user=c["username"],
        password=c["password"],
        host=c["host"],
        port=c["port"],
        database=c["database"],
    )

def handler(event, context):
    # smoke test: prove we can reach DB
    rows = fetch_all("SELECT current_database() AS db, current_user AS usr")
    return {"ok": True, "db_check": rows}
