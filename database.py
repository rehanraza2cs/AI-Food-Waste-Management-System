import sqlite3
from pathlib import Path
import hashlib

DB_PATH = Path(__file__).with_name("food_waste.db")

def connect():
    return sqlite3.connect(DB_PATH)

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT, item TEXT NOT NULL,
            quantity INTEGER NOT NULL, expiry TEXT NOT NULL, historical INTEGER NOT NULL,
            price REAL NOT NULL, added_by TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Available')""")

def register_user(name, username, password, role):
    try:
        with connect() as conn:
            conn.execute("INSERT INTO users(name, username, password, role) VALUES (?, ?, ?, ?)",
                         (name, username, hash_password(password), role))
        return True
    except sqlite3.IntegrityError:
        return False

def login_user(username, password):
    with connect() as conn:
        row = conn.execute("SELECT name, username, role FROM users WHERE username=? AND password=?",
                           (username, hash_password(password))).fetchone()
    return {"name": row[0], "username": row[1], "role": row[2]} if row else None

def add_food(item, quantity, expiry, historical, price, added_by):
    with connect() as conn:
        conn.execute("""INSERT INTO foods(item, quantity, expiry, historical, price, added_by)
                        VALUES (?, ?, ?, ?, ?, ?)""",
                     (item, quantity, expiry, historical, price, added_by))

def get_food():
    with connect() as conn:
        rows = conn.execute("SELECT id, item, quantity, expiry, historical, price, added_by, status FROM foods ORDER BY id DESC").fetchall()
    keys = ["id", "item", "quantity", "expiry", "historical", "price", "added_by", "status"]
    return [dict(zip(keys, row)) for row in rows]

def update_food_status(food_id, status):
    with connect() as conn:
        conn.execute("UPDATE foods SET status=? WHERE id=?", (status, food_id))

def get_report():
    with connect() as conn:
        rows = conn.execute("""SELECT item, quantity, status, added_by, expiry FROM foods
                               WHERE status IN ('Claimed', 'Sold', 'Donated') ORDER BY id DESC""").fetchall()
    keys = ["item", "quantity", "status", "added_by", "expiry"]
    return [dict(zip(keys, row)) for row in rows]
