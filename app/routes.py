"""Rutas del catalogo publico, del panel de administracion y del login."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import db
from app.forms import EliminacionForm, LoginForm, ProductForm
from app.models import Producto, Usuario

main = Blueprint("main", __name__)

def _usuario_actual():
    """Devuelve el usuario de la sesion o None si no hay uno valido."""
    usuario_id = session.get("usuario_id")
    if not usuario_id:
        return None
    usuario = db.session.get(Usuario, usuario_id)
    if not usuario or not usuario.activo:
        session.pop("usuario_id", None)
        return None
    return usuario


@main.route("/")
def index():
    """Muestra el catalogo publico sin los productos ocultos."""
    productos = (
        Producto.query.filter(Producto.estado != "oculto")
        .order_by(Producto.nombre)
        .all()
    )
    return render_template("index.html", productos=productos)


@main.route("/admin")
def admin():
    """Panel de administracion con el listado de productos."""
    if not _usuario_actual():
        flash("Debes iniciar sesión para acceder.", "warning")
        return redirect(url_for("main.login"))

    productos = Producto.query.order_by(Producto.nombre).all()
    return render_template("admin.html", productos=productos)


@main.route("/admin/create", methods=["GET", "POST"])
def create():
    """Crea un producto nuevo desde el formulario."""
    if not _usuario_actual():
        flash("Debes iniciar sesión para acceder.", "warning")
        return redirect(url_for("main.login"))

    form = ProductForm()

    if form.validate_on_submit():
        # Los textos se guardan en minusculas para evitar duplicados por mayusculas.
        producto = Producto(
            nombre=form.nombre.data.strip().lower(),
            marca=form.marca.data.strip().lower(),
            diseño=form.diseno.data.strip().lower(),
            material=form.material.data.strip().lower(),
            descripcion=(form.descripcion.data).strip().lower().title(),
            precio=form.precio.data,
            stock=form.stock.data,
            estado=form.estado.data,
            creado_por_id=_usuario_actual().id,
        )

        # Si el nombre ya existe, la base lanza IntegrityError.
        try:
            db.session.add(producto)
            db.session.commit()
            flash("Producto creado.", "success")
            return redirect(url_for("main.admin"))
        except IntegrityError:
            db.session.rollback()
            flash("No se pudo guardar: revisa si hay datos duplicados.", "danger")
            return redirect(url_for("main.admin"))

    return render_template("create.html", form=form)

@main.route("/admin/delete", methods=["GET", "POST"])
def delete():
    """Elimina un producto elegido por nombre."""
    if not _usuario_actual():
        flash("Debes iniciar sesión para acceder.", "warning")
        return redirect(url_for("main.login"))

    form = EliminacionForm()

    # Las opciones del select se cargan con los nombres que hay en la base.
    nombres = db.session.scalars(
        select(Producto.nombre).order_by(Producto.nombre)
    ).all()

    form.eliminar.choices = [(nombre, nombre) for nombre in nombres]

    if form.validate_on_submit():
        producto = Producto.query.filter_by(nombre=form.eliminar.data).first()

        if not producto:
            flash("No se encontró el producto.", "warning")
            return redirect(url_for("main.delete"))

        try:
            db.session.delete(producto)
            db.session.commit()
            flash(f'Producto "{producto.nombre}" eliminado.', "success")
        except IntegrityError:
            db.session.rollback()
            flash(
                "No se puede eliminar el producto tiene registros nulos.",
                "danger",
            )

        return redirect(url_for("main.delete"))

    return render_template("delete.html", form=form)

@main.route("/admin/update", methods=["GET", "POST"])
def update(producto_id=None):
    """Muestra y guarda los cambios de un producto."""
    if not _usuario_actual():
        flash("Debes iniciar sesión para acceder.", "warning")
        return redirect(url_for("main.login"))

    productos = Producto.query.order_by(Producto.nombre).all()
    if not productos:
        return redirect(url_for("main.admin"))

    # Se usa el id de la URL o, si no viene, el primer producto de la lista.
    pid = producto_id or request.args.get("producto_id", type=int) or productos[0].id
    producto = db.session.get(Producto, pid) or productos[0]

    # En GET el formulario se rellena con los datos actuales del producto.
    form = ProductForm(obj=producto) if request.method == "GET" else ProductForm()

    if form.validate_on_submit():
        producto.nombre = form.nombre.data.strip().lower()
        producto.marca = form.marca.data.strip().lower()
        producto.diseño = form.diseno.data.strip().lower()
        producto.material = form.material.data.strip().lower()
        producto.descripcion = form.descripcion.data.strip().lower().title()
        producto.precio = form.precio.data
        producto.stock = form.stock.data
        producto.estado = form.estado.data
        db.session.commit()
        flash("Producto actualizado.", "success")
        return redirect(url_for("main.admin"))

    return render_template("update.html", form=form, producto=producto, productos=productos)

@main.route("/admin/read", methods=["GET", "POST"])
def read():
    """Muestra todos los productos en una tabla."""
    if not _usuario_actual():
        flash("Debes iniciar sesión para acceder.", "warning")
        return redirect(url_for("main.login"))

    productos = (
        Producto.query
        .order_by(Producto.estado.asc(), Producto.stock.desc(), Producto.id.desc())
        .all()
    )
    return render_template("read.html", productos=productos)

@main.route("/auth/login", methods=["GET", "POST"])
def login():
    """Inicia sesion con correo y contraseña."""
    form = LoginForm()

    if form.validate_on_submit():
        correo = form.correo.data.strip().lower()
        password = form.contraseña.data
        usuario = Usuario.query.filter_by(correo=correo).first()

        # Solo entra un usuario activo con la contraseña correcta.
        if usuario and usuario.activo and usuario.verificar_contraseña(password):
            session["usuario_id"] = usuario.id
            flash("Sesión iniciada correctamente.", "success")
            return redirect(url_for("main.admin"))

        flash("Correo o contraseña incorrectos.", "danger")
    elif request.method == "POST":
        flash("Revisa los campos del formulario e inténtalo de nuevo.", "warning")

    return render_template("login.html", form=form)

@main.app_errorhandler(404)
def not_found_page(error):
    """Pagina de error para rutas que no existen."""
    return render_template('404.html'), 404