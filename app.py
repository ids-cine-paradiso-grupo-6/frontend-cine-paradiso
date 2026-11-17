from datetime import date, timedelta

from flask import Flask, render_template, request, redirect, url_for, session, flash

from src.cartelera import armar_cartelera, armar_dias, armar_generos
from src.constants import CANTIDAD_DIAS_CARTELERA, SECRET_KEY
from src.routes.auth_admin_routes import auth_admin_bp
from src.routes.auth_cliente_routes import auth_cliente_bp
from src.routes.escaner_routes import escaner_bp
from src.routes.estadisticas_routes import estadisticas_bp
from src.routes.funciones_admin_routes import funciones_admin_bp
from src.routes.funciones_cliente_routes import funciones_cliente_bp
from src.routes.locales_salas_routes import locales_salas_bp
from src.routes.peliculas_routes import peliculas_bp
from src.routes.compras_routes import compras_bp
from src.routes.peliculas_admin_routes import peliculas_admin_bp
from src.routes.servicios_admin_routes import servicios_admin_bp
from src.routes.servicios_cliente_routes import servicios_cliente_bp
from src.routes.usuarios_cliente_routes import usuarios_cliente_bp
from src.routes.usuarios_admin_routes import usuarios_admin_bp
from src.services.funciones_admin_service import obtener_funciones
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
app.register_blueprint(peliculas_admin_bp)
app.register_blueprint(funciones_admin_bp)
app.register_blueprint(funciones_cliente_bp)
app.register_blueprint(locales_salas_bp)
app.register_blueprint(servicios_admin_bp)
app.register_blueprint(servicios_cliente_bp)
app.register_blueprint(usuarios_cliente_bp)
app.register_blueprint(usuarios_admin_bp)
app.register_blueprint(escaner_bp)
app.register_blueprint(compras_bp)

def mostrar_cartelera(tab):
    # dia es cuantos dias despues de hoy (0 hoy, 1 mañana...), si viene cualquier cosa uso hoy
    dia = request.args.get("dia", 0, type=int)
    if dia < 0 or dia >= CANTIDAD_DIAS_CARTELERA:
        dia = 0
    fecha = date.today() + timedelta(days=dia)

    genero = request.args.get("genero", "")

    # los GET de peliculas y funciones son publicos, no hace falta token
    peliculas, status = obtener_peliculas(None)
    if status >= 400:
        return render_template("index.html", tab=tab, error=sacar_mensaje(peliculas, status),
                               dias=armar_dias(dia), generos=[], genero=genero,
                               en_cartel=[], proximas=[])

    # si fallan las funciones igual muestro las pelis, sin horarios
    funciones, status = obtener_funciones(None)
    if status >= 400:
        funciones = []

    en_cartel, proximas = armar_cartelera(peliculas, funciones, fecha, genero)

    return render_template("index.html", tab=tab, error=None, dias=armar_dias(dia),
                           generos=armar_generos(peliculas), genero=genero,
                           en_cartel=en_cartel, proximas=proximas)

@app.route("/")
def home():
    return mostrar_cartelera("cartelera")

@app.route("/cartelera")
def cartelera():
    return mostrar_cartelera("cartelera")

