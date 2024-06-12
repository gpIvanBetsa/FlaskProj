import sqlite3

conn = sqlite3.connect('database.db')


conn.execute('''CREATE TABLE IF NOT EXISTS users 
		(userId INTEGER PRIMARY KEY, 
		password TEXT,
		email TEXT,
		firstName TEXT,
		lastName TEXT,
		address TEXT,
		country TEXT,
		city TEXT, 
		phone TEXT
		)''')

conn.execute('''CREATE TABLE IF NOT EXISTS cart
		(userId INTEGER,
		productId INTEGER,
		FOREIGN KEY(userId) REFERENCES users(userId),
		FOREIGN KEY(productId) REFERENCES products(productId)
		)''')

conn.execute('''
CREATE TABLE IF NOT EXISTS orders (
    orderID INTEGER PRIMARY KEY,
    userId INTEGER,
    totalPrice INTEGER,
    FOREIGN KEY(userId) REFERENCES users(userId)
)
''')


conn.execute('''
CREATE TABLE IF NOT EXISTS order_items (
    orderItemID INTEGER PRIMARY KEY,
    orderID INTEGER,
    productId INTEGER,
    FOREIGN KEY(orderID) REFERENCES orders(orderID),
    FOREIGN KEY(productId) REFERENCES products(productId)
)
''')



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


#Для users был добавлен столбец is_admin

#Для order были добавлены status и deliveryMethod

#Для cart были добавлены count
#Для user_orders были добавлены count



conn.commit()
conn.close()