import re

from src.validators.common import leer_texto

ROLES = [
    {"valor": "cliente", "etiqueta": "Cliente"},
    {"valor": "admin", "etiqueta": "Administrador"},
]


def validar_usuario_form(form, crear=False):
    errores = []
    datos = {
        "nombre_completo": leer_texto(
            form, "nombre_completo", "Nombre completo", errores, obligatorio=True, max_largo=100
        ),
        "email": leer_texto(form, "email", "Email", errores, obligatorio=True, max_largo=200),
        "rol": leer_texto(form, "rol", "Rol", errores, obligatorio=True, max_largo=100),
    }

    if datos["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", datos["email"]):
        errores.append("Ingresá un correo electrónico válido.")

    roles_validos = {rol["valor"] for rol in ROLES}
    if datos["rol"] and datos["rol"] not in roles_validos:
        errores.append("Elegí un rol válido.")

    clave = form.get("clave", "")
    if crear and not clave:
        errores.append("La clave es obligatoria para crear un usuario.")
    if clave:
        if len(clave) < 6 or not clave.strip():
            errores.append("La clave debe tener al menos 6 caracteres no vacíos.")
        elif len(clave.encode("utf-8")) > 72:
            errores.append("La clave no puede superar los 72 bytes.")
        else:
            datos["clave"] = clave

    return datos, errores
