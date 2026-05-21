# Panduan Login & Manajemen User

## Fitur Login/Logout

Aplikasi Sistem Manajemen Keuangan Percetakan Pak Boss kini dilengkapi dengan fitur autentikasi yang aman.

### Cara Menggunakan

#### 1. Login
- Akses halaman login di `http://localhost:5000/login`
- Masukkan username dan password
- Klik tombol "Masuk"

**Akun Default:**
- Username: `admin`
- Password: `admin123`

#### 2. Akses Halaman
Setelah login, Anda dapat mengakses semua halaman:
- **Index (/)** - Halaman publik (dapat diakses tanpa login)
- **Tambah Transaksi (/tambah)** - Hanya untuk user yang login
- **Laporan Arus Kas (/laporan)** - Hanya untuk user yang login
- **Laporan Laba Rugi (/laba_rugi)** - Hanya untuk user yang login
- **Neraca Keuangan (/neraca)** - Hanya untuk user yang login
- **Grafik Keuangan (/grafik)** - Hanya untuk user yang login
- **Export Data (/export)** - Hanya untuk user yang login
- **Manajemen User (/users)** - Hanya untuk user yang login

#### 3. Logout
- Klik tombol "🚪 Logout" di pojok kanan atas halaman
- Anda akan diarahkan kembali ke halaman login

### Manajemen User

Halaman `/users` memungkinkan Anda untuk:

#### Menambah User Baru
1. Login dengan akun yang sudah ada
2. Akses halaman `/users` atau klik tombol "👥 User" di header
3. Isi form "Tambah User Baru":
   - Username: nama pengguna yang unik
   - Password: minimal 6 karakter
4. Klik tombol "Tambah"

#### Menghapus User
1. Login dengan akun yang sudah ada
2. Akses halaman `/users`
3. Pada daftar user, klik tombol "🗑️ Hapus" di sebelah user yang ingin dihapus
4. Konfirmasi penghapusan

**Catatan:** Anda tidak dapat menghapus akun sendiri yang sedang digunakan.

### Keamanan

- Password disimpan dengan hash SHA-256 dan salt acak
- Session management menggunakan Flask session
- Setiap halaman yang memerlukan login dilindungi dengan decorator `@login_required`
- Jika user belum login dan mencoba mengakses halaman yang dilindungi, akan diarahkan ke halaman login

### Database

Tabel `users` di database menyimpan:
- `id`: ID user (auto increment)
- `username`: Username unik
- `password_hash`: Hash password dengan salt
- `created_at`: Waktu pembuatan akun

### Menjalankan Aplikasi

```bash
# Pastikan dependencies sudah terinstall
pip install -r requirements.txt

# Inisialisasi database (jika belum)
python create_schema.py

# Jalankan aplikasi
python app.py
```

Aplikasi akan berjalan di `http://localhost:5000`

### Troubleshooting

**Masalah:** Tidak bisa login
- Pastikan username dan password benar
- Pastikan database sudah terinisialisasi dengan `python create_schema.py`

**Masalah:** Halaman selalu redirect ke login
- Pastikan sudah login dengan benar
- Cek apakah session masih aktif

**Masalah:** User tidak bisa dihapus
- Pastikan Anda tidak mencoba menghapus akun sendiri
- Pastikan user ID valid