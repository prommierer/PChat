import sqlite3

db = sqlite3.connect("users.db")

cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY,
email TEXT UNIQUE,
password TEXT,
verified INTEGER
)
""")

db.commit()
db.close()

print("Login Datenbank erstellt")