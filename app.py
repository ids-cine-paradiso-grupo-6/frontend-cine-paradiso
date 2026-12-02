from datetime import timedelta
import json

from flask import Flask, render_template, request, redirect, url_for, session, flash

from src import fechas
from src.cartelera import armar_cartelera, armar_dias, armar_generos
from src.constants import CANTIDAD_DIAS_CARTELERA, SECRET_KEY
from src.routes.auth_admin_routes import auth_admin_bp
from src.routes.auth_cliente_routes import auth_cliente_bp
from src.routes.escaner_admin_routes import escaner_admin_bp
from src.routes.estadisticas_admin_routes import estadisticas_admin_bp
from src.routes.funciones_admin_routes import funciones_admin_bp
from src.routes.funciones_cliente_routes import funciones_cliente_bp
from src.routes.locales_salas_admin_routes import locales_salas_admin_bp
from src.routes.peliculas_routes import peliculas_bp
from src.routes.compras_routes import compras_bp
from src.routes.peliculas_admin_routes import peliculas_admin_bp
from src.routes.servicios_admin_routes import servicios_admin_bp
from src.routes.servicios_cliente_routes import servicios_cliente_bp
from src.routes.usuarios_cliente_routes import usuarios_cliente_bp
from src.routes.usuarios_admin_routes import usuarios_admin_bp
from src.services.funciones_admin_service import obtener_funciones
from src.services.peliculas_service import obtener_peliculas
from src.services.locales_salas_admin_service import obtener_locales
from src.utils import sacar_iniciales, sacar_mensaje, formatear_numero

app = Flask(__name__)

if not SECRET_KEY:
    raise RuntimeError("Falta SECRET_KEY. Copiá .env.example a .env y completá el valor (init.sh lo hace).")
app.secret_key = SECRET_KEY

app.register_blueprint(auth_admin_bp)
app.register_blueprint(auth_cliente_bp)
app.register_blueprint(estadisticas_admin_bp)
app.register_blueprint(peliculas_bp)
app.register_blueprint(peliculas_admin_bp)
app.register_blueprint(funciones_admin_bp)
app.register_blueprint(funciones_cliente_bp)
app.register_blueprint(locales_salas_admin_bp)
app.register_blueprint(servicios_admin_bp)
app.register_blueprint(servicios_cliente_bp)
app.register_blueprint(usuarios_cliente_bp)
app.register_blueprint(usuarios_admin_bp)
app.register_blueprint(escaner_admin_bp)
app.register_blueprint(compras_bp)


def mostrar_cartelera(tab):
    q = request.args.get("q", "").strip().lower()
    dia = request.args.get("dia", 0, type=int)
    if dia < 0 or dia >= CANTIDAD_DIAS_CARTELERA:
        dia = 0
    fecha = fechas.fecha_actual_argentina() + timedelta(days=dia)

    genero = request.args.get("genero", "")
    idioma = request.args.get("idioma", "").strip()
    local_id = request.args.get("local_id", type=int)

    locales, status_locales = obtener_locales(None)
    if status_locales >= 400:
        locales = []

    peliculas, status = obtener_peliculas(None)
    if status >= 400:
        return render_template("index.html", tab=tab, error=sacar_mensaje(peliculas, status),
                               dias=armar_dias(dia), generos=[], genero=genero,
                               idiomas=[], idioma=idioma,
                               en_cartel=[], proximas=[], locales=locales, local_seleccionado=local_id)

    funciones, status = obtener_funciones(None, local_id=local_id)
    if status >= 400:
        funciones = []

    idiomas = sorted({f.get("idioma") for f in funciones if f.get("idioma")})

    if idioma:
        funciones = [f for f in funciones if (f.get("idioma") or "").lower() == idioma.lower()]

    if q:
        peliculas = [p for p in peliculas if q in p.get("titulo", "").lower()]

    en_cartel, proximas = armar_cartelera(peliculas, funciones, fecha, genero)

    return render_template("index.html", tab=tab, error=None, dias=armar_dias(dia),
                           generos=armar_generos(peliculas), genero=genero,
                           idiomas=idiomas, idioma=idioma,
                           en_cartel=en_cartel, proximas=proximas, locales=locales, local_seleccionado=local_id)

