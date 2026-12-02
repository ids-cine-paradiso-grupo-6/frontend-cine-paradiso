from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_file, Response, make_response, send_file
from src.routes.pdf_entrada import _generar_qr_buffer
from src.services.compras_service import (
    crear_compra,
    listar_compras,
    obtener_compra,
    cancelar_compra,
    validar_qr,
)
from src.validators.compras_validator import validar_compra_form, validar_cancelacion_form
from src.utils import sacar_mensaje
from src.routes.pdf_entrada import generar_pdf_compra

compras_bp = Blueprint("compras", __name__)


def _token():
    return session.get("token")


@compras_bp.route("/compras", methods=["POST"])
def post_compra():
    token = _token()
    if not token:
        return redirect(url_for("auth_cliente.login"))
    try:
        data = validar_compra_form(request.get_json(silent=True))
    except ValueError as exc:
        return {"error": str(exc)}, 400

    respuesta, status = crear_compra(
        data["id_funcion"], data["butacas"], data["servicios"], token
    )
    if status >= 400:
        return {"error": sacar_mensaje(respuesta, status)}, status
    return respuesta, status


@compras_bp.route("/mis-compras")
def mis_compras():
    token = _token()
    if not token:
        return redirect(url_for("auth_cliente.login"))
    limit = request.args.get("_limit", 10, type=int)
    offset = request.args.get("_offset", 0, type=int)
    respuesta, status = listar_compras(token, limit, offset)
    if status >= 400:
        flash(sacar_mensaje(respuesta, status), "error")
        return render_template("compras/lista.html", compras=[], total=0)
    return render_template(
        "compras/lista.html",
        compras=respuesta.get("compras", []),
        total=respuesta.get("total", 0),
    )


@compras_bp.route("/mis-compras/<int:id_compra>")
def detalle_compra(id_compra):
    token = _token()
    if not token:
        return redirect(url_for("auth_cliente.login"))
    respuesta, status = obtener_compra(id_compra, token)
    if status >= 400:
        flash(sacar_mensaje(respuesta, status), "error")
        return redirect(url_for("compras.mis_compras"))
    return render_template("compras/detalle.html", compra=respuesta)


@compras_bp.route("/mis-compras/<int:id_compra>/cancelar", methods=["POST"])
def cancelar(id_compra):
    """Cancela la compra. Acepta tanto JSON (fetch desde JS) como
    form HTML (fallback sin JS)."""
    token = _token()
    if not token:
        return redirect(url_for("auth_cliente.login"))

    # Detectar si viene como JSON (JS) o como form (HTML puro).
    payload = request.get_json(silent=True)
    if payload is None:
        # Form HTML: leer estado del form
        estado = request.form.get("estado")
        if estado != "cancelada":
            flash("Solicitud inválida.", "error")
            return redirect(url_for("compras.detalle_compra", id_compra=id_compra))
        es_form = True
    else:
        # JSON: validar con el validator
        try:
            validar_cancelacion_form(payload)
        except ValueError as exc:
            return {"error": str(exc)}, 400
        es_form = False

    respuesta, status = cancelar_compra(id_compra, token)

    if es_form:
        # Respuesta HTML: flash + redirect
        if status >= 400:
            flash(sacar_mensaje(respuesta, status), "error")
        else:
            flash("La compra fue cancelada exitosamente.", "success")
        return redirect(url_for("compras.detalle_compra", id_compra=id_compra))

    # Respuesta JSON (para JS)
    if status >= 400:
        return {"error": sacar_mensaje(respuesta, status)}, status
    return respuesta, status


@compras_bp.route("/escaner/validar", methods=["POST"])
def escanear():
    token = _token()
    if not token:
        return redirect(url_for("auth_cliente.login"))
    codigo = (request.get_json(silent=True) or {}).get("codigo_qr", "").strip()
    if not codigo:
        return {"error": "El código QR no puede estar vacío"}, 400
    respuesta, status = validar_qr(codigo, token)
    return respuesta, status


@compras_bp.route("/mis-compras/<int:id_compra>/pdf")
def descargar_pdf(id_compra):
    """Descarga el PDF de la compra.

    `generar_pdf_compra` puede devolver bytes, str o una Response ya armada.
    Envolvemos con los headers correctos para que el navegador lo descargue
    en vez de mostrarlo como texto.
    """
    token = _token()
    if not token:
        return redirect(url_for("auth_cliente.login"))
    respuesta, status = obtener_compra(id_compra, token)
    if status >= 400:
        flash(sacar_mensaje(respuesta, status), "error")
        return redirect(url_for("compras.mis_compras"))

    pdf = generar_pdf_compra(respuesta)

    # Si ya es una Response armada, la respetamos.
    if isinstance(pdf, Response):
        return pdf

    # Si es str, lo pasamos a bytes.
    if isinstance(pdf, str):
        pdf = pdf.encode("latin-1")

    # Si es bytes, le ponemos los headers de descarga.
    response = make_response(pdf)
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = f"attachment; filename=entrada_{id_compra}.pdf"
    return response

@compras_bp.route("/qr/<codigo>")
def qr_imagen(codigo):
    buf = _generar_qr_buffer(codigo)
    return send_file(buf, mimetype="image/png")