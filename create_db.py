import sqlite3

conn = sqlite3.connect("events.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS admin(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE,
password TEXT
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS events(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
description TEXT,
image TEXT,
price INTEGER
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS bookings(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
event TEXT,
date TEXT,
guests INTEGER
)
""")

events = [

("Birthday Event",
"Amazing birthday decorations and cake setup",
"https://images.unsplash.com/photo-1464349153735-7db50ed83c84",
5000),

("Anniversary Event",
"Romantic anniversary celebration setup",
"https://images.unsplash.com/photo-1519741497674-611481863552",
8000),

("Proposal Event",
"Romantic love proposal arrangements",
"https://images.unsplash.com/photo-1518199266791-5375a83190b7",
10000),

("Car Surprise",
"Luxury car surprise gift event",
"https://images.unsplash.com/photo-1503376780353-7e6692767b70",
15000),

("Bike Surprise",
"Stylish bike surprise celebration",
"https://images.unsplash.com/photo-1558981806-ec527fa84c39",
12000),

("Random Event",
"Custom celebration events",
"https://images.unsplash.com/photo-1492684223066-81342ee5ff30",
7000)

]

conn.executemany(
"INSERT INTO events(name,description,image,price) VALUES (?,?,?,?)",
events
)

conn.commit()
conn.close()

print("Database created successfully")