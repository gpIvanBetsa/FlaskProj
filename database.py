import sqlite3

conn = sqlite3.connect('database.db')




conn.execute('''CREATE TABLE IF NOT EXISTS products
		(productId INTEGER PRIMARY KEY,
		name TEXT,
		price INTEGER,
		description TEXT,
		image TEXT
		)''')




#cursor = conn.cursor()

#cursor.execute('INSERT INTO categories (name) VALUES (?)', ('Одежда',))
#cursor.execute('INSERT INTO categories (name) VALUES (?)', ('Аксессуары',))
#cursor.execute('INSERT INTO categories (name) VALUES (?)', ('Концтовары',))



conn.commit()
conn.close()