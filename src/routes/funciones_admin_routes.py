from flask import Blueprint

from src import fechas
from src.abm import armar_pestanas_funciones_y_salas, registrar_rutas
from src.services.funciones_admin_service import (
    obtener_funciones,
    obtener_funcion,
    crear_funcion,
    modificar_funcion,
    eliminar_funcion,
)
from src.services.locales_salas_admin_service import obtener_salas
from src.services.peliculas_service import obtener_peliculas
from src.utils import armar_opciones
from src.validators.funciones_admin_validator import validar_funcion_form

funciones_admin_bp = Blueprint("funciones_admin", __name__)

def armar_opciones_de_salas(salas):
    opciones = []
    for sala in salas:
        etiqueta = f"{sala.get('local_nombre', '')} - {sala.get('nombre', '')}"
        opciones.append({"valor": sala.get("id"), "etiqueta": etiqueta})

    return opciones

def armar_campos(token):
    peliculas, status = obtener_peliculas(token)
    if status >= 400:
        return None, peliculas, status

    salas, status = obtener_salas(token)
    if status >= 400:
        return None, salas, status

    campos = [
        {
            "nombre": "pelicula_id", "etiqueta": "Película", "tipo": "seleccion_id",
            "obligatorio": True, "opciones": armar_opciones(peliculas, "titulo"),
        },
        {
            "nombre": "sala_id", "etiqueta": "Sala", "tipo": "seleccion_id",
            "obligatorio": True, "opciones": armar_opciones_de_salas(salas),
        },
        {"nombre": "fecha_hora", "etiqueta": "Fecha y hora", "tipo": "fechahora", "obligatorio": True},
        {
            "nombre": "precio", "etiqueta": "Precio", "tipo": "numero",
            "obligatorio": True, "minimo": 0, "maximo": 99999999.99,
        },
        {"nombre": "idioma", "etiqueta": "Idioma", "tipo": "texto", "obligatorio": True, "max_largo": 20},
    ]

    return campos, None, 200

def armar_celdas(funcion):
    return [
        funcion.get("pelicula_titulo"),
        funcion.get("local_nombre"),
        funcion.get("sala_nombre"),
        fechas.para_mostrar(funcion.get("fecha_hora")),
        f"$ {funcion.get('precio')}",
        funcion.get("idioma"),
    ]

def valores_desde_item(funcion):
    valores = dict(funcion)
    valores["fecha_hora"] = fechas.para_input_fechahora(funcion.get("fecha_hora"))

    return valores

def armar_config():
    return {
        "ruta": "/admin/funciones",
        "titulo": "Funciones y salas",
        "subtitulo": "Programá qué película se proyecta, en qué sala y a qué hora.",
        "pestanas": armar_pestanas_funciones_y_salas(),
        "nombre_singular": "función",
        "articulo": "la",
        "texto_nuevo": "Nueva función",
        "texto_eliminar": "Dar de baja la funcion",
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

registrar_rutas(funciones_admin_bp, armar_config())
