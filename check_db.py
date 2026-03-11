import sqlite3

conn = sqlite3.connect('instance/attendance.db')
cursor = conn.cursor()

print("=== All Tables ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
for table in cursor.fetchall():
    print(f"- {table[0]}")

print("\n=== Table Structures ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
for table in cursor.fetchall():
    table_name = table[0]
    print(f"\n{table_name}:")
    cursor.execute(f"PRAGMA table_info({table_name});")
    for col in cursor.fetchall():
        print(f"  {col[1]} ({col[2]})")

print("\n=== Sample Data ===")
tables = ['users', 'students', 'drivers', 'buses', 'attendance']
for table in tables:
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        count = cursor.fetchone()[0]
        print(f"{table}: {count} records")
        if count > 0:
            cursor.execute(f"SELECT * FROM {table} LIMIT 2;")
            for row in cursor.fetchall():
                print(f"  {row}")
    except:
        print(f"{table}: table doesn't exist or error")

conn.close()
