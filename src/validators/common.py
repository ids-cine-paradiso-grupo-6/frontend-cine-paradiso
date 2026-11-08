import math

from src import fechas

# Las funciones "leer_..." leen un campo del formulario y devuelven su valor.
# Si el campo está mal, agregan el mensaje a la lista "errores" y devuelven None.

def leer_valor(form, nombre, etiqueta, errores, obligatorio):
    # Devuelve el texto del campo, o None si está vacío (y avisa si era obligatorio)
    texto = form.get(nombre, "").strip()

    if texto == "":
        if obligatorio:
            errores.append(f"El campo «{etiqueta}» es obligatorio.")
        return None

    return texto

def revisar_rango(numero, etiqueta, minimo, maximo, errores):
    if minimo is not None and numero < minimo:
        errores.append(f"El campo «{etiqueta}» no puede ser menor a {minimo}.")

    if maximo is not None and numero > maximo:
        errores.append(f"El campo «{etiqueta}» no puede ser mayor a {maximo}.")

def leer_texto(form, nombre, etiqueta, errores, obligatorio=False, max_largo=None):
    texto = leer_valor(form, nombre, etiqueta, errores, obligatorio)
    if texto is None:
        return None

    if max_largo is not None and len(texto) > max_largo:
        errores.append(f"El campo «{etiqueta}» admite hasta {max_largo} caracteres.")
        return None

    return texto

def leer_numero(form, nombre, etiqueta, errores, obligatorio=False, minimo=None, maximo=None):
    texto = leer_valor(form, nombre, etiqueta, errores, obligatorio)
    if texto is None:
        return None

    try:
        numero = float(texto.replace(",", "."))
    except ValueError:
        errores.append(f"El campo «{etiqueta}» tiene que ser un número.")
        return None

    if not math.isfinite(numero):
        errores.append(f"El campo «{etiqueta}» tiene que ser un número.")
        return None

    revisar_rango(numero, etiqueta, minimo, maximo, errores)
    return numero

def leer_entero(form, nombre, etiqueta, errores, obligatorio=False, minimo=None, maximo=None):
    texto = leer_valor(form, nombre, etiqueta, errores, obligatorio)
    if texto is None:
        return None

    try:
        numero = int(texto)
    except ValueError:
        errores.append(f"El campo «{etiqueta}» tiene que ser un número entero.")
        return None

    revisar_rango(numero, etiqueta, minimo, maximo, errores)
    return numero

def leer_id(form, nombre, etiqueta, errores, obligatorio=False):
    texto = leer_valor(form, nombre, etiqueta, errores, obligatorio)
    if texto is None:
        return None

    if not texto.isdigit():
        errores.append(f"Elegí una opción válida en «{etiqueta}».")
        return None

    return int(texto)

def leer_ids(form, nombre, etiqueta, errores):
    ids = []

    for texto in form.getlist(nombre):
        if not texto.isdigit():
            errores.append(f"El campo «{etiqueta}» tiene una opción inválida.")
            return None

        ids.append(int(texto))

    return ids

def leer_fecha_hora(form, nombre, etiqueta, errores, obligatorio=False):
    texto = leer_valor(form, nombre, etiqueta, errores, obligatorio)
    if texto is None:
        return None

    fecha_hora = fechas.del_input_al_backend(texto)
    if fecha_hora is None:
        errores.append(f"La fecha y hora de «{etiqueta}» no es válida.")

    return fecha_hora

def leer_fecha(form, nombre, etiqueta, errores, obligatorio=False):
    texto = leer_valor(form, nombre, etiqueta, errores, obligatorio)
    if texto is None:
        return None

    fecha = fechas.validar_fecha(texto)
    if fecha is None:
        errores.append(f"La fecha de «{etiqueta}» no es válida.")

    return fecha