from flask import Blueprint

from src.abm import armar_pestanas_funciones_y_salas, registrar_rutas
from src.services.locales_salas_admin_service import obtener_locales, obtener_salas, crear_sala, modificar_sala
from src.utils import armar_opciones
from src.validators.locales_salas_admin_validator import validar_sala_form


locales_salas_admin_bp = Blueprint("locales_salas", __name__)

def armar_campos(token):
    locales, status = obtener_locales(token)
    if status >= 400:
        return None, locales, status

    campos = [
        {
            "nombre": "local_id", "etiqueta": "Local", "tipo": "seleccion_id",
            "obligatorio": True, "opciones": armar_opciones(locales, "nombre"),
        },
        {"nombre": "nombre", "etiqueta": "Nombre de la sala", "tipo": "texto", "obligatorio": True, "max_largo": 100},
    ]

    return campos, None, 200

def armar_celdas(sala):
    return [
        sala.get("local_nombre"),
        sala.get("nombre"),
        f"{sala.get('capacidad')} butacas",
    ]

def armar_config():
    return {
        "ruta": "/admin/salas",
        "titulo": "Funciones y salas",
        "subtitulo": (
            "Cargá las salas de cada local. La capacidad es la cantidad de butacas "
            "de la sala y la define la base de datos."
        ),
        "pestanas": armar_pestanas_funciones_y_salas(),
        "nombre_singular": "sala",
        "articulo": "la",
        "texto_nuevo": "Nueva sala",
        "campos_busqueda": ["nombre", "local_nombre"],
        "columnas": ["Local", "Sala", "Capacidad"],
        "obtener_lista": obtener_salas,
        "crear": crear_sala,
        "modificar": modificar_sala,
        "validar_form": validar_sala_form,
        "armar_celdas": armar_celdas,
        "armar_campos": armar_campos,
    }

registrar_rutas(locales_salas_admin_bp, armar_config())
