#!/usr/bin/env python3
"""
Database migration script to update schema and ensure compatibility
"""
import sqlite3
import os
import hashlib
import secrets

DATABASE = 'database.db'

def hash_password(password):
    """Hash password with salt using SHA-256"""
    salt = secrets.token_hex(16)
    password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"{salt}${password_hash}"

def migrate():
    """Run database migration"""
    print("Starting database migration...")
    
    # Delete old database to start fresh
    if os.path.exists(DATABASE):
        print(f"Deleting old {DATABASE}...")
        os.remove(DATABASE)
        # Also remove WAL files if they exist
        for ext in ['-shm', '-wal']:
            wal_file = DATABASE + ext
            if os.path.exists(wal_file):
                os.remove(wal_file)
        print("Old database deleted.")
    
    # Create new database with correct schema
    print("Creating new database with updated schema...")
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Enable WAL mode for better performance
    cursor.execute("PRAGMA journal_mode=WAL")
    
    # Create transaksi table with REAL for jumlah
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
    print("✓ Transaksi table created")
    
    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    print("✓ Users table created")
    
    # Create indexes
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transaksi_tanggal ON transaksi(tanggal)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transaksi_jenis ON transaksi(jenis)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transaksi_kategori ON transaksi(kategori)')
    print("✓ Indexes created")
    
    # Insert default admin user
    default_password = hash_password('admin123')
    cursor.execute('''
    INSERT OR IGNORE INTO users (username, password_hash) 
    VALUES (?, ?)
    ''', ('admin', default_password))
    print("✓ Default admin user created (username: admin, password: admin123)")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Migration completed successfully!")
    print("The database is now ready to use.")

if __name__ == "__main__":
    migrate()