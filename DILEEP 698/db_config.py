# =============================================================
#  Calico Games — Database Configuration
#  Group 6: Rudresh Kale, Aditi Jha, Nikshit, Dileep
#  File: db_config.py
#  Purpose: Central MySQL connection — import this everywhere
# =============================================================

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host":       "141.209.241.57",
    "port":       3306,
    "user":       "kale1r",
    "password":   "mypass",
    "database":   "BIS698WSpring26Group_6",
    "autocommit": False
}


def get_connection():
    """
    Opens and returns a live MySQL connection.
    Call this at the start of every function that needs DB access.
    Always close the connection in a finally block.

    Usage:
        conn = get_connection()
        if conn is None:
            return   # show error to user
    """
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"[DB ERROR] Could not connect: {e}")
        return None


def test_connection():
    """
    Quick check — call this once when the app starts to verify
    the DB is reachable before the user hits any screen.
    Returns True if connected, False otherwise.
    """
    conn = get_connection()
    if conn:
        print("[DB] Connection successful!")
        conn.close()
        return True
    print("[DB] Connection FAILED — check db_config.py credentials.")
    return False
