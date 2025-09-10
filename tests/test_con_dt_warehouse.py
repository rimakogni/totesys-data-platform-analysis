
import json
import boto3
import pg8000

# SEC_ARN = 'arn:aws:secretsmanager:eu-west-2:175261507981:secret:rds-db-credentials/db-7FSF7A4HRNJUXOG67Q5WCMNGCU/postgres/1757412982697-VgHMAu'
# def conn():
#     sm = boto3.client("secretsmanager")
#     s = json.loads(sm.get_secret_value(SecretId=SEC_ARN)["SecretString"])
#     # pg8000 DB-API connection; SSL is on by default for RDS (set ssl_context=True explicitly if needed)
#     print(s["host"], s["port"], s["database"], s["username"])

#     return pg8000.connect(
#         user=s["username"], password=s["password"],
#         host=s["host"], port=int(s["port"]),
#         database=s["database"], ssl_context=True)

# RDS configuration
host = "totesys-data-warehouse-test-03.ct2iywk2wuzo.eu-west-2.rds.amazonaws.com"
port = 5432
database = "postgres"
user = "postgres"
password = "2025-06-de-team-grimsargh"
# Connect to PostgreSQL
conn = pg8000.connect(
    host=host,
    port=port,
    database=database,
    user=user,
    password=password,
    timeout=5
)
print("Connection successful!")
# Close connection
cursor = conn.cursor()
# psql -h totesys-data-warehouse-test-03.ct2iywk2wuzo.eu-west-2.rds.amazonaws.com -p 5432 -U postgres postgres
# psql -h host -p 5432 -U username postgres
sql = """CREATE TABLE IF NOT EXISTS dim_date (
                        date_id DATE PRIMARY KEY,
                        year INT,
                        month INT,
                        day INT,
                        day_of_week INT,
                        day_name TEXT,
                        month_name TEXT,
                        quarter INT
                    );"""



cursor.execute(sql)
conn.commit()
cursor.close()
conn.close()

# totesys-data-warehouse-test-01
# port 5432