@app.route("/")
def home():
    return mostrar_cartelera("cartelera")


@app.route("/cartelera")
def cartelera():
    return mostrar_cartelera("cartelera")


# Alias para mantener compatibilidad con las plantillas que utilizan url_for("funcion").
# La ruta real está registrada en el blueprint funciones_cliente.
app.add_url_rule(
    "/funcion/<int:id>/butacas",
    endpoint="funcion",
    view_func=app.view_functions["funciones_cliente.seleccionar_butacas"],
    methods=["GET", "POST"],
)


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

EXPERIENCIAS_CINE = [
    {
        "etiqueta": "TODOS LOS JUEVES",
        "color": "dorado",
        "icono": "film",
        "titulo": "Ciclos Retro en 35mm",
        "descripcion": "Proyecciones en película de 35mm con el grano y la calidez del cine analógico. Una experiencia que ninguna pantalla doméstica puede replicar.",
        "detalle_extra": "Proyectores originales restaurados en Sala 1 (Abasto). Incluye ficha técnica impresa de colección y presentación previa a la función.",
        "imagen": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=800&q=80",
    },
    {
        "etiqueta": "VIERNES DE CADA MES",
        "color": "rojo",
        "icono": "moon",
        "titulo": "Noches de Terror",
        "descripcion": "Maratón de medianoche con clásicos del horror, efectos de sonido en vivo y sala completamente a oscuras. Para los verdaderos valientes.",
        "detalle_extra": "Funciones trasnoche desde las 23:45 hs en Abasto y Caballito. Ambientación sonora envolvente y clásicos sin cortes.",
        "imagen": "https://images.unsplash.com/photo-1509248961158-e54f6934749c?auto=format&fit=crop&w=800&q=80",
    },
    {
        "etiqueta": "SÁBADOS 15:00 HS",
        "color": "azul",
        "icono": "users",
        "titulo": "Funciones Inclusivas",
        "descripcion": "Funciones con audiodescripción, subtítulos ampliados, luz tenue y volumen moderado. El cine es para todxs.",
        "detalle_extra": "Sala adaptada sensorialmente, acceso prioritario sin filas y libertad de movimiento durante toda la proyección en todas nuestras sedes.",
        "imagen": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=800&q=80",
    },
    {
        "etiqueta": "VIE Y SÁB · RESERVA PREVIA",
        "color": "dorado",
        "icono": "sparkles",
        "titulo": "Acceso VIP con Cena",
        "descripcion": "Butacas premium reclinables, menú de autor a la butaca y sommelier de vinos. El cine como nunca lo imaginaste.",
        "detalle_extra": "Disponible combinando tu entrada con nuestros servicios VIP Sala Lounge o Butaca Reclinable en el paso de servicios.",
        "imagen": "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=800&q=80",
    },
    {
        "etiqueta": "SEDE PALERMO · VERANO",
        "color": "verde",
        "icono": "globe",
        "titulo": "Cine al Aire Libre",
        "descripcion": "Proyecciones bajo las estrellas en nuestra terraza de Abasto. Ambiente distendido, frazadas y picada incluida para una noche perfecta.",
        "detalle_extra": "Proyección láser 4K en pantalla gigante exterior con auriculares inalámbricos de alta fidelidad. Se reprograma en caso de lluvia.",
        "imagen": "https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?auto=format&fit=crop&w=800&q=80",
    },
    {
        "etiqueta": "QUINCENAL",
        "color": "azul",
        "icono": "chat",
        "titulo": "Cine-Debate con Especialistas",
        "descripcion": "Post-función con críticos y directores. Analizamos lenguaje cinematográfico, contexto histórico y simbolismos de cada obra.",
        "detalle_extra": "30 minutos de charla abierta con el público al finalizar los créditos. Ideal para estudiantes de cine y cinéfilos.",
        "imagen": "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=800&q=80",
    },
    {
        "etiqueta": "DOMINGOS SELECTOS",
        "color": "rojo",
        "icono": "bolt",
        "titulo": "Maratones de Trilogías",
        "descripcion": "3 películas seguidas, mismas butacas, sin interrupciones. Snacks especiales y material inédito entre funciones.",
        "detalle_extra": "Incluye intervalos de 20 minutos entre entregas, combos exclusivos en confitería y credencial conmemorativa del evento.",
        "imagen": "https://images.unsplash.com/photo-1478720568477-152d9b164e26?auto=format&fit=crop&w=800&q=80",
    },
    {
        "etiqueta": "RESERVA CON 48 HS",
        "color": "dorado",
        "icono": "cup",
        "titulo": "Experiencia Gourmet en Butaca",
        "descripcion": "Menú degustación de 5 pasos maridado con la película. La gastronomía como extensión del relato cinematográfico.",
        "detalle_extra": "Platos inspirados en la época y estética del film, servidos de forma silenciosa en momentos clave de la proyección.",
        "imagen": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=800&q=80",
    },
]

