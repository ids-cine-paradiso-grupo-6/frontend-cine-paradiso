from src.validators.common import leer_entero, leer_fecha, leer_ids, leer_texto

def validar_pelicula_form(form):
    errores = []

    datos = {
        "imdb_id": leer_texto(form, "imdb_id", "Código IMDb (único)", errores, obligatorio=True, max_largo=50),
        "titulo": leer_texto(form, "titulo", "Título", errores, obligatorio=True, max_largo=200),
        "sinopsis": leer_texto(form, "sinopsis", "Sinopsis", errores),
        "duracion_min": leer_entero(form, "duracion_min", "Duración (minutos)", errores, obligatorio=True, minimo=1, maximo=1000),
        "clasificacion": leer_texto(form, "clasificacion", "Clasificación", errores, max_largo=100),
        "poster_url": leer_texto(form, "poster_url", "Enlace del póster", errores, max_largo=500),
        "fecha_estreno": leer_fecha(form, "fecha_estreno", "Fecha de estreno", errores),
        "generos_ids": leer_ids(form, "generos_ids", "Géneros", errores),
    }

    return datos, errores