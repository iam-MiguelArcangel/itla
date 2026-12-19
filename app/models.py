"""Modelos de la base de datos: usuarios y productos."""

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class Usuario(db.Model):
    """Usuario que puede iniciar sesion en el panel."""

    __tablename__ = "usuarios"

    id = db.Column(Integer, primary_key=True, autoincrement=True, index=True)
    nombre = db.Column(String(150), nullable=False)
    apellido = db.Column(String(150), nullable=False)
    correo = db.Column(String(150), unique=True, nullable=False)
    contraseña = db.Column(String(255), nullable=False)  # Siempre se guarda con hash.
    rol = db.Column(String(30), default="editor", nullable=False)
    activo = db.Column(Boolean, default=True, nullable=False)  # Solo los activos pueden entrar.
    fecha_creacion = db.Column(DateTime(timezone=True), server_default=func.now())

    # Productos creados por este usuario.
    productos = relationship("Producto", back_populates="owner")

    def establecer_contraseña(self, nueva_contraseña):
        """Guarda la contraseña cifrada con hash."""
        self.contraseña = generate_password_hash(nueva_contraseña)

    def verificar_contraseña(self, contraseña_ingresada):
        """Comprueba la contraseña contra el hash guardado."""
        return check_password_hash(self.contraseña, contraseña_ingresada)


class Producto(db.Model):
    """Producto del catalogo."""

    __tablename__ = "productos"

    id = db.Column(Integer, primary_key=True, autoincrement=True, index=True)
    nombre = db.Column(String(150), unique=True, nullable=False)
    marca = db.Column(String(100), nullable=False)
    diseño = db.Column(String(150), nullable=False)
    material = db.Column(String(150), nullable=False)
    descripcion = db.Column(Text, nullable=True)
    precio = db.Column(Numeric(10, 2), nullable=True)
    stock = db.Column(Integer, default=0, nullable=False)

    # Usuario que creo el producto.
    creado_por_id = db.Column(Integer, ForeignKey("usuarios.id"), unique = True, nullable=True)

    # disponible u oculto; los ocultos no salen en el catalogo.
    estado = db.Column(
        String(30), default="disponible", nullable=False
    )

    fecha_creacion = db.Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("Usuario", back_populates="productos")
