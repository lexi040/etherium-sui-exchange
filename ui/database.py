import sqlite3

DB_PATH = "wallets.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS eth_wallets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address TEXT UNIQUE,
            private_key TEXT
        )
    """)


    c.execute("""
        CREATE TABLE IF NOT EXISTS sui_wallets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            public_key TEXT UNIQUE,
            private_key TEXT
        )
    """)

    conn.commit()
    conn.close()

def save_eth_wallet(address, private_key):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO eth_wallets (address, private_key) VALUES (?, ?)",
              (address, private_key))
    conn.commit()
    conn.close()

def save_sui_wallet(public_key, private_key):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO sui_wallets (public_key, private_key) VALUES (?, ?)",
              (public_key, private_key))
    conn.commit()
    conn.close()

def get_eth_wallets():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, address FROM eth_wallets")
    wallets = c.fetchall()
    conn.close()
    return wallets

def get_sui_wallets():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, public_key FROM sui_wallets")
    wallets = c.fetchall()
    conn.close()
    return wallets

init_db()
