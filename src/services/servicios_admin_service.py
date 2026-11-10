from src.services import api_client

def obtener_servicios(token):
    return api_client.get_lista("/servicios", token=token)

def crear_servicio(datos, token):
    return api_client.post("/servicios", datos, token=token)

def modificar_servicio(id, datos, token):
    return api_client.patch(f"/servicios/{id}", datos, token=token)

def eliminar_servicio(id, token):
    return api_client.delete(f"/servicios/{id}", token=token)
