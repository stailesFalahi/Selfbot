from database import cursor, conn

# ---------------------- Accounts ----------------------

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
    last_login TEXT
)
""")

# ---------------------- Licenses ----------------------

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

# ---------------------- Logs ----------------------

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

# ---------------------- Settings ----------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS settings(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT UNIQUE,
    value TEXT
)
""")

conn.commit()