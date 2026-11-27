import requests

from src.constants import API_URL, API_TIMEOUT

# Todas las funciones devuelven (cuerpo, status), igual que los servicios del backend.
# Si falla la conexión devuelven ({"error": "..."}, 502).

def llamar_api(metodo, ruta, datos=None, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        respuesta = requests.request(
            metodo,
            f"{API_URL}{ruta}",
            json=datos,
            headers=headers,
            timeout=API_TIMEOUT,
        )
    except requests.exceptions.Timeout:
        return {"error": "El servidor tardó demasiado en responder."}, 502
    except requests.exceptions.ConnectionError:
        return {"error": "No se pudo conectar con el servidor."}, 502
    except requests.exceptions.RequestException:
        return {"error": "Error inesperado al comunicarse con el servidor."}, 502

    try:
        cuerpo = respuesta.json() if respuesta.content else None
    except ValueError:
        cuerpo = None

        if respuesta.ok:
            return {"error": "El servidor devolvió una respuesta que no es JSON válido."}, 502

    return cuerpo, respuesta.status_code

def get(ruta, token=None):
    return llamar_api("GET", ruta, token=token)

def post(ruta, datos=None, token=None):
    return llamar_api("POST", ruta, datos=datos, token=token)

def patch(ruta, datos=None, token=None):
    return llamar_api("PATCH", ruta, datos=datos, token=token)

# <-- CORRECCIÓN: Función put que faltaba y que usa cancelar_compra
def put(ruta, datos=None, token=None):
    return llamar_api("PUT", ruta, datos=datos, token=token)

def delete(ruta, token=None):
    return llamar_api("DELETE", ruta, token=token)

def get_lista(ruta, token=None):
    cuerpo, status = get(ruta, token=token)

    if status < 400 and not isinstance(cuerpo, list):
        return {"error": "El servidor devolvió una lista inválida."}, 502

    return cuerpo, status

def get_dict(ruta, token=None):
    cuerpo, status = get(ruta, token=token)

    if status < 400 and not isinstance(cuerpo, dict):
        return {"error": "El servidor devolvió un dato inválido."}, 502

    return cuerpo, status