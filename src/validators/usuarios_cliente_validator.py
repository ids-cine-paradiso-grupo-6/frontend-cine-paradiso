from src.validators.common import leer_texto

def validar_perfil_form(form):
    errores = []
    datos = {
        "nombre_completo": leer_texto(form, "nombre_completo", "Nombre completo", errores, obligatorio=True, max_largo=100),
    }
    
    clave = form.get("clave", "")
    if clave:
        if len(clave) < 6:
            errores.append("La nueva contraseña debe tener al menos 6 caracteres.")
        else:
            datos["clave"] = clave

    return datos, errores
