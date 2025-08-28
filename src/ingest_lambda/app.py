from common.db import fetch_all

TABLES = [
  "counterparty","currency","department","design","staff","sales_order",
  "address","payment","purchase_order","payment_type","transaction"
]

def load_table(name, watermark=None):
    sql = f"SELECT * FROM {name}"
    params = None
    if watermark:
        sql += " WHERE last_updated > %s"
        params = (watermark,)
    return fetch_all(sql, params)  # -> list[dict]
