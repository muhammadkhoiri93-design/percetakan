# Sistem Manajemen Keuangan - Percetakan Pak Boss

## 🚀 Cara Menjalankan Aplikasi

### Langkah 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Langkah 2: Migrasi Database (PENTING!)
```bash
python migrate.py
```
Script ini akan:
- Menghapus database lama (jika ada)
- Membuat database baru dengan schema yang benar
- Membuat user admin default (username: admin, password: admin123)

### Langkah 3: Jalankan Aplikasi
```bash
python app.py
```
Aplikasi akan berjalan di: **http://localhost:5000**

### Langkah 4: Login
- **Username:** admin
- **Password:** admin123

---

## 📋 Changelog - Perbaikan & Optimasi

### 🔒 Security Improvements
- ✅ Implementasi authentication system dengan session
- ✅ Password hashing dengan salt (SHA-256)
- ✅ Input validation di semua form
- ✅ Parameterized queries untuk mencegah SQL Injection
- ✅ Secure secret key generation

### ⚡ Performance Optimizations
- ✅ Database connection pooling dengan Flask context
- ✅ SQLite WAL mode untuk concurrent access
- ✅ Database indexes untuk query performance
- ✅ Matplotlib render in-memory (no file I/O)
- ✅ Base64 encoded chart (no static file needed)
- ✅ Server-side filtering (bukan client-side)

### 🗄️ Database Improvements
- ✅ Tipe data REAL untuk jumlah (decimal support)
- ✅ CHECK constraint untuk jenis kolom
- ✅ created_at timestamp otomatis
- ✅ Indexes: tanggal, jenis, kategori
- ✅ Users table untuk authentication

### ✨ New Features
- ✅ Edit transaksi functionality
- ✅ Delete transaksi dengan confirmation
- ✅ Flash messages untuk user feedback
- ✅ Server-side filtering di laporan
- ✅ Export CSV dengan timestamp di filename
- ✅ UTF-8 BOM encoding untuk Excel compatibility

### 🎨 UI/UX Improvements
- ✅ Flash messages dengan dismiss button
- ✅ Consistent design across all pages
- ✅ Improved grafik page dengan embedded chart
- ✅ Better form validation feedback
- ✅ Logout button di dashboard
- ✅ Responsive design improvements

### 🧹 Code Cleanup
- ✅ Hapus templates/database.db (duplicate)
- ✅ Hapus templates/dashboard.html (unused)
- ✅ Create requirements.txt
- ✅ Create migrate.py (database migration)
- ✅ Update TODO.md

---

## 📊 Database Schema

```sql
CREATE TABLE transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tanggal TEXT NOT NULL,
    deskripsi TEXT NOT NULL,
    kategori TEXT NOT NULL,
    jenis TEXT NOT NULL CHECK(jenis IN ('masuk', 'keluar')),
    jumlah REAL NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🔧 Future Improvements (Belum Diimplementasi)
- [ ] Pagination untuk data yang banyak
- [ ] Multi-user support dengan role-based access
- [ ] Backup & restore database
- [ ] Email notifications
- [ ] Laporan periodik (bulanan/tahunan)
- [ ] Dashboard dengan summary statistics
- [ ] Chart interaktif (Chart.js)
- [ ] Export to PDF
- [ ] API endpoints untuk mobile app

---

## ⚠️ PENTING!
Jika mengalami error setelah update, jalankan ulang migrasi:
```bash
python migrate.py
```
Kemudian restart aplikasi:
```bash
python app.py