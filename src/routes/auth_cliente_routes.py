from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from src.services.auth_cliente_service import iniciar_sesion, registrar_cuenta, confirmar_cuenta, solicitar_recuperacion, restablecer_clave
from src.validators.auth_cliente_validator import validar_login, validar_registro
from src.utils import sacar_mensaje, sacar_iniciales

auth_cliente_bp = Blueprint("auth_cliente", __name__)

@auth_cliente_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("token"):
        return redirect(url_for("home")) 

    if request.method == "GET":
        return render_template("login.html")

    datos, errores = validar_login(request.form)
    if errores:
        for err in errores:
            flash(err, "danger")
        return render_template("login.html", email=request.form.get("email")), 400

    resultado, status = iniciar_sesion(datos["email"], datos["clave"])
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return render_template("login.html", email=datos["email"]), status

    usuario = resultado["usuario"]
    usuario["iniciales"] = sacar_iniciales(usuario.get("nombre_completo", ""))
    
    session.clear()
    session["token"] = resultado["token"]
    session["usuario"] = usuario

    return redirect(url_for("home"))

@auth_cliente_bp.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "GET":
        return render_template("registro.html")

    datos, errores = validar_registro(request.form)
    if errores:
        for err in errores:
            flash(err, "danger")
        return render_template("registro.html", **request.form), 400

    resultado, status = registrar_cuenta(datos)
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return render_template("registro.html", **request.form), status

    flash("¡Registro exitoso! Revisá tu email para confirmar la cuenta.", "success")
    return redirect(url_for("auth_cliente.login"))

@auth_cliente_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Cerraste sesión correctamente.", "success")
    return redirect(url_for("home"))

@auth_cliente_bp.route("/confirmar-cuenta/<token>", methods=["GET"])
def confirmar(token):
    resultado, status = confirmar_cuenta(token)
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
    else:
        flash("Cuenta confirmada correctamente. ¡Ya podés iniciar sesión!", "success")
    return redirect(url_for("auth_cliente.login"))

@auth_cliente_bp.route("/recuperar-clave", methods=["GET", "POST"])
def recuperar():
    if request.method == "GET":
        return render_template("recuperar_clave.html")

    email = request.form.get("email", "").strip()
    if not email:
        flash("Ingresá tu correo electrónico.", "danger")
        return render_template("recuperar_clave.html"), 400

    resultado, status = solicitar_recuperacion(email)
    
    flash("Si el correo está registrado, te enviamos un enlace para restablecer tu contraseña.", "info")
    return redirect(url_for("auth_cliente.login"))

@auth_cliente_bp.route("/restablecer-clave/<token>", methods=["GET", "POST"])
def restablecer(token):
    if request.method == "GET":
        return render_template("restablecer_clave.html", token=token)

    nueva_clave = request.form.get("clave", "")
    clave_confirmar = request.form.get("clave_confirmar", "")

    if not nueva_clave or len(nueva_clave) < 6:
        flash("La contraseña debe tener al menos 6 caracteres.", "danger")
        return render_template("restablecer_clave.html", token=token), 400

    if nueva_clave != clave_confirmar:
        flash("Las contraseñas no coinciden.", "danger")
        return render_template("restablecer_clave.html", token=token), 400

    resultado, status = restablecer_clave(token, nueva_clave)
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return render_template("restablecer_clave.html", token=token), status

    flash("Tu contraseña se cambió con éxito. Iniciá sesión con tu nueva clave.", "success")
    return redirect(url_for("auth_cliente.login"))
