import sqlite3
import random

conn = sqlite3.connect("database.db")

# USERS TABLE
conn.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,
    balance INTEGER DEFAULT 0,
    account_no INTEGER
)
""")

# TRANSACTIONS TABLE
conn.execute("""
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    type TEXT,
    amount INTEGER
)
""")

# FEEDBACK TABLE
conn.execute("""
CREATE TABLE feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    message TEXT
)
""")

# ADMIN ACCOUNT
conn.execute("""
INSERT INTO users (name,email,password,balance,account_no)
VALUES ('Admin','admin@gmail.com','123456',0,999999)
""")

# DUMMY USERS (for demo)
for i in range(3):
    conn.execute(
        "INSERT INTO users (name,email,password,balance,account_no) VALUES (?,?,?,?,?)",
        (
            f"User{i}",
            f"user{i}@mail.com",
            "123",
            random.randint(500,2000),
            random.randint(100000,999999)
        )
    )

conn.commit()
conn.close()

print("Database Ready ✅")