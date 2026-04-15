from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_wtf.csrf import CSRFProtect
import pymysql
import bcrypt
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production-2024'
csrf = CSRFProtect(app)

# Database configuration
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'iWANTITIGOTIT@29',
    'database': 'event_management',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db():
    return pymysql.connect(**DB_CONFIG)

# ========== DECORATORS FOR SECURITY ==========

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if session.get('role') not in allowed_roles:
                flash('Access denied. Insufficient permissions.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ========== AUTHENTICATION ROUTES ==========

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role', 'user')
        
        # Hash password
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)",
                (username, email, hashed.decode('utf-8'), role)
            )
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except pymysql.Error as e:
            flash('Username or email already exists', 'danger')
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
    
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = %s",
            (username,)
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', role=session.get('role'))

# ========== EVENT MANAGEMENT ==========

@app.route('/events')
@login_required
def list_events():
    conn = get_db()
    cursor = conn.cursor()
    
    if session['role'] == 'admin':
        cursor.execute("""
            SELECT e.*, u.username as organizer_name 
            FROM events e 
            JOIN users u ON e.organizer_id = u.id 
            ORDER BY e.date DESC
        """)
    elif session['role'] == 'organizer':
        cursor.execute("""
            SELECT e.*, u.username as organizer_name 
            FROM events e 
            JOIN users u ON e.organizer_id = u.id 
            WHERE e.organizer_id = %s 
            ORDER BY e.date DESC
        """, (session['user_id'],))
    else:
        cursor.execute("""
            SELECT e.*, u.username as organizer_name 
            FROM events e 
            JOIN users u ON e.organizer_id = u.id 
            WHERE e.status = 'approved' 
            ORDER BY e.date DESC
        """)
    
    events = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('events/list.html', events=events)

@app.route('/events/create', methods=['GET', 'POST'])
@login_required
@role_required(['organizer', 'admin'])
def create_event():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        date = request.form['date']
        time = request.form['time']
        location = request.form['location']
        max_capacity = request.form['max_capacity']
        
        if not title or not date or not location:
            flash('Title, date, and location are required', 'danger')
            return redirect(url_for('create_event'))
        
        conn = get_db()
        cursor = conn.cursor()
        
        status = 'approved' if session['role'] == 'admin' else 'pending'
        
        cursor.execute("""
            INSERT INTO events (title, description, date, time, location, max_capacity, organizer_id, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (title, description, date, time, location, max_capacity, session['user_id'], status))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Event created successfully!', 'success')
        return redirect(url_for('list_events'))
    
    return render_template('events/create.html')

@app.route('/events/book/<int:event_id>')
@login_required
@role_required(['user'])
def book_event(event_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT max_capacity, current_bookings, status FROM events WHERE id = %s", (event_id,))
    event = cursor.fetchone()
    
    if not event:
        flash('Event not found', 'danger')
        return redirect(url_for('list_events'))
    
    if event['status'] != 'approved':
        flash('This event is not available for booking', 'danger')
        return redirect(url_for('list_events'))
    
    if event['current_bookings'] >= event['max_capacity']:
        flash('Event is fully booked', 'danger')
        return redirect(url_for('list_events'))
    
    cursor.execute("SELECT id FROM bookings WHERE user_id = %s AND event_id = %s", 
                   (session['user_id'], event_id))
    existing = cursor.fetchone()
    
    if existing:
        flash('You have already booked this event', 'warning')
        return redirect(url_for('list_events'))
    
    cursor.execute("INSERT INTO bookings (user_id, event_id) VALUES (%s, %s)", 
                   (session['user_id'], event_id))
    cursor.execute("UPDATE events SET current_bookings = current_bookings + 1 WHERE id = %s", (event_id,))
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Event booked successfully!', 'success')
    return redirect(url_for('my_bookings'))

@app.route('/my-bookings')
@login_required
def my_bookings():
    conn = get_db()
    cursor = conn.cursor()
    
    if session['role'] == 'organizer':
        cursor.execute("""
            SELECT b.*, e.title as event_title, u.username as user_name, e.date, e.time
            FROM bookings b
            JOIN events e ON b.event_id = e.id
            JOIN users u ON b.user_id = u.id
            WHERE e.organizer_id = %s AND b.status = 'confirmed'
            ORDER BY b.booking_date DESC
        """, (session['user_id'],))
    else:
        cursor.execute("""
            SELECT b.*, e.title as event_title, e.date, e.time, e.location
            FROM bookings b
            JOIN events e ON b.event_id = e.id
            WHERE b.user_id = %s AND b.status = 'confirmed'
            ORDER BY b.booking_date DESC
        """, (session['user_id'],))
    
    bookings = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('events/bookings.html', bookings=bookings)

@app.route('/events/cancel-booking/<int:booking_id>')
@login_required
def cancel_booking(booking_id):
    conn = get_db()
    cursor = conn.cursor()
    
    if session['role'] == 'user':
        cursor.execute("SELECT event_id FROM bookings WHERE id = %s AND user_id = %s", 
                       (booking_id, session['user_id']))
    else:
        cursor.execute("""
            SELECT b.event_id FROM bookings b
            JOIN events e ON b.event_id = e.id
            WHERE b.id = %s AND e.organizer_id = %s
        """, (booking_id, session['user_id']))
    
    booking = cursor.fetchone()
    
    if booking:
        cursor.execute("UPDATE bookings SET status = 'cancelled' WHERE id = %s", (booking_id,))
        cursor.execute("UPDATE events SET current_bookings = current_bookings - 1 WHERE id = %s", (booking['event_id'],))
        conn.commit()
        flash('Booking cancelled successfully', 'success')
    else:
        flash('Booking not found or you lack permission', 'danger')
    
    cursor.close()
    conn.close()
    return redirect(url_for('my_bookings'))

@app.route('/admin/users')
@login_required
@role_required(['admin'])
def manage_users():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, role, created_at FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin/users.html', users=users)

@app.route('/admin/change-role/<int:user_id>', methods=['POST'])
@login_required
@role_required(['admin'])
def change_role(user_id):
    new_role = request.form['role']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET role = %s WHERE id = %s", (new_role, user_id))
    conn.commit()
    cursor.close()
    conn.close()
    flash('User role updated', 'success')
    return redirect(url_for('manage_users'))

if __name__ == '__main__':
    app.run(debug=True)