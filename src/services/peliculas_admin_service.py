from src.services import api_client

def obtener_peliculas(token):
    return api_client.get_lista("/peliculas", token=token)

def crear_pelicula(datos, token):
    return api_client.post("/peliculas", datos, token=token)

def modificar_pelicula(id, datos, token):
    return api_client.patch(f"/peliculas/{id}", datos, token=token)

def eliminar_pelicula(id, token):
    return api_client.delete(f"/peliculas/{id}", token=token)