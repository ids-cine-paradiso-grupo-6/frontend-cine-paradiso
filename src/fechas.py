from datetime import datetime
from email.utils import parsedate_to_datetime

DIAS_DE_LA_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]

def leer_fecha(texto):
    if not texto:
        return None

    try:
        return datetime.fromisoformat(str(texto))
    except ValueError:
        pass

    try:
        return parsedate_to_datetime(str(texto)).replace(tzinfo=None)
    except (TypeError, ValueError):
        return None

def para_mostrar(texto):
    fecha = leer_fecha(texto)

    if fecha is None:
        return texto or ""

    return fecha.strftime("%d/%m/%Y %H:%M")

def para_mostrar_fecha(texto):
    fecha = leer_fecha(texto)

    if fecha is None:
        return texto or ""

    return fecha.strftime("%d/%m/%Y")

def para_mostrar_dia_mes(texto):
    fecha = leer_fecha(texto)

    if fecha is None:
        return texto or ""

    return fecha.strftime("%d/%m")

def para_input_fechahora(texto):
    fecha = leer_fecha(texto)

    if fecha is None:
        return ""

    return fecha.strftime("%Y-%m-%dT%H:%M")

def para_input_fecha(texto):
    fecha = leer_fecha(texto)

    if fecha is None:
        return ""

    return fecha.strftime("%Y-%m-%d")

def del_input_al_backend(texto):
    for formato in ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            fecha = datetime.strptime(texto, formato)
            return fecha.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            pass

    return None

def validar_fecha(texto):
    try:
        datetime.strptime(texto, "%Y-%m-%d")
        return texto
    except ValueError:
        return None

def texto_de_hoy():
    hoy = datetime.now()

    dia = DIAS_DE_LA_SEMANA[hoy.weekday()]
    mes = MESES[hoy.month - 1]

    return f"{dia}, {hoy.day} {mes}".upper()