import re
from src.validators.common import leer_texto

def validar_login(form):
    errores = []
    datos = {
        "email": leer_texto(form, "email", "Correo electrónico", errores, obligatorio=True),
        "clave": leer_texto(form, "clave", "Contraseña", errores, obligatorio=True)
    }
    return datos, errores

def validar_registro(form):
    errores = []
    datos = {
        "nombre_completo": leer_texto(form, "nombre_completo", "Nombre completo", errores, obligatorio=True, max_largo=100),
        "email": leer_texto(form, "email", "Correo electrónico", errores, obligatorio=True, max_largo=200),
        "clave": leer_texto(form, "clave", "Contraseña", errores, obligatorio=True)
    }
    
    if datos["email"] and not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', datos["email"]):
        errores.append("Ingresá un correo electrónico válido.")
        
    if datos["clave"] and len(datos["clave"]) < 6:
        errores.append("La contraseña debe tener al menos 6 caracteres.")
        
    return datos, errores
