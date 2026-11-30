from flask import Blueprint

from src.abm import registrar_rutas
from src.constants import PESTANAS_FUNCIONES_Y_SALAS
from src.services.locales_salas_admin_service import obtener_locales, obtener_salas, crear_sala, modificar_sala
from src.validators.locales_salas_admin_validator import validar_sala_form


locales_salas_admin_bp = Blueprint("locales_salas", __name__)

def armar_campos(token):
    locales, status = obtener_locales(token)
    if status >= 400:
        return None, locales, status

    opciones = []
    for local in locales:
        opciones.append({"valor": local.get("id"), "etiqueta": local.get("nombre")})

    campos = [
        {"nombre": "local_id", "etiqueta": "Local", "tipo": "seleccion_id", "obligatorio": True, "opciones": opciones},
        {"nombre": "nombre", "etiqueta": "Nombre de la sala", "tipo": "texto", "obligatorio": True, "max_largo": 100},
    ]

    return campos, None, 200

def armar_celdas(sala):
    return [
        sala.get("local_nombre"),
        sala.get("nombre"),
        f"{sala.get('capacidad')} butacas",
    ]

CONFIG = {
    "plural": "salas",
    "ruta": "/admin/salas",
    "titulo": "Funciones y salas",
    "subtitulo": "Cargá las salas de cada local. La capacidad es la cantidad de butacas de la sala y la define la base de datos.",
    "eyebrow": "Gestión de contenido",
    "eyebrow_form": "Funciones y salas",
    "pestanas": PESTANAS_FUNCIONES_Y_SALAS,
    "nombre_singular": "sala",
    "articulo": "la",
    "texto_nuevo": "Nueva sala",
    "texto_eliminar": None,
    "campo_nombre": "nombre",
    "campos_busqueda": ["nombre", "local_nombre"],
    "columnas": ["Local", "Sala", "Capacidad"],
    "valores_nuevo": {},
    "obtener_lista": obtener_salas,
    "crear": crear_sala,
    "modificar": modificar_sala,
    "validar_form": validar_sala_form,
    "armar_celdas": armar_celdas,
    "armar_campos": armar_campos,
}

registrar_rutas(locales_salas_admin_bp, CONFIG)