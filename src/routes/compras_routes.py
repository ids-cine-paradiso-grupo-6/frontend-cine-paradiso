from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from src.services.compras_service import (
    crear_compra, listar_compras, obtener_compra, cancelar_compra, validar_qr,
)
from src.validators.compras_validator import validar_cancelacion_form
from src.utils import sacar_mensaje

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
    respuesta, status = crear_compra(data["id_funcion"], data["butacas"], data["servicios"], token)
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
    return render_template("compras/lista.html", compras=respuesta.get("compras", []), total=respuesta.get("total", 0))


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
    """Cancela la compra mediante un formulario HTML tradicional (sin JS)."""
    token = _token()
    if not token:
        return redirect(url_for("auth_cliente.login"))
    
    # Validamos que venga el estado desde el formulario HTML
    estado = request.form.get("estado")
    if estado != "cancelada":
        flash("Solicitud inválida.", "error")
        return redirect(url_for("compras.detalle_compra", id_compra=id_compra))

    # Llamamos al servicio que se comunica con el backend
    respuesta, status = cancelar_compra(id_compra, token)
    
    if status >= 400:
        flash(sacar_mensaje(respuesta, status), "error")
    else:
        flash("La compra fue cancelada exitosamente.", "success")
        
    # Redirigimos de vuelta al detalle para que se actualice la vista
    return redirect(url_for("compras.detalle_compra", id_compra=id_compra))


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