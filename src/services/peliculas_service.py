from src.services import api_client

# El backend responde las películas y los géneros así: {"exito": ..., "mensaje": ..., "datos": ...}
# Estas funciones sacan los datos para devolver directamente la lista o la película.

def sacar_datos(respuesta, status, tipo):
    if status >= 400:
        return respuesta, status

    if not isinstance(respuesta, dict) or not isinstance(respuesta.get("datos"), tipo):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502

    return respuesta["datos"], status

def obtener_peliculas(token):
    respuesta, status = api_client.get("/peliculas", token=token)
    return sacar_datos(respuesta, status, list)

def obtener_pelicula(id, token):
    respuesta, status = api_client.get(f"/peliculas/{id}", token=token)
    return sacar_datos(respuesta, status, dict)

def obtener_generos(token):
    respuesta, status = api_client.get("/generos", token=token)
    return sacar_datos(respuesta, status, list)

def crear_pelicula(datos, token):
    return api_client.post("/peliculas", datos, token=token)

def modificar_pelicula(id, datos, token):
    return api_client.patch(f"/peliculas/{id}", datos, token=token)

def eliminar_pelicula(id, token):
    return api_client.delete(f"/peliculas/{id}", token=token)

def importar_pelicula_omdb(busqueda, token):
    return api_client.post("/peliculas/importar", {"busqueda": busqueda}, token=token)