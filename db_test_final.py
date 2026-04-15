import mysql.connector
import sys

# !!! IMPORTANT - CHANGE THIS TO YOUR ACTUAL PASSWORD !!!
# The password you used in Step 1 when you saw the "+---+" output
MY_MYSQL_PASSWORD = "YOUR_PASSWORD_HERE"  # <-- CHANGE THIS

print("=" * 50)
print("MySQL Connection Test")
print("=" * 50)

# Test 1: Check Python version
print(f"\n[1] Python version: {sys.version}")

# Test 2: Try to connect
print(f"\n[2] Attempting to connect to MySQL with password: {'*' * len(MY_MYSQL_PASSWORD)}")

try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        MY_MYSQL_PASSWORD = "iWANTITIGOTIT@29",
        database='event_management'
    )
    print("[3] ✅ CONNECTION SUCCESSFUL!")
    
    # Test 4: Query users
    cursor = conn.cursor()
    cursor.execute("SELECT username, email, role FROM users")
    results = cursor.fetchall()
    
    print(f"\n[4] Found {len(results)} users in database:")
    for row in results:
        print(f"     - Username: {row[0]}, Email: {row[1]}, Role: {row[2]}")
    
    cursor.close()
    conn.close()
    print("\n[5] ✅ ALL TESTS PASSED!")
    
except mysql.connector.Error as err:
    print(f"\n[ERROR] MySQL Error Code: {err.errno}")
    print(f"[ERROR] MySQL Error Message: {err.msg}")
    print(f"[ERROR] Full Error: {err}")
    
    if err.errno == 1049:
        print("\n💡 HINT: Database 'event_management' doesn't exist. Create it first.")
    elif err.errno == 1045:
        print("\n💡 HINT: Wrong password. Check your MySQL password.")
    elif err.errno == 2003:
        print("\n💡 HINT: MySQL server not running. Start MySQL service.")
        
except Exception as e:
    print(f"\n[ERROR] General Error: {type(e).__name__}: {e}")

print("\n" + "=" * 50)
print("Test completed")
print("=" * 50)