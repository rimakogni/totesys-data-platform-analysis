from common.db import fetch_all

def handler(event, context):
    # smoke test: prove we can reach DB
    rows = fetch_all("SELECT current_database() AS db, current_user AS usr")
    return {"ok": True, "db_check": rows}
