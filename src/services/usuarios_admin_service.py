from src.services import api_client


def obtener_usuarios(token):
    return api_client.get_lista("/usuarios", token=token)


def obtener_usuario(id, token):
    return api_client.get_dict(f"/usuarios/{id}", token=token)


def crear_usuario(datos, token):
    return api_client.post("/usuarios", datos, token=token)


def modificar_usuario(id, datos, token):
    return api_client.patch(f"/usuarios/{id}", datos, token=token)


def eliminar_usuario(id, token):
    return api_client.delete(f"/usuarios/{id}", token=token)