@app.route("/pelicula/<int:id>")
def pelicula(id):
    peliculas = {
        1: {
            "id": 1,
            "imdb_id": "tt0048424",
            "titulo": "La noche del cazador",
            "sinopsis": "Un falso predicador y asesino en serie se casa con una viuda ingenua para apoderarse de un botín oculto por su difunto esposo, mientras persigue sin piedad a los dos pequeños hijos de la mujer, únicos que conocen el escondite.",
            "duracion_min": 93,
            "duracion_texto": "1h 33m",
            "clasificacion": "Drama",
            "poster_url": "https://images.unsplash.com/photo-1536440136628-849c177e76a1?auto=format&fit=crop&w=800&q=80",
            "fecha_estreno": "18 Septiembre, 2026",
            "activa": True,
        },
        2: {
            "id": 2,
            "imdb_id": "tt0017136",
            "titulo": "Metrópolis",
            "sinopsis": "En una megalópolis futurista del siglo XXI dividida entre pensadores en la superficie y obreros en las profundidades, el hijo del líder de la ciudad se enamora de una activista que profetiza la llegada de un mediador.",
            "duracion_min": 148,
            "duracion_texto": "2h 28m",
            "clasificacion": "Ciencia ficción",
            "poster_url": "https://images.unsplash.com/photo-1485846234645-a62644f84728?auto=format&fit=crop&w=800&q=80",
            "fecha_estreno": "10 Enero, 2026",
            "activa": True,
        },
        3: {
            "id": 3,
            "imdb_id": "tt0095765",
            "titulo": "Cinema Paradiso",
            "sinopsis": "Un exitoso cineasta recuerda su infancia en un pequeño pueblo siciliano, donde descubrió la magia del cine de la mano del entrañable proyectorista local, una amistad que transformó su vida para siempre.",
            "duracion_min": 124,
            "duracion_texto": "2h 04m",
            "clasificacion": "Drama",
            "poster_url": "https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?auto=format&fit=crop&w=800&q=80",
            "fecha_estreno": "17 Noviembre, 2026",
            "activa": True,
        },
        4: {
            "id": 4,
            "imdb_id": "tt0021749",
            "titulo": "Luces de la ciudad",
            "sinopsis": "Un entrañable vagabundo se enamora de una joven florista ciega y entabla una amistad cómica con un millonario excéntrico, haciendo lo imposible para conseguir el dinero de la operación que le devolverá la vista.",
            "duracion_min": 87,
            "duracion_texto": "1h 27m",
            "clasificacion": "Comedia",
            "poster_url": "https://images.unsplash.com/photo-1574375927938-d5a98e8ffe85?auto=format&fit=crop&w=800&q=80",
            "fecha_estreno": "30 Enero, 2026",
            "activa": True,
        }
    }
    locales_funciones = [
        {
            "id": 1,
            "nombre": "Cine Paradiso Abasto",
            "direccion": "Av. Corrientes 3247, CABA",
            "salas": [
                {
                    "id": 4,
                    "nombre": "Sala 1",
                    "funciones": [
                        {"id": 1, "fecha": "08/11", "hora": "16:00", "precio": "7.500"},
                        {"id": 2, "fecha": "08/11", "hora": "18:30", "precio": "7.500"},
                        {"id": 3, "fecha": "09/11", "hora": "21:00", "precio": "7.500"},
                        {"id": 4, "fecha": "09/11", "hora": "23:30", "precio": "7.500"}
                    ]
                },
                {
                    "id": 5,
                    "nombre": "Sala 2",
                    "funciones": [
                        {"id": 5, "fecha": "08/11", "hora": "17:15", "precio": "7.500"},
                        {"id": 6, "fecha": "10/11", "hora": "20:00", "precio": "7.500"}
                    ]
                }
            ]
        },
        {
            "id": 2,
            "nombre": "Cine Paradiso Unicenter",
            "direccion": "Parana 3745, San Isidro",
            "salas": [
                {
                    "id": 1,
                    "nombre": "Sala 1",
                    "funciones": [
                        {"id": 7, "fecha": "08/11", "hora": "15:45", "precio": "7.500"},
                        {"id": 8, "fecha": "08/11", "hora": "18:15", "precio": "7.500"},
                        {"id": 9, "fecha": "09/11", "hora": "20:45", "precio": "7.500"}
                    ]
                },
                {
                    "id": 2,
                    "nombre": "Sala 2",
                    "funciones": [
                        {"id": 10, "fecha": "08/11", "hora": "19:00", "precio": "7.500"}
                    ]
                }
            ]
        },
        {
            "id": 3,
            "nombre": "Cine Paradiso Caballito",
            "direccion": "Antezana 247, CABA",
            "salas": [
                {
                    "id": 6,
                    "nombre": "Sala 1",
                    "funciones": [
                        {"id": 11, "fecha": "08/11", "hora": "17:00", "precio": "7.500"},
                        {"id": 12, "fecha": "09/11", "hora": "20:15", "precio": "7.500"}
                    ]
                }
            ]
        }
    ]
    pelicula = peliculas.get(id, peliculas[1])
    return render_template(
        "pelicula.html",
        pelicula=pelicula,
        locales=locales_funciones
    )

@app.route("/proximamente")
def proximamente():
    return mostrar_cartelera("proximos")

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
        "precio": 7500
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

    total = f"{len(seleccionadas) * 7500:,}".replace(",", ".")

    return render_template(
        "funcion.html",
        funcion=funcion_data,
        filas=filas,
        seleccionadas=seleccionadas,
        total=total
    )

