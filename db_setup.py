import sqlite3

conn = sqlite3.connect('pravesha.db')
c = conn.cursor()

# Students table
c.execute('''
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usn TEXT UNIQUE,
    name TEXT,
    father_name TEXT,
    phone TEXT,
    email TEXT,
    branch TEXT,
    picture TEXT
)
''')

# Drivers table
c.execute('''
CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    phone TEXT,
    email TEXT,
    bus_number TEXT
)
''')

conn.commit()
conn.close()
print("Database and tables created successfully!")
