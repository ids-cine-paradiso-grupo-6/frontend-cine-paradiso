from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from src.services.usuarios_cliente_service import obtener_perfil, modificar_perfil
from src.validators.usuarios_cliente_validator import validar_perfil_form
from src.utils import sacar_mensaje, sacar_iniciales, sesion_cliente_vencida

usuarios_cliente_bp = Blueprint("usuarios_cliente", __name__)

@usuarios_cliente_bp.route("/perfil", methods=["GET", "POST"])
def perfil():
    token = session.get("token")
    if not token:
        return redirect(url_for("auth_cliente.login"))

    if request.method == "POST":
        datos, errores = validar_perfil_form(request.form)
        if errores:
            for err in errores:
                flash(err, "danger")
        else:
            resultado, status = modificar_perfil(datos, token)
            if status == 401:
                return sesion_cliente_vencida()
            if status >= 400:
                flash(sacar_mensaje(resultado, status), "danger")
            else:
                flash("Tus datos fueron actualizados.", "success")
                session["usuario"]["nombre_completo"] = datos["nombre_completo"]
                session["usuario"]["iniciales"] = sacar_iniciales(datos["nombre_completo"])
                session.modified = True

    perfil_data, status = obtener_perfil(token)
    if status == 401:
        return sesion_cliente_vencida()
    if status >= 400:
        flash("No se pudo cargar el perfil.", "danger")
        return redirect(url_for("home"))

    iniciales = sacar_iniciales(perfil_data.get("nombre_completo", ""))
    
    # Mockeos temporales
    entradas = [] 
    vistas = []

    return render_template("perfil.html", usuario=perfil_data, iniciales=iniciales, entradas=entradas, vistas=vistas)
