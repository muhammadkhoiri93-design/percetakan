from flask import Flask, render_template, request, redirect, send_file, flash, url_for, session
from functools import wraps
import sqlite3
import csv
import os
import io
import base64
import matplotlib.pyplot as plt
import secrets
import hashlib
import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(16)

DATABASE = 'database.db'

# ================= HELPER FUNCTIONS =================
def get_db_connection():
    """Membuat koneksi ke database"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    """Hash password dengan salt"""
    salt = secrets.token_hex(16)
    password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"{salt}${password_hash}"

def verify_password(password, password_hash):
    """Verifikasi password dengan hash yang tersimpan"""
    try:
        salt, stored_hash = password_hash.split('$')
        return hashlib.sha256((password + salt).encode()).hexdigest() == stored_hash
    except (ValueError, AttributeError):
        return False

def login_required(f):
    """Dekorator untuk memproteksi halaman yang membutuhkan login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def init_db():
    """Inisialisasi database dengan tabel users jika belum ada"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Buat tabel users jika belum ada
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Cek apakah admin sudah ada
    cursor.execute('SELECT id FROM users WHERE username=?', ('admin',))
    if not cursor.fetchone():
        default_pw = hash_password('admin123')
        cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', ('admin', default_pw))
        print("Default admin created (username: admin, password: admin123)")
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# Database is managed by migrate.py. Run `python migrate.py` to create/upgrade the database.

# ================= AUTHENTICATION =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash("Username dan password harus diisi.", "danger")
            return redirect(url_for('login'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, password_hash FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and verify_password(password, user['password_hash']):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f"Selamat datang, {user['username']}!", "success")
            return redirect(url_for('index'))
        else:
            flash("Username atau password salah.", "danger")
            return redirect(url_for('login'))
    
    # Jika sudah login, redirect ke index
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah logout.", "info")
    return redirect(url_for('login'))

# ================= USER MANAGEMENT =================
@app.route("/users", methods=["GET", "POST"])
@login_required
def users():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == "POST":
        # Tambah user baru
        new_username = request.form.get('username', '').strip()
        new_password = request.form.get('password', '')
        
        if not new_username or not new_password:
            flash("Username dan password harus diisi.", "danger")
            return redirect(url_for('users'))
        
        if len(new_password) < 6:
            flash("Password minimal 6 karakter.", "danger")
            return redirect(url_for('users'))
        
        try:
            password_hash = hash_password(new_password)
            cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', 
                          (new_username, password_hash))
            conn.commit()
            flash(f"User '{new_username}' berhasil ditambahkan.", "success")
        except sqlite3.IntegrityError:
            flash(f"Username '{new_username}' sudah digunakan.", "danger")
        
        return redirect(url_for('users'))
    
    # GET - tampilkan daftar user
    cursor.execute('SELECT id, username, created_at FROM users ORDER BY id')
    users_list = cursor.fetchall()
    conn.close()
    
    return render_template("users.html", users=users_list)

@app.route("/users/delete/<int:id>", methods=["POST"])
@login_required
def delete_user(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Cek apakah user yang akan dihapus adalah diri sendiri
    if 'user_id' in session and session['user_id'] == id:
        flash("Tidak dapat menghapus akun sendiri.", "danger")
        return redirect(url_for('users'))
    
    cursor.execute('SELECT username FROM users WHERE id = ?', (id,))
    user = cursor.fetchone()
    
    if user:
        cursor.execute('DELETE FROM users WHERE id = ?', (id,))
        conn.commit()
        flash(f"User '{user['username']}' berhasil dihapus.", "success")
    else:
        flash("User tidak ditemukan.", "warning")
    
    conn.close()
    return redirect(url_for('users'))

# ================= HOME =================
@app.route("/")
def index():
    # Kirim info user ke template jika sudah login
    current_user = session.get('username', None)
    return render_template("index.html", current_user=current_user)

# ================= TAMBAH TRANSAKSI =================
@app.route("/tambah", methods=["GET", "POST"])
@login_required
def tambah():
    if request.method == "POST":
        tanggal = request.form['tanggal']
        deskripsi = request.form['deskripsi']
        kategori = request.form['kategori']
        jenis = request.form['jenis']
        try:
            jumlah = float(request.form['jumlah'])
        except (ValueError, TypeError):
            flash("Jumlah harus berupa angka.", "danger")
            return redirect("/tambah")

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute('''
        INSERT INTO transaksi (tanggal, deskripsi, kategori, jenis, jumlah)
        VALUES (?, ?, ?, ?, ?)
        ''', (tanggal, deskripsi, kategori, jenis, jumlah))

        conn.commit()
        conn.close()

        return redirect("/laporan")

    return render_template("tambah.html")

@app.route("/edit/<int:id>", methods=["GET","POST"])
@login_required
def edit(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    if request.method == "POST":
        tanggal = request.form['tanggal']
        deskripsi = request.form['deskripsi']
        kategori = request.form['kategori']
        jenis = request.form['jenis']
        try:
            jumlah = float(request.form['jumlah'])
        except (ValueError, TypeError):
            flash("Jumlah harus berupa angka.", "danger")
            return redirect(url_for('edit', id=id))
        cursor.execute('UPDATE transaksi SET tanggal=?, deskripsi=?, kategori=?, jenis=?, jumlah=? WHERE id=?',
                       (tanggal, deskripsi, kategori, jenis, jumlah, id))
        conn.commit()
        conn.close()
        flash("Transaksi diperbarui.", "success")
        return redirect("/laporan")
    cursor.execute('SELECT * FROM transaksi WHERE id=?', (id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        flash("Transaksi tidak ditemukan.", "warning")
        return redirect("/laporan")
    return render_template("edit.html", row=row)

@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM transaksi WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash("Transaksi dihapus.", "info")
    return redirect("/laporan")

# ================= AMBIL DATA =================
def get_data(filters=None):
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    query = "SELECT * FROM transaksi"
    params = []
    if filters:
        clauses = []
        if filters.get('jenis') and filters['jenis'] != 'all':
            clauses.append("jenis = ?"); params.append(filters['jenis'])
        if filters.get('kategori') and filters['kategori'] != 'all':
            clauses.append("kategori = ?"); params.append(filters['kategori'])
        if filters.get('dari'):
            clauses.append("tanggal >= ?"); params.append(filters['dari'])
        if filters.get('sampai'):
            clauses.append("tanggal <= ?"); params.append(filters['sampai'])
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ================= ARUS KAS =================
@app.route("/laporan")
@login_required
def laporan():
    jenis = request.args.get('jenis', 'all')
    kategori = request.args.get('kategori', 'all')
    dari = request.args.get('dari', '')
    sampai = request.args.get('sampai', '')
    filters = {'jenis': jenis, 'kategori': kategori, 'dari': dari, 'sampai': sampai}

    data = get_data(filters)

    total_masuk = sum(d['jumlah'] for d in data if d['jenis'] == "masuk")
    total_keluar = sum(d['jumlah'] for d in data if d['jenis'] == "keluar")
    saldo = total_masuk - total_keluar

    return render_template(
        "laporan.html",
        data=data,
        masuk=total_masuk,
        keluar=total_keluar,
        saldo=saldo,
        current_filter_jenis=jenis,
        current_filter_kategori=kategori,
        current_filter_dari=dari,
        current_filter_sampai=sampai
    )

# ================= LABA RUGI =================
@app.route("/laba_rugi")
@login_required
def laba_rugi():
    data = get_data()

    # pendapatan = sum(d[5] for d in data if d[4] == "masuk")
    # beban = sum(d[5] for d in data if d[4] == "keluar")
    pendapatan = sum(d['jumlah'] for d in data if d['jenis'] == "masuk")
    beban = sum(d['jumlah'] for d in data if d['jenis'] == "keluar")
    laba = pendapatan - beban

    return render_template(
        "laba_rugi.html",
        pendapatan=pendapatan,
        beban=beban,
        laba=laba
    )

# ================= NERACA =================
@app.route("/neraca")
@login_required
def neraca():
    data = get_data()

    # Hitung kas dari transaksi
    # kas = sum(d[5] if d[4] == "masuk" else -d[5] for d in data)
    kas = sum(d['jumlah'] if d['jenis'] == "masuk" else -d['jumlah'] for d in data)
    
    # Aset Lancar
    saldo_bank = 0  # Belum ada transaksi bank terpisah
    piutang = 0  # Belum ada data piutang
    persediaan = 0  # Belum ada data persediaan
    
    # Aset Tetap
    peralatan = 0  # Belum ada data peralatan
    inventaris = 0  # Belum ada data inventaris
    
    # Total Aset
    aset = kas + saldo_bank + piutang + persediaan + peralatan + inventaris
    
    # Kewajiban
    utang_usaha = 0  # Belum ada data utang
    utang_bank = 0  # Belum ada data utang bank
    biaya_dibayar = 0  # Belum ada data biaya yang masih harus dibayar
    
    # Total Kewajiban
    kewajiban = utang_usaha + utang_bank + biaya_dibayar
    
    # Modal
    modal_awal = 0  # Belum ada data modal awal
    laba_ditahan = 0  # Belum ada data laba ditahan
    
    # Hitung laba berjalan dari transaksi
    # pendapatan = sum(d[5] for d in data if d[4] == "masuk")
    pendapatan = sum(d['jumlah'] for d in data if d['jenis'] == "masuk")
    # beban = sum(d[5] for d in data if d[4] == "keluar")
    beban = sum(d['jumlah'] for d in data if d['jenis'] == "keluar")
    laba_berjalan = pendapatan - beban
    
    # Total Modal
    modal = modal_awal + laba_ditahan + laba_berjalan

    return render_template(
        "neraca.html",
        # Aset
        aset=aset,
        kas=kas,
        saldo_bank=saldo_bank,
        piutang=piutang,
        persediaan=persediaan,
        peralatan=peralatan,
        inventaris=inventaris,
        # Kewajiban
        kewajiban=kewajiban,
        utang_usaha=utang_usaha,
        utang_bank=utang_bank,
        biaya_dibayar=biaya_dibayar,
        # Modal
        modal=modal,
        modal_awal=modal_awal,
        laba_ditahan=laba_ditahan,
        laba_berjalan=laba_berjalan
    )

# ================= GRAFIK =================
@app.route("/grafik")
@login_required
def grafik():
    data = get_data()

    # masuk = sum(d[5] for d in data if d[4] == "masuk")
    masuk = sum(d['jumlah'] for d in data if d['jenis'] == "masuk")
    # keluar = sum(d[5] for d in data if d[4] == "keluar")
    keluar = sum(d['jumlah'] for d in data if d['jenis'] == "keluar")

    labels = ['Masuk', 'Keluar']
    values = [masuk, keluar]

    plt.figure()
    plt.bar(labels, values)
    plt.title("Grafik Arus Kas")

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    buf.seek(0)
    img_data = base64.b64encode(buf.read()).decode('ascii')

    return render_template("grafik.html", img_data=img_data)

# ================= EXPORT CSV =================
@app.route("/export")
@login_required
def export():
    data = get_data()

    if not os.path.exists("exports"):
        os.makedirs("exports")

    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    file_path = f"exports/laporan_{timestamp}.csv"

    with open(file_path, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["Tanggal", "Deskripsi", "Kategori", "Jenis", "Jumlah"])

        # for d in data:
        #     writer.writerow(d[1:])
        for d in data:
            writer.writerow([d['tanggal'], d['deskripsi'], d['kategori'], d['jenis'], d['jumlah']])

    return send_file(file_path, as_attachment=True)

# ================= RUN APP =================
# if __name__ == "__main__":
#     app.run(debug=True, use_reloader=False)

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )