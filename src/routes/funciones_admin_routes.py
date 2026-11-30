from flask import Blueprint

from src import fechas
from src.abm import registrar_rutas
from src.constants import PESTANAS_FUNCIONES_Y_SALAS
from src.services.funciones_admin_service import obtener_funciones, obtener_funcion, crear_funcion, modificar_funcion, eliminar_funcion
from src.services.locales_salas_admin_service import obtener_salas
from src.services.peliculas_service import obtener_peliculas
from src.validators.funciones_admin_validator import validar_funcion_form

funciones_admin_bp = Blueprint("funciones_admin", __name__)

def armar_campos(token):
    peliculas, status = obtener_peliculas(token)
    if status >= 400:
        return None, peliculas, status

    salas, status = obtener_salas(token)
    if status >= 400:
        return None, salas, status

    opciones_peliculas = []
    for pelicula in peliculas:
        opciones_peliculas.append({"valor": pelicula.get("id"), "etiqueta": pelicula.get("titulo")})

    opciones_salas = []
    for sala in salas:
        etiqueta = f"{sala.get('local_nombre', '')} - {sala.get('nombre', '')}"
        opciones_salas.append({"valor": sala.get("id"), "etiqueta": etiqueta})

    campos = [
        {"nombre": "pelicula_id", "etiqueta": "Película", "tipo": "seleccion_id", "obligatorio": True, "opciones": opciones_peliculas},
        {"nombre": "sala_id", "etiqueta": "Sala", "tipo": "seleccion_id", "obligatorio": True, "opciones": opciones_salas},
        {"nombre": "fecha_hora", "etiqueta": "Fecha y hora", "tipo": "fechahora", "obligatorio": True},
        {"nombre": "precio", "etiqueta": "Precio", "tipo": "numero", "obligatorio": True, "minimo": 0, "maximo": 99999999.99},
        {"nombre": "idioma", "etiqueta": "Idioma", "tipo": "texto", "obligatorio": True, "max_largo": 20},
    ]

    return campos, None, 200

def armar_celdas(funcion):
    return [
        funcion.get("pelicula_titulo"),
        funcion.get("local_nombre"),
        funcion.get("sala_nombre"),
        fechas.para_mostrar(funcion.get("fecha_hora")),
        "$ " + str(funcion.get("precio")),
        funcion.get("idioma"),
    ]

def valores_desde_item(funcion):
    valores = dict(funcion)
    valores["fecha_hora"] = fechas.para_input_fechahora(funcion.get("fecha_hora"))

    return valores

CONFIG = {
    "plural": "funciones",
    "ruta": "/admin/funciones",
    "titulo": "Funciones y salas",
    "subtitulo": "Programá qué película se proyecta, en qué sala y a qué hora.",
    "eyebrow": "Gestión de contenido",
    "eyebrow_form": "Funciones y salas",
    "pestanas": PESTANAS_FUNCIONES_Y_SALAS,
    "nombre_singular": "función",
    "articulo": "la",
    "texto_nuevo": "Nueva función",
    "texto_eliminar": "Eliminar",
    "mensaje_eliminado": "Se eliminó la función.",
    "ayuda_al_eliminar": "Si ya tiene entradas vendidas, no se puede eliminar.",
    "campo_nombre": "pelicula_titulo",
    "campos_busqueda": ["pelicula_titulo", "sala_nombre", "local_nombre", "idioma"],
    "columnas": ["Película", "Local", "Sala", "Fecha y hora", "Precio", "Idioma"],
    "valores_nuevo": {"idioma": "Español"},
    "obtener_lista": obtener_funciones,
    "obtener_uno": obtener_funcion,
    "crear": crear_funcion,
    "modificar": modificar_funcion,
    "eliminar": eliminar_funcion,
    "validar_form": validar_funcion_form,
    "armar_celdas": armar_celdas,
    "armar_campos": armar_campos,
    "valores_desde_item": valores_desde_item,
}

registrar_rutas(funciones_admin_bp, CONFIG)