# CareLog XOR

## Deskripsi

CareLog XOR adalah aplikasi simulasi pencatatan perawatan lansia berbasis web untuk Tugas Sesi 6: Implementasi Kriptografi. Aplikasi menggunakan data fiktif, Python, Flask, MySQL, dan kriptografi simetris Stream XOR. Tujuannya adalah menunjukkan proses CRUD serta perbedaan antara plaintext dan ciphertext dalam penyimpanan data.

## Cara Kerja Aplikasi

Penerapan kriptografi dalam proses CRUD pada aplikasi ini adalah sebagai berikut:

- **Create:** catatan dienkripsi dengan Stream XOR sebelum disimpan ke database melalui perintah INSERT.
- **Read:** ciphertext dan nonce diambil dari database, lalu didekripsi untuk ditampilkan sebagai plaintext. Ciphertext juga ditampilkan dalam format hexadecimal sebagai bukti enkripsi.
- **Update:** catatan yang diperbarui dienkripsi ulang dengan nonce baru sebelum dijalankan perintah UPDATE.
- **Delete:** baris dihapus dari database berdasarkan ID.

## Algoritma Stream XOR

Stream XOR menggunakan operasi XOR untuk enkripsi dan dekripsi. P adalah plaintext, C adalah ciphertext, dan K adalah keystream. Rumusnya sebagai berikut:

```
C = P XOR K  (enkripsi)
P = C XOR K  (dekripsi)
```

`K` di sini adalah keystream, bukan kunci rahasia secara langsung. Keystream dibentuk dari HMAC-SHA256 dengan masukan: kunci rahasia 32 byte, nonce acak 16 byte, dan counter 8 byte. Setiap blok menghasilkan 32 byte keystream.

Nonce disimpan bersama ciphertext di database, sedangkan kunci rahasia disimpan dalam file `.env` yang tidak dipublikasikan. Kode penghuni tidak dienkripsi. Query database menggunakan parameter terpisah untuk mencegah SQL injection.

## Struktur Proyek

```text
carelog-xor/
  app.py              ← aplikasi Flask (routing CRUD, koneksi MySQL)
  crypto.py           ← implementasi algoritma Stream XOR
  database.sql        ← skema database MySQL (tanpa data)
  requirements.txt    ← daftar paket Python yang dibutuhkan
  seed_sample.py      ← skrip untuk menyisipkan data contoh
  test_crypto.py      ← 3 unit test fungsi kriptografi
  .env.example        ← template konfigurasi lingkungan
  .gitignore          ← daftar file yang dikecualikan dari repository
  README.md           ← dokumentasi proyek
  screenshots/        ← dokumentasi hasil pengujian
  templates/
    base.html         ← template dasar HTML
    index.html        ← halaman daftar dan form tambah catatan
    edit.html         ← halaman form ubah catatan
```

## Panduan Menjalankan di Windows

1. Instal **Python 3.10+** ([python.org/downloads](https://www.python.org/downloads/)) dan **MySQL Community Server 8** ([dev.mysql.com/downloads/installer](https://dev.mysql.com/downloads/installer/)). Aktifkan opsi "Add Python to PATH" saat instalasi Python.

2. Ekstrak proyek dan buka folder `carelog-xor` di terminal (PowerShell).

3. Import skema database melalui MySQL Workbench: `File > Open SQL Script` → pilih `database.sql` → klik Execute (⚡). Atau jalankan perintah berikut di PowerShell:
   ```powershell
   Get-Content database.sql | & "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p
   ```

4. Buat virtual environment dan instal paket:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

5. Generate kunci acak — jalankan perintah berikut dan salin dua baris outputnya:
   ```powershell
   .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32)); print(secrets.token_hex(32))"
   ```

6. Buka file `.env` dan isi seluruh nilainya:
   ```
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=password_mysql_anda
   XOR_KEY=baris_pertama_output_langkah_5
   FLASK_SECRET=baris_kedua_output_langkah_5
   ```
   > ⚠️ Jangan mengubah `XOR_KEY` setelah ada data tersimpan di database. Data yang sudah dienkripsi tidak dapat didekripsi menggunakan kunci yang berbeda.

7. Jalankan aplikasi:
   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

8. Buka **http://127.0.0.1:5000** di browser. Hentikan aplikasi dengan `Ctrl+C`.

## Pengujian CRUD

Berikut hasil pengujian yang telah dilakukan:

| Operasi | Langkah Pengujian | Hasil |
|---|---|---|
| Create | Tambah kode `P001` dengan catatan `Makan pagi habis.` | Baris baru muncul beserta ciphertext dalam format hex |
| Read | Buka halaman utama | Catatan asli terbaca sebagai plaintext hasil dekripsi |
| Update | Edit catatan menjadi `Makan pagi setengah porsi.` | Catatan dan ciphertext berubah (nonce baru dibuat) |
| Delete | Klik Hapus dan konfirmasi | Baris berhasil dihapus dari database |

Untuk memverifikasi bahwa data tidak tersimpan sebagai plaintext, jalankan query berikut di MySQL Workbench atau terminal setelah operasi Create:

```sql
USE carelog_xor;
SELECT id, kode, HEX(nonce) AS nonce_hex, HEX(ciphertext) AS ciphertext_hex FROM catatan;
```

Hasil query menampilkan ciphertext dalam format hexadecimal. Keberhasilan enkripsi dan dekripsi juga diperiksa melalui pengujian fungsi kriptografi. Dokumentasi hasil pengujian tersedia di folder screenshots/.

## Uji Fungsi Kriptografi

Tiga unit test tersedia untuk memverifikasi fungsi kriptografi tanpa memerlukan koneksi MySQL:

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

| Test | Yang Diuji |
|---|---|
| `test_roundtrip` | Enkripsi lalu dekripsi menghasilkan teks asli kembali |
| `test_nonce` | Teks yang sama menghasilkan ciphertext berbeda karena nonce acak |
| `test_xor` | Sifat reversibel XOR: `XOR(XOR(data)) == data` |

## Data Contoh

Setelah konfigurasi `.env` selesai, jalankan perintah berikut untuk menyisipkan 3 baris data fiktif ke database:

```powershell
.\.venv\Scripts\python.exe seed_sample.py
```

Skrip ini membaca `XOR_KEY` dari file `.env` lokal, mengenkripsi 3 catatan contoh, dan menyimpannya ke database. Data hanya dapat didekripsi menggunakan kunci yang sama.

## Batasan dan Kesimpulan

Aplikasi CareLog XOR dibuat sebagai simulasi pembelajaran dengan menggunakan data fiktif. Aplikasi ini masih memiliki keterbatasan dalam hal keamanan dan autentikasi pengguna, serta belum dilengkapi dengan pemeriksaan integritas data terenkripsi. Oleh karena itu, aplikasi ini tidak digunakan untuk menyimpan data perawatan yang sebenarnya.

Melalui aplikasi ini, dapat diketahui bahwa kriptografi simetris Stream XOR dapat diterapkan pada proses CRUD menggunakan database MySQL. Catatan dienkripsi sebelum disimpan ke database dan didekripsi kembali menggunakan kunci yang sama agar dapat dibaca oleh pengguna.
