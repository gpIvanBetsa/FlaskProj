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

#cursor = conn.cursor()


#cursor.execute('INSERT INTO categories (name) VALUES (?)', ('Одежда',))
#cursor.execute('INSERT INTO categories (name) VALUES (?)', ('Аксессуары',))
#cursor.execute('INSERT INTO categories (name) VALUES (?)', ('Концтовары',))



conn.commit()
conn.close()