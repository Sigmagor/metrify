import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'Sigmagor52$',
    'database': 'metrify',
    'charset': 'utf8mb4',
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def execute_query(query, params=None):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchall()
    except Error as e:
        print(f"[DB ERROR] {e}")
        return []
    finally:
        if conn and conn.is_connected():
            conn.close()
