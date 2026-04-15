import mysql.connector
import sys

print("Step 1: Starting database test...")
print(f"Python version: {sys.version}")

try:
    print("Step 2: Attempting to connect to MySQL...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',  # Try blank first, change if needed
        database='event_management',
        connection_timeout=5
    )
    print("Step 3: Connection successful!")
    
    cursor = conn.cursor()
    
    print("Step 4: Checking if database exists...")
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    if tables:
        print(f"Step 5: Found {len(tables)} tables")
        for table in tables:
            print(f"   - {table[0]}")
    else:
        print("Step 5: No tables found - database might be empty")
    
    cursor.close()
    conn.close()
    print("Step 6: Test completed successfully!")
    
except mysql.connector.Error as err:
    print(f"MySQL Error: {err}")
    print(f"Error code: {err.errno}")
    print(f"Error message: {err.msg}")
except Exception as e:
    print(f"General Error: {type(e).__name__}: {e}")

print("Test finished.")