import os
import secrets
from contextlib import contextmanager
from flask import Flask, render_template, request, redirect, url_for, flash, abort, session
import mysql.connector
from dotenv import load_dotenv
from crypto import encrypt, decrypt

load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ['FLASK_SECRET']
KEY = bytes.fromhex(os.environ['XOR_KEY'])
if len(KEY) != 32:
    raise ValueError('XOR_KEY harus 32 byte (64 karakter hex).')

@contextmanager
def db():
    conn = mysql.connector.connect(host=os.getenv('DB_HOST', '127.0.0.1'),
        port=int(os.getenv('DB_PORT', '3306')), user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''), database='carelog_xor')
    cursor = conn.cursor(dictionary=True)
    try:
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

@app.before_request
def protect_forms():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(32)
    if request.method == 'POST' and not secrets.compare_digest(request.form.get('csrf', ''), session['csrf']):
        abort(400)

@app.get('/')
def index():
    with db() as c:
        c.execute('SELECT * FROM catatan ORDER BY id DESC')
        rows = c.fetchall()
    for row in rows:
        row['catatan'] = decrypt(row['nonce'], row['ciphertext'], KEY)
        row['hex'] = bytes(row['ciphertext']).hex()
    return render_template('index.html', rows=rows)

def fields():
    kode = request.form.get('kode', '').strip()
    catatan = request.form.get('catatan', '').strip()
    if not kode or len(kode) > 30 or not catatan or len(catatan) > 1000:
        abort(400, 'Kode wajib 1–30 karakter dan catatan 1–1000 karakter.')
    return kode, catatan

@app.post('/create')
def create():
    kode, catatan = fields()
    nonce, ciphertext = encrypt(catatan, KEY)
    with db() as c:
        c.execute('INSERT INTO catatan (kode, nonce, ciphertext) VALUES (%s,%s,%s)', (kode, nonce, ciphertext))
    flash('Catatan berhasil ditambahkan.')
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    with db() as c:
        c.execute('SELECT * FROM catatan WHERE id=%s', (id,))
        row = c.fetchone()
        if not row:
            abort(404)
        if request.method == 'POST':
            kode, catatan = fields()
            nonce, ciphertext = encrypt(catatan, KEY)
            c.execute('UPDATE catatan SET kode=%s, nonce=%s, ciphertext=%s WHERE id=%s', (kode, nonce, ciphertext, id))
        else:
            row['catatan'] = decrypt(row['nonce'], row['ciphertext'], KEY)
            return render_template('edit.html', row=row)
    flash('Catatan berhasil diperbarui.')
    return redirect(url_for('index'))

@app.post('/delete/<int:id>')
def delete(id):
    with db() as c:
        c.execute('DELETE FROM catatan WHERE id=%s', (id,))
        if not c.rowcount:
            abort(404)
    flash('Catatan berhasil dihapus.')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
