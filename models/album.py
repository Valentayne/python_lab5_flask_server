# models/album.py

import json
import re
from models import db


class Album(db.Model):
    """Модель музичного альбому гурту Скрябін."""

    __tablename__ = 'album'

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    year        = db.Column(db.Integer)
    description = db.Column(db.Text, default='')
    cover_url   = db.Column(db.String(500), default='')
    tracklist   = db.Column(db.Text, default='[]')   # зберігається як JSON-рядок
    slug        = db.Column(db.String(200), unique=True, nullable=False)
    created_at  = db.Column(db.DateTime, default=db.func.now())

    def __repr__(self):
        return f'<Album {self.title} ({self.year})>'

    # ── Properties ─────────────────────────────────────────────────

    @property
    def tracks(self) -> list[str]:
        """Повертає треклист як список рядків."""
        try:
            return json.loads(self.tracklist) if self.tracklist else []
        except (json.JSONDecodeError, TypeError):
            return []

    @tracks.setter
    def tracks(self, value: list[str]):
        """Зберігає список треків як JSON."""
        self.tracklist = json.dumps(value, ensure_ascii=False)

    # ── Class methods ──────────────────────────────────────────────

    @classmethod
    def make_slug(cls, title: str, year) -> str:
        """Генерує унікальний slug на основі назви та року."""
        base = re.sub(r'[^a-zA-Z0-9]+', '-', title).strip('-').lower()
        slug = f'{base}-{year}' if year else base

        # Перевіряємо унікальність і додаємо суфікс при потребі
        candidate, i = slug, 1
        while cls.query.filter_by(slug=candidate).first():
            candidate = f'{slug}-{i}'
            i += 1
        return candidate

    @classmethod
    def get_by_slug(cls, slug: str):
        """Повертає альбом за slug або None."""
        return cls.query.filter_by(slug=slug).first()

    @classmethod
    def all_ordered(cls):
        """Повертає всі альбоми, відсортовані за роком."""
        return cls.query.order_by(cls.year).all()

    # ── Instance methods ───────────────────────────────────────────

    def to_dict(self) -> dict:
        """Серіалізує альбом у словник (для REST API)."""
        return {
            'id':          self.id,
            'title':       self.title,
            'year':        self.year,
            'description': self.description,
            'cover_url':   self.cover_url,
            'tracklist':   self.tracks,
            'slug':        self.slug,
        }

    def update_from_form(self, form) -> None:
        """Оновлює поля альбому з даних HTML-форми."""
        self.title       = form.get('title', '').strip()
        year_raw         = form.get('year', '').strip()
        self.year        = int(year_raw) if year_raw.isdigit() else None
        self.description = form.get('description', '').strip()
        self.cover_url   = form.get('cover_url', '').strip()

        raw_tracks = form.get('tracklist', '')
        self.tracks = [t.strip() for t in raw_tracks.splitlines() if t.strip()]
