import time
from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from src import fechas
from src.services.funciones_cliente_service import (
    obtener_detalle_funcion,
    obtener_butacas_funcion,
    bloquear_butacas_funcion,
    liberar_bloqueo_funcion,
)
from src.validators.funciones_cliente_validator import validar_seleccion_butacas
from src.utils import sacar_mensaje, sesion_vencida, formatear_numero

funciones_cliente_bp = Blueprint("funciones_cliente", __name__)

DURACION_BLOQUEO_SEG = 300  # 5 minutos

def esta_ocupada(butaca_api):
    if butaca_api.get("ocupada") is True:
        return True
    if butaca_api.get("disponible") is False:
        return True
    return str(butaca_api.get("estado", "")).lower() in ("ocupada", "bloqueada", "reservada", "vendida")

def armar_filas_y_mapa(butacas_api):
    filas_dict = {}
    mapa_codigo_a_id = {}

    for b in butacas_api:
        letra = str(b.get("fila", "")).upper()
        numero = b.get("numero", "")
        codigo = f"{letra}{numero}"
        ocupada = esta_ocupada(b)

        if not ocupada and b.get("id") is not None:
            mapa_codigo_a_id[codigo] = b.get("id")

        if letra not in filas_dict:
            filas_dict[letra] = []

        filas_dict[letra].append({
            "id": b.get("id"),
            "codigo": codigo,
            "ocupada": ocupada,
        })

    filas = [{"letra": letra, "butacas": filas_dict[letra]} for letra in sorted(filas_dict.keys())]
    return filas, mapa_codigo_a_id

def formatear_datos_funcion(funcion_api):
    fecha_dt = fechas.leer_fecha(funcion_api.get("fecha_hora"))
    duracion = funcion_api.get("duracion_min") or 0
    precio_num = float(funcion_api.get("precio") or 0)

    return {
        "id": funcion_api.get("id"),
        "pelicula": funcion_api.get("pelicula_titulo") or funcion_api.get("pelicula", ""),
        "fecha_texto": fechas.para_mostrar_fecha(funcion_api.get("fecha_hora")),
        "hora_texto": fecha_dt.strftime("%H:%M hs") if fecha_dt else "",
        "duracion_texto": f"{duracion // 60}h{duracion % 60:02d}m" if duracion else "",
        "local": funcion_api.get("local_nombre") or funcion_api.get("local", ""),
        "sala": funcion_api.get("sala_nombre") or funcion_api.get("sala", ""),
        "formato": funcion_api.get("idioma", "Español"),
        "precio": int(round(precio_num)),
        "precio_unitario": precio_num,
    }

@funciones_cliente_bp.route("/funcion/<int:id>/butacas", methods=["GET", "POST"])
def seleccionar_butacas(id):
    token = session.get("token")
    if not token:
        flash("Iniciá sesión para seleccionar tus butacas.", "warning")
        return redirect(url_for("auth_cliente.login"))

    funcion_api, status_f = obtener_detalle_funcion(id, token=token)
    if status_f == 401:
        return sesion_vencida()
    if status_f >= 400:
        flash(sacar_mensaje(funcion_api, status_f), "danger")
        return redirect(url_for("home"))

    butacas_api, status_b = obtener_butacas_funcion(id, token=token)
    if status_b >= 400:
        flash(sacar_mensaje(butacas_api, status_b), "danger")
        return redirect(url_for("home"))

    funcion_data = formatear_datos_funcion(funcion_api)
    filas, mapa_codigo_a_id = armar_filas_y_mapa(butacas_api)

    if request.method == "POST":
        codigos_elegidos, errores = validar_seleccion_butacas(request.form)
        if errores:
            for err in errores:
                flash(err, "danger")
            return render_template(
                "funcion.html", funcion=funcion_data, filas=filas, seleccionadas=[], total="0"
            ), 400

        butacas_ids = []
        for cod in codigos_elegidos:
            if cod not in mapa_codigo_a_id:
                flash(f"La butaca {cod} ya no está disponible.", "danger")
                return redirect(url_for("funciones_cliente.seleccionar_butacas", id=id))
            butacas_ids.append(mapa_codigo_a_id[cod])

        liberar_bloqueo_funcion(id, token)

        res_bloqueo, status_bloq = bloquear_butacas_funcion(id, butacas_ids, token)
        if status_bloq == 401:
            return sesion_vencida()
        if status_bloq >= 400:
            flash(sacar_mensaje(res_bloqueo, status_bloq), "danger")
            return redirect(url_for("funciones_cliente.seleccionar_butacas", id=id))

        subtotal_entradas = funcion_data["precio_unitario"] * len(butacas_ids)

        session["compra_en_curso"] = {
            "funcion_id": id,
            "funcion": funcion_data,
            "butacas_ids": butacas_ids,
            "butacas_codigos": codigos_elegidos,
            "subtotal_entradas": subtotal_entradas,
            "entradas_total_fmt": formatear_numero(subtotal_entradas),
            "servicios": [],
            "subtotal_servicios": 0.0,
            "servicios_total_fmt": "0",
            "total_fmt": formatear_numero(subtotal_entradas),
            "bloqueo_expira": time.time() + DURACION_BLOQUEO_SEG,
        }
        session.modified = True

        # CAMBIO: redirigir con los datos por query string (flujo GET restaurado).
        return redirect(url_for(
            "servicios_cliente.elegir_servicios",
            funcion_id=id,
            butacas=codigos_elegidos,
        ))

    return render_template(
        "funcion.html",
        funcion=funcion_data,
        filas=filas,
        seleccionadas=[],
        total="0",
    )