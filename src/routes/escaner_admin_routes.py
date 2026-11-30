from flask import Blueprint, render_template, request, session

from src.services.compras_service import validar_qr
from src.utils import sacar_mensaje, sesion_vencida, validar_admin

escaner_admin_bp = Blueprint("escaner", __name__)

MAX_LARGO_CODIGO = 255

TITULOS_DE_ERROR = {
    404: "Código no encontrado",
    409: "Entrada rechazada",
}

def armar_resultado_ok(respuesta):
    return {
        "tipo": "exito",
        "icono": "✓",
        "titulo": "Entrada válida",
        "mensaje": "El ingreso quedó registrado y la entrada se marcó como usada.",
        "detalles": {
            "Entrada": respuesta.get("id_entrada"),
            "Compra": respuesta.get("id_compra"),
        },
    }

def armar_resultado_error(mensaje, status=None):
    return {
        "tipo": "error",
        "icono": "✕",
        "titulo": TITULOS_DE_ERROR.get(status, "No se pudo validar"),
        "mensaje": mensaje,
        "detalles": {},
    }

def mostrar_pantalla(codigo="", resultado=None, estado=200):
    return render_template(
        "admin/escaner.html",
        titulo="Validación de ingreso",
        subtitulo="Escaneá el QR o ingresá el código manualmente.",
        eyebrow="Control de acceso",
        codigo=codigo,
        resultado=resultado,
    ), estado

@escaner_admin_bp.route("/admin/escaner", methods=["GET", "POST"])
def escanear_entrada():
    acceso = validar_admin()
    if acceso:
        return acceso

    if request.method == "GET":
        return mostrar_pantalla()

    codigo = request.form.get("codigo", "").strip()

    if codigo == "":
        resultado = armar_resultado_error("Escaneá un QR o ingresá el código de la entrada.")
        return mostrar_pantalla(resultado=resultado, estado=400)

    if len(codigo) > MAX_LARGO_CODIGO:
        resultado = armar_resultado_error(f"El código admite hasta {MAX_LARGO_CODIGO} caracteres.")
        return mostrar_pantalla(codigo=codigo, resultado=resultado, estado=400)

    respuesta, status = validar_qr(codigo, session["token"])
    if status == 401:
        return sesion_vencida()

    if status >= 400:
        resultado = armar_resultado_error(sacar_mensaje(respuesta, status), status)
        return mostrar_pantalla(codigo=codigo, resultado=resultado, estado=status)

    return mostrar_pantalla(resultado=armar_resultado_ok(respuesta))