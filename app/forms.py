"""Formularios de la aplicacion y sus validaciones."""

from flask_wtf import FlaskForm
from wtforms import IntegerField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import (
    AnyOf,
    DataRequired,
    Email,
    Length,
    NumberRange,
    input_required,
)


class LoginForm(FlaskForm):
    """Formulario de inicio de sesion."""

    correo = StringField(
        'correo electrónico',
        validators = [DataRequired(), Email()]
    )
    contraseña = PasswordField(
        'Contraseña',
        validators=[DataRequired()]
    )

    enviar = SubmitField('Iniciar Sesión')


class ProductForm(FlaskForm):
    """Formulario para crear y actualizar productos."""

    nombre = StringField(
        'nombre',
        validators = [
            DataRequired(message='El nombre es obligatorio.'),
            Length(min=2, max=100, message='Limite de Caracteres entre 2 y 100.')
        ]
    )

    marca = StringField(
        'marca',
        validators = [
            DataRequired(message='La marca del producto es obligatorio.'),
            Length(min=5, max=60, message='Limite de Caracteres entre 5 y 60.')
        ]
    )

    diseno = StringField(
        'diseno',
        validators = [
            DataRequired(message='La especificacion del diseño es obligatorio.'),
            Length(min=5, max=100, message='Limite de Caracteres entre 5 y 100.')
        ]
    )

    material = StringField(
        'material',
        validators = [
            DataRequired(message='La especificacion del material es obligatorio.'),
            Length(min=5, max=100, message='Limite de Caracteres entre 5 y 100.')
        ]
    )

    descripcion = StringField(
        'descripcion',
        validators = [
            DataRequired(message='La descripcion es obligatorio.'),
            Length(min=5, max=100, message='Limite de Caracteres entre 5 y 100.')
        ]
    )

    precio = IntegerField(
        'precio',
        validators = [
            input_required(message='El precio es obligatorio.'),
            NumberRange(min=1, max=999, message='Cantidad entre 1 y 999.')
        ]
    )

    stock = IntegerField(
        'stock',
        validators = [
            input_required(message='El stock es obligatorio.'),
            NumberRange(min=0, max=100, message='No puede haber una cantidad negativa.')
        ]
    )

    estado = SelectField(
        "estado",
        choices=[
            ("disponible", "Disponible"),
            ("oculto", "Oculto"),
        ],
        validators=[
            DataRequired(message="Selecciona un estado."),
            AnyOf(["disponible", "oculto"], message="Opción no válida."),
        ],
    )

    enviar = SubmitField('Agregar Producto')


class EliminacionForm(FlaskForm):
    """Formulario para eliminar un producto por nombre.

    Las opciones del campo se cargan en la ruta delete.
    """

    eliminar = SelectField(
            "eliminar",
            choices=[],
            validators=[DataRequired(message="Selecciona un nombre de producto.")],
        )

    enviar = SubmitField('Eliminar Producto')
