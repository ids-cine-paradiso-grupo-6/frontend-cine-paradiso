from src.services import api_client

def obtener_funciones(token=None, local_id=None):
    url = "/funciones"
    if local_id is not None:
        url = f"/funciones?local_id={local_id}"
    return api_client.get_lista(url, token=token)

def obtener_funcion(id_funcion, token):
    return api_client.get_dict(f"/funciones/{id_funcion}", token=token)

def crear_funcion(datos, token):
    return api_client.post("/funciones", datos, token=token)

def modificar_funcion(id_funcion, datos, token):
    return api_client.patch(f"/funciones/{id_funcion}", datos, token=token)

def eliminar_funcion(id_funcion, token):
    return api_client.delete(f"/funciones/{id_funcion}", token=token)