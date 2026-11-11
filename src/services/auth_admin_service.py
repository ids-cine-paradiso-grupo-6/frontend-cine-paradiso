from src.constants import ROL_ADMIN
from src.services import api_client

def iniciar_sesion_admin(email, clave):
    respuesta, status = api_client.post("/login", {"email": email, "clave": clave})
    if status >= 400:
        return respuesta, status

    datos_usuario = None
    if isinstance(respuesta, dict):
        datos_usuario = respuesta.get("usuario")

    if not isinstance(datos_usuario, dict) or not datos_usuario.get("token_sesion"):
        return {"error": "El servidor no devolvió el token de sesión."}, 502
    token = datos_usuario["token_sesion"]

    usuario, status = api_client.get_dict("/usuarios/me", token=token)
    if status >= 400:
        return usuario, status

    if usuario.get("rol") != ROL_ADMIN:
        return {"error": "No tenés permisos para entrar al backoffice."}, 403

    return {"token": token, "usuario": usuario}, 200

def cerrar_sesion(token):
    return api_client.post("/logout", token=token)
