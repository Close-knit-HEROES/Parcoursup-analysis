import os
import snowflake.connector

conn = snowflake.connector.connect(
    account="IF55848",        # identifiant de compte (voir ci-dessous)
    user="MON_UTILISATEUR",
    password=os.environ["SNOWFLAKE_PASSWORD"],
    role="ACCOUNTADMIN",
    warehouse="PC_DATA",
    database="SNOWFLAKE_SAMPLE_DATA",
    schema="TPCH_SF1",
)

cur = conn.cursor()
try:
    cur.execute("SELECT CURRENT_ROLE(), CURRENT_DATABASE(), CURRENT_SCHEMA()")
    print(cur.fetchone())

    cur.execute("SELECT * FROM CUSTOMER LIMIT 5")
    for row in cur.fetchall():
        print(row)
finally:
    cur.close()
    conn.close()