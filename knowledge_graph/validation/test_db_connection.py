
import os
import sys
from pathlib import Path

import pymysql
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "connect_timeout": 10,
}

if not DB_CONFIG["user"] or not DB_CONFIG["database"]:
    print("ERROR: DB_USER or DB_NAME is missing.")
    sys.exit(1)

connection = None

try:
    print("Connecting to MariaDB...")

    connection = pymysql.connect(**DB_CONFIG)

    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT DATABASE() AS database_name,
                   VERSION() AS mariadb_version
        """)

        info = cursor.fetchone()

        print("\n=== DATABASE INFORMATION ===")
        print("Database:", info["database_name"])
        print("Version:", info["mariadb_version"])

        print("\n=== TABLE CONNECTION TEST ===")

        tables = [
            "zones",
            "lots",
            "zone_commodites",
            "zone_services",
        ]

        for table in tables:
            cursor.execute(
                f"SELECT COUNT(*) AS total FROM `{table}`"
            )
            print(f"{table}: {cursor.fetchone()['total']} records")

    print("\nSUCCESS: MariaDB connection established.")

except pymysql.MySQLError as error:
    print("\nERROR: Database connection failed.")
    print(error)
    sys.exit(1)

finally:
    if connection:
        connection.close()
