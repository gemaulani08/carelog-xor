"""Seed data contoh untuk demonstrasi/dokumentasi tugas."""
import os
from dotenv import load_dotenv
import mysql.connector
from crypto import encrypt

load_dotenv()
KEY = bytes.fromhex(os.environ["XOR_KEY"])

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database="carelog_xor",
)
cur = conn.cursor()
samples = [
    ("P001", "Makan pagi habis, minum obat pagi sudah."),
    ("P002", "Fisioterapi sesi 3, kondisi membaik."),
    ("P003", "Tidur siang 2 jam, tekanan darah 130/80."),
]
for kode, teks in samples:
    nonce, cipher = encrypt(teks, KEY)
    cur.execute(
        "INSERT INTO catatan (kode, nonce, ciphertext) VALUES (%s,%s,%s)",
        (kode, nonce, cipher),
    )
conn.commit()
print(f"OK: {len(samples)} baris data contoh berhasil dimasukkan.")
cur.close()
conn.close()