@app.route("/servicios")
def servicios():
    funcion_data = {
        "pelicula": "La noche del cazador",
        "fecha_texto": "Jueves, 18 de septiembre",
        "hora_texto": "20:45 hs",
        "duracion_texto": "1h33m",
        "local": "Palermo",
        "sala": "Sala 3"
    }

    butacas = request.args.getlist("butacas") or ["D4", "D5"]
    entradas_total = f"{len(butacas) * 7500:,}".replace(",", ".")

    servicios_data = [
        {
            "id": 1,
            "nombre": "Combo Pochoclo Grande + 2 Gaseosas",
            "descripcion": "Balde gigante de pochoclo y dos vasos de 500ml",
            "precio": 10000,
            "precio_fmt": "10.000",
            "tipo": "combos",
            "disponible": True
        },
        {
            "id": 2,
            "nombre": "Combo Pochoclo Mediano + Gaseosa",
            "descripcion": "Pochoclo mediano y un vaso de gaseosa de 350ml",
            "precio": 7500,
            "precio_fmt": "7.500",
            "tipo": "combos",
            "disponible": True
        },
        {
            "id": 3,
            "nombre": "Combo Nachos + 2 Gaseosas",
            "descripcion": "Porción grande de nachos con dip de queso y dos gaseosas",
            "precio": 9000,
            "precio_fmt": "9.000",
            "tipo": "combos",
            "disponible": True
        },
        {
            "id": 4,
            "nombre": "Nachos con Queso",
            "descripcion": "Porción de nachos crujientes con dip de queso cheddar caliente",
            "precio": 8000,
            "precio_fmt": "8.000",
            "tipo": "snacks",
            "disponible": True
        },
        {
            "id": 5,
            "nombre": "Pochoclo Grande",
            "descripcion": "Balde gigante de pochoclo salado o dulce",
            "precio": 6000,
            "precio_fmt": "6.000",
            "tipo": "snacks",
            "disponible": True
        },
        {
            "id": 6,
            "nombre": "Pancho con Papas",
            "descripcion": "Pancho clásico con mostaza y kétchup acompañado de papas fritas",
            "precio": 5500,
            "precio_fmt": "5.500",
            "tipo": "snacks",
            "disponible": True
        },
        {
            "id": 7,
            "nombre": "Agua Mineral 500ml",
            "descripcion": "Botella de agua mineral sin gas",
            "precio": 1500,
            "precio_fmt": "1.500",
            "tipo": "bebidas",
            "disponible": True
        },
        {
            "id": 8,
            "nombre": "Gaseosa 500ml",
            "descripcion": "Vaso de gaseosa a elección: Coca-Cola, Sprite o Fanta",
            "precio": 2000,
            "precio_fmt": "2.000",
            "tipo": "bebidas",
            "disponible": True
        },
        {
            "id": 9,
            "nombre": "Cerveza Artesanal",
            "descripcion": "Pinta de cerveza artesanal IPA o Golden de tirada",
            "precio": 4500,
            "precio_fmt": "4.500",
            "tipo": "bebidas",
            "disponible": True
        },
        {
            "id": 10,
            "nombre": "Estacionamiento por Función",
            "descripcion": "Estacionamiento cubierto exclusivo dentro del complejo durante la función",
            "precio": 2000,
            "precio_fmt": "2.000",
            "tipo": "estacionamiento",
            "disponible": True
        },
        {
            "id": 11,
            "nombre": "Acceso VIP Sala Lounge",
            "descripcion": "Acceso a la sala de espera preferencial con bebidas de cortesía",
            "precio": 15000,
            "precio_fmt": "15.000",
            "tipo": "vip",
            "disponible": True
        },
        {
            "id": 12,
            "nombre": "Butaca VIP Reclinable",
            "descripcion": "Upgrade a butaca reclinable premium con mayor espacio y apoyabrazos doble",
            "precio": 5000,
            "precio_fmt": "5.000",
            "tipo": "vip",
            "disponible": True
        }
    ]

    return render_template(
        "servicios.html",
        funcion=funcion_data,
        butacas=butacas,
        entradas_total=entradas_total,
        servicios=servicios_data
    )

