from flask import *
import sqlite3, hashlib, os
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash

import random
from datetime import datetime

app = Flask(__name__) #Создание объекта на основе класса
app.secret_key = 'random string'
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = set(['jpeg', 'jpg', 'png', 'gif', 'svg'])
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER



def getLoginDetails():
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        if 'email' not in session:
            loggedIn = False
            firstName = ''
            cartItems = 0
        else:
            loggedIn = True
            cur.execute("SELECT userId, firstName FROM users WHERE email = ?", (session['email'], ))
            userId, firstName = cur.fetchone()
            cur.execute("SELECT count(productId) FROM cart WHERE userId = ?", (userId, ))
            cartItems = cur.fetchone()[0]
    conn.close()
    return (loggedIn, firstName, cartItems)

@app.route('/') #Декоратор @. Отслеживание URL главная страница
def homepage():  #Создание функции
    loggedIn, firstName, cartItems  = getLoginDetails()
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT productId, name, price, description, image, stock FROM products')
        itemData = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    itemData = parse(itemData)   
    return render_template('index.html', itemData=itemData, categoryData=categoryData, loggedIn=loggedIn, firstName=firstName, cartItems=cartItems)

@app.route("/loginForm")
def loginForm():
    if 'email' in session:
        return redirect(url_for('homepage'))
    else:
        return render_template('login.html', error='')

