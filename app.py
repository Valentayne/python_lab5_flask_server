
import os
from flask import (
    Flask, request, jsonify, session,
    render_template, redirect, url_for, flash,
)

from models        import db
from models.user   import User
from models.album  import Album
from models.seed   import run_seed

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = 'skryabin-local-secret-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f'sqlite:///{os.path.join(BASE_DIR, "skryabin.db")}'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

app.jinja_env.globals['current_user'] = lambda: session.get('username')

def require_login():
    """Перевіряє авторизацію; повертає redirect або None."""
    if 'user_id' not in session:
        flash('Потрібна авторизація', 'error')
        return redirect(url_for('login', next=request.url))
    return None


@app.route('/')
def index():
    return render_template('index.html', albums=Album.all_ordered())


@app.route('/albums')
def albums_page():
    return render_template('albums.html', albums=Album.all_ordered())


@app.route('/albums/<slug>')
def album_detail(slug):
    album = Album.get_by_slug(slug)
    if not album:
        flash('Альбом не знайдено', 'error')
        return redirect(url_for('albums_page'))
    return render_template('album_detail.html', album=album, tracks=album.tracks)


@app.route('/history')
def history_page():
    events = [
        {'year': 1989, 'event': 'Андрій Кузьменко та Юрій Здоренко засновують гурт у місті Стрий на Львівщині.'},
        {'year': 1993, 'event': 'Вихід дебютного альбому «Скрябін». Початок всеукраїнської популярності.'},
        {'year': 1995, 'event': 'Реліз альбому «Птах» — новий рівень звукової зрілості та поетики.'},
        {'year': 1996, 'event': 'Альбом «Хробак» закріплює статус гурту як флагмана українського рок-руху.'},
        {'year': 1999, 'event': 'Перехід до поп-звучання. Альбом «Модель» підкорює масову аудиторію.'},
        {'year': 2003, 'event': 'Гурт стає одним із найпопулярніших музичних проєктів України.'},
        {'year': 2005, 'event': 'Реліз «Казки» — один із найуспішніших альбомів у дискографії.'},
        {'year': 2009, 'event': 'Вихід альбому «Мій самогон» з характерним кузьминим гумором та ліризмом.'},
        {'year': 2010, 'event': 'Грандіозний концерт на честь 20-річчя сценічної діяльності.'},
        {'year': 2015, 'event': '2 лютого трагічно загинув Андрій Кузьменко. Вся Україна скорбить.'},
        {'year': 2016, 'event': 'Гурт відновлює діяльність. Виходять архівні матеріали та трибьют-проєкти.'},
        {'year': 2020, 'event': 'Творчість Скрябіна офіційно визнана частиною культурної спадщини України.'},
    ]
    return render_template('history.html', events=events)


@app.route('/about')
def about_page():
    facts = [
        {'label': 'Років на сцені',     'value': '25+'},
        {'label': 'Студійних альбомів', 'value': '12'},
        {'label': 'Мільйонів фанів',    'value': '5+'},
        {'label': 'Рік заснування',     'value': '1989'},
    ]
    return render_template('about.html', facts=facts)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.authenticate(
            request.form.get('username', '').strip(),
            request.form.get('password', ''),
        )
        if user:
            session['user_id']  = user.id
            session['username'] = user.username
            flash(f'Ласкаво просимо, {user.username}!', 'success')
            return redirect(request.args.get('next') or url_for('index'))
        flash('Невірний логін або пароль', 'error')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Ви вийшли з системи', 'info')
    return redirect(url_for('index'))


@app.route('/albums/new', methods=['GET', 'POST'])
def album_new():
    redir = require_login()
    if redir:
        return redir

    if request.method == 'POST':
        title    = request.form.get('title', '').strip()
        year_raw = request.form.get('year', '').strip()
        year     = int(year_raw) if year_raw.isdigit() else None

        if not title:
            flash('Назва альбому обов\'язкова', 'error')
            return render_template('album_form.html', album=None)

        slug  = Album.make_slug(title, year)
        album = Album(title=title, year=year, slug=slug)
        album.update_from_form(request.form)
        db.session.add(album)
        db.session.commit()

        flash(f'Альбом «{album.title}» створено!', 'success')
        return redirect(url_for('album_detail', slug=album.slug))

    return render_template('album_form.html', album=None)


@app.route('/albums/<slug>/edit', methods=['GET', 'POST'])
def album_edit(slug):
    redir = require_login()
    if redir:
        return redir

    album = Album.get_by_slug(slug)
    if not album:
        flash('Альбом не знайдено', 'error')
        return redirect(url_for('albums_page'))

    if request.method == 'POST':
        if not request.form.get('title', '').strip():
            flash('Назва альбому обов\'язкова', 'error')
            return render_template('album_form.html', album=album,
                                   tracks_str='\n'.join(album.tracks))
        album.update_from_form(request.form)
        db.session.commit()
        flash(f'Альбом «{album.title}» оновлено!', 'success')
        return redirect(url_for('album_detail', slug=album.slug))

    return render_template('album_form.html', album=album,
                           tracks_str='\n'.join(album.tracks))


@app.route('/albums/<slug>/delete', methods=['POST'])
def album_delete(slug):
    redir = require_login()
    if redir:
        return redir

    album = Album.get_by_slug(slug)
    if not album:
        flash('Альбом не знайдено', 'error')
        return redirect(url_for('albums_page'))

    title = album.title
    db.session.delete(album)
    db.session.commit()
    flash(f'Альбом «{title}» видалено', 'info')
    return redirect(url_for('albums_page'))


@app.route('/api/albums')
def api_albums():
    return jsonify([a.to_dict() for a in Album.all_ordered()])


@app.route('/api/albums/<slug>')
def api_album(slug):
    album = Album.get_by_slug(slug)
    return jsonify(album.to_dict()) if album else (jsonify({'error': 'Not found'}), 404)


@app.route('/api/me')
def api_me():
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'username': session['username']})
    return jsonify({'authenticated': False})


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        run_seed()

    print('\n' + '=' * 50)
    print('Скрябін — сайт запущено!')
    print('http://127.0.0.1:5000')
    print('admin / admin123')
    print('=' * 50 + '\n')

    app.run(debug=True, port=5000)
