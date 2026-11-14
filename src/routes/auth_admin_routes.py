from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from src.services.auth_admin_service import cerrar_sesion, iniciar_sesion_admin
from src.utils import sacar_iniciales, sacar_mensaje

auth_admin_bp = Blueprint("auth_admin", __name__)

@auth_admin_bp.route("/admin/login", methods=["GET", "POST"])
def login():
    if session.get("token"):
        return redirect(url_for("estadisticas.dashboard"))

    if request.method == "GET":
        return render_template("admin/login.html")

    email = request.form.get("email", "").strip()
    clave = request.form.get("clave", "")

    if not email or not clave:
        flash("Completá el email y la clave.", "danger")
        return render_template("admin/login.html", email=email), 400

    resultado, status = iniciar_sesion_admin(email, clave)
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return render_template("admin/login.html", email=email), status

    usuario = resultado["usuario"]
    usuario["iniciales"] = sacar_iniciales(usuario.get("nombre_completo", ""))

    session.clear()
    session["token"] = resultado["token"]
    session["usuario"] = usuario

    return redirect(url_for("estadisticas.dashboard"))

@auth_admin_bp.route("/admin/logout", methods=["POST"])
def logout():
    token = session.get("token")

    if token:
        resultado, status = cerrar_sesion(token)
    else:
        resultado, status = None, 200

    session.clear()
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "warning")
    else:
        flash("Cerraste sesión correctamente.", "success")

    return redirect(url_for("auth_admin.login"))
