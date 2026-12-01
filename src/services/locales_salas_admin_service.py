from src.services import api_client

def obtener_locales(token):
    return api_client.get_lista("/locales", token=token)

def obtener_salas(token):
    return api_client.get_lista("/salas", token=token)

def crear_sala(datos, token):
    return api_client.post("/salas", datos, token=token)

def modificar_sala(id_sala, datos, token):
    return api_client.patch(f"/salas/{id_sala}", datos, token=token)