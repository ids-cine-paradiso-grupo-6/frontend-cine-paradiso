from flask import Blueprint
from src.abm import registrar_rutas
from src.utils import celda_estado
from src.services.peliculas_admin_service import obtener_peliculas, crear_pelicula, modificar_pelicula, eliminar_pelicula
from src.validators.peliculas_admin_validator import validar_pelicula_form

peliculas_admin_bp = Blueprint("peliculas_admin", __name__)

GENEROS = [
    {"valor": "accion", "etiqueta": "Acción"},
    {"valor": "comedia", "etiqueta": "Comedia"},
    {"valor": "drama", "etiqueta": "Drama"},
    {"valor": "terror", "etiqueta": "Terror"},
    {"valor": "ciencia_ficcion", "etiqueta": "Ciencia Ficción"},
    {"valor": "animacion", "etiqueta": "Animación"},
    {"valor": "otro", "etiqueta": "Otro"},
]

CAMPOS = [
    {"nombre": "titulo", "etiqueta": "Título", "tipo": "texto", "obligatorio": True, "max_largo": 200},
    {"nombre": "descripcion", "etiqueta": "Descripción / Sinopsis", "tipo": "textarea"},
    {"nombre": "duracion", "etiqueta": "Duración (minutos)", "tipo": "numero", "obligatorio": True, "minimo": 1, "maximo": 500},
    {"nombre": "genero", "etiqueta": "Género", "tipo": "seleccion", "opciones": GENEROS},
    {"nombre": "director", "etiqueta": "Director", "tipo": "texto", "max_largo": 100},
    {"nombre": "en_cartelera", "etiqueta": "En Cartelera", "tipo": "casilla"},
]

def nombre_del_genero(valor):
    for genero in GENEROS:
        if genero["valor"] == valor:
            return genero["etiqueta"]
    return valor

def armar_campos(token):
    return CAMPOS, None, 200

def armar_celdas(pelicula):
    return [
        pelicula.get("titulo"),
        nombre_del_genero(pelicula.get("genero")),
        str(pelicula.get("duracion")) + " min",
        celda_estado(pelicula.get("en_cartelera"), "En cartelera", "Inactiva"),
    ]

def valores_desde_form(form):
    valores = form.to_dict()
    valores["en_cartelera"] = "en_cartelera" in form
    return valores

CONFIG = {
    "plural": "peliculas",
    "ruta": "/admin/peliculas",
    "titulo": "Películas",
    "subtitulo": "Cargá, modificá y administrá las películas de la cartelera.",
    "eyebrow": "Gestión de contenido",
    "eyebrow_form": "Película",
    "pestanas": None,
    "nombre_singular": "película",
    "articulo": "la",
    "texto_nuevo": "Nueva película",
    "texto_eliminar": "Eliminar",
    "mensaje_eliminado": "Se eliminó la película.",
    "ayuda_al_eliminar": "Si la película tiene funciones asociadas, desmarcá «En cartelera» en lugar de eliminarla.",
    "campo_nombre": "titulo",
    "campos_busqueda": ["titulo", "director", "genero"],
    "columnas": ["Título", "Género", "Duración", "Estado"],
    "valores_nuevo": {"genero": "accion", "en_cartelera": True},
    "obtener_lista": obtener_peliculas,
    "crear": crear_pelicula,
    "modificar": modificar_pelicula,
    "eliminar": eliminar_pelicula,
    "validar_form": validar_pelicula_form,
    "armar_celdas": armar_celdas,
    "armar_campos": armar_campos,
    "valores_desde_form": valores_desde_form,
}

registrar_rutas(peliculas_admin_bp, CONFIG)