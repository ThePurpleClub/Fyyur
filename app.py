"""Fyyur application entry point."""

import logging
import os
from datetime import datetime
from logging import FileHandler, Formatter

import babel.dates
import dateutil.parser
from dateutil.parser import ParserError
from flask import Flask, render_template
from flask_migrate import Migrate
from flask_moment import Moment

import models  # noqa: F401  (register models on SQLAlchemy metadata)
from config import Config
from models import db
from routes import register_routes


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    Moment(app)
    db.init_app(app)
    Migrate(app, db)
    register_routes(app)
    _register_filters(app)
    _register_error_handlers(app)
    _configure_logging(app)
    _register_commands(app)
    return app


def _register_filters(app):
    @app.template_filter('datetime')
    def format_datetime(value, fmt='medium'):
        if not value:
            return ''
        try:
            if isinstance(value, datetime):
                parsed = value
            else:
                parsed = dateutil.parser.parse(str(value))
        except (ParserError, ValueError, TypeError, OverflowError):
            return str(value)

        if fmt == 'full':
            pattern = "EEEE MMMM, d, y 'at' h:mma"
        elif fmt == 'medium':
            pattern = "EE MM, dd, y h:mma"
        else:
            pattern = fmt
        return babel.dates.format_datetime(parsed, pattern, locale='en')


def _register_error_handlers(app):
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template('errors/500.html'), 500


def _configure_logging(app):
    if app.debug:
        return
    handler = FileHandler('error.log')
    handler.setFormatter(
        Formatter(
            '%(asctime)s %(levelname)s: %(message)s '
            '[in %(pathname)s:%(lineno)d]'
        )
    )
    handler.setLevel(logging.INFO)
    app.logger.setLevel(logging.INFO)
    app.logger.addHandler(handler)
    app.logger.info('Fyyur startup')


def _register_commands(app):
    @app.cli.command('seed')
    def seed_command():
        """Insert sample venues, artists, and shows."""
        from seed import seed_data

        seed_data()


app = create_app()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5000'))
    app.run(host='0.0.0.0', port=port, debug=app.config['DEBUG'])
