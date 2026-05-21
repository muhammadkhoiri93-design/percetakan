#!/usr/bin/env python3
"""
Create DB schema and default admin WITHOUT deleting existing database.
Run: python create_schema.py
"""
import sqlite3
import os
import hashlib
import secrets

DATABASE = 'database.db'

def hash_password(password):
    salt = secrets.token_hex(16)
    password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"{salt}${password_hash}"

def main():
    creating_new = not os.path.exists(DATABASE)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Enable WAL for better concurrency
    cursor.execute("PRAGMA journal_mode=WAL")

    # Create transaksi table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS transaksi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tanggal TEXT NOT NULL,
        deskripsi TEXT NOT NULL,
        kategori TEXT NOT NULL,
        jenis TEXT NOT NULL CHECK(jenis IN ('masuk', 'keluar')),
        jumlah REAL NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Indexes
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transaksi_tanggal ON transaksi(tanggal)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transaksi_jenis ON transaksi(jenis)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transaksi_kategori ON transaksi(kategori)')

    # Insert default admin if not exists
    cursor.execute('SELECT id FROM users WHERE username=?', ('admin',))
    if not cursor.fetchone():
        default_pw = hash_password('admin123')
        cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', ('admin', default_pw))
        print("Default admin created (username: admin, password: admin123)")
    else:
        print("Admin user already exists; skipping creation.")

    conn.commit()
    conn.close()

    if creating_new:
        print(f"Database '{DATABASE}' created with schema.")
    else:
        print(f"Schema ensured on existing database '{DATABASE}' (no deletion performed).")

if __name__ == '__main__':
    main()