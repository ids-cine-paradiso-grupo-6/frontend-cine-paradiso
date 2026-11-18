import json
import time
from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from src.services.servicios_cliente_service import obtener_servicios_disponibles
from src.services.funciones_cliente_service import liberar_bloqueo_funcion
from src.utils import sacar_mensaje, formatear_numero

servicios_cliente_bp = Blueprint("servicios_cliente", __name__)

def verificar_tiempo_compra():
    """Devuelve (compra, segundos_restantes). Si expiró o no existe, libera y limpia sesión."""
    compra = session.get("compra_en_curso")
    if not compra:
        return None, 0

    restantes = int(compra.get("bloqueo_expira", 0) - time.time())
    if restantes <= 0:
        token = session.get("token")
        if token and compra.get("funcion_id"):
            liberar_bloqueo_funcion(compra["funcion_id"], token)
        session.pop("compra_en_curso", None)
        return None, 0

    return compra, restantes

@servicios_cliente_bp.route("/servicios", methods=["GET", "POST"])
def elegir_servicios():
    compra, segundos_restantes = verificar_tiempo_compra()
    if not compra:
        flash("Se agotó el tiempo de 5 minutos para completar tu compra y las butacas fueron liberadas.", "warning")
        return redirect(url_for("home"))

    servicios, status = obtener_servicios_disponibles(token=session.get("token"))
    if status >= 400:
        flash(sacar_mensaje(servicios, status), "danger")
        servicios = []

    if request.method == "POST":
        raw_json = request.form.get("servicios_json", "[]")
        try:
            elegidos_raw = json.loads(raw_json)
        except (ValueError, TypeError):
            elegidos_raw = []

        catalogo = {s["id"]: s for s in servicios}
        seleccionados = []
        subtotal_servicios = 0.0

        for item in elegidos_raw:
            srv_id = item.get("id_servicio")
            cantidad = int(item.get("cantidad") or 0)
            if srv_id in catalogo and cantidad > 0:
                srv = catalogo[srv_id]
                sub = srv["precio_unitario"] * cantidad
                subtotal_servicios += sub
                seleccionados.append({
                    "servicio_id": srv_id,
                    "nombre": srv["nombre"],
                    "cantidad": cantidad,
                    "precio_unitario": srv["precio_unitario"],
                    "subtotal": sub,
                    "subtotal_fmt": formatear_numero(sub),
                })

        total_general = compra["subtotal_entradas"] + subtotal_servicios
        compra["servicios"] = seleccionados
        compra["subtotal_servicios"] = subtotal_servicios
        compra["servicios_total_fmt"] = formatear_numero(subtotal_servicios)
        compra["total_fmt"] = formatear_numero(total_general)

        session["compra_en_curso"] = compra
        session.modified = True

        # CAMBIO: propagar funcion_id, butacas y servicios_json por query string
        # para que el flujo GET funcione aunque la sesión falle o se pierda.
        servicios_json_final = json.dumps([
            {"id_servicio": s["servicio_id"], "cantidad": s["cantidad"]}
            for s in seleccionados
        ])
        return redirect(url_for(
            "pago",
            funcion_id=compra["funcion_id"],
            butacas=compra["butacas_codigos"],
            servicios_json=servicios_json_final,
        ))

    # Fallback para GET directo a /servicios?funcion_id=...&butacas=...
    # (por si el usuario refresca o vuelve atrás).
    funcion_id_args = request.args.get("funcion_id")
    butacas_args = request.args.getlist("butacas")

    if funcion_id_args:
        compra["funcion_id"] = int(funcion_id_args)
    if butacas_args:
        compra["butacas_codigos"] = butacas_args

    return render_template(
        "servicios.html",
        servicios=servicios,
        funcion=compra["funcion"],
        butacas=compra["butacas_codigos"],
        entradas_total=compra["entradas_total_fmt"],
        segundos_restantes=segundos_restantes,
    )

@servicios_cliente_bp.route("/compra/expirada", methods=["GET"])
def compra_expirada():
    compra = session.pop("compra_en_curso", None)
    token = session.get("token")
    if compra and token and compra.get("funcion_id"):
        liberar_bloqueo_funcion(compra["funcion_id"], token)

    flash("Se agotó el tiempo de 5 minutos para completar tu compra. Tus butacas fueron liberadas.", "warning")
    return redirect(url_for("home"))