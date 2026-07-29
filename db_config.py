import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg2

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

DB_PARAMS = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "database": os.environ.get("DB_NAME", "tpch_data"),
    "user": os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD"),
    "port": os.environ.get("DB_PORT", "5432"),
}

def get_connection():
    conn = psycopg2.connect(**DB_PARAMS)
    conn.autocommit = True
    return conn

def run_ddl(sql):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(sql)
        conn.close()
        return True
    except Exception as e:
        print(f"DB Error: {e}")
        return False