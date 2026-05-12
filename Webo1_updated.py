import os
import sqlite3
from flask import Flask, redirect, request, session, render_template, jsonify

app = Flask(__name__)
app.secret_key = 'sqlinjection'
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

VIRUS_MARKER = "# VIRUS SAYS HI!"

def is_infected(filepath):
    """Check if a file contains the virus marker."""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        return VIRUS_MARKER in content
    except:
        return False

def check_all_files_for_virus():
    """Check all .py files in the project directory for virus."""
    infected_files = []
    base_dir = os.path.dirname(__file__)
    for fname in os.listdir(base_dir):
        if fname.endswith('.py') or fname.endswith('.pyw'):
            fpath = os.path.join(base_dir, fname)
            if is_infected(fpath):
                infected_files.append(fname)
    return infected_files

def connect_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS user(
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT    NOT NULL UNIQUE,
                password TEXT    NOT NULL
            )
        ''')
        cur.execute('''
            CREATE TABLE IF NOT EXISTS time_line(
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id  INTEGER NOT NULL,
                content  TEXT    NOT NULL,
                FOREIGN KEY(user_id) REFERENCES user(id)
            )
        ''')
        conn.commit()

def init_data():
    with connect_db() as conn:
        cur = conn.cursor()
        cur.executemany(
            'INSERT OR IGNORE INTO user(username, password) VALUES (?,?)',
            [('alice','alicepw'), ('bob','bobpw')]
        )
        cur.executemany(
            'INSERT OR IGNORE INTO time_line(user_id, content) VALUES (?,?)',
            [(1,'Hello world'), (2,'Hi there')]
        )
        conn.commit()

def authenticate(username, password):
    with connect_db() as conn:
        cur = conn.cursor()
        query = "SELECT id, username FROM user WHERE username=? AND password=?"
        cur.execute(query, (username, password))
        row = cur.fetchone()
        return dict(row) if row else None

def delete_time_line(uid, tid):
    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM time_line WHERE user_id=? AND id=?", (uid, tid))
        conn.commit()

def create_time_line(uid, content):
    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute('INSERT INTO time_line(user_id, content) VALUES (?,?)', (uid, content))
        conn.commit()

def get_time_lines():
    with connect_db() as conn:
        cur = conn.cursor()
        cur.execute('''
            SELECT tl.id, tl.user_id, tl.content, u.username
            FROM time_line tl
            JOIN user u ON tl.user_id = u.id
            ORDER BY tl.id DESC
        ''')
        return [dict(r) for r in cur.fetchall()]

@app.route('/api/virus-check')
def virus_check():
    infected = check_all_files_for_virus()
    return jsonify({'infected': len(infected) > 0, 'files': infected})

@app.route('/search')
def search():
    keyword = request.args.get('keyword', '')
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT tl.id, tl.user_id, tl.content, u.username FROM time_line tl JOIN user u ON tl.user_id = u.id WHERE tl.content LIKE ?",
        (f"%{keyword}%",)
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify({'results': rows})

@app.route('/post', methods=['POST'])
def post():
    if 'uid' not in session:
        return redirect('/login')
    content = request.form.get('content', '').strip()
    if content:
        create_time_line(session['uid'], content)
    return redirect('/')

@app.route('/delete/<int:tid>', methods=['POST'])
def delete(tid):
    if 'uid' not in session:
        return redirect('/login')
    delete_time_line(session['uid'], tid)
    return redirect('/')

@app.route('/init')
def init_page():
    create_tables()
    init_data()
    return "Database berhasil diinisialisasi! <a href='/'>Kembali ke Home</a>"

@app.route('/')
def index():
    if 'uid' in session:
        tl = get_time_lines()
        return render_template('index.html', user=session['username'], uid=session['uid'], tl=tl)
    return redirect('/login')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = authenticate(request.form['username'], request.form['password'])
        if user:
            session['uid'] = user['id']
            session['username'] = user['username']
            return redirect('/')
        return render_template('login.html', error="Username atau password salah!")
    return render_template('login.html', error=None)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    if not os.path.exists(DATABASE_PATH):
        print("Membuat database baru...")
    create_tables()
    init_data()
    print("Aplikasi siap dijalankan.")
    app.run(debug=True)