"""Fabrica de la aplicacion y extensiones compartidas."""

from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from config import Config

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    """Crea la aplicacion Flask y conecta la configuracion, la base y las rutas."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    # Se enlazan las extensiones a esta instancia de la app.
    db.init_app(app)
    migrate.init_app(app, db)

    # Se importan los modelos para que SQLAlchemy los tenga registrados.
    from app import models
    from app.routes import main

    app.register_blueprint(main)

    return app
