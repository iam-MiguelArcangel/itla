"""Pruebas basicas del login y del CRUD con pytest (base SQLite en memoria)."""
import os
# config.py lee DATABASE_URL al importarse, por eso se define antes de importar la app.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
import pytest
from app import create_app, db
from app.models import Producto, Usuario

CREDENCIALES = {"correo": "ana@example.com", "contraseña": "clave123"}
FORMULARIO = {"marca": "marca nueva", "diseno": "diseño clasico", "material": "acero inoxidable",
              "descripcion": "reloj de prueba", "precio": "150", "stock": "5", "estado": "disponible"}

@pytest.fixture()
def app():
    """Crea la app con la base limpia y el usuario ana@example.com listo."""
    app = create_app()
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with app.app_context():
        db.create_all()
        usuario = Usuario(nombre="ana", apellido="perez", correo="ana@example.com")
        usuario.establecer_contraseña("clave123")
        db.session.add(usuario)
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def sesion(client):
    """Devuelve el cliente con la sesion ya iniciada."""
    client.post("/auth/login", data=CREDENCIALES)
    return client

def crear(app, nombre, **cambios):
    """Inserta un producto directo en la base para preparar el escenario."""
    with app.app_context():
        producto = Producto(nombre=nombre, marca="marca", diseño="diseño", material="material",
                            descripcion="descripcion", precio=100, stock=10, **cambios)
        db.session.add(producto)
        db.session.commit()
        return producto.id

def test_login_correcto(client):
    respuesta = client.post("/auth/login", data=CREDENCIALES)
    assert respuesta.status_code == 302 and "/admin" in respuesta.headers["Location"]

def test_login_incorrecto(client):
    respuesta = client.post("/auth/login", data={"correo": "ana@example.com", "contraseña": "mala"})
    assert "Correo o contraseña incorrectos".encode() in respuesta.data
    respuesta = client.post("/auth/login", data={"correo": "mal", "contraseña": "x"})
    assert "Revisa los campos del formulario".encode() in respuesta.data

def test_rutas_admin_sin_sesion(client):
    for ruta in ["/admin", "/admin/create", "/admin/read", "/admin/update", "/admin/delete"]:
        respuesta = client.get(ruta)
        assert respuesta.status_code == 302 and "/auth/login" in respuesta.headers["Location"]

def test_crear_producto(sesion, app):
    respuesta = sesion.post("/admin/create", data=FORMULARIO | {"nombre": "  Reloj Omega  "})
    assert respuesta.status_code == 302
    with app.app_context():
        producto = Producto.query.one()
        assert producto.nombre == "reloj omega" and producto.descripcion == "Reloj De Prueba"
        assert (producto.precio, producto.stock, producto.estado) == (150, 5, "disponible")

def test_crear_producto_duplicado(sesion, app):
    sesion.post("/admin/create", data=FORMULARIO | {"nombre": "reloj omega"})
    sesion.post("/admin/create", data=FORMULARIO | {"nombre": "reloj omega"})
    with app.app_context():
        assert Producto.query.count() == 1

def test_crear_producto_invalido(sesion, app):
    respuesta = sesion.post("/admin/create", data=FORMULARIO | {"nombre": "a"})
    with app.app_context():
        assert respuesta.status_code == 200 and Producto.query.count() == 0

def test_leer_productos(sesion, app):
    crear(app, "reloj uno")
    crear(app, "reloj dos")
    respuesta = sesion.get("/admin/read")
    assert b"reloj uno" in respuesta.data and b"reloj dos" in respuesta.data

def test_actualizar_producto(sesion, app):
    producto_id = crear(app, "reloj viejo")
    assert b"reloj viejo" in sesion.get(f"/admin/update?producto_id={producto_id}").data
    datos = FORMULARIO | {"nombre": "reloj nuevo", "precio": "200"}
    respuesta = sesion.post(f"/admin/update?producto_id={producto_id}", data=datos)
    assert respuesta.status_code == 302
    with app.app_context():
        producto = db.session.get(Producto, producto_id)
        assert producto.nombre == "reloj nuevo" and producto.precio == 200

def test_eliminar_producto(sesion, app):
    producto_id = crear(app, "reloj viejo")
    assert b"reloj viejo" in sesion.get("/admin/delete").data
    respuesta = sesion.post("/admin/delete", data={"eliminar": "reloj viejo"}, follow_redirects=True)
    assert b"eliminado" in respuesta.data
    with app.app_context():
        assert db.session.get(Producto, producto_id) is None

def test_index_oculta_productos_ocultos(client, app):
    crear(app, "reloj visible")
    crear(app, "reloj oculto", estado="oculto")
    respuesta = client.get("/")
    assert b"reloj visible" in respuesta.data and b"reloj oculto" not in respuesta.data

def test_ruta_inexistente_muestra_404(client):
    assert client.get("/no-existe").status_code == 404

def test_contrasena_se_guarda_con_hash():
    usuario = Usuario(nombre="luis", apellido="gomez", correo="luis@example.com")
    usuario.establecer_contraseña("secreta123")
    assert usuario.contraseña != "secreta123" and usuario.verificar_contraseña("secreta123")
    assert not usuario.verificar_contraseña("otra")