@app.route("/proximamente")
def proximamente():
    genero = request.args.get("genero", "")
    peliculas, status = obtener_peliculas(None)
    if status >= 400:
        return render_template(
            "proximamente.html",
            error=sacar_mensaje(peliculas, status),
            generos=[],
            genero=genero,
            proximas=[],
        )

    _, proximas = armar_cartelera(peliculas, [], fechas.fecha_actual_argentina(), genero)
    return render_template(
        "proximamente.html",
        error=None,
        generos=armar_generos(peliculas),
        genero=genero,
        proximas=proximas,
    )

@app.route("/experiencias")
def experiencias():
    return render_template("experiencias.html", experiencias=EXPERIENCIAS_CINE)

@app.route("/pago", methods=["GET", "POST"])
def pago():
    import time
    token = session.get("token")

    if not token:
        return redirect(url_for("auth_cliente.login"))

    compra = session.get("compra_en_curso") or {}

    from src.validators.compras_validator import (
        validar_datos_pago_form,
        parsear_servicios_json,
        resolver_butacas_por_codigos,
        detectar_paso_error_backend,
    )
    from src.services import api_client
    from src.services.compras_service import crear_compra

    # Recuperar los datos enviados por el formulario o la URL.
    if request.method == "POST":
        funcion_id_raw = request.form.get("funcion_id")
        butacas_codigos = request.form.getlist("butacas")
        servicios_json_raw = request.form.get("servicios_json")
    else:
        funcion_id_raw = request.args.get("funcion_id")
        butacas_codigos = request.args.getlist("butacas")
        servicios_json_raw = request.args.get("servicios_json")

    # Fallback a la sesión si no llegaron datos por form/URL.
    if not funcion_id_raw:
        funcion_id_raw = compra.get("funcion_id")

    if not butacas_codigos:
        butacas_codigos = compra.get("butacas_codigos", [])

    if not servicios_json_raw:
        servicios_sesion = compra.get("servicios", [])
        servicios_para_pago = [
            {
                "id_servicio": servicio.get("servicio_id"),
                "cantidad": servicio.get("cantidad", 1)
            }
            for servicio in servicios_sesion
            if servicio.get("servicio_id") is not None
        ]
        servicios_json_raw = json.dumps(servicios_para_pago)

    # Actualizar la sesión con lo que llegó por URL (GET), para que el timer siga vivo.
    if request.method == "GET" and funcion_id_raw and butacas_codigos:
        if not compra:
            # Reconstruir la compra básica a partir de la URL.
            compra = {
                "funcion_id": int(funcion_id_raw),
                "funcion": compra.get("funcion", {}),
                "butacas_codigos": butacas_codigos,
                "subtotal_entradas": 0.0,
                "entradas_total_fmt": "0",
                "servicios": [],
                "subtotal_servicios": 0.0,
                "servicios_total_fmt": "0",
                "total_fmt": "0",
                "bloqueo_expira": time.time() + 300,
            }
        else:
            compra["funcion_id"] = int(funcion_id_raw)
            compra["butacas_codigos"] = butacas_codigos
        session["compra_en_curso"] = compra
        session.modified = True

    try:
        datos = validar_datos_pago_form(funcion_id_raw, butacas_codigos)
    except ValueError as exc:
        flash(str(exc), "error")
        if compra:
            return redirect(url_for("servicios_cliente.elegir_servicios"))
        return redirect(url_for("cartelera"))

    id_funcion = datos["id_funcion"]
    butacas_codigos = datos["butacas"]

    servicios_payload = parsear_servicios_json(servicios_json_raw)

    def _redirigir_al_paso(paso):
        if paso == "butacas":
            return redirect(url_for("funcion", id=id_funcion))
        if paso in ("servicios", "pago"):
            return redirect(url_for("servicios_cliente.elegir_servicios"))
        return redirect(url_for("cartelera"))

    if request.method == "POST":
        butacas_backend, status = api_client.get(
            f"/funciones/{id_funcion}/butacas",
            token=token
        )

        if status >= 400 or not isinstance(butacas_backend, list):
            flash("No se pudieron obtener las butacas de la función.", "error")
            return _redirigir_al_paso("butacas")

        butacas_ids, faltantes = resolver_butacas_por_codigos(
            butacas_backend,
            butacas_codigos
        )

        if faltantes:
            flash(f"No existen las butacas: {', '.join(faltantes)}.", "error")
            return _redirigir_al_paso("butacas")

        respuesta, status = crear_compra(
            id_funcion,
            butacas_ids,
            servicios_payload,
            token
        )

        if status >= 400 or not isinstance(respuesta, dict) or "id" not in respuesta:
            mensaje = sacar_mensaje(respuesta, status)
            paso = detectar_paso_error_backend(mensaje)
            flash(mensaje, "error")
            return _redirigir_al_paso(paso)

        # Limpiar la compra en curso una vez confirmada.
        session.pop("compra_en_curso", None)

        return redirect(
            url_for(
                "compras.detalle_compra",
                id_compra=respuesta["id"]
            )
        )

    # Ya no existe la pantalla de tarjeta: si entran por GET a /pago, redirigimos
    if compra:
        return redirect(url_for("servicios_cliente.elegir_servicios"))
    return redirect(url_for("cartelera"))

