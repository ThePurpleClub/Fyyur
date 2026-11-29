"""Runtime configuration loaded from the environment."""

import os
from typing import ClassVar

from dotenv import load_dotenv

load_dotenv()


def _database_url():
    """Return a psycopg2 SQLAlchemy URL.

    Accepts ``postgres://`` and ``postgresql://``. The driver is pinned to
    psycopg2 so a URL copied from a host does not depend on which PostgreSQL
    dialect SQLAlchemy treats as the default.
    """
    url = os.environ.get('DATABASE_URL')
    if not url:
        raise RuntimeError(
            'DATABASE_URL is not set. Copy .env.example to .env and set it '
            'to your PostgreSQL database.'
        )
    if url.startswith('postgres://'):
        url = 'postgresql://' + url[len('postgres://'):]
    if url.startswith('postgresql://'):
        url = 'postgresql+psycopg2://' + url[len('postgresql://'):]
    return url


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise RuntimeError(
            'SECRET_KEY is not set. Copy .env.example to .env and set one.'
        )

    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS: ClassVar[dict] = {'pool_pre_ping': True}

    DEBUG = os.environ.get('FLASK_DEBUG', '0') not in (
        '0', 'false', 'False', ''
    )
