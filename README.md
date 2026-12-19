# Gestor Omega System

Aplicación pequeña en Flask para llevar el catálogo de productos de Sumiko.
Tiene una página pública y un panel de administración con inicio de sesión y
CRUD de productos. La información se guarda en SQLite.

## Requisitos

Python 3.14 y pip. Las dependencias están en `requirements.txt` (Flask,
Flask-SQLAlchemy, Flask-Migrate, Flask-WTF y pytest).

## Instalación

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En Linux o macOS el entorno se activa con `source .venv/bin/activate`.

## Configuración

La configuración está en `config.py`. Se puede cambiar con las variables de
entorno `SECRET_KEY` y `DATABASE_URL`. Por defecto usa
`sqlite:///instance/sumiko.db`, así que para desarrollo no hace falta tocar nada.

## Base de datos

Las tablas se pueden crear desde el shell de Flask:

```
flask --app run.py shell
>>> from app import db
>>> db.create_all()
>>> exit()
```

Si prefieres migraciones, ejecuta `flask --app run.py db migrate -m "inicial"` y
después `flask --app run.py db upgrade`.

## Primer usuario

No hay pantalla de registro, así que el primer usuario se crea desde el shell:

```
flask --app run.py shell
>>> from app import db
>>> from app.models import Usuario
>>> usuario = Usuario(nombre="Ana", apellido="Perez", correo="ana@example.com")
>>> usuario.establecer_contraseña("clave123")
>>> db.session.add(usuario)
>>> db.session.commit()
>>> exit()
```

## Ejecutar

```
python run.py
```

Después abre `http://127.0.0.1:5000`.

## Uso

- `/`: catálogo público.
- `/auth/login`: inicio de sesión.
- `/admin`: panel con los botones para crear, leer, actualizar y eliminar.

Los productos con estado `oculto` no aparecen en el catálogo, pero sí en el
panel de administración.

## Pruebas

```
.\.venv\Scripts\python.exe -m pytest tests -v
```

Son 12 pruebas que usan una base SQLite en memoria, sin tocar la base real. Para
ver la cobertura de código:

```
.\.venv\Scripts\python.exe -m pytest tests --cov=app --cov=config --cov-report=term-missing
```

El detalle está en `docs/pruebas.md`.
