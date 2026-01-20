from flask import Flask, render_template, request, redirect, session
from flask_socketio import SocketIO, emit
import sqlite3

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ttni_gizli'
socketio = SocketIO(app)

def get_db():
    # Sütun hatası almamak için bağlantıyı burada kuruyoruz
    conn = sqlite3.connect('chat.db', check_same_thread=False)
    return conn

def init_db():
    db = get_db()
    # Sütunları 'u' (kullanıcı) ve 'p' (şifre) olarak netleştiriyoruz
    db.execute('CREATE TABLE IF NOT EXISTS users (u TEXT PRIMARY KEY, p TEXT, pfp TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS msgs (u TEXT, m TEXT, room TEXT)')
    db.commit()

@app.route('/')
def home():
    if 'u' in session:
        return render_template('index.html', user=session['u'])
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u, p = request.form['u'], request.form['p']
        db = get_db()
        user = db.execute('SELECT u FROM users WHERE u=? AND p=?', (u, p)).fetchone()
        if user:
            session['u'] = u
            return redirect('/')
    return '<h2>Giriş</h2><form method="post"><input name="u" placeholder="Ad"><input name="p" type="password"><button>Giriş</button></form><br><a href="/reg">Kayıt Ol</a>'

@app.route('/reg', methods=['GET', 'POST'])
def reg():
    if request.method == 'POST':
        u, p = request.form['u'], request.form['p']
        db = get_db()
        try:
            db.execute('INSERT INTO users VALUES (?, ?, ?)', (u, p, "https://via.placeholder.com/150"))
            db.commit()
            return redirect('/login')
        except:
            return "<h2>Hata: Bu isim zaten kayıtlı!</h2><a href='/reg'>Tekrar Dene</a>"
    return '<h2>Kayıt</h2><form method="post"><input name="u" placeholder="Ad"><input name="p" type="password"><button>Kayıt Ol</button></form>'

@socketio.on('send_msg')
def handle_msg(data):
    u = session.get('u')
    # Genel sohbet veya DM ayrımı için room bilgisini de kaydediyoruz
    db = get_db()
    db.execute('INSERT INTO msgs VALUES (?, ?, ?)', (u, data['msg'], data['to']))
    db.commit()
    emit('msg_rev', {'u': u, 'm': data['msg'], 'to': data['to']}, broadcast=True)

if __name__ == '__main__':
    init_db()
    socketio.run(app, debug=True)