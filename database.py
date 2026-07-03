import sqlite3
import json
import threading
from datetime import datetime, timedelta
from config import DATABASE_PATH

DATABASE_PATH.parent.mkdir(exist_ok=True)

_db_lock = threading.Lock()

def get_connection():
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 20000")
    return conn

# ===== ایجاد جداول =====
with _db_lock:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT UNIQUE NOT NULL,
            api_id INTEGER NOT NULL,
            api_hash TEXT NOT NULL,
            session_file TEXT NOT NULL,
            status INTEGER DEFAULT 1,
            expire_date TEXT,
            created_at TEXT,
            last_login TEXT,
            first_name TEXT,
            last_name TEXT,
            username TEXT,
            user_id INTEGER
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS licenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER,
            plan TEXT,
            start_date TEXT,
            expire_date TEXT,
            active INTEGER DEFAULT 1,
            FOREIGN KEY(account_id) REFERENCES accounts(id)
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER,
            action TEXT,
            description TEXT,
            created_at TEXT,
            FOREIGN KEY(account_id) REFERENCES accounts(id)
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT UNIQUE,
            value TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS assistant_settings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT NOT NULL,
            key TEXT NOT NULL,
            value TEXT,
            UNIQUE(phone, key)
        )
        """)

        conn.commit()
        print("✅ جداول دیتابیس با موفقیت ایجاد شدند.")
    except Exception as e:
        print(f"❌ خطا در ایجاد جداول: {e}")
    finally:
        conn.close()

# ===========================
# توابع Accounts
# ===========================

def add_account(phone, api_id, api_hash, session_file, expire_date,
                first_name="", last_name="", username="", user_id=0):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO accounts(
                    phone, first_name, last_name, username, user_id,
                    api_id, api_hash, session_file, expire_date,
                    created_at, last_login
                ) VALUES(?,?,?,?,?,?,?,?,?,?,?)
            """, (phone, first_name, last_name, username, user_id,
                  api_id, api_hash, session_file, expire_date,
                  datetime.now().isoformat(), datetime.now().isoformat()))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

def get_account(phone):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM accounts WHERE phone=?", (phone,))
            return cursor.fetchone()
        finally:
            conn.close()

def get_account_by_id(account_id):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM accounts WHERE id=?", (account_id,))
            return cursor.fetchone()
        finally:
            conn.close()

def get_accounts():
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM accounts ORDER BY id DESC")
            return cursor.fetchall()
        finally:
            conn.close()

def delete_account(phone):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM accounts WHERE phone=?", (phone,))
            conn.commit()
        finally:
            conn.close()

def delete_account_by_id(account_id):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM accounts WHERE id=?", (account_id,))
            conn.commit()
        finally:
            conn.close()

def update_status(phone, status):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE accounts SET status=? WHERE phone=?", (status, phone))
            conn.commit()
        finally:
            conn.close()

def update_expire_by_id(account_id, expire_date):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE accounts SET expire_date=? WHERE id=?", (expire_date, account_id))
            conn.commit()
        finally:
            conn.close()

# ===========================
# توابع Licenses
# ===========================

def add_license(account_id, plan, start_date, expire_date, active=1):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO licenses(account_id, plan, start_date, expire_date, active)
                VALUES(?,?,?,?,?)
            """, (account_id, plan, start_date, expire_date, active))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

def deactivate_licenses(account_id):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE licenses SET active=0 WHERE account_id=?", (account_id,))
            conn.commit()
        finally:
            conn.close()

# ===========================
# توابع Logs
# ===========================

def add_log(account_id, action, description):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO logs(account_id, action, description, created_at)
                VALUES(?,?,?,?)
            """, (account_id, action, description, datetime.now().isoformat()))
            conn.commit()
        finally:
            conn.close()

# ===========================
# توابع Assistant Settings
# ===========================

def save_assistant_setting(phone, key, value):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            json_value = json.dumps(value) if not isinstance(value, str) else value
            cursor.execute(
                "INSERT OR REPLACE INTO assistant_settings (phone, key, value) VALUES (?, ?, ?)",
                (phone, key, json_value)
            )
            conn.commit()
        finally:
            conn.close()

def get_assistant_setting(phone, key, default=None):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM assistant_settings WHERE phone=? AND key=?", (phone, key))
            row = cursor.fetchone()
            if row:
                try:
                    return json.loads(row["value"])
                except:
                    return row["value"]
            return default
        finally:
            conn.close()

def get_all_assistant_settings(phone):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT key, value FROM assistant_settings WHERE phone=?", (phone,))
            rows = cursor.fetchall()
            result = {}
            for row in rows:
                try:
                    result[row["key"]] = json.loads(row["value"])
                except:
                    result[row["key"]] = row["value"]
            return result
        finally:
            conn.close()

def delete_assistant_settings(phone):
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM assistant_settings WHERE phone=?", (phone,))
            conn.commit()
        finally:
            conn.close()

# ===========================
# توابع آمار
# ===========================

def total_accounts():
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS total FROM accounts")
            return cursor.fetchone()["total"]
        finally:
            conn.close()

def active_accounts():
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS total FROM accounts WHERE status=1")
            return cursor.fetchone()["total"]
        finally:
            conn.close()

def inactive_accounts():
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS total FROM accounts WHERE status=0")
            return cursor.fetchone()["total"]
        finally:
            conn.close()