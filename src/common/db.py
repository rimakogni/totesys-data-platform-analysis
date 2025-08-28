import pg8000
from .secrets import get_db_creds

def get_pg_conn():
    c = get_db_creds()
    return pg8000.connect(
        user=c["username"],
        password=c["password"],
        host=c["host"],
        port=c["port"],
        database=c["database"],
    )

# def fetch_all(sql: str, params: tuple | None = None):
#     with get_pg_conn() as conn:
#         with conn.cursor() as cur:
#             cur.execute(sql, params or ())
#             cols = [d[0] for d in cur.description] if cur.description else []
#             rows = cur.fetchall()
#     return [dict(zip(cols, r)) for r in rows]



