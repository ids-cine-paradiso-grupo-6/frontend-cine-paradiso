from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from src.services.auth_cliente_service import iniciar_sesion, registrar_cuenta, confirmar_cuenta, solicitar_recuperacion, restablecer_clave, cerrar_sesion
from src.validators.auth_cliente_validator import validar_login, validar_registro
from src.utils import sacar_mensaje, sacar_iniciales

auth_cliente_bp = Blueprint("auth_cliente", __name__)

# el login/registro es un popup que esta en base.html, no una pagina aparte.
# entonces cada ruta vuelve a la pagina donde estaba el usuario y deja en la sesion
# que panel del popup abrir (base.html lo lee y main.js lo abre)
def a_donde_volver():
    # solo acepto rutas internas, asi nadie me manda a otro sitio con el volver
    volver = request.form.get("volver", "")
    if not volver.startswith("/") or volver.startswith("//") or "\\" in volver:
        return url_for("home")

    return volver

def volver_al_popup(panel, email="", nombre=""):
    session["popup"] = {"panel": panel, "email": email, "nombre": nombre}
    return redirect(a_donde_volver())

@auth_cliente_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("token"):
        return redirect(url_for("home"))

    if request.method == "GET":
        return volver_al_popup("login")

    datos, errores = validar_login(request.form)
    if errores:
        for err in errores:
            flash(err, "danger")
        return volver_al_popup("login", email=request.form.get("email", ""))

    resultado, status = iniciar_sesion(datos["email"], datos["clave"])
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return volver_al_popup("login", email=datos["email"])

    usuario = resultado["usuario"]
    usuario["iniciales"] = sacar_iniciales(usuario.get("nombre_completo", ""))

    session.clear()
    session["token"] = resultado["token"]
    session["usuario"] = usuario

    return redirect(a_donde_volver())

@auth_cliente_bp.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "GET":
        return volver_al_popup("registro")

    email = request.form.get("email", "")
    nombre = request.form.get("nombre_completo", "")

    datos, errores = validar_registro(request.form)
    if errores:
        for err in errores:
            flash(err, "danger")
        return volver_al_popup("registro", email=email, nombre=nombre)

    resultado, status = registrar_cuenta(datos)
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return volver_al_popup("registro", email=email, nombre=nombre)

    flash("¡Registro exitoso! Revisá tu email para confirmar la cuenta.", "success")
    return volver_al_popup("login", email=email)

@auth_cliente_bp.route("/logout", methods=["POST"])
def logout():
    token = session.get("token")
    if token:
        cerrar_sesion(token)

    session.clear()
    return redirect(url_for("home"))

@auth_cliente_bp.route("/confirmar-cuenta/<token>", methods=["GET"])
def confirmar(token):
    resultado, status = confirmar_cuenta(token)
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
    else:
        flash("Cuenta confirmada correctamente. ¡Ya podés iniciar sesión!", "success")
    return volver_al_popup("login")

@auth_cliente_bp.route("/recuperar-clave", methods=["GET", "POST"])
def recuperar():
    if request.method == "GET":
        return volver_al_popup("recuperar")

    email = request.form.get("email", "").strip()
    if not email:
        flash("Ingresá tu correo electrónico.", "danger")
        return volver_al_popup("recuperar")

    solicitar_recuperacion(email)

    # no digo si el mail existe o no, asi no se puede averiguar quien tiene cuenta
    flash("Si el correo está registrado, te enviamos un enlace para restablecer tu contraseña.", "info")
    return volver_al_popup("recuperar", email=email)

# a esta se llega desde el link del mail, por eso si es una pagina
@auth_cliente_bp.route("/restablecer-clave/<token>", methods=["GET", "POST"])
def restablecer(token):
    if request.method == "GET":
        return render_template("login/restablecer_clave.html", token=token)

    nueva_clave = request.form.get("clave", "")
    clave_confirmar = request.form.get("clave_confirmar", "")

    if not nueva_clave or len(nueva_clave) < 6:
        flash("La contraseña debe tener al menos 6 caracteres.", "danger")
        return render_template("login/restablecer_clave.html", token=token), 400

    if nueva_clave != clave_confirmar:
        flash("Las contraseñas no coinciden.", "danger")
        return render_template("login/restablecer_clave.html", token=token), 400

    resultado, status = restablecer_clave(token, nueva_clave)
    if status >= 400:
        flash(sacar_mensaje(resultado, status), "danger")
        return render_template("login/restablecer_clave.html", token=token), status

    flash("Tu contraseña se cambió con éxito. Iniciá sesión con tu nueva clave.", "success")
    session["popup"] = {"panel": "login"}
    return redirect(url_for("home"))
