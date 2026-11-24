from src.services import api_client

def obtener_detalle_compra(id_compra, token):
    return api_client.get(f"/compras/{id_compra}", token=token)

def obtener_entradas_activas(token):
    return api_client.get_lista("/compras/activas", token=token)


def obtener_peliculas_vistas(token):
    return api_client.get_lista("/compras/vistas", token=token)

def validar_qr(codigo, token):
    respuesta, status = api_client.post("/compras/validar", {"codigo_qr": codigo}, token=token)

    if status < 400 and not isinstance(respuesta, dict):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502

    return respuesta, status


def crear_compra(id_funcion, butacas, servicios, token):
    datos = {
        "id_funcion": id_funcion,
        "butacas": butacas,
        "servicios": servicios,
    }
    respuesta, status = api_client.post("/compras", datos, token=token)
    if status < 400 and not isinstance(respuesta, dict):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502
    return respuesta, status


def listar_compras(token, limit=10, offset=0):
    ruta = f"/compras?_limit={limit}&_offset={offset}"
    respuesta, status = api_client.get(ruta, token=token)
    if status == 204:
        return {"compras": [], "total": 0, "_limit": limit, "_offset": offset}, 200
    if status < 400 and not isinstance(respuesta, dict):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502
    return respuesta, status


def obtener_compra(id_compra, token):
    respuesta, status = api_client.get(f"/compras/{id_compra}", token=token)
    if status < 400 and not isinstance(respuesta, dict):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502
    return respuesta, status


def cancelar_compra(id_compra, token):
    respuesta, status = api_client.put(f"/compras/{id_compra}/estado", {"estado": "cancelada"}, token=token)
    if status < 400 and not isinstance(respuesta, dict):
        return {"error": "El servidor devolvió una respuesta inválida."}, 502
    return respuesta, status