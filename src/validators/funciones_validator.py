from src.validators.common import leer_fecha_hora, leer_id, leer_numero, leer_texto

def validar_funcion_form(form):
    errores = []

    datos = {
        "pelicula_id": leer_id(form, "pelicula_id", "Película", errores, obligatorio=True),
        "sala_id": leer_id(form, "sala_id", "Sala", errores, obligatorio=True),
        "fecha_hora": leer_fecha_hora(form, "fecha_hora", "Fecha y hora", errores, obligatorio=True),
        "precio": leer_numero(form, "precio", "Precio", errores, obligatorio=True, minimo=0, maximo=99999999.99),
        "idioma": leer_texto(form, "idioma", "Idioma", errores, obligatorio=True, max_largo=20),
    }

    return datos, errores