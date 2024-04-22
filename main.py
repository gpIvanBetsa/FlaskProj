from flask import Flask, render_template, url_for

app = Flask(__name__) #Создание объекта на основе класса


@app.route('/') #Декоратор @. Отслеживание URL главная страница
def homepage(): #Создание функции
    return render_template('index.html') 


@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/cloth')
def cloth():
    return render_template('cloth.html')

if __name__ == "__main__": #Проверка по имени файла
    app.run(debug=True) #Вывод ошибок на страницу
