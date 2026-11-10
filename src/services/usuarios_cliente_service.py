from src.services import api_client

def obtener_perfil(token):
    return api_client.get_dict("/usuarios/me", token=token)

def modificar_perfil(datos, token):
    return api_client.patch("/usuarios/me", datos, token=token)
