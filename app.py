from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql
import hashlib  # VULNERABILITY 2: Using weak MD5 instead of bcrypt
from functools import wraps

app = Flask(__name__)
app.secret_key = 'weak-secret-key-123'  # Weak secret key

# ========== NO CSRF PROTECTION (VULNERABILITY 4) ==========
# CSRFProtect is NOT imported or initialized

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

# ========== VULNERABILITY 3: BROKEN ACCESS CONTROL ==========
# No role checking - any logged-in user can access admin functions

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# NO role_required decorator exists!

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
        
        # VULNERABILITY 2: Weak MD5 hashing (no salt, fast to crack)
        password_hash = hashlib.md5(password.encode('utf-8')).hexdigest()
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # VULNERABILITY 1: SQL INJECTION - String concatenation
            query = f"INSERT INTO users (username, email, password_hash, role) VALUES ('{username}', '{email}', '{password_hash}', '{role}')"
            cursor.execute(query)
            conn.commit()
            flash('Registration successful!', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Registration failed', 'danger')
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
        
        # VULNERABILITY 2: Weak MD5 hashing
        password_hash = hashlib.md5(password.encode('utf-8')).hexdigest()
        
        conn = get_db()
        cursor = conn.cursor()
        
        # VULNERABILITY 1: SQL INJECTION - String concatenation
        # Attackers can input: ' OR '1'='1' --
        query = f"SELECT id, username, password_hash, role FROM users WHERE username = '{username}' AND password_hash = '{password_hash}'"
        cursor.execute(query)
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            # VULNERABILITY 5: SESSION FIXATION - No session.clear()
            # Session ID remains the same after login
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', role=session.get('role', 'user'))

# ========== VULNERABLE EVENT MANAGEMENT ==========

@app.route('/events')
@login_required
def list_events():
    conn = get_db()
    cursor = conn.cursor()
    
    # VULNERABILITY 1: SQL injection possible through URL parameters
    cursor.execute("SELECT e.*, u.username as organizer_name FROM events e JOIN users u ON e.organizer_id = u.id ORDER BY e.date DESC")
    events = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('events/list.html', events=events)

@app.route('/events/create', methods=['GET', 'POST'])
@login_required
def create_event():
    # VULNERABILITY 3: BROKEN ACCESS CONTROL
    # ANY logged-in user can create events (including regular users)
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        date = request.form['date']
        time = request.form['time']
        location = request.form['location']
        max_capacity = request.form['max_capacity']
        
        conn = get_db()
        cursor = conn.cursor()
        
        # VULNERABILITY 1: SQL INJECTION - String concatenation
        query = f"""
            INSERT INTO events (title, description, date, time, location, max_capacity, organizer_id, status)
            VALUES ('{title}', '{description}', '{date}', '{time}', '{location}', {max_capacity}, {session['user_id']}, 'pending')
        """
        cursor.execute(query)
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Event created!', 'success')
        return redirect(url_for('list_events'))
    
    return render_template('events/create.html')

@app.route('/events/book/<int:event_id>')
@login_required
def book_event(event_id):
    # VULNERABILITY 3: BROKEN ACCESS CONTROL
    # Organizers and admins can also book (should be users only)
    # VULNERABILITY: No capacity check, no duplicate prevention
    
    conn = get_db()
    cursor = conn.cursor()
    
    # VULNERABILITY 1: SQL INJECTION
    cursor.execute(f"INSERT INTO bookings (user_id, event_id) VALUES ({session['user_id']}, {event_id})")
    cursor.execute(f"UPDATE events SET current_bookings = current_bookings + 1 WHERE id = {event_id}")
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Event booked!', 'success')
    return redirect(url_for('my_bookings'))

@app.route('/my-bookings')
@login_required
def my_bookings():
    conn = get_db()
    cursor = conn.cursor()
    
    # VULNERABILITY 3: BROKEN ACCESS CONTROL
    # No ownership verification - can see ALL bookings
    cursor.execute("SELECT b.*, e.title as event_title, e.date, e.time, u.username as user_name FROM bookings b JOIN events e ON b.event_id = e.id JOIN users u ON b.user_id = u.id ORDER BY b.booking_date DESC")
    bookings = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('events/bookings.html', bookings=bookings)

@app.route('/events/cancel-booking/<int:booking_id>')
@login_required
def cancel_booking(booking_id):
    # VULNERABILITY 3: BROKEN ACCESS CONTROL
    # ANY user can cancel ANY booking (no ownership check)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # VULNERABILITY 1: SQL INJECTION
    cursor.execute(f"UPDATE bookings SET status = 'cancelled' WHERE id = {booking_id}")
    cursor.execute(f"UPDATE events SET current_bookings = current_bookings - 1 WHERE id = (SELECT event_id FROM bookings WHERE id = {booking_id})")
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Booking cancelled', 'success')
    return redirect(url_for('my_bookings'))

# ========== ADMIN PANEL - NO ACCESS CONTROL! ==========

@app.route('/admin/users')
@login_required
def manage_users():
    # VULNERABILITY 3: BROKEN ACCESS CONTROL
    # ANY logged-in user can access admin panel!
    # No role check - regular users can see all users and change roles
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, role, created_at FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin/users.html', users=users)

@app.route('/admin/change-role/<int:user_id>', methods=['POST'])
@login_required
def change_role(user_id):
    # VULNERABILITY 3: BROKEN ACCESS CONTROL
    # ANY user can change ANY user's role (including making themselves admin!)
    
    new_role = request.form['role']
    conn = get_db()
    cursor = conn.cursor()
    
    # VULNERABILITY 1: SQL INJECTION
    cursor.execute(f"UPDATE users SET role = '{new_role}' WHERE id = {user_id}")
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('User role updated', 'success')
    return redirect(url_for('manage_users'))

if __name__ == '__main__':
    app.run(debug=True)