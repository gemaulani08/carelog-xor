# CareLog XOR

## Deskripsi
CareLog XOR adalah aplikasi simulasi pencatatan perawatan lansia berbasis web untuk Tugas Sesi 6: Implementasi Kriptografi. Aplikasi menggunakan data fiktif, Python, Flask, MySQL, dan kriptografi simetris Stream XOR. Tujuannya menunjukkan proses CRUD serta perbedaan plaintext dan ciphertext.

## Cara kerja
- Create: catatan UTF-8 dienkripsi sebelum INSERT ke database.
- Read: ciphertext dan nonce diambil dari database, lalu didekripsi untuk ditampilkan. Ciphertext juga ditampilkan dalam format hexadecimal.
- Update: catatan baru dienkripsi dengan nonce baru sebelum UPDATE.
- Delete: baris dihapus berdasarkan ID.

Stream XOR menggunakan rumus C = P XOR K dan P = C XOR K. K di sini adalah keystream, bukan langsung kunci rahasia. Program membentuk keystream dari HMAC-SHA256 dengan kunci rahasia 32 byte, nonce acak 16 byte, dan counter 8 byte. Setiap blok menghasilkan 32 byte keystream. Nonce disimpan bersama ciphertext, sedangkan kunci rahasia disimpan dalam .env. Kode penghuni tidak dienkripsi. Query menggunakan parameter untuk menghindari penggabungan input pengguna ke SQL.

## Struktur proyek
```text
carelog-xor/
  app.py              ← aplikasi Flask (routing CRUD, koneksi MySQL)
  crypto.py           ← algoritma Stream XOR (encrypt/decrypt)
  database.sql        ← skema MySQL (tanpa data, aman di-commit)
  requirements.txt    ← daftar paket Python
  seed_sample.py      ← skrip sisipkan data contoh (tidak di-commit)
  test_crypto.py      ← 3 unit test fungsi kriptografi
  .env.example        ← template konfigurasi (aman di-commit)
  .env                ← konfigurasi aktif dengan kunci rahasia (JANGAN di-commit)
  .gitignore
  README.md
  screenshots/        ← folder dokumentasi pengujian
  templates/
    base.html
    index.html
    edit.html
```

## Panduan menjalankan di Windows
1. Instal **Python 3.10+** (https://www.python.org/downloads/) dan **MySQL Community Server 8** (https://dev.mysql.com/downloads/installer/). Aktifkan opsi "Add Python to PATH" saat instalasi Python.
2. Ekstrak ZIP dan buka folder `carelog-xor` di terminal (PowerShell atau Command Prompt).
3. Import skema database — jalankan di PowerShell (ganti `PASSWORD` dengan password root MySQL Anda):
```powershell
Get-Content database.sql | & "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p
```
Atau buka MySQL Workbench → `File > Open SQL Script` → pilih `database.sql` → klik Execute (⚡).
4. Buat virtual environment, install paket, dan buat file `.env`:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```
5. Generate kunci acak (jalankan sekali, salin 2 baris outputnya):
```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32)); print(secrets.token_hex(32))"
```
6. Buka `.env` dan isi nilainya:
```
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=password_mysql_anda
XOR_KEY=baris_pertama_output_langkah_5
FLASK_SECRET=baris_kedua_output_langkah_5
```
> ⚠️ Jangan ubah `XOR_KEY` setelah ada data di database — data lama tidak bisa didekripsi dengan kunci berbeda.
7. Jalankan aplikasi:
```powershell
.\.venv\Scripts\python.exe app.py
```
8. Buka **http://127.0.0.1:5000** di browser. Hentikan aplikasi dengan `Ctrl+C`.

## Simulasi pengujian CRUD
| Operasi | Langkah | Hasil yang diharapkan |
|---|---|---|
| Create | Tambah P001 dengan catatan Makan pagi habis. | Baris baru dan ciphertext muncul |
| Read | Buka halaman utama | Catatan asli terbaca |
| Update | Edit menjadi Makan pagi setengah porsi. | Catatan dan ciphertext berubah |
| Delete | Klik Hapus dan konfirmasi | Baris hilang |

Untuk membuktikan data tidak tersimpan sebagai plaintext, jalankan SQL berikut setelah Create dan sebelum Delete:
```sql
USE carelog_xor;
SELECT id, kode, HEX(nonce) AS nonce_hex, HEX(ciphertext) AS ciphertext_hex FROM catatan;
```
Ambil screenshot aplikasi dan hasil query SQL, simpan di folder `screenshots/` sebagai bukti praktik.

Untuk mengekspor ulang skema database (PowerShell, Windows):
```powershell
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe" -u root -p --no-data --databases carelog_xor --result-file=database.sql
```
Jangan membagikan data pasien asli atau file `.env`. Dump skema kosong sudah cukup untuk membuat ulang struktur database.

## Membuat ulang data contoh
Setelah setup `.env` selesai, dosen atau penguji dapat menyisipkan 3 baris data fiktif dengan kunci enkripsi milik sendiri:
```powershell
.\.venv\Scripts\python.exe seed_sample.py
```
Skrip ini membaca `XOR_KEY` dari `.env` lokal, mengenkripsi 3 catatan contoh, lalu memasukkannya ke database. Data yang dihasilkan hanya dapat didekripsi dengan kunci yang sama di `.env` lokal — bukan kunci milik pembuat proyek.

## Uji fungsi kriptografi
```powershell
.\.venv\Scripts\python.exe -m unittest -v
```
Tiga tes mencakup enkripsi/dekripsi teks UTF-8, nonce berbeda, dan sifat reversibel XOR. Tes ini tidak menggantikan pengujian CRUD dengan server MySQL.

## Unggah ke GitHub
1. Buat repository baru bernama `carelog-xor` di https://github.com/new (pilih **Public**, jangan centang "Add README").
2. Di PowerShell dalam folder proyek:
```powershell
git init
git add .
git commit -m "Implementasi CRUD MySQL dengan Stream XOR"
git branch -M main
git remote add origin https://github.com/USERNAME/carelog-xor.git
git push -u origin main
```
Ganti `USERNAME` dengan akun GitHub Anda sendiri.

File yang **tidak** akan ikut ter-commit (sudah diatur di `.gitignore`):
- `.env` — berisi kunci rahasia dan password
- `.venv/` — virtual environment Python
- `__pycache__/` — cache bytecode Python

File yang **aman** dan **harus** di-commit: semua file `.py`, `templates/`, `database.sql`, `requirements.txt`, `.env.example`, `README.md`, `screenshots/`.

## Batasan dan kesimpulan
Aplikasi adalah demonstrasi akademik lokal tanpa autentikasi pengguna. Stream XOR di sini tidak memiliki autentikasi ciphertext; manipulasi data tidak selalu terdeteksi. Untuk sistem nyata gunakan algoritma AEAD standar seperti AES-GCM atau ChaCha20-Poly1305, pengelolaan kunci dan kontrol akses yang tepat. Jangan gunakan aplikasi ini untuk data medis nyata. Dengan simulasi ini, CRUD dan konsep enkripsi simetris dapat dipelajari dalam satu aplikasi.
