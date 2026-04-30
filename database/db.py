import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'smart_city.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

def execute_query(sql: str):
    """Execute a SQL query and return results as list of dicts."""
    conn = get_connection()
    try:
        cursor = conn.execute(sql)
        if sql.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            return [dict(row) for row in rows], None
        else:
            conn.commit()
            return f"{cursor.rowcount} row(s) affected.", None
    except Exception as e:
        return None, str(e)
    finally:
        conn.close()