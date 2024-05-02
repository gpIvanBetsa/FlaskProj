import sqlite3

conn = sqlite3.connect('database.db')


conn.execute('''CREATE TABLE products
		(productId INTEGER PRIMARY KEY,
		name TEXT,
		price REAL,
		description TEXT,
		image TEXT,
		stock INTEGER
		)''')

conn.close()