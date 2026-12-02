from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from src.constants import HORAS_ARGENTINA_RESPECTO_UTC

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

def dar_formato(texto, formato, si_falla):
    fecha = leer_fecha(texto)

    if fecha is None:
        return si_falla

    return fecha.strftime(formato)

def para_mostrar(texto):
    return dar_formato(texto, "%d/%m/%Y %H:%M", texto or "")

def para_mostrar_fecha(texto):
    return dar_formato(texto, "%d/%m/%Y", texto or "")

def para_mostrar_dia_mes(texto):
    return dar_formato(texto, "%d/%m", texto or "")

def para_input_fechahora(texto):
    return dar_formato(texto, "%Y-%m-%dT%H:%M", "")

def para_input_fecha(texto):
    return dar_formato(texto, "%Y-%m-%d", "")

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

def hora_actual_argentina():
    zona_argentina = timezone(timedelta(hours=HORAS_ARGENTINA_RESPECTO_UTC))
    return datetime.now(zona_argentina).replace(tzinfo=None)

def fecha_actual_argentina():
    return hora_actual_argentina().date()

def texto_de_hoy():
    hoy = hora_actual_argentina()

    dia = DIAS_DE_LA_SEMANA[hoy.weekday()]
    mes = MESES[hoy.month - 1]

    return f"{dia}, {hoy.day} {mes}".upper()