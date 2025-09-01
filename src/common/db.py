from src.common.secrets import get_db_creds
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

