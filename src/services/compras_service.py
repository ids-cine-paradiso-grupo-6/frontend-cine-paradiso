from src.services import api_client


def obtener_entradas_activas(token):
    return api_client.get_lista("/compras/activas", token=token)


def obtener_peliculas_vistas(token):
    return api_client.get_lista("/compras/vistas", token=token)


def validar_qr(codigo, token):
    respuesta, status = api_client.post("/compras/validar", {"codigo_qr": codigo}, token=token)

    if status < 400 and not isinstance(respuesta, dict):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502

    return respuesta, status