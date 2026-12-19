"""Configuracion de la aplicacion.

Los valores se pueden cambiar con las variables de entorno SECRET_KEY y
DATABASE_URL.
"""

import os

# Rutas base del proyecto y de la carpeta instance, donde vive la base SQLite.
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)


class Config:
    """Configuracion usada en desarrollo."""

    # Clave para firmar las sesiones; en produccion debe venir del entorno.
    SECRET_KEY = os.environ.get("SECRET_KEY") or "clave-desarrollo-123"
    # Por defecto se usa SQLite dentro de instance/.
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "sqlite:///" + os.path.join(INSTANCE_DIR, "sumiko.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = True