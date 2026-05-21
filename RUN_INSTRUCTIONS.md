# Cara install Python (python.org) di Windows & menjalankan skrip

1) Download & install
- Buka https://www.python.org/downloads/windows/ dan unduh installer versi stabil (mis. Python 3.11/3.12).
- Jalankan installer. **Centang "Add Python to PATH"** lalu pilih "Install Now" (atau Customize > Install for all users).
- Setelah selesai, tutup dan buka kembali terminal (PowerShell / CMD).

2) Verifikasi instalasi
```powershell
# PowerShell
python --version
py -3 --version
```

3) (Opsional) install dependency
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

4) Jalankan skrip pembuatan schema (non-destruktif)
```powershell
# PowerShell — jalankan perintah satu per satu
python create_schema.py
# atau jika menggunakan Python launcher:
py -3 create_schema.py
```

5) Jalankan aplikasi Flask
```powershell
python app.py
# atau
py -3 app.py
```
Aplikasi akan berjalan di http://localhost:5000

Catatan PowerShell: jangan gunakan `&&` (token ini bukan pemisah di PowerShell). Jalankan perintah satu per satu atau pisahkan dengan `;`:
```powershell
python create_schema.py; python app.py
```

Masalah umum
- "Python was not found": instal ulang dengan opsi "Add Python to PATH" atau gunakan installer lagi lalu restart terminal.
- Jika Windows menampilkan App Execution Alias konflik: Settings → Apps → Advanced app settings → App execution aliases → nonaktifkan alias yang menyebabkan konflik.

Keamanan / data
- migrate.py akan *menghapus* database lama. Kami menyediakan create_schema.py yang tidak menghapus DB; jalankan create_schema.py untuk membuat schema + admin tanpa menghapus data.

Jika ingin, saya dapat mencoba menjalankan skrip di lingkungan Anda sekarang — beri izin eksekusi.