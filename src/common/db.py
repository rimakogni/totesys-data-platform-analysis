from src.common.secrets import get_creds, get_db_creds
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
def get_conn(secret_id=None):

    c = get_creds(secret_id)
    return pg8000.connect(
        user=c["user"],
        password=c["password"],
        host=c["host"],
        port=c["port"],
        database=c["database"],
    )

