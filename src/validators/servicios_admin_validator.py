from src.validators.common import leer_numero, leer_texto

# Devuelve (datos, errores): "datos" es lo que se le manda al backend.

def validar_servicio_form(form):
    errores = []

    datos = {
        "nombre": leer_texto(form, "nombre", "Nombre", errores, obligatorio=True, max_largo=200),
        "descripcion": leer_texto(form, "descripcion", "Descripción", errores),
        "precio": leer_numero(form, "precio", "Precio", errores, obligatorio=True, minimo=0, maximo=99999999.99),
        "tipo": leer_texto(form, "tipo", "Tipo", errores),
        "disponible": "disponible" in form,
    }

    return datos, errores
