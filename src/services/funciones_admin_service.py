from src.services import api_client

def obtener_funciones(token):
    return api_client.get_lista("/funciones", token=token)

def obtener_funcion(id, token):
    return api_client.get_dict(f"/funciones/{id}", token=token)

def crear_funcion(datos, token):
    return api_client.post("/funciones", datos, token=token)

def modificar_funcion(id, datos, token):
    return api_client.patch(f"/funciones/{id}", datos, token=token)

def eliminar_funcion(id, token):
    return api_client.delete(f"/funciones/{id}", token=token)