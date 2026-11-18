from flask import Blueprint, request, flash, session, redirect, url_for

from src import fechas
from src.abm import registrar_rutas
from src.services.peliculas_service import (
    obtener_peliculas,
    obtener_pelicula,
    obtener_generos,
    crear_pelicula,
    modificar_pelicula,
    eliminar_pelicula,
    importar_pelicula_omdb
)
from src.utils import celda_estado, sacar_mensaje, validar_admin
from src.validators.peliculas_validator import validar_pelicula_form

peliculas_bp = Blueprint("peliculas", __name__)

CAMPOS = [
    {"nombre": "titulo", "etiqueta": "Título", "tipo": "texto", "obligatorio": True, "max_largo": 200},
    {"nombre": "sinopsis", "etiqueta": "Sinopsis", "tipo": "textarea"},
    {"nombre": "duracion_min", "etiqueta": "Duración (minutos)", "tipo": "entero", "obligatorio": True, "minimo": 1, "maximo": 1000},
    {"nombre": "clasificacion", "etiqueta": "Clasificación", "tipo": "texto", "max_largo": 100},
    {"nombre": "poster_url", "etiqueta": "Enlace del póster", "tipo": "texto", "max_largo": 500},
    {"nombre": "fecha_estreno", "etiqueta": "Fecha de estreno", "tipo": "fecha"},
]

def armar_campos(token):
    generos, status = obtener_generos(token)
    if status >= 400:
        return None, generos, status

    opciones = []
    for genero in generos:
        opciones.append({"valor": genero.get("id"), "etiqueta": genero.get("nombre", "")})

    campos = CAMPOS + [{"nombre": "generos_ids", "etiqueta": "Géneros", "tipo": "multiple", "opciones": opciones}]

    return campos, None, 200

def armar_detalle(pelicula):
    nombres = []
    for genero in pelicula.get("generos") or []:
        nombres.append(genero.get("nombre", ""))

    partes = []
    if nombres:
        partes.append(", ".join(nombres))

    minutos = pelicula.get("duracion_min")
    if isinstance(minutos, int):
        partes.append(f"{minutos // 60}h {minutos % 60}m")

    return " · ".join(partes)

def armar_celdas(pelicula):
    celda_pelicula = {
        "tipo": "pelicula",
        "titulo": pelicula.get("titulo"),
        "poster_url": pelicula.get("poster_url"),
        "detalle": armar_detalle(pelicula),
    }

    return [
        celda_pelicula,
        pelicula.get("clasificacion"),
        fechas.para_mostrar_fecha(pelicula.get("fecha_estreno")),
        celda_estado(pelicula.get("activa"), "En cartel", "Fuera de cartel"),
    ]

def valores_desde_item(pelicula):
    ids_de_generos = []
    for genero in pelicula.get("generos") or []:
        ids_de_generos.append(str(genero.get("id")))

    valores = dict(pelicula)
    valores["fecha_estreno"] = fechas.para_input_fecha(pelicula.get("fecha_estreno"))
    valores["generos_ids"] = ids_de_generos

    return valores

def valores_desde_form(form):
    valores = form.to_dict()
    valores["generos_ids"] = form.getlist("generos_ids")

    return valores

CONFIG = {
    "plural": "peliculas",
    "ruta": "/admin/peliculas",
    "titulo": "Películas y cartelera",
    "subtitulo": "Administrá títulos, funciones y períodos de proyección.",
    "eyebrow": "Gestión de contenido",
    "eyebrow_form": "Películas y cartelera",
    "pestanas": None,
    "nombre_singular": "película",
    "articulo": "la",
    "texto_nuevo": "Nueva película",
    "texto_eliminar": "Dar de baja",
    "mensaje_eliminado": "Se dio de baja la película.",
    "campo_nombre": "titulo",
    "campos_busqueda": ["titulo", "clasificacion", "imdb_id"],
    "columnas": ["Película", "Clasificación", "Estreno", "Estado"],
    "valores_nuevo": {},
    "obtener_lista": obtener_peliculas,
    "obtener_uno": obtener_pelicula,
    "crear": crear_pelicula,
    "modificar": modificar_pelicula,
    "eliminar": eliminar_pelicula,
    "validar_form": validar_pelicula_form,
    "armar_celdas": armar_celdas,
    "armar_campos": armar_campos,
    "valores_desde_item": valores_desde_item,
    "valores_desde_form": valores_desde_form,
}

registrar_rutas(peliculas_bp, CONFIG)

@peliculas_bp.route("/admin/peliculas/importar", methods=["POST"])
def importar_imdb():
    acceso = validar_admin()
    if acceso:
        return acceso

    busqueda = request.form.get("busqueda", "").strip()
    if not busqueda:
        flash("Ingresá un título o un código de IMDb.", "danger")
        return redirect(url_for("peliculas.listar_peliculas"))

    respuesta, status = importar_pelicula_omdb(busqueda, session["token"])
    if status >= 400:
        flash(sacar_mensaje(respuesta, status), "danger")
        return redirect(url_for("peliculas.listar_peliculas"))

    mensaje = respuesta.get("mensaje") or "Película importada correctamente."
    flash(mensaje, "success")
    return redirect(url_for("peliculas.listar_peliculas"))