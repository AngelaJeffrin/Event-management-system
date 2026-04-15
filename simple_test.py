import mysql.connector

print("Testing MySQL connection...")

try:
    conn = mysql.connector.connect(
        host='127.0.0.1',
        user='root',
        password='iWANTITIGOTIT@29',
        database='event_management'
    )
    print("SUCCESS! Connected to database.")
    
    cursor = conn.cursor()
    cursor.execute("SELECT username, role FROM users")
    users = cursor.fetchall()
    
    print(f"Found {len(users)} users:")
    for user in users:
        print(f"  - {user[0]} ({user[1]})")
    
    cursor.close()
    conn.close()
    
except mysql.connector.Error as err:
    print(f"Database error: {err}")
except Exception as e:
    print(f"Error: {e}")