from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_file

from src.services.compras_service import (
    crear_compra,
    listar_compras,
    obtener_compra,
    cancelar_compra,
    validar_qr,
    obtener_detalle_compra
)
from src.services.funciones_admin_service import obtener_funcion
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
        return redirect(url_for("auth.login"))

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
        return redirect(url_for("auth.login"))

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
        return redirect(url_for("auth.login"))

    respuesta, status = obtener_compra(id_compra, token)
    if status >= 400:
        flash(sacar_mensaje(respuesta, status), "error")
        return redirect(url_for("compras.mis_compras"))
    return render_template("compras/detalle.html", compra=respuesta)


@compras_bp.route("/mis-compras/<int:id_compra>/cancelar", methods=["POST"])
def cancelar(id_compra):
    token = _token()
    if not token:
        return redirect(url_for("auth.login"))

    try:
        validar_cancelacion_form(request.get_json(silent=True))
    except ValueError as exc:
        return {"error": str(exc)}, 400

    respuesta, status = cancelar_compra(id_compra, token)
    if status >= 400:
        return {"error": sacar_mensaje(respuesta, status)}, status
    return respuesta, status


@compras_bp.route("/escaner/validar", methods=["POST"])
def escanear():
    token = _token()
    if not token:
        return redirect(url_for("auth.login"))

    codigo = (request.get_json(silent=True) or {}).get("codigo_qr", "").strip()
    if not codigo:
        return {"error": "El código QR no puede estar vacío"}, 400

    respuesta, status = validar_qr(codigo, token)
    return respuesta, status


@compras_bp.route("/mis-compras/<int:id_compra>/pdf")
def descargar_entrada_pdf(id_compra):
    token = _token()
    if not token:
        return redirect(url_for("auth.login"))

    respuesta, status = obtener_compra(id_compra, token)
    if status >= 400:
        flash(sacar_mensaje(respuesta, status), "error")
        return redirect(url_for("compras.mis_compras"))

    pdf_buffer = generar_pdf_compra(respuesta)
    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"entrada_cine_paradiso_{id_compra}.pdf",
    )