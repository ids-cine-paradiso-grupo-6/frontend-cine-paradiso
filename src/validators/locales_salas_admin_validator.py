from src.validators.common import leer_id, leer_texto

def validar_sala_form(form):
    errores = []

    datos = {
        "local_id": leer_id(form, "local_id", "Local", errores, obligatorio=True),
        "nombre": leer_texto(form, "nombre", "Nombre de la sala", errores, obligatorio=True, max_largo=100),
    }

    return datos, errores