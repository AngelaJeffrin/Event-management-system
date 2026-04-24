from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql
import hashlib

app = Flask(__name__)
app.secret_key = 'weak-secret'

DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'iWANTITIGOTIT@29',
    'database': 'event_management',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db():
    return pymysql.connect(**DB_CONFIG)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # VULNERABLE: MD5 hashing
        password_hash = hashlib.md5(password.encode()).hexdigest()
        
        conn = get_db()
        cursor = conn.cursor()
        
        # VULNERABLE: String concatenation - SQL INJECTION!
        query = f"SELECT id, username, password_hash, role FROM users WHERE username = '{username}' AND password_hash = '{password_hash}'"
        cursor.execute(query)
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            # VULNERABLE: No session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('auth/login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', role=session.get('role', 'user'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)