from flask import flash, redirect, session, url_for

from src.constants import ROL_ADMIN

def validar_admin():
    usuario = session.get("usuario")

    if not session.get("token") or not usuario:
        return redirect(url_for("auth_admin.login"))

    if usuario.get("rol") != ROL_ADMIN:
        session.clear()
        return redirect(url_for("auth_admin.login"))

    return None

def sesion_vencida():
    session.clear()
    flash("Tu sesión expiró. Volvé a iniciar sesión.", "warning")

    return redirect(url_for("auth_admin.login"))

# igual que la del admin pero para el cliente: si el back no acepta mas el token
# (ej. entro con la misma cuenta en otro lado) limpio la sesion y abro el popup de login
def sesion_cliente_vencida():
    session.clear()
    flash("Tu sesión expiró. Volvé a iniciar sesión.", "warning")

    return redirect(url_for("home", login="1"))

def sacar_texto(item):
    if isinstance(item, str):
        return item

    if isinstance(item, dict):
        if item.get("description"):
            return item.get("description")

        if item.get("message"):
            return item.get("message")

    return ""

def sacar_mensaje(cuerpo, status):
    if isinstance(cuerpo, dict):
        if isinstance(cuerpo.get("error"), str):
            return cuerpo["error"]

        if isinstance(cuerpo.get("mensaje"), str):
            return cuerpo["mensaje"]

        for clave in ("errors", "errores"):
            lista = cuerpo.get(clave)

            if isinstance(lista, list):
                textos = []
                for item in lista:
                    texto = sacar_texto(item)
                    if texto:
                        textos.append(texto)

                if textos:
                    return " ".join(textos)

    return f"El servidor respondió con un error ({status})."

def buscar_por_id(lista, id):
    for item in lista:
        if item.get("id") == id:
            return item

    return None

def filtrar_items(items, texto, campos):
    if texto == "":
        return items

    texto = texto.lower()
    resultado = []

    for item in items:
        for campo in campos:
            valor = str(item.get(campo) or "").lower()

            if texto in valor:
                resultado.append(item)
                break

    return resultado

def celda_estado(valor, texto_si, texto_no):
    return {"tipo": "estado", "valor": valor, "texto_si": texto_si, "texto_no": texto_no}

def sacar_iniciales(nombre_completo):
    partes = nombre_completo.split()

    if len(partes) == 0:
        return ""

    if len(partes) == 1:
        return partes[0][0].upper()

    return (partes[0][0] + partes[-1][0]).upper()

def a_numero(valor):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return 0.0

def formatear_numero(valor, decimales=0):
    texto = f"{valor:,.{decimales}f}"

    texto = texto.replace(",", "X")
    texto = texto.replace(".", ",")
    texto = texto.replace("X", ".")

    return texto

def armar_opciones(registros, campo_etiqueta):
    opciones = []
    for registro in registros:
        opciones.append({"valor": registro.get("id"), "etiqueta": registro.get(campo_etiqueta)})

    return opciones
