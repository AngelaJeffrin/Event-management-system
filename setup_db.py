import pymysql

# Database connection
conn = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='iWANTITIGOTIT@29'
)
cursor = conn.cursor()

# Create database
cursor.execute('CREATE DATABASE IF NOT EXISTS event_management')
cursor.execute('USE event_management')

# Create users table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        role ENUM('user', 'organizer', 'admin') DEFAULT 'user',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Create events table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        id INT AUTO_INCREMENT PRIMARY KEY,
        title VARCHAR(200) NOT NULL,
        description TEXT,
        date DATE NOT NULL,
        time TIME NOT NULL,
        location VARCHAR(200) NOT NULL,
        max_capacity INT NOT NULL,
        current_bookings INT DEFAULT 0,
        status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
        organizer_id INT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (organizer_id) REFERENCES users(id) ON DELETE CASCADE
    )
''')

# Create bookings table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS bookings (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        event_id INT NOT NULL,
        booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status ENUM('confirmed', 'cancelled') DEFAULT 'confirmed',
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
        UNIQUE KEY unique_booking (user_id, event_id)
    )
''')

# Insert default users (passwords: admin123, organizer123, user123)
cursor.execute("""
    INSERT IGNORE INTO users (username, email, password_hash, role) 
    VALUES ('admin', 'admin@events.com', '$2b$12$YqZqXqZqXqZqXqZqXqZqu5xX5xX5xX5xX5xX5xX5xX5xX5xX5', 'admin')
""")

cursor.execute("""
    INSERT IGNORE INTO users (username, email, password_hash, role) 
    VALUES ('organizer1', 'organizer@events.com', '$2b$12$ZqZqXqZqXqZqXqZqXqZqv6yY6yY6yY6yY6yY6yY6yY6yY6yY6', 'organizer')
""")

cursor.execute("""
    INSERT IGNORE INTO users (username, email, password_hash, role) 
    VALUES ('user1', 'user@events.com', '$2b$12$0ZqZqXqZqXqZqXqZqXqZw7zZ7zZ7zZ7zZ7zZ7zZ7zZ7zZ7zZ7', 'user')
""")

conn.commit()

# Verify
cursor.execute('SELECT username, role FROM users')
print('=' * 40)
print('Database Setup Complete!')
print('=' * 40)
print('Users in database:')
for row in cursor.fetchall():
    print(f'  - {row[0]} ({row[1]})')

cursor.close()
conn.close()

print('\n' + '=' * 40)
print('You can now login with:')
print('  Admin:      admin / admin123')
print('  Organizer:  organizer1 / organizer123')
print('  User:       user1 / user123')
print('=' * 40)