@app.route("/login", methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        if email == 'admin' and password == 'admin':
            session['email'] = email
            session['is_admin'] = True
            return redirect(url_for('admin'))
        
        # Проверка обычного пользователя
        if is_valid(email, password):
            session['email'] = email
            session['is_admin'] = False  
            return redirect(url_for('homepage'))
        else:
            error = 'Неверное имя пользователя или пароль'
            return render_template('login.html', error=error)
    
    return render_template('login.html')

@app.route("/admin")
def admin():
    if 'email' not in session or not session.get('is_admin'):
        return redirect(url_for('loginForm'))
    
    return render_template("admin.html")
        

@app.route("/register", methods = ['GET', 'POST'])
def register():
    if request.method == 'POST':
        #Parse form data    
        password = request.form['password']
        email = request.form['email']
        firstName = request.form['firstName']
        lastName = request.form['lastName']
        address = request.form['address']
        city = request.form['city']
        country = request.form['country']
        phone = request.form['phone']

        with sqlite3.connect('database.db') as con:
            try:
                cur = con.cursor()
                cur.execute('INSERT INTO users (password, email, firstName, lastName, address, city, country, phone) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', (hashlib.md5(password.encode()).hexdigest(), email, firstName, lastName, address, city, country, phone))

                con.commit()

                msg = "Успешная регистрация"
            except:
                con.rollback()
                msg = "Ошибка регистрации"
        con.close()
        return render_template("login.html", error=msg)

@app.route("/registerForm")
def registrationForm():
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()

    return render_template("register.html", categoryData=categoryData)

@app.route("/logout")
def logout():
    session.pop('email', None)
    return redirect(url_for('homepage'))

def is_valid(email, password):
    con = sqlite3.connect('database.db')
    cur = con.cursor()
    cur.execute('SELECT email, password FROM users')
    data = cur.fetchall()
    for row in data:
        if row[0] == email and row[1] == hashlib.md5(password.encode()).hexdigest():
            return True
    return False

def allowed_file(filename):
    return '.' in filename and \
            filename.rsplit('.', 1)[1] in ALLOWED_EXTENSIONS

###profile###
@app.route("/account/profile")
def profile():
    if 'email' not in session:
        return redirect(url_for('homepage'))
    loggedIn, firstName, noOfItems = getLoginDetails()
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    return render_template("profile.html", loggedIn=loggedIn, firstName=firstName, noOfItems=noOfItems, categoryData=categoryData)

@app.route("/account/profile/edit")
def editProfile():
    if 'email' not in session:
        return redirect(url_for('homepage'))
    loggedIn, firstName, noOfItems = getLoginDetails()
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute("SELECT userId, email, firstName, lastName, address, city, country, phone FROM users WHERE email = ?", (session['email'], ))
        profileData = cur.fetchone()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    conn.close()
    return render_template("editProfile.html", profileData=profileData, loggedIn=loggedIn, firstName=firstName, noOfItems=noOfItems, categoryData=categoryData)

@app.route("/account/profile/changePassword", methods=["GET", "POST"])
def changePassword():
    if 'email' not in session:
        return redirect(url_for('loginForm'))
    if request.method == "POST":
        oldPassword = request.form['oldpassword']
        oldPassword = hashlib.md5(oldPassword.encode()).hexdigest()
        newPassword = request.form['newpassword']
        newPassword = hashlib.md5(newPassword.encode()).hexdigest()
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("SELECT userId, password FROM users WHERE email = ?", (session['email'], ))
            userId, password = cur.fetchone()
            if (password == oldPassword):
                try:
                    cur.execute("UPDATE users SET password = ? WHERE userId = ?", (newPassword, userId))
                    conn.commit()
                    msg="Успешно изменен"
                except:
                    conn.rollback()
                    msg = "Ошибка"
                return render_template("changePassword.html", msg=msg)
            else:
                msg = "Несоответсвие"
        conn.close()
        return render_template("changePassword.html", msg=msg)
    else:
        return render_template("changePassword.html")
    
@app.route("/updateProfile", methods=["GET", "POST"])
def updateProfile():
    if request.method == 'POST':
        email = request.form['email']
        firstName = request.form['firstName']
        lastName = request.form['lastName']
        city = request.form['city']
        country = request.form['country']
        phone = request.form['phone']
        with sqlite3.connect('database.db') as con:
                try:
                    cur = con.cursor()
                    cur.execute('UPDATE users SET firstName = ?, lastName = ?, city = ?, country = ?, phone = ? WHERE email = ?', (firstName, lastName, city, country, phone, email))

                    con.commit()
                    msg = "Успешно"
                except:
                    con.rollback()
                    msg = "Обнаружена ошибка"
        con.close()
        print(msg)
        return redirect(url_for('editProfile'))

###profile###



@app.route('/about')
def about():
    loggedIn, firstName, cartItems  = getLoginDetails()
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT productId, name, price, description, stock, image FROM products')
        itemData = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    itemData= parse(itemData)
    return render_template('about.html', itemData=itemData, categoryData=categoryData, loggedIn=loggedIn, cartItems=cartItems, firstName=firstName)

@app.route('/contacts')
def contacts():
    loggedIn, firstName, cartItems  = getLoginDetails()
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT productId, name, price, description, stock, image FROM products')
        itemData = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    itemData= parse(itemData)
    return render_template('contacts.html', itemData=itemData, categoryData=categoryData, loggedIn=loggedIn, cartItems=cartItems, firstName=firstName)

@app.route('/payment_deliv')
def payment_deliv():
    loggedIn, firstName, cartItems  = getLoginDetails()
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT productId, name, price, description, stock, image FROM products')
        itemData = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    itemData= parse(itemData)
    return render_template('/payment_deliv.html', itemData=itemData, categoryData=categoryData, loggedIn=loggedIn, cartItems=cartItems, firstName=firstName)







@app.route("/add")
def add():
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT productId, name, price, description, stock, image FROM products')
        data = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categories = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
        
    conn.close()
    return render_template('add.html', data=data, categoryData=categoryData, categories=categories)
    


@app.route("/addItem", methods=["GET", "POST"])
def addItem():
    if request.method == "POST":
        name = request.form['name']
        price = int(request.form['price'])
        description = request.form['description']
        stock = int(request.form['stock'])
        categoryId = int(request.form['category'])

        #Uploading image procedure
        image = request.files['image']
        if image and allowed_file(image.filename):
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        imagename = filename
        with sqlite3.connect('database.db') as conn:
            try:
                cur = conn.cursor()
                cur.execute('''INSERT INTO products (name, price, description, stock, categoryId, image) VALUES (?, ?, ?, ?, ?, ?)''', (name, price, description, stock, categoryId, imagename))
                conn.commit()
                msg="успешно добавлено"
            except:
                msg="ошибка добавления"
                conn.rollback()
        conn.close()
        print(msg)
        return redirect(url_for('add'))
    


@app.route("/remove")
def remove():
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT productId, name, price, description, stock, image FROM products')
        data = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    conn.close()
    return render_template('remove.html', data=data, categoryData=categoryData)



@app.route("/removeItem")
def removeItem():
    productId = request.args.get('productId')
    with sqlite3.connect('database.db') as conn:
        try:
            cur = conn.cursor()
            cur.execute('DELETE FROM products WHERE productID = ?', (productId, ))
            conn.commit()
            msg = "Deleted successsfully"
        except:
            conn.rollback()
            msg = "Error occured"
    conn.close()
    print(msg)
    return redirect(url_for('remove'))


@app.route("/productPreview")
def productPreview():
    loggedIn, firstName, cartItems  = getLoginDetails()
    productId = request.args.get('productId')
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT productId, name, price, description, image, stock FROM products WHERE productId = ?', (productId, ))
        productData = cur.fetchone()
        cur.execute('SELECT categoryId, name FROM categories')
        categories = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    conn.close()
    return render_template("productPreview.html", data=productData, loggedIn = loggedIn, cartItems=cartItems, categories=categories, categoryData=categoryData, firstName=firstName)

@app.route("/categories")
def displayCategory():
        loggedIn, firsName, cartItems  = getLoginDetails()
        categoryId = request.args.get("categoryId")
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("SELECT products.productId, products.name, products.price, products.image, categories.name FROM products, categories WHERE products.categoryId = categories.categoryId AND categories.categoryId = ?", (categoryId, ))
            data = cur.fetchall()
            cur.execute('SELECT categoryId, name FROM categories')
            categoryData = cur.fetchall()
            categoryName=data[0][4]
        conn.close()
        data = parse(data)
        return render_template('categories.html', data=data, categoryName=categoryName, categoryData=categoryData, loggedIn=loggedIn, firsName=firsName, cartItems=cartItems )





### cart ###
@app.route("/addToCart")
def addToCart():
    if 'email' not in session:
        return redirect(url_for('loginForm'))
    else:
        productId = int(request.args.get('productId'))
        count = int(request.args.get('count'))
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("SELECT userId FROM users WHERE email = ?", (session['email'], ))
            userId = cur.fetchone()[0]
            try:
                cur.execute("INSERT INTO cart (userId, productId, count) VALUES (?, ?, ?)", (userId, productId, count))
                conn.commit()
                msg = "Успешно добавлено"
            except:
                conn.rollback()
                msg = "Обнаружена ошибка добавления"
        conn.close()
        print(msg)
        print(count)
        return redirect(url_for('homepage'))

@app.route("/cart")
def cart():
    if 'email' not in session:
        return redirect(url_for('loginForm'))
    loggedIn, firstName, cartItems  = getLoginDetails()
    email = session['email']
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute("SELECT userId FROM users WHERE email = ?", (email, ))
        userId = cur.fetchone()[0]
        cur.execute("""SELECT products.productId, products.name, products.price, products.image, cart.count FROM products, cart WHERE products.productId = cart.productId AND cart.userId = ?""", (userId, ))
        products = cur.fetchall()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
    
    totalPrice = 0
    for row in products:
        totalPrice += row[2] * row[4]  # Умножаем цену на количество
    
    hasProducts = len(products) > 0
    return render_template(
        "cart.html", 
        products=products, 
        totalPrice=totalPrice, 
        loggedIn=loggedIn, 
        firstName=firstName, 
        cartItems=cartItems, 
        categoryData=categoryData, 
        hasProducts=hasProducts
    )

@app.route("/removeFromCart")
def removeFromCart():
    if 'email' not in session:
        return redirect(url_for('loginForm'))
    email = session['email']
    productId = int(request.args.get('productId'))
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute("SELECT userId FROM users WHERE email = ?", (email, ))
        userId = cur.fetchone()[0]
        try:
            cur.execute("DELETE FROM cart WHERE userId = ? AND productId = ?", (userId, productId))
            conn.commit()
            msg = "removed successfully"
        except:
            conn.rollback()
            msg = "error occured"
    conn.close()
    return redirect(url_for('cart'))
### cart ###


###orders###
@app.route("/manage_orders", methods=['GET', 'POST'])
def manage_orders():
    if 'is_admin' not in session or not session['is_admin']:
        return redirect(url_for('login'))
    
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        
        # Получаем все заказы
        cur.execute("""
            SELECT orders.orderID, orders.orderDate, orders.totalPrice, orders.deliveryMethod, orders.status, users.email 
            FROM orders 
            JOIN users ON orders.userId = users.userId
        """)
        orders = cur.fetchall()
        
        # Получаем все категории
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
        
        if request.method == 'POST':
            orderID = request.form['orderID']
            status = request.form['status']
            cur.execute("UPDATE orders SET status = ? WHERE orderID = ?", (status, orderID))
            conn.commit()
            return redirect(url_for('manage_orders'))
    
    return render_template("manage_orders.html", orders=orders, categoryData=categoryData)



@app.route("/order", methods=['POST'])
def order():
    if 'email' not in session:
        return redirect(url_for('loginForm'))

    loggedIn, firstName, cartItems = getLoginDetails()
    email = session['email']
    if cartItems == 0:
        flash('Ваша корзина пуста. Невозможно создать заказ без товаров.')
        return redirect(url_for('cart')) 

    orderID = random.randint(100000, 999999)
    deliveryMethod = request.form.get('deliveryMethod')  # Получение данных из формы
    orderDate = datetime.now().strftime('%Y-%m-%d')

    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
        cur.execute("SELECT userId FROM users WHERE email = ?", (email,))
        userId = cur.fetchone()[0]
        
        cur.execute("SELECT products.productId, products.name, products.price, products.image, cart.count FROM products, cart WHERE products.productId = cart.productId AND cart.userId = ?", (userId,))
        products = cur.fetchall()

        totalPrice = 0
        for row in products:
            totalPrice += row[2] * row[4]  # Умножение на количество
        cur.execute("INSERT INTO orders (orderID, userId, totalPrice, deliveryMethod, orderDate, status) VALUES (?, ?, ?, ?, ?, ?)", (orderID, userId, totalPrice, deliveryMethod, orderDate, 'Обрабатывается'))

        for product in products:
            cur.execute("INSERT INTO order_items (orderID, productId, count) VALUES (?, ?, ?)", (orderID, product[0], product[4]))  # Добавление количества
            cur.execute("DELETE FROM cart WHERE userId = ? AND productId = ?", (userId, product[0]))  # Очистка корзины после оформления заказа

        conn.commit()

    return render_template("order.html", orderID=orderID, products=products, totalPrice=totalPrice, loggedIn=loggedIn, firstName=firstName, cartItems=cartItems, categoryData=categoryData)

@app.route("/user_orders")
def user_orders():
    if 'email' not in session:
        return redirect(url_for('loginForm'))

    loggedIn, firstName, _ = getLoginDetails()
    email = session['email']

    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute('SELECT categoryId, name FROM categories')
        categoryData = cur.fetchall()
        cur.execute("SELECT userId FROM users WHERE email = ?", (email,))
        userId = cur.fetchone()[0]
        cur.execute("SELECT orderID, orderDate, totalPrice, deliveryMethod, status FROM orders WHERE userId = ?", (userId,))
        orders = cur.fetchall()

        order_list = []
        for order in orders:
            orderID, orderDate, totalPrice, deliveryMethod, status = order
            cur.execute("SELECT products.name, products.price FROM products, order_items WHERE products.productId = order_items.productId AND order_items.orderID = ?", (orderID,))
            products = cur.fetchall()
            product_list = [{'name': product[0], 'price': product[1]} for product in products]
            order_list.append({
                'orderID': orderID,
                'orderDate': orderDate,
                'totalPrice': totalPrice,
                'deliveryMethod': deliveryMethod,
                'status': status,
                'products': product_list
            })

    return render_template("user_orders.html", loggedIn=loggedIn, firstName=firstName, orders=order_list, categoryData=categoryData)
###orders###


def is_valid(email, password):
    con = sqlite3.connect('database.db')
    cur = con.cursor()
    cur.execute('SELECT email, password FROM users')
    data = cur.fetchall()
    for row in data:
        if row[0] == email and row[1] == hashlib.md5(password.encode()).hexdigest():
            return True
    return False


def allowed_file(filename):
    return '.' in filename and \
            filename.rsplit('.', 1)[1] in ALLOWED_EXTENSIONS

def parse(data):
    ans = []
    i = 0
    while i < len(data):
        curr = []
        for j in range(7):
            if i >= len(data):
                break
            curr.append(data[i])
            i += 1
        ans.append(curr)
    return ans




if __name__ == "__main__": #Проверка по имени файла
    app.run(debug=True) #Вывод ошибок на страницу
