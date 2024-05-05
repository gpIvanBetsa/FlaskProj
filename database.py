import sqlite3

conn = sqlite3.connect('database.db')


conn.execute('''CREATE TABLE IF NOT EXISTS products
		(productId INTEGER PRIMARY KEY,
		name TEXT,
		price INTEGER,
		description TEXT,
		image TEXT,
        stock INTEGER,
        categoryId INTEGER,
		FOREIGN KEY(categoryId) REFERENCES categories(categoryId)
		)''')

conn.execute('''CREATE TABLE IF NOT EXISTS categories
		(categoryId INTEGER PRIMARY KEY,
		name TEXT
		)''')





conn.commit()
conn.close()