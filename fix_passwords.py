import pymysql
import bcrypt

# Database connection
conn = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='iWANTITIGOTIT@29',
    database='event_management'
)
cursor = conn.cursor()

# Create real bcrypt hashes for default passwords
# Password: admin123
admin_hash = bcrypt.hashpw(b'admin123', bcrypt.gensalt()).decode('utf-8')
# Password: organizer123  
organizer_hash = bcrypt.hashpw(b'organizer123', bcrypt.gensalt()).decode('utf-8')
# Password: user123
user_hash = bcrypt.hashpw(b'user123', bcrypt.gensalt()).decode('utf-8')

print("Generated hashes:")
print(f"admin123 -> {admin_hash}")
print(f"organizer123 -> {organizer_hash}")
print(f"user123 -> {user_hash}")
print()

# Update admin user
cursor.execute("""
    UPDATE users SET password_hash = %s WHERE username = 'admin'
""", (admin_hash,))

# Update organizer user
cursor.execute("""
    UPDATE users SET password_hash = %s WHERE username = 'organizer1'
""", (organizer_hash,))

# Update user
cursor.execute("""
    UPDATE users SET password_hash = %s WHERE username = 'user1'
""", (user_hash,))

conn.commit()
print("✅ Password hashes updated successfully!")

# Verify
cursor.execute("SELECT username, role FROM users")
print("\nUsers in database:")
for row in cursor.fetchall():
    print(f"  - {row[0]} ({row[1]})")

cursor.close()
conn.close()

print("\n" + "="*40)
print("You can now login with:")
print("  Admin:      admin / admin123")
print("  Organizer:  organizer1 / organizer123")
print("  User:       user1 / user123")
print("="*40)