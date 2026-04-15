import mysql.connector

try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='iWANTITIGOTIT@29',  # CHANGE THIS - put your MySQL password between the quotes
        database='event_management'
    )
    print("✅ Database connection successful!")
    
    cursor = conn.cursor()
    cursor.execute("SELECT username, role FROM users")
    users = cursor.fetchall()
    
    print("\n📋 Users in database:")
    for user in users:
        print(f"   - {user[0]} ({user[1]})")
    
    conn.close()
    
except mysql.connector.Error as err:
    print(f"❌ Database error: {err}")
except Exception as e:
    print(f"❌ Connection failed: {e}")