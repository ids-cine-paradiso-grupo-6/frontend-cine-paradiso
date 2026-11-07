from src.services import api_client

def validar_qr(codigo, token):
    respuesta, status = api_client.post("/compras/validar", {"codigo_qr": codigo}, token=token)

    if status < 400 and not isinstance(respuesta, dict):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502

    return respuesta, status