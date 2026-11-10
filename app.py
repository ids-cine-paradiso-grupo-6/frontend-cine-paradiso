from flask import Flask, render_template, request, redirect, url_for

from src.cartelera import armar_cartelera, armar_dias, armar_generos
from src.constants import CANTIDAD_DIAS_CARTELERA, SECRET_KEY
from src.routes.auth_admin_routes import auth_admin_bp
from src.routes.auth_cliente_routes import auth_cliente_bp
from src.routes.escaner_routes import escaner_bp
from src.routes.estadisticas_routes import estadisticas_bp
from src.routes.funciones_routes import funciones_bp
from src.routes.locales_salas_routes import locales_salas_bp
from src.routes.peliculas_routes import peliculas_bp
from src.routes.servicios_admin_routes import servicios_admin_bp
from src.routes.usuarios_cliente_routes import usuarios_cliente_bp
from src.services.funciones_service import obtener_funciones
from src.services.peliculas_service import obtener_peliculas
from src.utils import sacar_iniciales, sacar_mensaje

app = Flask(__name__)

if not SECRET_KEY:
    raise RuntimeError("Falta SECRET_KEY. Copiá .env.example a .env y completá el valor (init.sh lo hace).")
app.secret_key = SECRET_KEY

app.register_blueprint(auth_admin_bp)
app.register_blueprint(auth_cliente_bp)
app.register_blueprint(estadisticas_bp)
app.register_blueprint(peliculas_bp)
app.register_blueprint(funciones_bp)
app.register_blueprint(locales_salas_bp)
app.register_blueprint(servicios_admin_bp)
app.register_blueprint(usuarios_cliente_bp)
app.register_blueprint(escaner_bp)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/cartelera")
def cartelera():
    return render_template("index.html")

@app.route("/proximamente")
def proximamente():
    return render_template("base.html")

@app.route("/experiencias")
def experiencias():
    return render_template("base.html")

@app.route("/funcion/<id>/butacas")
def funcion(id):
    funcion_data = {
        "id": id,
        "pelicula": "La noche del cazador",
        "fecha_texto": "Jueves, 18 de septiembre",
        "hora_texto": "20:45 hs",
        "duracion_texto": "1h33m",
        "local": "Palermo",
        "sala": "Sala 3",
        "formato": "4K Restaurado · 2D"
    }

    letras = ["A", "B", "C", "D", "E", "F"]
    ocupadas = {"A3", "B4", "B5", "C9", "D1", "D6", "E4", "E9", "F3"}
    seleccionadas = ["D4", "D5"]

    filas = []
    for letra in letras:
        butacas = []
        for num in range(1, 13):
            cod = f"{letra}{num}"
            butacas.append({"codigo": cod, "ocupada": cod in ocupadas})
        filas.append({"letra": letra, "butacas": butacas})

    return render_template(
        "funcion.html",
        funcion=funcion_data,
        filas=filas,
        seleccionadas=seleccionadas,
        total="22.500"
    )

@app.route("/servicios")
def servicios():
    return render_template("base.html")
    
if __name__ == "__main__":
    app.run("127.0.0.1", port=8080, debug=True)
