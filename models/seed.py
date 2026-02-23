
import json
from models import db
from models.user import User
from models.album import Album


ALBUMS = [
    dict(
        title='Скрябін', year=1993, slug='skryabin-1993',
        description='Дебютний альбом гурту, записаний у Стрию. Сирий, енергійний звук і щирі тексти одразу підкорили серця слухачів.',
        tracklist=json.dumps(['Маленька Марія', 'Я люблю тебе', 'Місячне сяйво', 'Сонце', 'Ніч', 'Мрія']),
    ),
    dict(
        title='Птах', year=1995, slug='ptah-1995',
        description='Зрілий другий альбом із більш відшліфованим звуком. Закріпив всеукраїнську популярність гурту.',
        tracklist=json.dumps(['Птах', 'Вогонь', 'Небо', 'Річка', 'Вітер', 'Зоря']),
    ),
    dict(
        title='Хробак', year=1996, slug='khrobak-1996',
        description='Найбільш «важкий» альбом дискографії. Гранжеве звучання та філософські тексти зробили його культовим.',
        tracklist=json.dumps(['Хробак', 'Земля', 'Коріння', 'Темрява', 'Глибина', 'Корінь']),
    ),
    dict(
        title='Модель', year=1999, slug='model-1999',
        description='Поворотний момент: перехід до поп-звучання. Альбом підкорив масову аудиторію й отримав широкий радіоефір.',
        tracklist=json.dumps(['Модель', 'Стиль', 'Краса', 'Гламур', 'Зірка', 'Блиск']),
    ),
    dict(
        title='Казка', year=2005, slug='kazka-2005',
        description='Один із найуспішніших альбомів. Чарівні мелодії та поетичні тексти залишили незабутній слід у серцях мільйонів.',
        tracklist=json.dumps(['Казка', 'Принцеса', 'Чарівник', 'Королівство', 'Дракон', 'Замок']),
    ),
    dict(
        title='Мій самогон', year=2009, slug='miy-samohon-2009',
        description='Гумористичний та ліричний альбом з яскравими образами українського побуту і неповторним кузьминим дотепом.',
        tracklist=json.dumps(['Мій самогон', 'Хата', 'Вечір', 'Сусід', 'Поле', 'Осінь']),
    ),
]


def run_seed():
    """Заповнює БД початковими даними, якщо вона порожня."""
    if not User.query.first():
        db.session.add(User(
            username='admin',
            password_hash=User.hash_password('admin123'),
        ))

    if not Album.query.first():
        for data in ALBUMS:
            db.session.add(Album(**data))

    db.session.commit()
