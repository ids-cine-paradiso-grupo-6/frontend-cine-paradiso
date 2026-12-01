from flask import Blueprint

from src.abm import registrar_rutas
from src.services.servicios_admin_service import obtener_servicios, crear_servicio, modificar_servicio, eliminar_servicio
from src.utils import celda_estado
from src.validators.servicios_admin_validator import validar_servicio_form

servicios_admin_bp = Blueprint("servicios_admin", __name__)

def armar_tipos():
    return [
        {"valor": "comida", "etiqueta": "Comida"},
        {"valor": "bebida", "etiqueta": "Bebida"},
        {"valor": "estacionamiento", "etiqueta": "Estacionamiento"},
        {"valor": "vip", "etiqueta": "VIP"},
        {"valor": "otro", "etiqueta": "Otro"},
    ]

def nombre_del_tipo(valor):
    for tipo in armar_tipos():
        if tipo["valor"] == valor:
            return tipo["etiqueta"]

    return valor

def armar_campos(token):
    campos = [
        {"nombre": "nombre", "etiqueta": "Nombre", "tipo": "texto", "obligatorio": True, "max_largo": 200},
        {"nombre": "descripcion", "etiqueta": "Descripción", "tipo": "textarea"},
        {
            "nombre": "precio", "etiqueta": "Precio", "tipo": "numero",
            "obligatorio": True, "minimo": 0, "maximo": 99999999.99,
        },
        {"nombre": "tipo", "etiqueta": "Tipo", "tipo": "seleccion", "opciones": armar_tipos()},
        {"nombre": "disponible", "etiqueta": "Disponible", "tipo": "casilla"},
    ]

    return campos, None, 200

def armar_celdas(servicio):
    return [
        servicio.get("nombre"),
        nombre_del_tipo(servicio.get("tipo")),
        f"$ {servicio.get('precio')}",
        celda_estado(servicio.get("disponible"), "Disponible", "No disponible"),
    ]

def valores_desde_form(form):
    valores = form.to_dict()
    valores["disponible"] = "disponible" in form

    return valores

def armar_config():
    return {
        "ruta": "/admin/servicios",
        "titulo": "Servicios",
        "subtitulo": "Cargá, modificá y dá de baja los servicios disponibles en todas las salas.",
        "nombre_singular": "servicio",
        "articulo": "el",
        "texto_nuevo": "Nuevo servicio",
        "texto_eliminar": "Eliminar",
        "mensaje_eliminado": "Se eliminó el servicio.",
        "ayuda_al_eliminar": "Si ya se vendió en alguna reserva, desmarcá «Disponible» en lugar de eliminarlo.",
        "campos_busqueda": ["nombre", "descripcion", "tipo"],
        "columnas": ["Servicio", "Tipo", "Precio", "Estado"],
        "valores_nuevo": {"tipo": "otro", "disponible": True},
        "obtener_lista": obtener_servicios,
        "crear": crear_servicio,
        "modificar": modificar_servicio,
        "eliminar": eliminar_servicio,
        "validar_form": validar_servicio_form,
        "armar_celdas": armar_celdas,
        "armar_campos": armar_campos,
        "valores_desde_form": valores_desde_form,
    }

registrar_rutas(servicios_admin_bp, armar_config())