@app.route("/pago", methods=["GET", "POST"])
def pago():
    token = session.get("token")
    if not token:
        return redirect(url_for("auth_cliente.login"))

    if request.method == "POST":
        funcion_id_raw = request.form.get("funcion_id")
        butacas_codigos = request.form.getlist("butacas")
        servicios_json_raw = request.form.get("servicios_json", "[]")
    else:
        funcion_id_raw = request.args.get("funcion_id")
        butacas_codigos = request.args.getlist("butacas")
        servicios_json_raw = request.args.get("servicios_json", "[]")

    from src.validators.compras_validator import (
        validar_datos_pago_form,
        parsear_servicios_json,
        resolver_butacas_por_codigos,
        detectar_paso_error_backend,
    )
    from src.services import api_client
    from src.services.compras_service import crear_compra

    try:
        datos = validar_datos_pago_form(funcion_id_raw, butacas_codigos)
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("cartelera"))

    id_funcion = datos["id_funcion"]
    butacas_codigos = datos["butacas"]
    servicios_payload = parsear_servicios_json(servicios_json_raw)

    def _redirigir_al_paso(paso):
        if paso == "butacas":
            return redirect(url_for("funcion", id=id_funcion))
        if paso == "servicios":
            return redirect(url_for(
                "servicios",
                funcion_id=id_funcion,
                butacas=butacas_codigos,
                servicios_json=servicios_json_raw,
            ))
        if paso == "pago":
            return redirect(url_for(
                "pago",
                funcion_id=id_funcion,
                butacas=butacas_codigos,
                servicios_json=servicios_json_raw,
            ))
        return redirect(url_for("cartelera"))

    if request.method == "POST":
        butacas_backend, status = api_client.get(f"/funciones/{id_funcion}/butacas", token=token)
        if status >= 400 or not isinstance(butacas_backend, list):
            flash("No se pudieron obtener las butacas de la función.", "error")
            return _redirigir_al_paso("butacas")

        butacas_ids, faltantes = resolver_butacas_por_codigos(butacas_backend, butacas_codigos)
        if faltantes:
            flash(f"No existen las butacas: {', '.join(faltantes)}.", "error")
            return _redirigir_al_paso("butacas")

        respuesta, status = crear_compra(id_funcion, butacas_ids, servicios_payload, token)
        if status >= 400 or not isinstance(respuesta, dict) or "id" not in respuesta:
            mensaje = sacar_mensaje(respuesta, status)
            paso = detectar_paso_error_backend(mensaje)
            flash(mensaje, "error")
            return _redirigir_al_paso(paso)

        return redirect(url_for("compras.detalle_compra", id_compra=respuesta["id"]))

    funcion_data = {
        "pelicula": "La noche del cazador",
        "fecha_texto": "Jueves, 18 de septiembre",
        "hora_texto": "20:45 hs",
        "duracion_texto": "1h33m",
        "local": "Palermo",
        "sala": "Sala 3"
    }

    catalogo_por_id = {s["id"]: s for s in _catalogo_servicios_hardcodeado()}
    servicios_elegidos = []
    servicios_total_num = 0.0
    for s in servicios_payload:
        info = catalogo_por_id.get(s["id_servicio"])
        if not info:
            continue
        subtotal = info["precio"] * s["cantidad"]
        servicios_total_num += subtotal
        servicios_elegidos.append({
            "nombre": info["nombre"],
            "cantidad": s["cantidad"],
            "subtotal_fmt": f"{subtotal:,.0f}".replace(",", "."),
        })

    entradas_total_num = len(butacas_codigos) * 7500
    total_num = entradas_total_num + servicios_total_num

    return render_template(
        "pago.html",
        reserva_id=1,
        funcion=funcion_data,
        butacas=butacas_codigos,
        servicios=servicios_elegidos,
        entradas_total=f"{entradas_total_num:,.0f}".replace(",", "."),
        servicios_total=f"{servicios_total_num:,.0f}".replace(",", "."),
        total=f"{total_num:,.0f}".replace(",", ".")
    )


def _catalogo_servicios_hardcodeado():
    return [
        {"id": 1, "nombre": "Combo Pochoclo Grande + 2 Gaseosas", "precio": 10000},
        {"id": 2, "nombre": "Combo Pochoclo Mediano + Gaseosa", "precio": 7500},
        {"id": 3, "nombre": "Combo Nachos + 2 Gaseosas", "precio": 9000},
        {"id": 4, "nombre": "Nachos con Queso", "precio": 8000},
        {"id": 5, "nombre": "Pochoclo Grande", "precio": 6000},
        {"id": 6, "nombre": "Pancho con Papas", "precio": 5500},
        {"id": 7, "nombre": "Agua Mineral 500ml", "precio": 1500},
        {"id": 8, "nombre": "Gaseosa 500ml", "precio": 2000},
        {"id": 9, "nombre": "Cerveza Artesanal", "precio": 4500},
        {"id": 10, "nombre": "Estacionamiento por Función", "precio": 2000},
        {"id": 11, "nombre": "Acceso VIP Sala Lounge", "precio": 15000},
        {"id": 12, "nombre": "Butaca VIP Reclinable", "precio": 5000},
    ]

if __name__ == "__main__":
    app.run("127.0.0.1", port=8080, debug=True)
