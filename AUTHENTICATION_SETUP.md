# Setup Autentikasi - Deteksi Penyakit Daun Singkong

Dokumentasi lengkap untuk setup sistem login dan Google OAuth pada aplikasi.

## 📋 Daftar Isi
1. [Instalasi Dependencies](#instalasi-dependencies)
2. [Struktur Database](#struktur-database)
3. [Cara Menggunakan](#cara-menggunakan)
4. [Google OAuth Setup](#google-oauth-setup)

---

## Instalasi Dependencies

Jalankan perintah berikut untuk menginstal semua dependencies:

```bash
pip install -r requirements.txt
```

### Dependencies yang ditambahkan:
- **streamlit-oauth**: Untuk Google OAuth login (opsional, bisa disetup nanti)
- Database menggunakan **SQLite 3** (built-in dengan Python)

---

## Struktur Database

Aplikasi menggunakan SQLite dengan tabel berikut:

### 1. **Tabel `users`**
Menyimpan data akun user.

| Kolom | Tipe | Keterangan |
|-------|------|-----------|
| id | INTEGER PRIMARY KEY | ID unik user |
| email | TEXT UNIQUE | Email user (unik) |
| username | TEXT | Username user |
| password_hash | TEXT | Hash password (terenkripsi PBKDF2) |
| salt | TEXT | Salt untuk hashing |
| created_at | TIMESTAMP | Waktu pembuatan akun |
| last_login | TIMESTAMP | Terakhir login |
| is_google_auth | BOOLEAN | Flag untuk Google Auth |

### 2. **Tabel `user_profiles`**
Menyimpan profil extended user.

| Kolom | Tipe | Keterangan |
|-------|------|-----------|
| id | INTEGER PRIMARY KEY | ID profil |
| user_id | INTEGER FOREIGN KEY | Referensi ke users |
| full_name | TEXT | Nama lengkap |
| profile_picture_url | TEXT | URL foto profil |

### 3. **Tabel `analysis_history`**
Menyimpan riwayat analisis per user.

| Kolom | Tipe | Keterangan |
|-------|------|-----------|
| id | INTEGER PRIMARY KEY | ID analisis |
| user_id | INTEGER FOREIGN KEY | User yang melakukan analisis |
| image_filename | TEXT | Nama file gambar |
| prediction | TEXT | Hasil prediksi (label penyakit) |
| confidence | REAL | Confidence score (0-1) |
| analysis_date | TIMESTAMP | Waktu analisis |
| details | TEXT | Detail tambahan (JSON) |

---

## Cara Menggunakan

### 1. **Login/Sign Up Awal Kali**

Saat pertama kali menjalankan aplikasi:

```bash
streamlit run app.py
```

Anda akan melihat halaman login dengan dua tab:
- **Tab Login**: Masukkan email dan password yang sudah terdaftar
- **Tab Sign Up**: Buat akun baru

### 2. **Membuat Akun Baru**

1. Klik tab **"📝 Sign Up"**
2. Isi form:
   - Email: `user@example.com`
   - Username: `username_unik` (tanpa spasi)
   - Nama Lengkap: `Nama Anda`
   - Password: Minimal 6 karakter
3. Klik tombol **"Daftar"**
4. Jika berhasil, login dengan akun baru Anda

### 3. **Login ke Aplikasi**

1. Klik tab **"🔐 Login"**
2. Masukkan email dan password
3. Klik tombol **"Login"**
4. Anda akan diarahkan ke halaman utama aplikasi

### 4. **Logout**

Di bagian atas sidebar aplikasi, Anda akan melihat:
- Nama user Anda (`👤 username`)
- Tombol **"Logout"**

Klik logout untuk keluar dari aplikasi.

### 5. **Riwayat Analisis Per User**

Setiap analisis yang Anda lakukan akan tersimpan di database dengan user_id Anda:
- Data tersimpan di database SQLite (`cassava_users.db`)
- Data juga tersimpan di `analysis_history.json` untuk backward compatibility
- Anda hanya melihat riwayat analisis milik Anda sendiri

---

## Google OAuth Setup

### Langkah 1: Buat Google Console Project

1. Buka [Google Cloud Console](https://console.cloud.google.com/)
2. Login dengan akun Google Anda
3. Klik **"Select a Project"** → **"NEW PROJECT"**
4. Isikan nama project: `Cassava Disease Detection`
5. Klik **"CREATE"**

### Langkah 2: Enable Google+ API

1. Di menu kiri, cari **"OAuth consent screen"**
2. Pilih User Type: **"External"**
3. Klik **"CREATE"**
4. Isi form:
   - App name: `Deteksi Penyakit Singkong`
   - User support email: Email Anda
   - Developer contact: Email Anda
5. Klik **"SAVE AND CONTINUE"**

### Langkah 3: Buat OAuth Credentials

1. Di menu kiri, pilih **"Credentials"**
2. Klik **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. Pilih **"Web application"**
4. Isi Authorized redirect URIs:
   ```
   http://localhost:8501
   https://yourdomain.com
   ```
5. Klik **"CREATE"**
6. Copy **Client ID** dan **Client Secret**

### Langkah 4: Konfigurasi di Aplikasi

Buat file `.streamlit/secrets.toml`:

```toml
[oauth]
client_id = "YOUR_CLIENT_ID.apps.googleusercontent.com"
client_secret = "YOUR_CLIENT_SECRET"
redirect_uri = "http://localhost:8501"
```

### Langkah 5: Update auth.py untuk Google OAuth

Edit bagian Google login di `auth.py`:

```python
# Uncomment dan update di login_page() function
with col_b:
    if st.button("Login dengan Gmail", key="google_login_btn", use_container_width=True):
        # Implementasi Google OAuth di sini
        # Gunakan streamlit-oauth untuk handle flow
        pass
```

---

## File Database

Database akan dibuat otomatis saat pertama kali aplikasi dijalankan:
- **File**: `cassava_users.db` (di folder root project)
- **Ukuran**: Mulai dari ~50KB, bertambah seiring data

### Backup Database

Untuk backup database:

```bash
# Backup ke folder backup
cp cassava_users.db backup/cassava_users_$(date +%Y%m%d).db
```

### Reset Database (Waspada!)

Jika ingin reset semua data user:

```bash
# Di Python console
import os
if os.path.exists('cassava_users.db'):
    os.remove('cassava_users.db')
print("Database reset!")
```

---

## Troubleshooting

### Error: "cassava_users.db not found"
- **Solusi**: Jalankan `app.py` sekali, database akan dibuat otomatis

### Error: "Email atau password salah"
- **Pastikan**: Email dan password benar, case-sensitive untuk password
- **Cek**: Apakah Anda sudah sign up terlebih dahulu?

### Error: "Email sudah terdaftar"
- **Solusi**: Gunakan email berbeda atau login jika sudah punya akun

### Error: "Username sudah digunakan"
- **Solusi**: Pilih username yang berbeda

### Google OAuth tidak bekerja
- **Cek**: Client ID dan Secret sudah benar di `.streamlit/secrets.toml`
- **Cek**: Redirect URI sudah diatur di Google Console
- **Cek**: Google+ API sudah enabled

---

## Security Notes

⚠️ **Penting untuk Production:**

1. **Password Hashing**: Menggunakan PBKDF2 dengan 100,000 iterations
2. **HTTPS**: Gunakan HTTPS di production, bukan HTTP
3. **Secrets**: Jangan commit `.streamlit/secrets.toml` ke git
4. **Database**: Backup database secara berkala
5. **CORS**: Setup CORS properly untuk OAuth

---

## API Reference

### Database Functions (database.py)

```python
# Register user
success, message = register_user(email, username, password, full_name)

# Login user
success, user_id, message = login_user(email, password)

# Save analysis
save_analysis(user_id, image_filename, prediction, confidence, details="")

# Get user history
history = get_user_history(user_id, limit=10)

# Get user profile
profile = get_user_profile(user_id)
```

### Auth Functions (auth.py)

```python
# Initialize session state
init_session_state()

# Require login (redirect jika belum login)
require_login()

# Get current user ID
user_id = get_current_user_id()

# Get current username
username = get_current_username()

# Check if authenticated
is_auth = is_authenticated()

# Show logout button
show_logout_button()
```

---

## Support & Contact

Jika ada pertanyaan atau masalah:
- 📧 Email: satriaashabulkahfi18@gmail.com
- 🐛 Report bug: GitHub Issues
- 💬 Diskusi: GitHub Discussions

---

**Terakhir diupdate**: 2024
**Versi**: 1.0.0