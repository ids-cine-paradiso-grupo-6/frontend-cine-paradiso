from flask import Blueprint

from src.abm import registrar_rutas
from src.services.usuarios_admin_service import (
    crear_usuario,
    eliminar_usuario,
    modificar_usuario,
    obtener_usuario,
    obtener_usuarios,
)
from src.utils import celda_estado
from src.validators.usuarios_admin_validator import ROLES, validar_usuario_form

usuarios_admin_bp = Blueprint("usuarios_admin", __name__)

CAMPOS = [
    {
        "nombre": "nombre_completo",
        "etiqueta": "Nombre completo",
        "tipo": "texto",
        "obligatorio": True,
        "max_largo": 100,
    },
    {"nombre": "email", "etiqueta": "Email", "tipo": "email", "obligatorio": True, "max_largo": 200},
    {"nombre": "rol", "etiqueta": "Rol", "tipo": "seleccion", "obligatorio": True, "opciones": ROLES},
    {"nombre": "clave", "etiqueta": "Contraseña (opcional al editar)", "tipo": "clave"},
]


def armar_campos(_token):
    return CAMPOS, None, 200


def armar_celdas(usuario):
    rol = "Administrador" if usuario.get("rol") == "admin" else "Cliente"
    return [
        usuario.get("nombre_completo"),
        usuario.get("email"),
        rol,
        celda_estado(usuario.get("cuenta_confirmada"), "Confirmada", "Pendiente"),
    ]


def validar_usuario_nuevo(form):
    return validar_usuario_form(form, crear=True)


def valores_desde_form(form):
    valores = form.to_dict()
    valores["clave"] = ""
    return valores


CONFIG = {
    "plural": "usuarios",
    "ruta": "/admin/usuarios",
    "titulo": "Usuarios",
    "subtitulo": "Administrá las cuentas y los permisos de clientes y administradores.",
    "eyebrow": "Gestión de cuentas",
    "eyebrow_form": "Usuarios",
    "pestanas": None,
    "nombre_singular": "usuario",
    "articulo": "el",
    "texto_nuevo": "Nuevo usuario",
    "texto_eliminar": "Eliminar",
    "mensaje_eliminado": "Se eliminó el usuario.",
    "campo_nombre": "nombre_completo",
    "campos_busqueda": ["nombre_completo", "email", "rol"],
    "columnas": ["Nombre", "Email", "Rol", "Cuenta"],
    "valores_nuevo": {"rol": "cliente"},
    "obtener_lista": obtener_usuarios,
    "obtener_uno": obtener_usuario,
    "crear": crear_usuario,
    "modificar": modificar_usuario,
    "eliminar": eliminar_usuario,
    "validar_form": validar_usuario_form,
    "validar_form_nuevo": validar_usuario_nuevo,
    "armar_celdas": armar_celdas,
    "armar_campos": armar_campos,
    "valores_desde_form": valores_desde_form,
}

registrar_rutas(usuarios_admin_bp, CONFIG)
