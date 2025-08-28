from common.db import fetch_all

def handler(event, context):
    # example transform needing a lookup
    ref = fetch_all("SELECT id, name FROM some_ref_table LIMIT 10")
    return {"ref_preview": ref}
