# models/user.py

import hashlib
from models import db


class User(db.Model):
    """Модель користувача (адміністратора сайту)."""

    __tablename__ = 'user'

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'

    @classmethod
    def hash_password(cls, password: str) -> str:
        """Повертає SHA-256 хеш пароля."""
        return hashlib.sha256(password.encode()).hexdigest()

    @classmethod
    def authenticate(cls, username: str, password: str):
        """
        Перевіряє логін і пароль.
        Повертає об'єкт User або None.
        """
        return cls.query.filter_by(
            username=username,
            password_hash=cls.hash_password(password)
        ).first()
