from flask import Flask, render_template, request, redirect, url_for
app = Flask(__name__)

@app.route("/")
def home():
    return render_template("base.html")

@app.route("/cartelera")
def cartelera():
    return render_template("base.html")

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