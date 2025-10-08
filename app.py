from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from config import Config
from database import db
from models import Cards
import os 

#создание приложения flask
app = Flask(__name__)

app.config.from_object(Config) #используем настрройки из Comfig

db.init_app(app)

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

@app.route('/')
def index():
    all_ads = Cards.query.order_by(Cards.date.desc()).all() #Запрос к талице Cards
    return render_template('index.html', ads=all_ads)

@app.route('/ads')
def ads_list():
    city_filter = request.args.get('city')
    type_filter = request.args.get('type')
    min_price = request.args.get('minPrice')
    max_price = request.args.get('maxPrice')

    query = Cards.query #Обращение к ads

    if city_filter:
        query = query.filter(Cards.city == city_filter)

    if type_filter:
        query = query.filter(Cards.type == type_filter)

    if min_price:
        query = query.filter(Cards.price >= int(min_price))

    if max_price:
        query = query.filter(Cards.price <= int(max_price))

    ads = query.all()

    #Получаем уникальзые значения из базы
    cities = db.session.query(Cards.city).distinct().all()
    cities = [city[0] for city in cities if city[0]]

    types = db.session.query(Cards.type).distinct().all()
    types = [type[0] for type in types if type[0]]

    return render_template('index.html', ads=ads, cities= cities, types=types)

# страница добавления
@app.route('/add', methods = ['GET'])
def show_add():
    return render_template('add_new.html') #ad=None

# страница сохранение нового
@app.route('/add', methods = ['POST'])
def add_ad():
    # данные из формы
    new_ad = Cards(
        title=request.form['title'],
        type=request.form['type'],
        city=request.form['city'],
        price=request.form['price'],
        description=request.form['description'],
        status=request.form['status'],
        photo_path=''
    )
    if 'photo_path' in request.files: #Есть ли в запросе файл с именем, поле
        photo_file = request.files['photo_path'] 
        if photo_file and photo_file.filename != '': #Проверка на пустоту файла
            db.session.add(new_ad)
            db.session.commit()
            
            #ID используем для имени файла
            filename = secure_filename(photo_file.filename)
            filename = f"{new_ad.id}_{filename}"
            filepath = os.path.join('static/uploads', filename) #Новый полный путь
            photo_file.save(filepath)
            
            new_ad.photo_path = filename #запись имени файла в базу
            db.session.commit()
            
            return redirect(url_for('index'))   

    # сохранение в базу
    db.session.add(new_ad)
    db.session.commit()

    # возвращение
    return redirect(url_for('index'))

# страница редактирования
@app.route('/edit/<int:ad_id>') #инт айди для каждой карточки
def edit_ad(ad_id):
    # находим объявление по id
    ad = Cards.query.get_or_404(ad_id)
    return render_template('add_edit.html', ad=ad)

# сохранение данных 
@app.route('/edit/<int:ad_id>', methods = ['POST'])
def update_ad(ad_id):
    ad = Cards.query.get_or_404(ad_id)

    # обновляем данные
    ad.title = request.form['title']
    ad.type = request.form['type']
    ad.city = request.form['city']
    ad.price = request.form['price']
    ad.description = request.form['description']
    ad.status = request.form['status']
    if 'photo_path' in request.files:
        photo_file = request.files['photo_path']
        #Проверяем, что файл был действительно выбран
        if photo_file and photo_file.filename != '':
            #Сохраняем файл и получаем его имя
            filename = secure_filename(photo_file.filename)
            #Сохраняем по этому пути
            photo_file.save(os.path.join('static/uploads', filename))
            ad.photo_path = filename

    db.session.commit()
    return redirect(url_for('index'))

# удаление объявления
@app.route('/delete/<int:ad_id>', methods = ['POST'])
def delete_ad(ad_id):
    ad = Cards.query.get_or_404(ad_id)

    db.session.delete(ad)
    db.session.commit()

    return redirect(url_for('index'))

if __name__=='__main__':
    #Cоздаем таблицы в базе если их нет
    with app.app_context():
        db.create_all()

    app.run(debug=True)