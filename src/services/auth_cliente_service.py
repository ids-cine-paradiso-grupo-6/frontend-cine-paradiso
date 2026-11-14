from src.services import api_client

def iniciar_sesion(email, clave):
    respuesta, status = api_client.post("/login", {"email": email, "clave": clave})
    if status >= 400:
        return respuesta, status

    datos_usuario = respuesta.get("usuario") if isinstance(respuesta, dict) else None
    if not isinstance(datos_usuario, dict) or not datos_usuario.get("token_sesion"):
        return {"error": "El servidor no devolvió el token de sesión."}, 502
    
    token = datos_usuario["token_sesion"]
    # Buscamos los datos del perfil para guardarlos en la sesión de Flask
    usuario, status_perfil = api_client.get_dict("/usuarios/me", token=token)
    
    if status_perfil >= 400:
        return usuario, status_perfil

    return {"token": token, "usuario": usuario}, 200

def registrar_cuenta(datos):
    return api_client.post("/registro", datos)

def confirmar_cuenta(token):
    return api_client.post("/confirmar-cuenta", {"token": token})

def solicitar_recuperacion(email):
    return api_client.post("/recuperar-clave", {"email": email})

def restablecer_clave(token, nueva_clave):
    return api_client.post("/restablecer-clave", {"token": token, "nueva_clave": nueva_clave})

def cerrar_sesion(token):
    return api_client.post("/logout", token=token)
