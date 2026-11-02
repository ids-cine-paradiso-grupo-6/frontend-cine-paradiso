from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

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

#en la bbdd solo esta nombre_completo, asi que saco las iniciales de la primer y ultima palabra
def sacar_iniciales(nombre_completo):
    partes = nombre_completo.split()
    if len(partes) == 1:
        return partes[0][0].upper()
    return (partes[0][0] + partes[-1][0]).upper()

@app.route("/perfil")
def perfil():
    #datos de prueba hasta que este el back
    usuario = {"nombre_completo": "Emilio Monard", "email": "emilioelpro2005@gmail.com"}
    entradas = [
        {"pelicula": "La noche del cazador", "fecha": "Jue 18 sep", "hora": "20:45", "sucursal": "Palermo", "butacas": "D4 · D5"},
    ]
    vistas = [
        {"titulo": "Metrópolis", "generos": "Ciencia ficción"},
        {"titulo": "Cinema Paradiso", "generos": "Drama · Romance"},
        {"titulo": "Luces de la ciudad", "generos": "Comedia · Romance"},
    ]
    iniciales = sacar_iniciales(usuario["nombre_completo"])
    return render_template("perfil.html", usuario=usuario, iniciales=iniciales, entradas=entradas, vistas=vistas)

if __name__ == "__main__":
    app.run("127.0.0.1", port=8080,debug=True)