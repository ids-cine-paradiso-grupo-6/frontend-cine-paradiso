from src.services import api_client

def obtener_estadisticas(token):
    return api_client.get_dict("/estadisticas", token=token)