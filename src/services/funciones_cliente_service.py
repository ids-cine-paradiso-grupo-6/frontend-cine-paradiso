from src.services import api_client

def obtener_detalle_funcion(funcion_id, token=None):
    return api_client.get_dict(f"/funciones/{funcion_id}", token=token)

def obtener_butacas_funcion(funcion_id, token=None):
    return api_client.get_lista(f"/funciones/{funcion_id}/butacas", token=token)

def bloquear_butacas_funcion(funcion_id, butacas_ids, token):
    return api_client.post(
        f"/funciones/{funcion_id}/bloqueos",
        {"butacas_ids": butacas_ids},
        token=token,
    )

def liberar_bloqueo_funcion(funcion_id, token):
    return api_client.delete(f"/funciones/{funcion_id}/bloqueos", token=token)