# ============================================================================
# Confirmación de cuenta y restablecimiento de contraseña (links de mails)
# ============================================================================

@app.route("/confirmar/<token>")
def confirmar_cuenta(token):
    """El usuario hace click en el link del mail de bienvenida.
    Llama al backend para confirmar la cuenta y redirige al login."""
    from src.services import api_client

    # La ruta en el backend es /auth/confirmar-cuenta y recibe el token por query param
    respuesta, status = api_client.get(f"/auth/confirmar-cuenta?token={token}")
    if status >= 400:
        mensaje = sacar_mensaje(respuesta, status) if respuesta else "Token inválido o expirado."
        flash(mensaje, "error")
        return redirect(url_for("auth_cliente.login"))

    flash("¡Cuenta confirmada! Ya podés iniciar sesión.", "success")
    return redirect(url_for("auth_cliente.login"))


@app.route("/restablecer/<token>")
def restablecer_form(token):
    """Muestra el form para cargar la nueva contraseña."""
    return render_template("login/restablecer.html", token=token, error=None)


@app.route("/restablecer/<token>", methods=["POST"])
def restablecer_submit(token):
    """Envía la nueva contraseña al backend."""
    from src.services import api_client

    nueva_clave = (request.form.get("nueva_clave") or "").strip()
    if not nueva_clave or len(nueva_clave) < 6:
        return render_template(
            "login/restablecer.html",
            token=token,
            error="La contraseña debe tener al menos 6 caracteres.",
        )

    # La ruta en el backend es /auth/restablecer-clave
    respuesta, status = api_client.post(
        "/auth/restablecer-clave",
        {"token": token, "nueva_clave": nueva_clave},
    )

    if status >= 400:
        mensaje = sacar_mensaje(respuesta, status) if respuesta else "Token inválido o expirado."
        return render_template("login/restablecer.html", token=token, error=mensaje)

    flash("Contraseña restablecida. Iniciá sesión con tu nueva clave.", "success")
    return redirect(url_for("auth_cliente.login"))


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
