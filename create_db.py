import sqlite3

# Connect to SQLite database (creates if doesn't exist)
conn = sqlite3.connect('flowers_store.db')
cursor = conn.cursor()

# Create Categories table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
)
''')

# Create Flowers table with Foreign Key
cursor.execute('''
CREATE TABLE IF NOT EXISTS Flowers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    price REAL,
    stock INTEGER,
    description TEXT,
    FOREIGN KEY (category_id) REFERENCES Categories (id)
)
''')

# Insert sample data into Categories
categories_data = [
    ('Seasonal Flowers',),
    ('Exotic Flowers',),
    ('Indoor Plants',)
]

cursor.executemany('INSERT INTO Categories (name) VALUES (?)', categories_data)

# Insert sample data into Flowers
flowers_data = [
    ('Rose', 1, 50.0, 100, 'Beautiful red rose'),
    ('Orchid', 2, 100.0, 50, 'Elegant orchid'),
    ('Sunflower', 1, 30.0, 200, 'Bright yellow sunflower'),
    ('Cactus', 3, 25.0, 75, 'Low-maintenance cactus'),
    ('Tulip', 1, 40.0, 150, 'Colorful tulip')
]

cursor.executemany('INSERT INTO Flowers (name, category_id, price, stock, description) VALUES (?, ?, ?, ?, ?)', flowers_data)

# Commit changes and close connection
conn.commit()
conn.close()

print("Database 'flowers_store.db' created successfully with tables and sample data.")